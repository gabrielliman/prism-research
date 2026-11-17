# F14 — Diagnóstico da reserva de memória (A14.5)

Gerado por `polyaxon/f14_diag_reserva.py` sobre 16 jobs; 530 reservas.

## Por braço

| braço | reservas | fração do tempo com reserva | duração p50 (s) | p90 (s) | terminou admitida | fase 1: esperando vítimas, p50 (s) | fase 2: memória livre até ativar, p50 (s) | memória livre parada p50 (GB) | vítimas por reserva | vítimas ocupadas | modelo·s bloqueados por reserva, p50 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2_A1_R0 | 277 | 84% | 25 | 60 | 82% | 0 | 15 | 18.9 | 0.4 | 0% | 165 |
| A0.2_A1_R2 | 253 | 80% | 30 | 60 | 78% | 0 | 15 | 16.6 | 0.3 | 0% | 201 |

## Por tamanho do modelo reservado (os dois braços)

| pesos (GB) | reservas | duração p50 (s) | fase 1 p50 (s) | fase 2 p50 (s) | admitida | como terminou |
| --- | --- | --- | --- | --- | --- | --- |
| 2.3 | 80 | 25 | 0 | 25 | 76% | {'expired': 19, 'admitted': 61} |
| 5.9 | 169 | 20 | 0 | 20 | 85% | {'admitted': 144, 'expired': 25} |
| 14.2 | 50 | 35 | 0 | 20 | 80% | {'admitted': 40, 'expired': 10} |
| 15.0 | 71 | 25 | 5 | 10 | 76% | {'admitted': 54, 'expired': 17} |
| 27.5 | 84 | 30 | 20 | 10 | 82% | {'expired': 15, 'admitted': 69} |
| 61.0 | 76 | 35 | 25 | 5 | 75% | {'admitted': 57, 'expired': 19} |
