# F14 — Resumo (f14d76-g09-r1, f14d76-g21-r1, f14d76-real-r1)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 3 cargas H

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 59.8 | 64.7 | 69.5 | 79.5 | 99.7 | 59.8 | 80.5 | 72.8 | 72.9 | 74.8 | 0.0 | 0.0 | 0.0 | 1.6 | 253.3 | 78.0 |
| A0.4 (Throughput swap) | 33.6 | 35.5 | 39.0 | 69.0 | 98.5 | 33.6 | 76.4 | 42.7 | 41.6 | 46.3 | 15.1 | 14.6 | 2.5 | 42.9 | 102.6 | 74.0 |
| A2.1 (EDF) S6 kR=2 | 18.4 | 19.4 | 21.5 | 71.6 | 98.6 | 18.4 | 82.5 | 24.7 | 23.5 | 32.4 | 11.2 | 11.2 | 1.4 | 51.2 | 197.5 | 80.3 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 21.2 | 22.3 | 25.5 | 70.2 | 98.8 | 21.2 | 73.4 | 31.1 | 28.0 | 40.6 | 11.4 | 17.4 | 1.4 | 24.5 | 181.0 | 94.3 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 14.8 | 16.2 | 18.7 | 71.0 | 97.9 | 14.8 | 77.4 | 24.0 | 21.8 | 29.8 | 15.3 | 16.2 | 6.0 | 54.2 | 111.2 | 77.3 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 15.6 | 16.8 | 18.6 | 68.1 | 97.2 | 15.6 | 73.9 | 21.3 | 20.5 | 24.4 | 11.2 | 11.2 | 4.9 | 72.3 | 131.6 | 61.7 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 17.9 | 18.8 | 20.5 | 67.0 | 97.3 | 17.9 | 70.8 | 23.9 | 22.9 | 28.3 | 15.5 | 14.1 | 2.9 | 52.4 | 115.5 | 68.3 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 43.3 | 48.2 | 51.2 | 70.0 | 99.7 | 43.3 | 82.0 | 52.0 | 52.7 | 54.1 | 0.0 | 0.0 | 0.0 | 3.2 | 442.9 | 62.0 |
| A0.4 (Throughput swap) | 22.9 | 23.4 | 25.7 | 59.3 | 97.5 | 22.9 | 76.1 | 26.8 | 26.7 | 31.8 | 7.4 | 7.4 | 7.4 | 44.3 | 127.0 | 94.0 |
| A2.1 (EDF) S6 kR=2 | 23.1 | 24.1 | 26.5 | 66.7 | 97.4 | 23.1 | 82.4 | 27.1 | 27.6 | 33.8 | 4.2 | 4.2 | 4.2 | 47.9 | 215.9 | 101.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 31.3 | 32.0 | 36.0 | 69.5 | 98.9 | 31.3 | 86.0 | 37.4 | 37.5 | 46.8 | 4.3 | 4.3 | 4.3 | 15.9 | 305.0 | 124.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 22.2 | 23.7 | 26.5 | 64.9 | 96.7 | 22.2 | 79.2 | 29.9 | 28.1 | 34.5 | 17.9 | 17.9 | 17.9 | 32.8 | 118.3 | 81.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 27.0 | 28.7 | 30.4 | 58.1 | 94.6 | 27.0 | 70.2 | 32.7 | 31.7 | 36.2 | 14.7 | 14.7 | 14.7 | 42.1 | 135.4 | 50.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 20.1 | 20.9 | 22.4 | 58.0 | 94.4 | 20.1 | 71.8 | 24.6 | 23.7 | 29.3 | 8.8 | 8.8 | 8.8 | 43.6 | 107.6 | 86.0 |

## H-G-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 46.2 | 53.9 | 62.7 | 92.5 | 99.8 | 46.2 | 68.3 | 72.4 | 70.7 | 74.5 | 0.0 | 0.0 | 0.0 | 1.4 | 315.9 | 84.0 |
| A0.4 (Throughput swap) | 9.3 | 10.6 | 13.8 | 86.1 | 99.5 | 9.3 | 68.7 | 20.3 | 17.5 | 22.8 | 12.6 | 11.2 | 0.0 | 84.2 | 152.5 | 71.0 |
| A2.1 (EDF) S6 kR=2 | 14.7 | 15.1 | 16.7 | 89.4 | 99.9 | 14.7 | 83.6 | 17.2 | 17.4 | 19.7 | 1.5 | 1.5 | 0.0 | 85.4 | 330.7 | 72.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 6.4 | 6.7 | 7.7 | 93.2 | 99.8 | 6.4 | 55.5 | 13.2 | 8.7 | 16.9 | 5.2 | 5.2 | 0.0 | 44.2 | 198.7 | 88.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 5.8 | 6.5 | 7.7 | 89.4 | 99.8 | 5.8 | 72.4 | 10.8 | 10.6 | 12.7 | 6.3 | 6.3 | 0.0 | 108.9 | 169.5 | 82.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 7.2 | 8.3 | 10.2 | 88.5 | 99.5 | 7.2 | 74.3 | 12.4 | 12.3 | 14.4 | 6.4 | 6.4 | 0.0 | 126.5 | 170.8 | 72.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 7.4 | 7.6 | 8.6 | 88.9 | 99.6 | 7.4 | 57.0 | 10.9 | 11.0 | 11.8 | 4.9 | 0.0 | 0.0 | 87.6 | 178.5 | 56.0 |

## H-P-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-P-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-real

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 90.0 | 92.1 | 94.6 | 76.1 | 99.5 | 89.8 | 91.2 | 94.1 | 95.4 | 95.7 | 0.0 | 0.0 | 0.0 | 0.2 | 1.0 | 88.0 |
| A0.4 (Throughput swap) | 68.7 | 72.6 | 77.5 | 61.5 | 98.5 | 68.6 | 84.3 | 80.9 | 80.7 | 84.3 | 25.2 | 25.2 | 0.0 | 0.3 | 28.2 | 57.0 |
| A2.1 (EDF) S6 kR=2 | 17.4 | 18.9 | 21.2 | 58.6 | 98.4 | 17.4 | 81.6 | 29.9 | 25.3 | 43.6 | 28.0 | 28.0 | 0.0 | 20.4 | 45.8 | 68.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 26.0 | 28.2 | 32.9 | 47.9 | 97.8 | 26.0 | 78.8 | 42.8 | 37.9 | 58.1 | 24.7 | 42.7 | 0.0 | 13.4 | 39.4 | 71.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 16.5 | 18.4 | 21.9 | 58.6 | 97.3 | 16.5 | 80.6 | 31.3 | 26.8 | 42.1 | 21.9 | 24.6 | 0.0 | 20.9 | 45.9 | 69.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 12.6 | 13.4 | 15.1 | 57.6 | 97.6 | 12.6 | 77.2 | 18.9 | 17.4 | 22.5 | 12.5 | 12.5 | 0.0 | 48.3 | 88.7 | 63.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 26.2 | 27.7 | 30.6 | 54.2 | 98.0 | 26.2 | 83.4 | 36.4 | 34.0 | 43.8 | 32.9 | 33.5 | 0.0 | 26.1 | 60.5 | 63.0 |

## H-G-0,9 rajadas

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## C10

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Por classe de tamanho, média das 7 cargas H (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 39.9 | 1.91 | 66.0 | 2.13 | 33.3 | 0.28 | 66.7 | 1.64 |
| A0.4 (Throughput swap) | 39.3 | 2.83 | 42.3 | 1.58 | 36.7 | 0.83 | 18.0 | 2.41 |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | 36.6 | 2.11 | 49.4 | 1.64 | 35.4 | 0.90 | 12.9 | 3.71 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 36.2 | 2.23 | 43.5 | 1.42 | 31.5 | 0.70 | 20.2 | 3.64 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 22.9 | 1.67 | 35.7 | 1.22 | 21.2 | 0.57 | 26.1 | 4.59 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 34.5 | 2.19 | 42.5 | 1.46 | 14.4 | 0.73 | 28.4 | 3.83 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 28.5 | 1.99 | 45.5 | 1.51 | 20.1 | 0.64 | 21.1 | 3.85 |

