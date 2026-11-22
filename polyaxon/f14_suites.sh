#!/bin/bash
# F14 joint campaign suites (D66, D67, D68, D69, D70): baseline policies and the size-aware adaptations A14 in the same
# jobs (rule 3). One job = one workload x the 8 arms, interleaved; the arm order rotates between workloads/reps (the job
# k starts at arm k mod 8), so no arm always runs first or last. Rate: R = 4 req/s on the H workloads, C10 at its
# reference level (0.2 req/s per model). No preemption (D68), no fixed headroom (D69), hold for the swap target on
# (D69, PRISM_HOLD_SWAP default 1). A1 = A1.1 b=4 (+ kvcached 5% floor) + A1.2 30 s + A1.3 10 s (D38).
#   A0.2_A1      idle threshold 10 s + A1
#   A0.4         throughput swap + A1
#   A9.2         residency-aware virtual lag time (lvf, cost-aware with the F14 Ĉ_rot table), S3 kA=5 + A1
#   A2.1         EDF between models, S3 kA=5 + A1
#   A0.2_A1_R0   A0.2_A1 + A14.5 memory reservation with backfilling, k_F = 0
#   A0.2_A1_R2   the same, k_F = 2
#   A0.4_BF      A0.4 + A14.6 best-fit victim set
#   A9.2_BF      A9.2 + A14.6
# (A0.4 + A14.5 was cut by D70: hold-by-default already gives A0.4 most of the reservation.)
# D70: rep 1 of every workload first; rep 2 only for the arms that matter after rep 1 (F14_ARMS selects them).
# Writes polyaxon/configs/f14_camp_<W>_r<rep>_suite.tsv and the queue polyaxon/configs/f14_camp_queue_r<rep>.tsv.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REP=${F14_REP:-1}
CROT="PRISM_CROT_FILE=reports/registro/c_rot_f14.json"
A1="PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30 PRISM_MIN_RESIDENCY=10"
NOHR="PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0"
S3="PRISM_OVL_SLO_SPEC=S3:kA=5,kD=5"
declare -A ENV=(
  [A0.2_A1]="PRISM_IDLE_THRESHOLD=10 $A1 $CROT"
  [A0.4]="PRISM_EVICTION=throughput $NOHR $A1 $CROT"
  [A9.2]="PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 $NOHR $A1 $S3 $CROT"
  [A2.1]="PRISM_EVICTION=edf $NOHR $A1 $S3 $CROT"
  [A0.2_A1_R0]="PRISM_IDLE_THRESHOLD=10 $A1 PRISM_RESERVE=1 PRISM_RESERVE_KF=0 $CROT"
  [A0.2_A1_R2]="PRISM_IDLE_THRESHOLD=10 $A1 PRISM_RESERVE=1 PRISM_RESERVE_KF=2 $CROT"
  [A0.4_BF]="PRISM_EVICTION=throughput $NOHR $A1 PRISM_VICTIM_BESTFIT=1 $CROT"
  [A9.2_BF]="PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 $NOHR $A1 $S3 PRISM_VICTIM_BESTFIT=1 $CROT"
)
# D75: the deadline-based arms with the swap-time deadline S6 (k_R × Ĉ_rot of the F14 table, PRISM_CROT_FILE, also used
# by the client) at k_R ∈ {1, 2, 4}: EDF, EDF with swap-time slack (A14.3), Residency-aware VLT, Size-aware
# residency-aware VLT (A14.2). E.g. F14_ARMS="A0.2_A1 A0.4 A2.1_S6k2 A14.3_S6k2 A9.2_S6k2 A14.2_S6k2".
for k in 1 2 4; do
  S6="PRISM_OVL_SLO_SPEC=S6:kR=$k,kD=5"
  ENV[A2.1_S6k$k]="PRISM_EVICTION=edf $NOHR $A1 $S6 $CROT"
  ENV[A14.3_S6k$k]="PRISM_EVICTION=edf PRISM_EDF_COST_AWARE=1 $NOHR $A1 $S6 $CROT"
  ENV[A9.2_S6k$k]="PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 $NOHR $A1 $S6 $CROT"
  ENV[A14.2_S6k$k]="PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 PRISM_LVF_SIZE_AWARE=1 $NOHR $A1 $S6 $CROT"
done
# D76: A14.8 starvation-aware Throughput swap (HRRN aging + starvation bound S × Ĉ_rot(m)), S ∈ {5, 10}
# D81 item 6: A14.8 and A14.6 (the *_BF arms) are stopped; their arms stay only to reproduce F14. The never-run arm
# A14.8_S*_SF (D80 item 3, PRISM_SWAP_HOLD_SHORTFALL) was dropped; the flag stays in the code, default off.
for S in 5 10; do
  ENV[A14.8_S$S]="PRISM_EVICTION=throughput $NOHR $A1 PRISM_SWAP_AGING=hrrn PRISM_SWAP_STARVE_S=$S $CROT"
done
# D82: A14.9 Max-slowdown swap (PRISM_EVICTION=slowdown, policy/deadline.py slowdown_select; no SLO used)
ENV[A14.9]="PRISM_EVICTION=slowdown $NOHR $A1 $CROT"
# D84: the deadline-style arms with the stuck-reservation fix (PRISM_SWAP_REARM=1), and Prism's default idle threshold
# (50 s) with the same structural constraints A1 as the Idle eviction 10 s baseline (without A1 it froze in 69% of the
# F5 levels)
for a in A2.1_S6k2 A14.3_S6k2 A9.2_S6k2 A14.9; do ENV[${a}_RA]="${ENV[$a]} PRISM_SWAP_REARM=1"; done
ENV[A0.1_A1]="PRISM_IDLE_THRESHOLD=50 $A1 $CROT"
# D85: the root cause of the stuck reservations (the residents' KV grows into the memory freed for the swap target):
# the swap hold also stops KV growth. _HA = through the memory arbiter (expensive: a lock on every KV free-size check;
# the arbiter also guards activations), _HF = a lock-free patched kvcached free size reading the same hold
for a in A9.2_S6k2_RA A14.9_RA; do
  ENV[${a}_HA]="${ENV[$a]} PRISM_MEMORY_ARBITER=1 PRISM_KV_HOLD=arbiter"
  ENV[${a}_HF]="${ENV[$a]} PRISM_KV_HOLD=file"
done
read -r -a ARMS <<<"${F14_ARMS:-A0.2_A1 A0.4 A9.2 A2.1 A0.2_A1_R0 A0.2_A1_R2 A0.4_BF A9.2_BF}"
# workload -> step and rate
declare -A STEP=([unif]=ovl_h_unif [g09]=ovl_h_g09 [g21]=ovl_h_g21 [p09]=ovl_h_p09 [p21]=ovl_h_p21 [real]=ovl_h_real
                 [g09b]=ovl_h_g09b [C10]=ovl_sizes [C1n10]=ovl_mem [T1]=ovl_trace_big)
# D74: F14_RATE = total rate of the H workloads (default 4 req/s); C10 scales with it (0.2 req/s per model at 4). A
# rate other than 4 tags the files and job suffixes with "R<rate>" (f14_camp_R2_<w>_r<rep>_suite.tsv, f14r2-<w>-r<rep>).
HRATE=${F14_RATE:-4}
# D76: F14_TAG names a new campaign (e.g. D76 -> f14_camp_D76_<w>_r1_suite.tsv, jobs f14d76-<w>-r1) so the suites of
# earlier campaigns with the same rep number are not overwritten
TAG="${F14_TAG:-}"
if [ "$HRATE" != 4 ]; then TAG="${TAG}R${HRATE}"; fi
declare -A RATE=([C10]=$(python3 -c "print(round(0.2 * $HRATE / 4, 4))") [C1n10]=0.2 [T1]=1)  # D82: equal-size
# workloads of F5/F6 at their reference level (10 x 8B, 12 x 8B; exact dedicated baselines for the slowdown)
# D77: F14_WORKLOADS picks a subset (e.g. "g09 real unif p09"); F14_EXTRA_ENV is appended to every arm (e.g.
# PRISM_H_WORKLOADS=polyaxon/configs/h_workloads_no32b.json for the 14-model mix without the 32B)
read -r -a ORDER <<< "${F14_WORKLOADS:-g09 g21 real g09b unif p09 p21 C10}"  # the 32B-heavy ones first (the starvation case)
queue="$HERE/configs/f14_camp${TAG:+_$TAG}_queue_r${REP}.tsv"
echo "# F14 joint campaign rep $REP (polyaxon/f14_suites.sh; D66/D67/D70): suffix<TAB>suite" > "$queue"
k=0
for w in "${ORDER[@]}"; do
  f="$HERE/configs/f14_camp${TAG:+_$TAG}_${w}_r${REP}_suite.tsv"
  n=${#ARMS[@]}; s=$(( (k + REP - 1) % n ))
  {
    echo "# F14 joint campaign (2026-11-11, D66/D67/D69/D70), workload $w rep $REP: ${n} arms interleaved, order rotated by $s"
    for ((i = 0; i < n; i++)); do
      a=${ARMS[$(( (s + i) % n ))]}
      echo -e "${a}\tPRISM_STEPS=${STEP[$w]} PRISM_OVL_RATES=${RATE[$w]:-$HRATE} ${ENV[$a]}${F14_EXTRA_ENV:+ $F14_EXTRA_ENV}"
    done
  } > "$f"
  echo -e "f14${TAG,,}-${w,,}-r${REP}\tpolyaxon/configs/$(basename "$f")" >> "$queue"
  k=$((k + 1))
done
echo "wrote $queue"
