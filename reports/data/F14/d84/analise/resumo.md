# F14 — Resumo (f14d84-c1n10-r1, f14d84-g09-r1, f14d84-t1-r1)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 1 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.4 (Throughput swap) | 21.1 | 21.9 | 23.9 | 59.8 | 93.8 | 21.1 | 78.6 | 25.0 | 24.7 | 29.9 | 5.3 | 5.3 | 5.3 | 47.7 | 155.0 | 98.0 |
| A0.1+A1 (Idle eviction 50 s) | 7.9 | 8.6 | 10.5 | 82.4 | 99.1 | 7.9 | 95.1 | 18.2 | 12.0 | 19.3 | 0.0 | 0.0 | 0.0 | 130.7 | 575.5 | 15.0 |
| A2.1 (EDF) S6 kR=2 + re-arm | 16.5 | 17.3 | 19.5 | 64.9 | 92.7 | 16.5 | 81.6 | 21.2 | 20.9 | 29.0 | 7.5 | 7.5 | 7.5 | 46.5 | 202.6 | 118.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 31.1 | 32.6 | 38.1 | 64.4 | 99.5 | 31.0 | 95.2 | 39.3 | 40.0 | 51.3 | 1.8 | 1.8 | 1.8 | 11.8 | 433.1 | 158.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 14.1 | 14.9 | 17.3 | 65.1 | 96.3 | 14.1 | 78.2 | 18.2 | 18.6 | 23.2 | 1.8 | 1.8 | 1.8 | 48.0 | 110.9 | 96.0 |
| A14.9 (Max-slowdown swap) + re-arm | 23.5 | 24.7 | 28.5 | 55.5 | 97.1 | 23.5 | 81.3 | 29.2 | 30.1 | 38.6 | 2.7 | 2.7 | 2.7 | 24.8 | 191.6 | 144.0 |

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

## Por classe de tamanho, média das 1 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | — | — | — | — | — | — | — | — |
| A0.4 (Throughput swap) | 39.5 | 0.59 | 32.8 | 0.75 | 5.3 | 0.85 | 6.9 | 1.89 |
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
| A0.1+A1 (Idle eviction 50 s) | 4.2 | 0.23 | 21.8 | 1.32 | 0.0 | 0.13 | 46.5 | 2.39 |
| A2.1 (EDF) S6 kR=2 + re-arm | 35.2 | 0.51 | 18.2 | 0.51 | 7.5 | 0.91 | 9.1 | 2.16 |
| A14.3 (EDF with swap-time slack) S6 kR=2 + re-arm | 50.7 | 0.75 | 58.6 | 1.24 | 50.2 | 1.57 | 1.8 | 0.91 |
| A9.2 (Residency-aware VLT) S6 kR=2 + re-arm | 25.8 | 0.46 | 24.5 | 0.58 | 18.2 | 0.98 | 1.8 | 2.15 |
| A14.9 (Max-slowdown swap) + re-arm | 41.7 | 0.64 | 41.9 | 1.07 | 25.1 | 1.23 | 2.7 | 1.38 |

