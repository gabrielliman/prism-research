# F14 — Resumo (f14d82-c1n10-r1, f14d82-c1n10-r2, f14d82-g09-r1)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 1 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 42.1 | 46.5 | 50.5 | 72.9 | 99.7 | 42.1 | 82.1 | 51.5 | 52.2 | 53.8 | 0.0 | 0.0 | 0.0 | 4.5 | 442.6 | 60.0 |
| A0.4 (Throughput swap) | 23.0 | 23.7 | 25.7 | 52.8 | 93.1 | 22.9 | 72.9 | 26.2 | 27.0 | 32.1 | 4.2 | 4.2 | 4.2 | 42.4 | 143.9 | 91.0 |
| A2.1 (EDF) S6 kR=2 | 18.9 | 20.2 | 22.3 | 60.1 | 91.5 | 18.4 | 80.5 | 23.3 | 23.7 | 30.0 | 11.1 | 11.1 | 11.1 | 47.9 | 195.0 | 86.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 18.6 | 19.8 | 22.1 | 48.9 | 92.3 | 18.4 | 71.0 | 25.5 | 24.0 | 31.2 | 13.6 | 13.6 | 13.6 | 47.4 | 155.5 | 89.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 17.2 | 18.4 | 20.6 | 51.3 | 90.4 | 16.7 | 70.9 | 21.4 | 21.9 | 27.6 | 1.8 | 1.8 | 1.8 | 46.2 | 139.3 | 107.0 |
| A14.9 (Max-slowdown swap) | 22.6 | 23.8 | 26.8 | 50.6 | 91.2 | 22.5 | 75.0 | 27.5 | 28.4 | 34.2 | 4.2 | 4.2 | 4.2 | 32.4 | 150.2 | 121.0 |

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

## Por classe de tamanho, média das 1 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 24.0 | 0.24 | 78.0 | 1.11 | 0.0 | 0.15 | 100.0 | 2.51 |
| A0.4 (Throughput swap) | 40.3 | 0.61 | 30.2 | 0.68 | 21.0 | 1.18 | 4.2 | 1.76 |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | 32.7 | 0.59 | 27.5 | 0.86 | 12.9 | 1.21 | 11.1 | 1.62 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 33.8 | 0.50 | 30.4 | 0.83 | 16.3 | 0.72 | 13.6 | 2.04 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 32.4 | 0.57 | 26.8 | 0.78 | 18.5 | 1.17 | 1.8 | 1.74 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | — | — | — | — | — | — | — | — |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.9 (Max-slowdown swap) | 42.8 | 0.62 | 33.2 | 0.94 | 18.5 | 1.01 | 4.2 | 1.63 |

