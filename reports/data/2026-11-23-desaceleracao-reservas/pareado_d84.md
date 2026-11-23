# D84: diferença pareada contra a *Throughput swap* (mesmo job), IC 95% por bootstrap estratificado por carga (`polyaxon/d84_pareado.py`)

Negativo = melhor que a *Throughput swap* (menos desaceleração, cauda menor); \* = IC não cruza zero. 2 pares por carga: IC frágil. 10000 reamostragens.

## com o 32B (g09, g21, g09b, real)

| política | pares | Δ ANTT (×) | IC 95% | Δ pior modelo (×) | IC 95% | Δ TTFT p99 (s) | IC 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 8 | -2,2* | [-2,7; -1,6] | -30,8* | [-36,2; -25,3] | -10 | [-34; +15] |
| Max-slowdown swap + re-arm | 8 | -5,0* | [-5,8; -4,2] | -35,0* | [-37,8; -32,2] | +86* | [+62; +110] |
| EDF + re-arm | 8 | +0,6 | [-3,3; +4,5] | +7,2 | [-20,2; +34,5] | +134* | [+85; +182] |
| EDF with swap-time slack + re-arm | 8 | +2,3 | [-0,2; +4,7] | +8,4 | [-7,0; +23,7] | +157* | [+85; +230] |
| Idle eviction 50 s | 8 | +112,4* | [+105,9; +118,8] | +351,0* | [+302,6; +399,6] | +492* | [+473; +511] |

## 8B iguais (C1n10, T1)

| política | pares | Δ ANTT (×) | IC 95% | Δ pior modelo (×) | IC 95% | Δ TTFT p99 (s) | IC 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 4 | -0,1 | [-0,4; +0,3] | -1,1* | [-1,5; -0,7] | +5* | [+2; +8] |
| Max-slowdown swap + re-arm | 4 | +0,8* | [+0,4; +1,3] | +0,7* | [+0,1; +1,3] | +27* | [+23; +32] |
| EDF + re-arm | 4 | +1,6* | [+1,2; +1,9] | +7,7* | [+3,2; +12,2] | +61* | [+37; +86] |
| EDF with swap-time slack + re-arm | 4 | +0,7* | [+0,6; +0,8] | +4,8* | [+3,6; +6,0] | +43* | [+43; +44] |
| Idle eviction 50 s | 4 | +20,6* | [+20,5; +20,7] | +76,1* | [+75,6; +76,5] | +327* | [+325; +328] |

## as 6 cargas

| política | pares | Δ ANTT (×) | IC 95% | Δ pior modelo (×) | IC 95% | Δ TTFT p99 (s) | IC 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 12 | -1,5* | [-1,9; -1,0] | -20,9* | [-24,4; -17,4] | -5 | [-21; +12] |
| Max-slowdown swap + re-arm | 12 | -3,1* | [-3,6; -2,5] | -23,1* | [-25,1; -21,1] | +66* | [+50; +82] |
| EDF + re-arm | 12 | +0,9 | [-1,8; +3,5] | +7,3 | [-11,1; +25,8] | +110* | [+75; +146] |
| EDF with swap-time slack + re-arm | 12 | +1,8* | [+0,1; +3,4] | +7,2 | [-3,1; +17,5] | +119* | [+71; +168] |
| Idle eviction 50 s | 12 | +81,8* | [+77,4; +86,1] | +259,4* | [+227,0; +291,7] | +437* | [+424; +449] |
