# F14 — Reservas paradas (A14.5, A14.7)

Gerado por `polyaxon/f14_diag_stall.py`. Médias por reserva. "sem saída" = parada e nenhum modelo saindo da GPU (DEACTIVATING).

| braço | reservado | reservas | duração (s) | parada (s) | % parada | % parada sem saída | vítimas | modelo·s bloqueados (cabiam) | como terminou |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2_A1_RP2_g09 | 14B/32B | 3 | 31.8 | 21.7 | 68% | 0% | 2.67 | 105 | {'admitted': 3} |
| A0.2_A1_RP2_g09 | 1B–8B | 9 | 11.7 | 4.5 | 38% | 19% | 1.00 | 36 | {'admitted': 8, 'short': 1} |
| A0.2_A1_RP2T_g09 | 14B/32B | 5 | 26.1 | 17.0 | 65% | 4% | 1.40 | 88 | {'admitted': 4, 'short': 1} |
| A0.2_A1_RP2T_g09 | 1B–8B | 4 | 13.8 | 5.0 | 36% | 9% | 1.25 | 31 | {'admitted': 4} |
| A0.2_A1_RP2G_g09 | 14B/32B | 5 | 24.1 | 16.0 | 67% | 0% | 1.60 | 92 | {'admitted': 3, 'short': 2} |
| A0.2_A1_RP2G_g09 | 1B–8B | 5 | 13.0 | 4.0 | 31% | 0% | 1.20 | 28 | {'admitted': 5} |
| A0.2_A1_RP2_unif | 14B/32B | 2 | 30.1 | 17.6 | 58% | 0% | 2.50 | 88 | {'admitted': 2} |
| A0.2_A1_RP2_unif | 1B–8B | 9 | 15.0 | 7.2 | 48% | 7% | 0.56 | 35 | {'admitted': 9} |
| A0.2_A1_RP2T_unif | 14B/32B | 2 | 30.1 | 20.1 | 67% | 0% | 2.00 | 90 | {'admitted': 2} |
| A0.2_A1_RP2T_unif | 1B–8B | 9 | 15.6 | 6.7 | 43% | 0% | 0.78 | 38 | {'admitted': 9} |
| A0.2_A1_RP2G_unif | 14B/32B | 2 | 30.1 | 17.6 | 58% | 0% | 2.50 | 88 | {'admitted': 2} |
| A0.2_A1_RP2G_unif | 1B–8B | 9 | 15.0 | 7.2 | 48% | 7% | 0.56 | 35 | {'admitted': 9} |
