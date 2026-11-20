# Base D82 — resumo (`polyaxon/d82_resumo.py`)

Média por carga (2 rep.), depois média das cargas do grupo. ANTT = média das desacelerações por modelo contra o modelo sozinho; pior = maior desaceleração; TTFT de todas as requisições enviadas.

## com o 32B (g09, g21, g09b, real)

| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | posição média por ANTT | posição média por pior modelo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | 18,7× | 66,8× | 119 | 174 | 82 | 2,2 | 2,8 |
| Max-slowdown swap | 20,0× | 39,1× | 131 | 188 | 96 | 2,8 | 2,5 |
| EDF with swap-time slack | 20,7× | 57,8× | 121 | 266 | 87 | 3,0 | 3,2 |
| EDF | 23,6× | 59,2× | 197 | 262 | 84 | 4,0 | 3,8 |
| Residency-aware VLT | 24,2× | 44,0× | 127 | 170 | 84 | 4,0 | 3,2 |
| Idle eviction 10 s | 35,3× | 122,1× | 260 | 561 | 79 | 5,0 | 5,5 |

## 8B iguais (C1n10, T1)

| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | posição média por ANTT | posição média por pior modelo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | 8,6× | 13,9× | 36 | 68 | 48 | 2,0 | 3,0 |
| Residency-aware VLT | 8,9× | 12,5× | 57 | 84 | 42 | 1,5 | 1,5 |
| Max-slowdown swap | 9,3× | 14,0× | 59 | 92 | 48 | 4,0 | 2,5 |
| EDF with swap-time slack | 9,4× | 15,5× | 52 | 124 | 50 | 4,0 | 3,5 |
| EDF | 9,7× | 18,6× | 53 | 140 | 44 | 3,5 | 4,5 |
| Idle eviction 10 s | 16,7× | 56,7× | 113 | 302 | 40 | 6,0 | 6,0 |

