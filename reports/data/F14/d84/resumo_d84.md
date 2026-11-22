# D82 + D84 — resumo (`polyaxon/d84_resumo.py`)

D82: políticas por prazo sem a correção; D84: com a correção das reservas presas (`PRISM_SWAP_REARM`, "+ re-arm") e a *Idle eviction 50 s*. Média por carga (2 rep.), depois média das cargas do grupo. ANTT = média das desacelerações por modelo contra o modelo sozinho; pior = maior desaceleração; TTFT de todas as requisições.

## com o 32B (g09, g21, g09b, real)

| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | ANTT g09 | ANTT g21 | ANTT g09b | ANTT real |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Max-slowdown swap + re-arm | 13,7× | 30,5× | 190 | 255 | 119 | 13,5× | 17,3× | 15,4× | 8,8× |
| Residency-aware VLT + re-arm | 16,6× | 34,8× | 117 | 159 | 103 | 17,5× | 21,4× | 16,5× | 11,1× |
| Throughput swap (D82) | 18,7× | 66,8× | 119 | 174 | 82 | 16,9× | 33,5× | 16,5× | 8,1× |
| Throughput swap (D84) | 18,8× | 65,5× | 119 | 169 | 82 | 16,8× | 33,6× | 15,8× | 9,0× |
| EDF + re-arm | 19,3× | 72,7× | 243 | 303 | 99 | 18,6× | 25,7× | 23,3× | 9,8× |
| Max-slowdown swap | 20,0× | 39,1× | 131 | 188 | 96 | 15,3× | 25,3× | 17,5× | 21,8× |
| EDF with swap-time slack | 20,7× | 57,8× | 121 | 266 | 87 | 22,9× | 22,2× | 25,1× | 12,7× |
| EDF with swap-time slack + re-arm | 21,1× | 73,9× | 183 | 327 | 106 | 15,4× | 40,2× | 19,3× | 9,4× |
| EDF | 23,6× | 59,2× | 197 | 262 | 84 | 22,4× | 27,2× | 29,9× | 15,0× |
| Residency-aware VLT | 24,2× | 44,0× | 127 | 170 | 84 | 21,7× | 31,0× | 26,9× | 17,1× |
| Idle eviction 10 s | 35,3× | 122,1× | 260 | 561 | 79 | 62,6× | 34,1× | 35,9× | 8,7× |
| Idle eviction 50 s | 131,1× | 416,5× | 417 | 661 | 24 | 126,1× | 278,0× | 111,5× | 8,9× |

## 8B iguais (C1n10, T1)

| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | ANTT C1n10 | ANTT T1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 8,2× | 11,2× | 45 | 63 | 55 | 8,3× | 8,1× |
| Throughput swap (D84) | 8,3× | 12,3× | 33 | 58 | 48 | 7,5× | 9,0× |
| Throughput swap (D82) | 8,6× | 13,9× | 36 | 68 | 48 | 7,9× | 9,2× |
| Residency-aware VLT | 8,9× | 12,5× | 57 | 84 | 42 | 8,7× | 9,1× |
| EDF with swap-time slack + re-arm | 9,0× | 17,1× | 38 | 101 | 63 | 8,3× | 9,6× |
| Max-slowdown swap + re-arm | 9,1× | 13,0× | 54 | 86 | 70 | 9,2× | 9,0× |
| Max-slowdown swap | 9,3× | 14,0× | 59 | 92 | 48 | 9,2× | 9,4× |
| EDF with swap-time slack | 9,4× | 15,5× | 52 | 124 | 50 | 9,4× | 9,3× |
| EDF | 9,7× | 18,6× | 53 | 140 | 44 | 10,3× | 9,2× |
| EDF + re-arm | 9,8× | 20,0× | 45 | 120 | 60 | 10,0× | 9,7× |
| Idle eviction 10 s | 16,7× | 56,7× | 113 | 302 | 40 | 15,7× | 17,7× |
| Idle eviction 50 s | 28,9× | 88,3× | 241 | 385 | 12 | 17,6× | 40,1× |

## Âncora: *Throughput swap* nas duas campanhas

| carga | ANTT D82 | ANTT D84 | TPOT p50 D82 (ms) | TPOT p50 D84 (ms) | ΔTPOT |
| --- | --- | --- | --- | --- | --- |
| g09 | 16,9× | 16,8× | 52,6 | 49,7 | -6% |
| g21 | 33,5× | 33,6× | 86,6 | 83,4 | -4% |
| g09b | 16,5× | 15,8× | 50,0 | 51,0 | +2% |
| real | 8,1× | 9,0× | 59,9 | 56,1 | -6% |
| C1n10 | 7,9× | 7,5× | 44,5 | 45,0 | +1% |
| T1 | 9,2× | 9,0× | 45,9 | 46,8 | +2% |
