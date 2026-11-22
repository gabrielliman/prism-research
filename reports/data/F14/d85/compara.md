# D85 — Residency-aware VLT on g09: re-arm vs KV hold (arbiter / file) (`polyaxon/d85_compara.py`)

Mean over runs [min–max]. ANTT = mean of the per-model slowdowns vs the model alone; TTFT over all requests (unserved counted to the end of the run). Held without fit: seconds with a swap reservation in flight and its model still not placed. KV hold on: seconds with the controller's hold published (> 0 GB).

| arm | runs | ANTT | worst model | TTFT p90 (s) | TTFT p99 (s) | served | TPOT p50 (ms) | deactivations | held without fit (s) | re-arms | lapsed (120 s) | KV hold on (s) | arbiter lock (s, all engines) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| no fix (D82) | 2 | 21,7 [17,4–26,1] | 37,2 [25,8–48,7] | 148 [139–156] | 204 [182–226] | 100,0% | 56,1 [55,7–56,6] | 98 [89–107] | 277 [241–312] | 0 | 0 | — | — |
| re-arm (D84) | 2 | 17,5 [16,2–18,7] | 30,6 [25,0–36,3] | 122 [111–133] | 193 [153–232] | 100,0% | 43,0 [42,5–43,4] | 112 [96–128] | 226 [196–256] | 36 [34–37] | 0 | — | — |
| re-arm (D85) | 2 | 25,8 [18,3–33,4] | 40,0 [29,7–50,3] | 155 [95–215] | 207 [118–297] | 100,0% | 64,9 [41,0–88,8] | 86 [75–98] | 305 [241–369] | 22 [14–30] | 0 | 0 | — |
| re-arm + KV hold, arbiter (expensive) | 2 | 18,8 [17,0–20,7] | 28,9 [28,7–29,0] | 144 [131–156] | 185 [161–208] | 100,0% | 46,5 [41,4–51,6] | 112 [107–118] | 249 [247–252] | 32 [31–34] | 0 | 249 [246–252] | 251,8 [244,7–259,0] |
| re-arm + KV hold, file (cheap) | 2 | 16,1 [14,7–17,6] | 27,4 [20,5–34,2] | 171 [107–236] | 258 [158–359] | 100,0% | 49,6 [49,1–50,1] | 124 [123–124] | 196 | 28 [23–32] | 0 | 196 | — |
