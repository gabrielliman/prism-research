# F14 — Resumo (f14d82-c1n10-r1, f14d82-c1n10-r2, f14d82-g09-r1, f14d82-g21-r1, f14d82-t1-r1, f14d82-t1-r2)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 2 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 37.5 | 42.4 | 49.3 | 74.0 | 98.9 | 37.5 | 72.7 | 59.2 | 59.1 | 61.5 | 0.0 | 0.0 | 0.0 | 5.0 | 390.4 | 70.0 |
| A0.4 (Throughput swap) | 16.2 | 17.2 | 19.4 | 64.3 | 93.0 | 16.1 | 64.3 | 22.4 | 21.4 | 26.4 | 5.8 | 5.8 | 2.1 | 92.7 | 183.4 | 80.0 |
| A2.1 (EDF) S6 kR=2 | 18.6 | 19.4 | 21.1 | 68.6 | 92.2 | 18.3 | 74.3 | 21.7 | 22.1 | 26.1 | 6.3 | 6.3 | 5.5 | 144.6 | 331.8 | 74.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 12.4 | 13.2 | 15.0 | 62.6 | 95.0 | 12.3 | 59.1 | 16.7 | 16.1 | 21.2 | 7.6 | 7.6 | 6.8 | 56.8 | 188.7 | 86.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 11.2 | 12.1 | 14.0 | 62.9 | 92.9 | 10.9 | 71.9 | 15.9 | 16.1 | 19.8 | 4.1 | 4.1 | 0.9 | 102.7 | 167.5 | 86.5 |
| A14.9 (Max-slowdown swap) | 15.2 | 16.0 | 18.2 | 64.8 | 92.3 | 15.1 | 72.9 | 18.9 | 19.3 | 23.8 | 2.8 | 2.8 | 2.1 | 75.5 | 170.7 | 103.5 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 42.1 | 46.5 | 50.5 | 72.9 | 99.7 | 42.1 | 82.1 | 51.5 | 52.2 | 53.8 | 0.0 | 0.0 | 0.0 | 4.5 | 442.6 | 60.0 |
| A0.4 (Throughput swap) | 23.0 | 23.7 | 25.7 | 52.8 | 93.1 | 22.9 | 72.9 | 26.2 | 27.0 | 32.1 | 4.2 | 4.2 | 4.2 | 42.4 | 143.9 | 91.0 |
| A2.1 (EDF) S6 kR=2 | 18.9 | 20.2 | 22.3 | 60.1 | 91.5 | 18.4 | 80.5 | 23.3 | 23.7 | 30.0 | 11.1 | 11.1 | 11.1 | 47.9 | 195.0 | 86.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 18.6 | 19.8 | 22.1 | 48.9 | 92.3 | 18.4 | 71.0 | 25.5 | 24.0 | 31.2 | 13.6 | 13.6 | 13.6 | 47.4 | 155.5 | 89.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 17.2 | 18.4 | 20.6 | 51.3 | 90.4 | 16.7 | 70.9 | 21.4 | 21.9 | 27.6 | 1.8 | 1.8 | 1.8 | 46.2 | 139.3 | 107.0 |
| A14.9 (Max-slowdown swap) | 22.6 | 23.8 | 26.8 | 50.6 | 91.2 | 22.5 | 75.0 | 27.5 | 28.4 | 34.2 | 4.2 | 4.2 | 4.2 | 32.4 | 150.2 | 121.0 |

## H-G-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 33.0 | 38.2 | 48.2 | 75.1 | 98.1 | 33.0 | 63.3 | 66.8 | 65.9 | 69.2 | 0.0 | 0.0 | 0.0 | 5.5 | 338.1 | 80.0 |
| A0.4 (Throughput swap) | 9.4 | 10.8 | 13.0 | 75.8 | 93.0 | 9.3 | 55.7 | 18.6 | 15.8 | 20.6 | 7.5 | 7.5 | 0.0 | 143.0 | 222.9 | 69.0 |
| A2.1 (EDF) S6 kR=2 | 18.2 | 18.7 | 19.9 | 77.2 | 92.9 | 18.1 | 68.1 | 20.1 | 20.5 | 22.2 | 1.5 | 1.5 | 0.0 | 241.3 | 468.5 | 63.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 6.2 | 6.5 | 7.8 | 76.4 | 97.6 | 6.2 | 47.1 | 7.9 | 8.3 | 11.3 | 1.5 | 1.5 | 0.0 | 66.2 | 221.9 | 83.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 5.2 | 5.9 | 7.3 | 74.4 | 95.3 | 5.1 | 72.8 | 10.4 | 10.3 | 12.0 | 6.4 | 6.4 | 0.0 | 159.1 | 195.8 | 66.0 |
| A14.9 (Max-slowdown swap) | 7.7 | 8.2 | 9.6 | 78.9 | 93.5 | 7.7 | 70.8 | 10.3 | 10.3 | 13.4 | 1.5 | 1.5 | 0.0 | 118.7 | 191.2 | 86.0 |

## H-P-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-P-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-real

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-G-0,9 rajadas

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## C10

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## C1n10 (10 × 8B)

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 56.4 | 56.9 | 58.2 | 41.0 | 99.7 | 56.3 | 98.2 | 59.2 | 59.0 | 63.1 | 59.2 | 0.0 | 0.0 | 0.2 | 193.3 | 17.0 |
| A0.4 (Throughput swap) | 35.7 | 37.9 | 43.4 | 88.1 | 99.9 | 35.7 | 99.4 | 45.6 | 45.2 | 54.7 | 45.6 | 26.5 | 26.5 | 9.8 | 41.0 | 37.0 |
| A2.1 (EDF) S6 kR=2 | 45.8 | 47.2 | 50.8 | 66.5 | 99.1 | 45.6 | 97.6 | 53.7 | 53.3 | 58.0 | 53.7 | 21.0 | 21.0 | 3.8 | 72.1 | 24.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 46.9 | 48.3 | 51.1 | 68.7 | 100.0 | 46.9 | 99.9 | 53.2 | 52.9 | 59.4 | 53.2 | 30.6 | 30.6 | 3.6 | 70.4 | 26.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 52.8 | 53.8 | 56.5 | 87.4 | 100.0 | 52.8 | 100.0 | 58.0 | 57.8 | 60.6 | 58.0 | 40.4 | 40.4 | 0.2 | 62.4 | 21.0 |
| A14.9 (Max-slowdown swap) | 48.5 | 49.6 | 52.4 | 79.0 | 99.7 | 48.5 | 99.3 | 53.7 | 53.6 | 57.5 | 53.7 | 40.7 | 40.7 | 2.4 | 65.1 | 23.0 |

## T1 (12 × 8B)

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 79.6 | 80.4 | 82.7 | 56.7 | 99.7 | 79.4 | 99.5 | 84.5 | 84.3 | 86.7 | 84.5 | 10.0 | 10.0 | 0.1 | 32.7 | 62.0 |
| A0.4 (Throughput swap) | 75.7 | 76.3 | 77.7 | 63.1 | 99.6 | 75.4 | 99.5 | 78.7 | 78.5 | 82.5 | 78.7 | 28.6 | 28.6 | 0.1 | 30.5 | 60.0 |
| A2.1 (EDF) S6 kR=2 | 62.2 | 64.1 | 67.7 | 63.4 | 99.1 | 61.6 | 98.9 | 70.0 | 69.6 | 76.6 | 70.0 | 46.8 | 46.8 | 0.1 | 33.0 | 64.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 58.8 | 59.8 | 63.9 | 69.1 | 98.9 | 57.8 | 98.5 | 66.1 | 65.8 | 75.2 | 66.1 | 33.3 | 33.3 | 0.1 | 33.3 | 74.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 53.6 | 54.7 | 57.8 | 69.1 | 99.5 | 53.2 | 99.4 | 59.7 | 59.3 | 64.5 | 59.7 | 31.6 | 31.6 | 0.3 | 50.8 | 63.5 |
| A14.9 (Max-slowdown swap) | 54.9 | 56.4 | 59.6 | 69.4 | 98.5 | 54.1 | 96.7 | 61.3 | 61.0 | 67.9 | 61.3 | 36.4 | 36.4 | 0.2 | 52.9 | 74.0 |

## Por classe de tamanho, média das 2 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 32.1 | 0.99 | 44.4 | 0.86 | 0.0 | 0.16 | 96.7 | 1.83 |
| A0.4 (Throughput swap) | 33.9 | 1.03 | 29.5 | 0.91 | 14.2 | 0.88 | 11.3 | 1.38 |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | 44.5 | 1.23 | 51.0 | 1.43 | 29.3 | 1.04 | 6.3 | 1.19 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 35.0 | 1.05 | 30.2 | 0.89 | 10.7 | 0.48 | 7.6 | 1.57 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 26.2 | 0.84 | 24.0 | 0.76 | 17.0 | 1.11 | 4.1 | 1.38 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | — | — | — | — | — | — | — | — |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.9 (Max-slowdown swap) | 37.6 | 1.10 | 36.2 | 1.10 | 18.0 | 0.90 | 2.8 | 1.28 |

