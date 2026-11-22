# D85 — Residency-aware VLT on g09: re-arm vs KV hold (arbiter / file) (`polyaxon/d85_compara.py`)

Mean over runs [min–max]. ANTT = mean of the per-model slowdowns vs the model alone; TTFT over all requests (unserved counted to the end of the run). Held without fit: seconds with a swap reservation in flight and its model still not placed. KV hold on: seconds with the controller's hold published (> 0 GB).

| arm | runs | ANTT | worst model | TTFT p90 (s) | TTFT p99 (s) | served | TPOT p50 (ms) | deactivations | held without fit (s) | re-arms | lapsed (120 s) | KV hold on (s) | arbiter lock (s, all engines) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no fix (D82) | 2 | 21,7 [17,4–26,1] | 37,2 [25,8–48,7] | 148 [139–156] | 204 [182–226] | 100,0% | 56,1 [55,7–56,6] | 98 [89–107] | 277 [241–312] | 0 | 0 | — | — |
| re-arm (D84) | 2 | 17,5 [16,2–18,7] | 30,6 [25,0–36,3] | 122 [111–133] | 193 [153–232] | 100,0% | 43,0 [42,5–43,4] | 112 [96–128] | 226 [196–256] | 36 [34–37] | 0 | — | — |
| re-arm (D85) | 1 | 33,4 | 50,3 | 215 | 297 | 100,0% | 88,8 | 75 | 369 | 14 | 0 | 0 | — |
| re-arm + KV hold, arbiter (expensive) | 1 | 20,7 | 28,7 | 131 | 161 | 100,0% | 41,4 | 107 | 252 | 31 | 0 | 252 | 244,7 |
| re-arm + KV hold, file (cheap) | 1 | 14,7 | 20,5 | 107 | 158 | 100,0% | 49,1 | 123 | 196 | 32 | 0 | 196 | — |
