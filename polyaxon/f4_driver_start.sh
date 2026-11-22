#!/bin/bash
# Start an F4 campaign driver detached from the terminal (resumable).
#   default: the F4.4 campaign, state reports/data/F04/campanha_jobs.tsv, log reports/data/F04/driver.log
#   bash polyaxon/f4_driver_start.sh folga   -> headroom check (D37): queue polyaxon/configs/f4_folga_queue.tsv,
#                                                state reports/data/F04/folga_jobs.tsv, log reports/data/F04/driver_folga.log
cd "$(dirname "$0")/.."
log=reports/data/F04/driver.log
if [ "${1:-}" = folga ]; then
  export F4_QUEUE=polyaxon/configs/f4_folga_queue.tsv F4_STATE=reports/data/F04/folga_jobs.tsv
  log=reports/data/F04/driver_folga.log
elif [ "${1:-}" = f5ded ]; then  # F5 dedicated base (polyaxon/f5_ded_suites.sh)
  mkdir -p reports/data/F05/validador
  export F4_QUEUE=polyaxon/configs/f5_ded_queue.tsv F4_STATE=reports/data/F05/ded_jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F5/ded F4_VAL=reports/data/F05/validador F4_TIMEOUT=14400
  log=reports/data/F05/driver_ded.log
elif [ "${1:-}" = f5smoke ] || [ "${1:-}" = f5 ]; then  # F5.1 smoke / campaign (polyaxon/f5_suites.sh)
  k=$([ "$1" = f5 ] && echo camp || echo smoke)
  mkdir -p reports/data/F05/$k/validador
  export F4_QUEUE=polyaxon/configs/f5_${k}_queue.tsv F4_STATE=reports/data/F05/$k/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F5/$k F4_VAL=reports/data/F05/$k/validador F4_TIMEOUT=14400 \
    F4_MAX_WORKERS=36 F4_EXCLUSIVE='_C1n1[49]_'  # D47 worker budget; D48 C1 14/19 models alone on the node
  log=reports/data/F05/$k/driver.log
elif [ "${1:-}" = f60 ]; then  # F6.0 (polyaxon/f6_0_suites.sh): 20 levels per job, up to ~6.5 h
  mkdir -p reports/data/F06/f60/validador
  export F4_QUEUE=polyaxon/configs/f60_queue.tsv F4_STATE=reports/data/F06/f60/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F6/f60 F4_VAL=reports/data/F06/f60/validador F4_TIMEOUT=36000 \
    F4_MAX_WORKERS=0  # D50: no worker budget (D48: K1 is not the worker count); 3 jobs max still (F4_MAX_ACTIVE)
  log=reports/data/F06/f60/driver.log
elif [ "${1:-}" = f616 ]; then  # F6.16 screening (polyaxon/f6_16_suites.sh): 12 levels per job, up to ~4 h
  mkdir -p reports/data/F06/f616/validador
  export F4_QUEUE=polyaxon/configs/f616_queue.tsv F4_STATE=reports/data/F06/f616/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F6/f616 F4_VAL=reports/data/F06/f616/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=0  # D50: no worker budget; 3 jobs max (F4_MAX_ACTIVE)
  log=reports/data/F06/f616/driver.log
elif [ "${1:-}" = f615 ]; then  # F6.15 confirmation (polyaxon/f6_15_suites.sh): 15 levels per job, up to ~4 h; 20 jobs
  mkdir -p reports/data/F06/f615/validador
  export F4_QUEUE=polyaxon/configs/f615_queue.tsv F4_STATE=reports/data/F06/f615/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F6/f615 F4_VAL=reports/data/F06/f615/validador F4_TIMEOUT=28800 \
    F4_MAX_WORKERS=0  # D50: no worker budget; 3 jobs max (F4_MAX_ACTIVE)
  log=reports/data/F06/f615/driver.log
elif [ "${1:-}" = f14d76 ]; then  # F14 D76 campaign (F14_TAG=D76 polyaxon/f14_suites.sh): 7 levels per job, ~4-5 h
  mkdir -p reports/data/F14/d76/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_D76_queue_r1.tsv F4_STATE=reports/data/F14/d76/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/d76 F4_VAL=reports/data/F14/d76/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=20  # D72: one 15-model H job at a time
  log=reports/data/F14/d76/driver.log
elif [ "${1:-}" = f14n32 ]; then  # F14 no-32B exploratory campaign (D77): 4 workloads x 7 arms, 14 models
  mkdir -p reports/data/F14/n32/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_N32_queue_r1.tsv F4_STATE=reports/data/F14/n32/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/n32 F4_VAL=reports/data/F14/n32/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=20  # D72: one 14/15-model H job at a time
  log=reports/data/F14/n32/driver.log
elif [ "${1:-}" = f14n32v2 ]; then  # D78: A14.8 v2 on the 3 overloaded no-32B workloads (one job, 3 levels)
  mkdir -p reports/data/F14/n32/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_N32v2_queue.tsv F4_STATE=reports/data/F14/n32/jobs_v2.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/n32 F4_VAL=reports/data/F14/n32/validador F4_TIMEOUT=10800 \
    F4_MAX_WORKERS=20
  log=reports/data/F14/n32/driver_v2.log
elif [ "${1:-}" = f14n32v3 ]; then  # D79: A14.8 v3 on the 3 overloaded no-32B workloads (one job, 3 levels)
  mkdir -p reports/data/F14/n32/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_N32v3_queue.tsv F4_STATE=reports/data/F14/n32/jobs_v3.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/n32 F4_VAL=reports/data/F14/n32/validador F4_TIMEOUT=10800 \
    F4_MAX_WORKERS=20
  log=reports/data/F14/n32/driver_v3.log
elif [ "${1:-}" = f14d82 ]; then  # F14 D82 base: 6 arms x g09 g21 g09b real C1n10 T1 x 2 reps; one 15-model job at a time
  mkdir -p reports/data/F14/d82/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_D82_queue.tsv F4_STATE=reports/data/F14/d82/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/d82 F4_VAL=reports/data/F14/d82/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=0 F4_MAX_BIG=1
  log=reports/data/F14/d82/driver.log
elif [ "${1:-}" = f14d84 ]; then  # F14 D84: 4 deadline arms + re-arm, Throughput swap, Idle eviction 50 s; one 15-model job at a time
  mkdir -p reports/data/F14/d84/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_D84_queue.tsv F4_STATE=reports/data/F14/d84/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/d84 F4_VAL=reports/data/F14/d84/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=0 F4_MAX_BIG=1
  log=reports/data/F14/d84/driver.log
elif [ "${1:-}" = f14d85 ]; then  # F14 D85 short test: Residency-aware VLT + re-arm on g09, KV hold arbiter/file/off, 2 reps
  mkdir -p reports/data/F14/d85/validador
  export F4_QUEUE=polyaxon/configs/f14_camp_D85_queue.tsv F4_STATE=reports/data/F14/d85/jobs.tsv \
    F4_RAW=/mnt/scratch/scheduler/prism-raw/F14/d85 F4_VAL=reports/data/F14/d85/validador F4_TIMEOUT=25200 \
    F4_MAX_WORKERS=0 F4_MAX_BIG=1
  log=reports/data/F14/d85/driver.log
fi
setsid nohup /mnt/scratch/scheduler/opt-env/bin/python polyaxon/f4_driver.py >> "$log" 2>&1 < /dev/null &
echo "driver pid $! (log $log)"
