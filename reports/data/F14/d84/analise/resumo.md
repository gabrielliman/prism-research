# F14 — Resumo (f14d84-c1n10-r1, f14d84-c1n10-r2, f14d84-g09-r1, f14d84-g21-r1, f14d84-t1-r1, f14d84-t1-r2)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 2 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 15.9 | 17.1 | 19.7 | 69.2 | 94.0 | 15.9 | 72.0 | 22.3 | 21.0 | 25.9 | 9.4 | 9.4 | 2.7 | 69.7 | 168.2 | 88.5 |
| A0.1+A1 (Idle eviction 50 s) | 4.5 | 4.9 | 6.0 | 79.4 | 98.5 | 4.5 | 87.8 | 10.2 | 6.7 | 10.9 | 0.0 | 0.0 | 0.0 | 224.8 | 586.2 | 14.5 |
| A2.1 (EDF) S6 kR=2 + re-arm | 19.2 | 20.0 | 21.8 | 74.4 | 95.8 | 18.9 | 88.2 | 23.2 | 23.1 | 28.3 | 4.5 | 4.5 | 3.8 | 217.5 | 369.7 | 90.5 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 17.7 | 18.6 | 21.9 | 71.4 | 98.7 | 17.6 | 72.1 | 27.3 | 23.7 | 35.2 | 0.9 | 0.9 | 0.9 | 28.6 | 351.4 | 121.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 10.6 | 11.3 | 13.0 | 70.0 | 94.7 | 10.6 | 68.0 | 14.2 | 14.3 | 18.0 | 1.8 | 1.8 | 0.9 | 91.4 | 166.3 | 97.0 |
| A14.9 (Max-slowdown swap) + re-arm | 16.3 | 17.3 | 20.4 | 68.5 | 96.1 | 16.3 | 75.1 | 21.4 | 21.8 | 28.2 | 2.1 | 2.1 | 1.4 | 119.2 | 271.4 | 127.0 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 21.1 | 21.9 | 23.9 | 59.8 | 93.8 | 21.1 | 78.6 | 25.0 | 24.7 | 29.9 | 5.3 | 5.3 | 5.3 | 47.7 | 155.0 | 98.0 |
| A0.1+A1 (Idle eviction 50 s) | 7.9 | 8.6 | 10.5 | 82.4 | 99.1 | 7.9 | 95.1 | 18.2 | 12.0 | 19.3 | 0.0 | 0.0 | 0.0 | 130.7 | 575.5 | 15.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 16.5 | 17.3 | 19.5 | 64.9 | 92.7 | 16.5 | 81.6 | 21.2 | 20.9 | 29.0 | 7.5 | 7.5 | 7.5 | 46.5 | 202.6 | 118.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 31.1 | 32.6 | 38.1 | 64.4 | 99.5 | 31.0 | 95.2 | 39.3 | 40.0 | 51.3 | 1.8 | 1.8 | 1.8 | 11.8 | 433.1 | 158.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 14.1 | 14.9 | 17.3 | 65.1 | 96.3 | 14.1 | 78.2 | 18.2 | 18.6 | 23.2 | 1.8 | 1.8 | 1.8 | 48.0 | 110.9 | 96.0 |
| A14.9 (Max-slowdown swap) + re-arm | 23.5 | 24.7 | 28.5 | 55.5 | 97.1 | 23.5 | 81.3 | 29.2 | 30.1 | 38.6 | 2.7 | 2.7 | 2.7 | 24.8 | 191.6 | 144.0 |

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

## H-G-0,9 rajadas

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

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

## Por classe de tamanho, média das 2 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | — | — | — | — | — | — | — | — |
| A0.4 (Throughput swap) | 35.4 | 1.10 | 27.6 | 0.86 | 9.4 | 0.90 | 13.0 | 1.42 |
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
| A0.1+A1 (Idle eviction 50 s) | 2.6 | 0.69 | 11.7 | 1.79 | 0.0 | 0.11 | 24.7 | 1.69 |
| A2.1 (EDF) S6 kR=2 + re-arm | 51.4 | 1.40 | 47.8 | 1.19 | 39.4 | 1.17 | 5.3 | 1.38 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 40.8 | 1.05 | 45.7 | 1.16 | 25.1 | 0.90 | 7.9 | 1.01 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 28.8 | 0.93 | 27.7 | 0.80 | 19.3 | 0.93 | 1.8 | 1.56 |
| A14.9 (Max-slowdown swap) + re-arm | 38.2 | 1.16 | 42.8 | 1.19 | 29.8 | 1.04 | 2.1 | 1.14 |

