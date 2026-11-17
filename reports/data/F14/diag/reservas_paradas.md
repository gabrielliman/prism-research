# F14 — Reservas paradas (A14.5)

Gerado por `polyaxon/f14_diag_stall.py`. Médias por reserva.

| braço | reservado | reservas | duração (s) | parada (s) | % parada | vítimas | modelo·s bloqueados (cabiam) | como terminou |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2_A1_R0 | 14B/32B | 88 | 33.4 | 26.1 | 78% | 0.55 | 166 | {'expired': 16, 'admitted': 72} |
| A0.2_A1_R0 | 1B–8B | 189 | 30.6 | 25.0 | 82% | 0.32 | 83 | {'admitted': 156, 'expired': 33} |
| A0.2_A1_R2 | 14B/32B | 72 | 39.0 | 32.9 | 84% | 0.39 | 194 | {'admitted': 54, 'expired': 18} |
| A0.2_A1_R2 | 1B–8B | 181 | 31.0 | 25.7 | 83% | 0.26 | 70 | {'admitted': 143, 'expired': 38} |
