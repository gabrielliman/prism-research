# F14 — Resumo (f14d84-c1n10-r1, f14d84-g09-r1, f14d84-g21-r1, f14d84-t1-r1)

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
| A0.4 (Throughput swap) | 34.1 | 36.7 | 40.9 | 82.8 | 100.0 | 34.1 | 99.8 | 44.4 | 43.6 | 56.9 | 44.4 | 37.9 | 37.9 | 10.0 | 36.2 | 39.0 |
| A0.1+A1 (Idle eviction 50 s) | 65.9 | 66.1 | 66.1 | 56.1 | 100.0 | 65.9 | 100.0 | 66.1 | 66.1 | 66.1 | 66.1 | 0.0 | 0.0 | 0.2 | 271.5 | 9.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 41.2 | 42.1 | 45.9 | 78.8 | 100.0 | 41.2 | 100.0 | 47.7 | 47.2 | 56.1 | 47.7 | 21.3 | 21.3 | 8.4 | 63.2 | 33.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 41.1 | 42.6 | 46.1 | 92.3 | 100.0 | 41.1 | 99.7 | 49.7 | 48.9 | 60.9 | 49.7 | 26.9 | 26.9 | 7.0 | 44.7 | 37.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 47.2 | 48.2 | 52.1 | 90.0 | 100.0 | 47.2 | 99.8 | 54.1 | 53.8 | 58.6 | 54.1 | 42.3 | 42.3 | 3.7 | 49.7 | 31.0 |
| A14.9 (Max-slowdown swap) + re-arm | 34.4 | 36.2 | 42.4 | 81.8 | 99.8 | 34.4 | 99.7 | 47.1 | 46.2 | 55.4 | 47.1 | 36.7 | 36.7 | 9.9 | 52.1 | 51.0 |

## T1 (12 × 8B)

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 75.8 | 77.0 | 79.0 | 49.3 | 98.0 | 74.1 | 97.2 | 79.7 | 79.5 | 83.6 | 79.7 | 22.5 | 22.5 | 0.1 | 27.2 | 54.0 |
| A0.1+A1 (Idle eviction 50 s) | 79.8 | 80.9 | 81.2 | 82.5 | 98.3 | 78.7 | 98.2 | 81.3 | 81.3 | 82.2 | 81.3 | 0.0 | 0.0 | 0.1 | 210.3 | 15.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 52.5 | 53.6 | 57.7 | 70.9 | 99.7 | 52.2 | 99.7 | 60.0 | 59.8 | 70.1 | 60.0 | 20.0 | 20.0 | 0.2 | 41.1 | 82.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 56.9 | 58.2 | 61.6 | 77.8 | 100.0 | 56.9 | 100.0 | 65.1 | 64.3 | 76.6 | 65.1 | 25.0 | 25.0 | 0.1 | 29.9 | 87.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 49.9 | 51.8 | 55.1 | 80.8 | 99.6 | 49.6 | 99.5 | 57.4 | 56.8 | 66.0 | 57.4 | 47.5 | 47.5 | 1.1 | 37.2 | 81.0 |
| A14.9 (Max-slowdown swap) + re-arm | 48.6 | 50.3 | 53.2 | 74.6 | 99.5 | 48.4 | 99.5 | 56.5 | 56.1 | 63.9 | 56.5 | 28.3 | 28.3 | 1.8 | 48.3 | 94.0 |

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

