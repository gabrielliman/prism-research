## Tabelas a 2 req/s

### Média das 7 cargas H

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 68.4 | 70.6 | 76.3 | 85.7 | 99.5 | 68.4 | 97.8 | 75.0 | 77.9 | 31.3 | 0.9 | 93.7 | 109.9 |
| Idle eviction 10 s + Reservation k=0 | 1 | 60.0 | 61.7 | 65.0 | 92.5 | 99.9 | 60.0 | 99.2 | 66.7 | 66.9 | 21.4 | 7.1 | 75.8 | 80.6 |
| Idle eviction 10 s + Reservation k=2 | 1 | 61.2 | 62.9 | 66.4 | 86.0 | 99.1 | 60.9 | 97.8 | 67.7 | 68.3 | 27.2 | 7.0 | 62.4 | 78.9 |
| Throughput swap (with Swap hold) | 1 | 67.3 | 68.4 | 71.2 | 82.3 | 99.5 | 67.2 | 94.7 | 73.7 | 73.1 | 34.2 | 2.4 | 98.4 | 63.4 |
| Residency-aware VLT + Best-fit victims | 1 | 48.1 | 49.9 | 54.5 | 85.1 | 99.1 | 48.0 | 94.9 | 59.8 | 58.4 | 43.0 | 7.4 | 38.1 | 87.3 |

### Uniforme

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 60.6 | 62.7 | 70.9 | 70.0 | 99.5 | 60.6 | 97.4 | 67.1 | 72.7 | 28.4 | 0.2 | 74.5 | 147.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 36.3 | 37.9 | 41.1 | 95.6 | 99.9 | 36.3 | 99.7 | 42.2 | 42.9 | 18.8 | 11.9 | 71.5 | 104.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 37.6 | 38.8 | 40.1 | 52.3 | 94.9 | 35.4 | 90.5 | 41.1 | 41.0 | 23.3 | 19.2 | 110.9 | 70.0 |
| Throughput swap (with Swap hold) | 1 | 73.9 | 74.1 | 75.5 | 70.0 | 98.8 | 73.9 | 97.7 | 75.5 | 76.2 | 3.7 | 0.1 | 61.4 | 61.0 |
| Residency-aware VLT + Best-fit victims | 1 | 46.7 | 48.2 | 52.5 | 80.4 | 99.5 | 46.7 | 98.8 | 52.5 | 54.6 | 28.8 | 3.3 | 43.6 | 110.0 |

### Grandes populares 0,9

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 44.6 | 47.1 | 52.7 | 88.6 | 97.2 | 44.6 | 94.7 | 50.1 | 53.6 | 0.0 | 3.5 | 320.4 | 116.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 36.4 | 38.2 | 40.4 | 98.2 | 99.7 | 36.4 | 99.1 | 45.0 | 42.7 | 0.0 | 18.3 | 196.5 | 51.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 37.4 | 39.1 | 43.3 | 98.4 | 99.8 | 37.4 | 99.3 | 45.7 | 45.9 | 6.1 | 13.9 | 132.3 | 63.0 |
| Throughput swap (with Swap hold) | 1 | 39.5 | 41.3 | 44.2 | 80.7 | 99.2 | 39.5 | 87.5 | 45.4 | 46.1 | 21.8 | 9.7 | 127.9 | 100.0 |
| Residency-aware VLT + Best-fit victims | 1 | 31.7 | 32.5 | 35.8 | 82.5 | 99.1 | 31.7 | 88.6 | 41.5 | 39.8 | 26.5 | 18.3 | 60.7 | 97.0 |

### Grandes populares 2,1

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 70.3 | 73.3 | 76.7 | 99.5 | 100.0 | 70.3 | 95.2 | 77.5 | 78.7 | 26.3 | 0.3 | 62.6 | 82.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 64.7 | 67.9 | 71.0 | 97.8 | 99.8 | 64.7 | 96.1 | 75.7 | 74.9 | 0.0 | 0.4 | 65.0 | 47.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 68.9 | 72.2 | 74.0 | 99.4 | 100.0 | 68.9 | 95.0 | 79.3 | 78.4 | 15.2 | 0.4 | 41.5 | 52.0 |
| Throughput swap (with Swap hold) | 1 | 42.1 | 44.3 | 48.6 | 92.3 | 99.8 | 42.1 | 82.2 | 59.5 | 53.7 | 29.0 | 6.4 | 49.2 | 65.0 |
| Residency-aware VLT + Best-fit victims | 1 | 31.7 | 35.2 | 41.3 | 98.0 | 99.7 | 31.7 | 91.6 | 56.2 | 48.9 | 23.1 | 10.7 | 62.1 | 55.0 |

### Pequenos populares 0,9

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 76.8 | 78.7 | 87.1 | 75.6 | 100.0 | 76.8 | 100.0 | 84.6 | 88.8 | 39.1 | 0.1 | 6.4 | 154.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 67.4 | 68.2 | 73.3 | 80.4 | 100.0 | 67.4 | 100.0 | 72.1 | 75.0 | 31.7 | 0.1 | 23.7 | 136.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 68.1 | 69.4 | 75.7 | 78.9 | 100.0 | 68.1 | 100.0 | 74.0 | 77.5 | 39.6 | 0.1 | 21.7 | 141.0 |
| Throughput swap (with Swap hold) | 1 | 82.1 | 82.9 | 85.4 | 76.1 | 100.0 | 82.1 | 99.7 | 85.1 | 86.0 | 37.8 | 0.1 | 12.3 | 59.0 |
| Residency-aware VLT + Best-fit victims | 1 | 63.2 | 64.4 | 69.9 | 84.7 | 100.0 | 63.2 | 100.0 | 67.7 | 70.5 | 52.2 | 0.1 | 21.4 | 136.0 |

### Pequenos populares 2,1

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 90.1 | 91.7 | 97.8 | 99.9 | 100.0 | 90.1 | 100.0 | 96.1 | 99.3 | 73.5 | 0.0 | 0.8 | 110.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 90.3 | 91.9 | 98.1 | 99.9 | 100.0 | 90.3 | 100.0 | 96.4 | 99.2 | 73.5 | 0.0 | 0.8 | 110.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 90.1 | 91.9 | 97.8 | 99.9 | 100.0 | 90.1 | 100.0 | 96.3 | 99.1 | 73.5 | 0.0 | 0.7 | 110.0 |
| Throughput swap (with Swap hold) | 1 | 96.7 | 97.2 | 98.7 | 99.8 | 100.0 | 96.7 | 100.0 | 98.8 | 99.4 | 94.1 | 0.0 | 0.1 | 31.0 |
| Residency-aware VLT + Best-fit victims | 1 | 93.9 | 94.8 | 97.3 | 99.9 | 100.0 | 93.9 | 100.0 | 96.7 | 98.3 | 90.5 | 0.0 | 0.1 | 38.0 |

### Popularidade real

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 88.8 | 89.6 | 91.8 | 93.6 | 100.0 | 88.8 | 100.0 | 93.5 | 93.4 | 51.9 | 0.1 | 2.4 | 58.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 88.0 | 89.2 | 90.4 | 93.9 | 99.9 | 88.0 | 99.9 | 92.6 | 91.5 | 25.9 | 0.1 | 4.2 | 60.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 86.7 | 88.1 | 90.2 | 94.5 | 100.0 | 86.7 | 100.0 | 92.1 | 91.7 | 29.6 | 0.1 | 4.8 | 57.0 |
| Throughput swap (with Swap hold) | 1 | 83.5 | 85.0 | 89.3 | 94.2 | 100.0 | 83.5 | 100.0 | 93.2 | 91.5 | 50.8 | 0.1 | 6.3 | 47.0 |
| Residency-aware VLT + Best-fit victims | 1 | 35.9 | 37.9 | 44.9 | 86.0 | 99.0 | 35.9 | 94.3 | 58.3 | 53.4 | 51.9 | 7.4 | 26.8 | 71.0 |

### Grandes populares 0,9 com rajadas

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 47.9 | 50.8 | 56.8 | 72.7 | 99.7 | 47.9 | 97.4 | 55.7 | 58.4 | 0.0 | 1.7 | 189.1 | 102.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 37.0 | 38.8 | 40.6 | 81.7 | 99.8 | 37.0 | 99.8 | 42.7 | 42.5 | 0.0 | 18.9 | 168.6 | 56.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 39.4 | 40.9 | 43.6 | 78.8 | 98.8 | 39.4 | 99.7 | 45.3 | 44.7 | 2.9 | 15.4 | 124.8 | 59.0 |
| Throughput swap (with Swap hold) | 1 | 53.5 | 54.2 | 56.9 | 63.0 | 98.5 | 52.9 | 96.0 | 58.4 | 59.0 | 2.3 | 0.4 | 432.0 | 81.0 |
| Residency-aware VLT + Best-fit victims | 1 | 33.5 | 36.2 | 40.3 | 63.9 | 96.7 | 32.8 | 91.1 | 45.4 | 43.6 | 28.1 | 12.1 | 52.1 | 104.0 |

### Controle de tamanhos (C10)

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1 | 55.9 | 59.9 | 74.3 | 86.4 | 99.8 | 55.9 | 97.3 | 81.0 | 82.7 | 1.7 | 0.3 | 66.1 | 96.0 |
| Idle eviction 10 s + Reservation k=0 | 1 | 47.2 | 48.6 | 54.7 | 95.0 | 100.0 | 47.2 | 100.0 | 62.0 | 58.5 | 47.8 | 3.0 | 35.6 | 79.0 |
| Idle eviction 10 s + Reservation k=2 | 1 | 46.8 | 49.9 | 58.0 | 93.9 | 100.0 | 46.8 | 100.0 | 63.9 | 63.3 | 43.9 | 2.2 | 31.1 | 85.0 |
| Throughput swap (with Swap hold) | 1 | 54.9 | 58.0 | 61.8 | 93.5 | 100.0 | 54.9 | 99.8 | 67.6 | 66.2 | 39.7 | 0.3 | 33.0 | 60.0 |
| Residency-aware VLT + Best-fit victims | 1 | 46.3 | 47.4 | 52.6 | 92.1 | 100.0 | 46.3 | 99.8 | 56.8 | 54.1 | 43.1 | 4.1 | 33.2 | 69.0 |

### Prazo relativo (S3 kA=5) por classe de tamanho, média das 7 cargas H

| política | 1–3B | 4–8B | 9–30B | 32B | GB·s/req 1–3B | GB·s/req 4–8B | GB·s/req 9–30B | GB·s/req 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 60.8 | 56.0 | 57.0 | 75.7 | 0.74 | 3.24 | 5.49 | 12.25 |
| Idle eviction 10 s + Reservation k=0 | 35.7 | 40.5 | 71.7 | 94.0 | 0.50 | 2.96 | 5.69 | 14.17 |
| Idle eviction 10 s + Reservation k=2 | 40.9 | 47.4 | 69.6 | 81.0 | 0.54 | 3.12 | 5.67 | 13.39 |
| Throughput swap (with Swap hold) | 71.2 | 63.7 | 69.2 | 40.5 | 1.17 | 4.22 | 9.17 | 10.41 |
| Residency-aware VLT + Best-fit victims | 54.0 | 56.7 | 39.9 | 58.5 | 1.10 | 4.13 | 8.27 | 13.70 |

### 32B e 14B no prazo relativo, por carga (média das repetições)

| política | Uniforme 32B | 14B | Grandes populares 0,9 32B | 14B | Grandes populares 2,1 32B | 14B | Pequenos populares 0,9 32B | 14B | Pequenos populares 2,1 32B | 14B | Popularidade real 32B | 14B | Grandes populares 0,9 com rajadas 32B | 14B | Controle de tamanhos (C10) 32B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 28.4 | 53.8 | 100.0 | 54.1 | 100.0 | 26.3 | 39.1 | 64.9 | 100.0 | 100.0 | 62.3 | 100.0 | 100.0 | 0.0 | 1.7 | 94.7 |
| Idle eviction 10 s + Reservation k=0 | 85.2 | 53.8 | 100.0 | 60.6 | 100.0 | 52.7 | 82.6 | 56.8 | 100.0 | 100.0 | 90.2 | 100.0 | 100.0 | 78.1 | 84.5 | 61.7 |
| Idle eviction 10 s + Reservation k=2 | 44.4 | 67.3 | 100.0 | 60.0 | 100.0 | 63.4 | 52.2 | 48.6 | 100.0 | 100.0 | 70.5 | 100.0 | 99.7 | 47.7 | 63.8 | 59.4 |
| Throughput swap (with Swap hold) | 3.7 | 56.7 | 21.8 | 55.3 | 65.6 | 51.1 | 39.1 | 37.8 | 100.0 | 100.0 | 50.8 | 100.0 | 2.3 | 83.2 | 39.7 | 66.2 |
| Residency-aware VLT + Best-fit victims | 35.8 | 28.8 | 38.2 | 27.1 | 66.1 | 23.1 | 56.5 | 56.8 | 100.0 | 50.0 | 82.0 | 57.8 | 30.8 | 35.5 | 74.1 | 49.6 |
