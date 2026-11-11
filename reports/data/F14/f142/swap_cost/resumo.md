# F5.0a — custo real da rotação (decisão → modelo que entra pronto)

Gerado por `polyaxon/swap_cost.py`. Tempos em s, p50 / p90. `saída` = decisão → última vítima fora; `ciclo` = vítima fora → controlador decide ativar; `fila` = decisão de ativar → pedido no GPU scheduler; `carga` = pedido → pronto; `C_rot` = decisão → pronto (só rotações `ok`). `lapsed`: a ativação não veio em 120 s. Níveis VALIDA usados: 14; inválidos descartados: 0.

| modo de saída | pesos (GB) | rotações | ok / lapsed / vítima presa | saída | ciclo | fila | carga | C_rot | Ĉ_at | C_rot / Ĉ_at (p50) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| finish | – | 41 | 40 / 1 / 0 | 5,8 / 23,7 | 4,1 / 4,6 | 0,0 / 0,0 | 1,4 / 2,3 | 7,7 / 33,0 | – / – | – |
| finish | 2,3 | 29 | 29 / 0 / 0 | 0,4 / 3,5 | 4,6 / 4,7 | 0,0 / 0,0 | 0,4 / 0,9 | 5,4 / 7,9 | 0,6 / 0,6 | 9,0 |
| finish | 5,9 | 92 | 92 / 0 / 0 | 0,6 / 12,5 | 4,4 / 4,6 | 0,0 / 0,0 | 0,8 / 1,5 | 5,8 / 10,9 | 0,8 / 0,8 | 7,0 |
| finish | 15,0 | 38 | 38 / 0 / 0 | 5,5 / 17,1 | 3,4 / 4,8 | 0,0 / 0,0 | 1,3 / 2,0 | 6,6 / 23,0 | 1,4 / 1,4 | 4,7 |
| finish | 22,8 | 43 | 41 / 2 / 0 | 5,8 / 29,4 | 4,1 / 6,8 | 0,0 / 0,0 | 1,9 / 4,4 | 7,7 / 44,8 | 1,9 / 1,9 | 4,0 |
| finish | 27,5 | 51 | 49 / 2 / 0 | 9,4 / 22,2 | 4,4 / 46,5 | 0,0 / 0,0 | 2,4 / 4,1 | 8,7 / 74,5 | 2,2 / 2,2 | 4,0 |
| finish | 61,0 | 46 | 19 / 27 / 0 | 8,2 / 22,6 | 2,8 / 5,3 | 0,0 / 0,0 | 3,7 / 6,3 | 11,2 / 19,5 | 4,3 / 4,3 | 2,6 |
| preempt | – | 10 | 10 / 0 / 0 | 0,6 / 2,5 | 4,4 / 29,8 | 0,0 / 0,0 | 1,2 / 4,6 | 6,2 / 33,2 | – / – | – |
| preempt | 2,3 | 10 | 10 / 0 / 0 | 0,5 / 2,0 | 4,5 / 4,6 | 0,0 / 0,0 | 0,4 / 0,5 | 5,4 / 5,5 | 0,6 / 0,6 | 8,9 |
| preempt | 5,9 | 27 | 27 / 0 / 0 | 0,5 / 2,4 | 4,6 / 4,7 | 0,0 / 0,0 | 0,8 / 2,1 | 5,8 / 7,7 | 0,8 / 0,8 | 6,9 |
| preempt | 15,0 | 8 | 8 / 0 / 0 | 0,7 / 1,7 | 4,4 / 16,9 | 0,0 / 0,0 | 1,3 / 2,8 | 6,4 / 19,9 | 1,4 / 1,7 | 4,4 |
| preempt | 22,8 | 10 | 10 / 0 / 0 | 0,8 / 3,7 | 4,2 / 4,4 | 0,0 / 0,0 | 3,7 / 5,5 | 9,4 / 12,6 | 1,9 / 2,0 | 5,0 |
| preempt | 27,5 | 14 | 14 / 0 / 0 | 0,8 / 2,2 | 4,2 / 4,5 | 0,0 / 0,0 | 4,3 / 5,9 | 9,3 / 10,9 | 2,2 / 2,2 | 4,3 |
| preempt | 61,0 | 10 | 9 / 1 / 0 | 1,0 / 1,6 | 4,1 / 4,3 | 0,0 / 0,0 | 3,6 / 4,5 | 8,7 / 9,7 | 4,3 / 4,3 | 2,0 |

**Base do S6** (`c_rot.json`, chave `s6`): Ĉ_rot(m) = saída com preempção + espera pelo ciclo (medianas sobre 88 rotações com preempção: 5,1 s) + Ĉ_at(m) sem ativações à frente (F2.3).

| pesos (GB) | Ĉ_at (s) | Ĉ_rot (s) | C_rot medido com preempção, p50 (s) | n |
| --- | --- | --- | --- | --- |
| 2,3 | 0,6 | 5,7 | 5,4 | 10 |
| 5,9 | 0,8 | 5,9 | 5,8 | 27 |
| 15,0 | 1,4 | 6,5 | 6,4 | 8 |
| 22,8 | 1,9 | 7,0 | 9,4 | 10 |
| 27,5 | 2,2 | 7,2 | 9,3 | 14 |
| 61,0 | 4,3 | 9,3 | 8,7 | 9 |
