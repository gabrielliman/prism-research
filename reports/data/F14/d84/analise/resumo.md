# F14 — Resumo (f14d84-c1n10-r1, f14d84-c1n10-r2, f14d84-g09-r1, f14d84-g09-r2, f14d84-g09b-r1, f14d84-g09b-r2, f14d84-g21-r1, f14d84-g21-r2, f14d84-real-r1, f14d84-t1-r1, f14d84-t1-r2)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 4 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 27.5 | 29.2 | 32.0 | 59.6 | 92.9 | 27.2 | 75.5 | 34.0 | 33.5 | 38.3 | 11.4 | 11.4 | 3.7 | 47.6 | 132.2 | 85.0 |
| A0.1+A1 (Idle eviction 50 s) | 23.0 | 24.4 | 26.4 | 65.4 | 95.8 | 22.9 | 89.8 | 30.3 | 28.1 | 31.6 | 0.0 | 0.0 | 0.0 | 130.8 | 476.4 | 20.6 |
| A2.1 (EDF) S6 kR=2 + re-arm | 18.8 | 19.8 | 22.6 | 62.0 | 95.4 | 18.5 | 85.0 | 24.8 | 24.5 | 34.1 | 6.0 | 6.0 | 5.0 | 97.5 | 272.7 | 100.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 17.1 | 18.6 | 22.4 | 59.4 | 95.7 | 16.8 | 74.5 | 29.1 | 26.1 | 39.9 | 11.2 | 12.1 | 6.0 | 24.5 | 205.4 | 108.6 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 12.6 | 13.7 | 16.2 | 59.8 | 93.6 | 12.4 | 71.3 | 17.4 | 17.5 | 22.9 | 3.9 | 3.9 | 3.4 | 59.7 | 125.0 | 104.9 |
| A14.9 (Max-slowdown swap) + re-arm | 18.7 | 20.4 | 24.6 | 58.2 | 94.8 | 18.4 | 75.9 | 27.7 | 27.4 | 36.9 | 6.6 | 6.9 | 1.7 | 73.2 | 212.5 | 123.4 |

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
| A0.4 (Throughput swap) | 12.1 | 13.5 | 15.9 | 80.4 | 94.6 | 12.1 | 68.5 | 20.2 | 17.8 | 22.1 | 13.1 | 13.1 | 0.0 | 92.4 | 171.0 | 74.5 |
| A0.1+A1 (Idle eviction 50 s) | 1.4 | 1.5 | 1.8 | 76.1 | 96.6 | 1.4 | 87.3 | 2.7 | 1.8 | 2.9 | 0.0 | 0.0 | 0.0 | 252.5 | 596.1 | 15.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 19.8 | 20.4 | 21.7 | 85.6 | 99.0 | 19.4 | 93.4 | 22.4 | 22.7 | 25.2 | 1.5 | 1.5 | 0.0 | 266.6 | 484.2 | 63.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 4.0 | 4.3 | 5.4 | 78.4 | 98.5 | 4.0 | 50.0 | 14.4 | 6.9 | 18.0 | 1.0 | 1.0 | 0.0 | 41.3 | 225.0 | 80.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 6.5 | 7.2 | 8.3 | 75.5 | 96.0 | 6.5 | 56.1 | 9.3 | 9.2 | 11.9 | 2.0 | 2.0 | 0.0 | 119.5 | 178.8 | 91.0 |
| A14.9 (Max-slowdown swap) + re-arm | 8.7 | 9.5 | 11.5 | 81.3 | 95.2 | 8.6 | 66.1 | 12.8 | 12.9 | 16.5 | 1.5 | 1.5 | 0.8 | 203.9 | 305.8 | 107.0 |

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
| A0.4 (Throughput swap) | 26.2 | 27.6 | 31.0 | 39.8 | 88.2 | 25.3 | 77.9 | 32.2 | 32.6 | 38.8 | 8.4 | 8.4 | 8.4 | 28.6 | 125.0 | 97.0 |
| A0.1+A1 (Idle eviction 50 s) | 25.7 | 28.7 | 33.3 | 43.2 | 92.7 | 25.7 | 89.9 | 41.3 | 38.1 | 43.4 | 0.0 | 0.0 | 0.0 | 62.5 | 533.8 | 19.5 |
| A2.1 (EDF) S6 kR=2 + re-arm | 18.0 | 19.2 | 22.3 | 41.8 | 90.9 | 17.6 | 79.5 | 23.6 | 24.1 | 32.3 | 4.8 | 4.8 | 4.8 | 35.6 | 143.6 | 107.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 22.6 | 24.3 | 29.0 | 40.1 | 91.2 | 21.6 | 84.8 | 32.1 | 31.9 | 43.3 | 13.8 | 12.4 | 12.4 | 18.9 | 200.3 | 115.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 18.5 | 20.2 | 24.1 | 45.0 | 87.0 | 17.7 | 79.0 | 25.7 | 26.4 | 33.9 | 7.9 | 7.9 | 7.9 | 30.6 | 112.2 | 117.5 |
| A14.9 (Max-slowdown swap) + re-arm | 23.9 | 25.4 | 29.8 | 37.3 | 91.3 | 22.9 | 77.7 | 30.3 | 31.6 | 39.7 | 1.9 | 1.9 | 1.9 | 23.5 | 199.5 | 134.0 |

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
| A0.4 (Throughput swap) | 41.3 | 1.68 | 38.3 | 1.22 | 26.7 | 0.89 | 13.3 | 1.95 |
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
| A0.1+A1 (Idle eviction 50 s) | 12.7 | 1.54 | 41.2 | 2.24 | 14.3 | 0.18 | 38.7 | 1.72 |
| A2.1 (EDF) S6 kR=2 + re-arm | 43.5 | 1.58 | 48.7 | 1.41 | 33.5 | 1.15 | 7.6 | 1.99 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 34.2 | 1.35 | 41.7 | 1.29 | 28.7 | 0.95 | 16.9 | 2.07 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 31.1 | 1.30 | 31.6 | 1.04 | 19.5 | 0.91 | 9.5 | 2.46 |
| A14.9 (Max-slowdown swap) + re-arm | 39.5 | 1.44 | 44.0 | 1.38 | 34.6 | 1.04 | 6.9 | 1.94 |

