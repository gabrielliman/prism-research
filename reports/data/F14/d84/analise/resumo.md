# F14 — Resumo (f14d84-c1n10-r1, f14d84-c1n10-r2, f14d84-g09-r1, f14d84-g09-r2, f14d84-g09b-r1, f14d84-g21-r1, f14d84-real-r1, f14d84-t1-r1, f14d84-t1-r2)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 4 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 31.0 | 32.9 | 36.0 | 58.7 | 93.6 | 30.7 | 75.9 | 37.6 | 37.4 | 42.1 | 12.2 | 12.2 | 3.8 | 41.4 | 130.5 | 85.6 |
| A0.1+A1 (Idle eviction 50 s) | 27.0 | 28.2 | 29.8 | 67.6 | 96.5 | 27.0 | 88.7 | 34.0 | 31.3 | 35.2 | 0.0 | 0.0 | 0.0 | 130.7 | 441.0 | 21.8 |
| A2.1 (EDF) S6 kR=2 + re-arm | 19.0 | 20.2 | 23.2 | 60.3 | 95.5 | 18.8 | 84.6 | 26.1 | 25.4 | 36.8 | 7.7 | 7.7 | 6.6 | 99.9 | 264.1 | 105.8 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 19.5 | 21.2 | 25.3 | 58.8 | 95.6 | 19.1 | 77.5 | 32.1 | 29.5 | 44.4 | 11.1 | 13.0 | 4.8 | 22.7 | 227.0 | 115.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 12.8 | 13.8 | 16.4 | 59.2 | 93.6 | 12.6 | 73.1 | 17.7 | 17.7 | 23.1 | 3.8 | 3.8 | 3.4 | 56.6 | 123.8 | 105.0 |
| A14.9 (Max-slowdown swap) + re-arm | 19.8 | 21.7 | 26.2 | 57.5 | 95.0 | 19.5 | 78.0 | 30.1 | 29.5 | 40.5 | 8.6 | 9.0 | 1.7 | 59.3 | 208.8 | 124.8 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 22.8 | 23.8 | 25.7 | 57.5 | 93.0 | 22.8 | 75.3 | 26.4 | 26.6 | 31.1 | 4.3 | 4.3 | 4.3 | 45.6 | 152.7 | 96.5 |
| A0.1+A1 (Idle eviction 50 s) | 8.0 | 8.4 | 9.9 | 71.7 | 96.3 | 8.0 | 91.0 | 15.1 | 10.9 | 16.4 | 0.0 | 0.0 | 0.0 | 142.8 | 536.9 | 15.5 |
| A2.1 (EDF) S6 kR=2 + re-arm | 23.5 | 24.7 | 28.1 | 64.5 | 96.0 | 23.5 | 88.1 | 29.5 | 29.7 | 39.5 | 5.5 | 5.5 | 5.5 | 29.7 | 305.9 | 138.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 25.6 | 27.0 | 31.3 | 62.3 | 96.3 | 25.6 | 87.8 | 33.7 | 33.4 | 44.6 | 8.5 | 8.5 | 8.5 | 19.5 | 279.4 | 139.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 16.2 | 17.1 | 20.2 | 63.8 | 95.9 | 16.2 | 78.7 | 21.2 | 21.4 | 27.1 | 2.1 | 2.1 | 2.1 | 41.9 | 121.9 | 112.0 |
| A14.9 (Max-slowdown swap) + re-arm | 26.4 | 27.6 | 31.5 | 58.4 | 96.8 | 26.4 | 83.4 | 32.3 | 32.9 | 41.0 | 3.4 | 3.4 | 3.4 | 22.6 | 220.5 | 146.5 |

## H-G-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 10.6 | 12.3 | 15.4 | 78.7 | 94.1 | 10.6 | 65.4 | 19.7 | 17.3 | 21.8 | 13.5 | 13.5 | 0.0 | 91.6 | 181.4 | 79.0 |
| A0.1+A1 (Idle eviction 50 s) | 1.1 | 1.2 | 1.5 | 76.4 | 98.0 | 1.1 | 80.5 | 2.2 | 1.5 | 2.5 | 0.0 | 0.0 | 0.0 | 318.9 | 596.9 | 14.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 21.9 | 22.7 | 24.1 | 83.9 | 98.9 | 21.3 | 94.7 | 25.1 | 25.3 | 27.6 | 1.5 | 1.5 | 0.0 | 388.6 | 536.8 | 63.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 4.3 | 4.7 | 5.8 | 78.5 | 98.0 | 4.2 | 49.1 | 15.3 | 7.3 | 19.0 | 0.0 | 0.0 | 0.0 | 45.4 | 269.7 | 84.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 7.0 | 7.8 | 8.8 | 74.9 | 93.0 | 7.0 | 57.8 | 10.1 | 10.0 | 12.7 | 1.9 | 1.9 | 0.0 | 134.9 | 221.7 | 98.0 |
| A14.9 (Max-slowdown swap) + re-arm | 9.2 | 10.0 | 12.2 | 81.4 | 95.0 | 9.1 | 68.8 | 13.5 | 13.6 | 17.8 | 1.5 | 1.5 | 0.0 | 213.7 | 351.1 | 110.0 |

## H-P-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-P-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-real

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 70.5 | 74.6 | 79.0 | 61.5 | 98.7 | 70.2 | 84.8 | 80.5 | 80.5 | 83.9 | 28.2 | 28.2 | 0.0 | 0.2 | 28.2 | 59.0 |
| A0.1+A1 (Idle eviction 50 s) | 90.6 | 93.3 | 94.6 | 76.0 | 99.4 | 90.4 | 91.8 | 94.2 | 94.9 | 95.4 | 0.0 | 0.0 | 0.0 | 0.2 | 0.9 | 44.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 8.7 | 10.4 | 13.7 | 50.2 | 96.0 | 8.7 | 73.4 | 22.8 | 18.4 | 44.4 | 18.0 | 18.0 | 14.3 | 18.5 | 41.8 | 83.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 15.4 | 18.9 | 25.5 | 53.9 | 97.9 | 15.4 | 76.3 | 43.2 | 38.1 | 67.4 | 31.5 | 41.0 | 0.0 | 12.4 | 28.5 | 89.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 6.0 | 6.7 | 7.9 | 49.9 | 97.7 | 6.0 | 71.6 | 9.4 | 8.7 | 14.8 | 3.6 | 3.6 | 3.6 | 33.9 | 48.9 | 93.0 |
| A14.9 (Max-slowdown swap) + re-arm | 13.3 | 18.1 | 26.8 | 53.7 | 97.1 | 13.3 | 77.0 | 42.9 | 37.1 | 63.8 | 32.9 | 35.0 | 0.0 | 12.2 | 36.0 | 89.0 |

## H-G-0,9 rajadas

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 28.5 | 30.1 | 34.2 | 38.4 | 89.2 | 27.1 | 78.9 | 35.2 | 36.1 | 42.4 | 10.5 | 10.5 | 10.5 | 24.2 | 137.7 | 97.0 |
| A0.1+A1 (Idle eviction 50 s) | 27.5 | 29.7 | 33.2 | 42.4 | 92.7 | 27.5 | 89.3 | 43.1 | 38.4 | 45.1 | 0.0 | 0.0 | 0.0 | 48.6 | 533.3 | 20.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 17.3 | 18.7 | 22.1 | 38.6 | 90.5 | 17.0 | 78.4 | 23.8 | 23.9 | 32.8 | 7.7 | 7.7 | 7.7 | 32.9 | 130.2 | 106.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 26.4 | 28.2 | 32.8 | 36.9 | 89.7 | 24.9 | 86.4 | 34.7 | 35.0 | 46.2 | 7.1 | 7.1 | 7.1 | 16.8 | 277.8 | 123.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 18.6 | 20.6 | 24.8 | 43.7 | 85.3 | 17.6 | 78.7 | 26.4 | 26.8 | 33.9 | 9.4 | 9.4 | 9.4 | 30.5 | 104.7 | 110.0 |
| A14.9 (Max-slowdown swap) + re-arm | 23.6 | 25.1 | 28.9 | 35.8 | 89.5 | 22.4 | 77.4 | 29.6 | 30.8 | 38.9 | 1.9 | 1.9 | 1.9 | 25.5 | 216.1 | 132.0 |

## C10

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## C1n10 (10 × 8B)

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 34.0 | 36.3 | 42.2 | 87.0 | 100.0 | 34.0 | 99.9 | 45.2 | 44.5 | 55.5 | 45.2 | 34.2 | 34.2 | 9.9 | 37.9 | 40.0 |
| A0.1+A1 (Idle eviction 50 s) | 65.9 | 66.1 | 66.1 | 55.5 | 100.0 | 65.9 | 100.0 | 66.1 | 66.1 | 66.1 | 66.1 | 0.0 | 0.0 | 0.2 | 271.6 | 8.5 |
| A2.1 (EDF) S6 kR=2 + re-arm | 34.3 | 35.6 | 39.6 | 74.1 | 99.9 | 34.2 | 99.2 | 42.2 | 41.7 | 52.3 | 42.2 | 19.1 | 19.1 | 11.1 | 55.7 | 35.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 39.6 | 41.1 | 44.6 | 89.9 | 100.0 | 39.6 | 99.8 | 48.2 | 47.7 | 60.2 | 48.2 | 26.0 | 26.0 | 7.7 | 46.5 | 40.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 46.5 | 47.6 | 50.9 | 88.5 | 100.0 | 46.5 | 99.5 | 52.8 | 52.6 | 57.3 | 52.8 | 43.2 | 43.2 | 4.4 | 51.4 | 29.5 |
| A14.9 (Max-slowdown swap) + re-arm | 34.1 | 35.7 | 41.1 | 77.5 | 99.4 | 34.1 | 98.6 | 44.9 | 44.2 | 53.7 | 44.9 | 32.0 | 32.0 | 10.7 | 56.2 | 46.0 |

## T1 (12 × 8B)

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 76.2 | 77.1 | 78.5 | 56.5 | 99.0 | 75.4 | 98.6 | 79.4 | 79.3 | 83.0 | 79.4 | 23.8 | 23.8 | 0.1 | 28.4 | 56.5 |
| A0.1+A1 (Idle eviction 50 s) | 80.7 | 81.2 | 81.4 | 84.7 | 99.1 | 80.1 | 99.1 | 81.6 | 81.5 | 82.3 | 81.6 | 0.0 | 0.0 | 0.1 | 210.6 | 16.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 54.7 | 55.8 | 60.1 | 73.1 | 99.8 | 54.5 | 99.8 | 62.5 | 62.2 | 73.1 | 62.5 | 27.4 | 27.4 | 0.1 | 34.9 | 84.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 57.3 | 58.7 | 62.6 | 73.4 | 100.0 | 57.3 | 100.0 | 65.6 | 65.1 | 77.0 | 65.6 | 27.5 | 27.5 | 0.1 | 28.8 | 85.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 51.7 | 53.2 | 56.5 | 78.5 | 99.7 | 51.5 | 99.6 | 58.8 | 58.3 | 66.2 | 58.8 | 43.4 | 43.4 | 0.7 | 37.8 | 80.0 |
| A14.9 (Max-slowdown swap) + re-arm | 48.1 | 49.8 | 53.4 | 83.0 | 99.6 | 47.8 | 99.6 | 56.1 | 55.6 | 63.5 | 56.1 | 33.6 | 33.6 | 2.2 | 51.4 | 95.0 |

## Por classe de tamanho, média das 4 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | — | — | — | — | — | — | — | — |
| A0.4 (Throughput swap) | 41.6 | 1.92 | 40.2 | 1.28 | 30.9 | 0.88 | 13.6 | 2.20 |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | — | — | — | — | — | — | — | — |
| A14.3 (EDF with swap-time slack) S6 kR=2 | — | — | — | — | — | — | — | — |
| A9.2 (Residency-aware VLT) S6 kR=2 | — | — | — | — | — | — | — | — |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | — | — | — | — | — | — | — | — |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.9 (Max-slowdown swap) | — | — | — | — | — | — | — | — |
| A0.1+A1 (Idle eviction 50 s) | 15.9 | 1.91 | 44.4 | 2.21 | 20.0 | 0.20 | 33.5 | 1.77 |
| A2.1 (EDF) S6 kR=2 + re-arm | 44.3 | 1.75 | 49.5 | 1.49 | 32.1 | 1.16 | 10.0 | 2.24 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 37.0 | 1.57 | 47.3 | 1.44 | 34.2 | 0.97 | 16.8 | 2.33 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 32.2 | 1.48 | 32.9 | 1.12 | 17.7 | 0.91 | 11.6 | 2.86 |
| A14.9 (Max-slowdown swap) + re-arm | 40.0 | 1.63 | 45.1 | 1.45 | 35.0 | 1.00 | 9.0 | 2.24 |

