#!/bin/bash
# Downloads the PDFs of the papers registered in reports/registro/referencias.md (R*) into referencias/pdf/.
# The PDFs are not versioned (copyright; origin is a public repo): run this script to rebuild the folder.
# Usage: referencias/fetch.sh   (from the repo root)
set -uo pipefail
cd "$(dirname "$0")"
mkdir -p pdf
get() {  # <file> <url>
  [ -s "pdf/$1" ] && { echo "ok (exists) $1"; return; }
  if curl -fsSL -A "Mozilla/5.0 (research paper fetch)" -o "pdf/$1.part" "$2" && head -c 4 "pdf/$1.part" | grep -q '%PDF'; then
    mv "pdf/$1.part" "pdf/$1"; echo "ok $1"
  else
    rm -f "pdf/$1.part"; echo "FAILED $1 <- $2"
  fi
}
# R1 Prism: the OSDI'26 version used in D55/D56 is ../Prism.pdf (repo root); the arXiv v3 is fetched too
M=/mnt/scratch/scheduler/prism-research; [ -s $M/Prism.pdf ] && cp -n $M/Prism.pdf pdf/R01_Prism_OSDI26.pdf
get R01_Prism_arXiv2505.04021v3.pdf https://arxiv.org/pdf/2505.04021v3
get R02_Clockwork_OSDI20.pdf https://arxiv.org/pdf/2006.02464
# R03 SwapServeLLM: only the Oxford Research Archive page (no direct PDF link), see README
[ -s $M/SuperInfer.pdf ] && cp -n $M/SuperInfer.pdf pdf/R04_SuperInfer.pdf
get R05_MuxServe_ICML24.pdf https://arxiv.org/pdf/2404.02015
get R06_Aegaeon_SOSP25.pdf https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf
get R07_ServerlessInTheWild_ATC20.pdf https://arxiv.org/pdf/2003.03423
# R08 GreedyDual-Size (USITS'97): HTML only, see README
get R09_QLM_SoCC24.pdf https://arxiv.org/pdf/2407.00047
get R10_SHEPHERD_NSDI23.pdf https://www.usenix.org/system/files/nsdi23-zhang-hong.pdf
get R11_DeltaZip_EuroSys25.pdf https://arxiv.org/pdf/2312.05215v3
get R12_BurstGPT_arXiv2401.17644v5.pdf https://arxiv.org/pdf/2401.17644v5
get R13_ServeGen_arXiv2505.09999v3.pdf https://arxiv.org/pdf/2505.09999v3
get R14_LMSYS-Chat-1M_ICLR24.pdf https://arxiv.org/pdf/2309.11998
get R15_LOS_Shmueli-Feitelson.pdf https://www.cs.huji.ac.il/~feit/papers/LOS04TR.pdf
get R16_VTC_OSDI24.pdf https://arxiv.org/pdf/2401.00588
get R17_DRF_NSDI11_TR.pdf https://www2.eecs.berkeley.edu/Pubs/TechRpts/2011/EECS-2011-18.pdf
get R18_ElasticKV_arXiv2608.23658.pdf https://arxiv.org/pdf/2608.23658
