# F14 — Resumo (f14d76-g09-r1, f14d76-g09b-r1, f14d76-g21-r1, f14d76-real-r1, f14d76-unif-r1)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 4 cargas H com todos os braços; fora da média, sem todos os braços: H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 55.4 | 60.1 | 64.8 | 69.3 | 98.4 | 55.3 | 81.2 | 67.2 | 67.7 | 69.9 | 0.0 | 0.0 | 0.0 | 2.3 | 265.9 | 78.5 |
| A0.4 (Throughput swap) | 31.1 | 33.1 | 36.5 | 58.0 | 93.2 | 30.9 | 76.6 | 40.3 | 39.1 | 44.5 | 15.6 | 14.7 | 5.5 | 38.3 | 95.6 | 79.0 |
| A2.1 (EDF) S6 kR=2 | 19.3 | 20.4 | 22.7 | 62.3 | 94.9 | 19.3 | 81.8 | 25.9 | 24.7 | 33.8 | 11.6 | 10.6 | 3.2 | 45.1 | 172.5 | 87.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 22.1 | 23.3 | 26.5 | 56.7 | 95.3 | 21.9 | 74.3 | 31.8 | 29.0 | 41.1 | 13.3 | 14.9 | 2.9 | 23.9 | 157.4 | 94.5 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 17.5 | 18.8 | 21.5 | 58.9 | 94.3 | 17.2 | 78.7 | 26.0 | 24.3 | 31.6 | 17.3 | 17.1 | 9.4 | 47.8 | 112.3 | 78.5 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 19.2 | 20.6 | 22.7 | 57.5 | 91.9 | 18.9 | 76.3 | 25.5 | 24.8 | 28.9 | 15.9 | 10.6 | 5.8 | 61.9 | 125.0 | 61.2 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 20.1 | 21.1 | 23.0 | 57.9 | 93.9 | 20.0 | 73.0 | 26.1 | 25.2 | 30.3 | 15.6 | 12.4 | 4.1 | 48.0 | 115.1 | 67.2 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 65.1 | 66.0 | 69.0 | 25.2 | 99.6 | 65.1 | 96.6 | 69.4 | 69.9 | 72.4 | 0.0 | 0.0 | 0.0 | 0.2 | 183.9 | 35.0 |
| A0.4 (Throughput swap) | 47.2 | 48.0 | 50.1 | 47.7 | 96.9 | 47.2 | 91.6 | 49.8 | 50.9 | 55.8 | 0.6 | 0.6 | 0.6 | 4.9 | 91.6 | 91.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 35.7 | 36.9 | 40.4 | 60.1 | 97.6 | 35.7 | 93.7 | 40.5 | 42.2 | 48.8 | 23.6 | 23.6 | 23.6 | 13.4 | 61.1 | 121.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 36.6 | 37.6 | 40.5 | 60.1 | 97.6 | 36.6 | 93.7 | 40.9 | 41.8 | 47.6 | 23.2 | 23.2 | 23.2 | 15.4 | 69.3 | 97.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 43.1 | 44.2 | 46.7 | 62.5 | 98.6 | 43.1 | 93.3 | 47.4 | 48.2 | 54.2 | 29.7 | 29.7 | 29.7 | 8.0 | 74.7 | 99.0 |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 43.3 | 48.2 | 51.2 | 72.0 | 99.5 | 43.3 | 82.0 | 52.0 | 52.7 | 54.1 | 0.0 | 0.0 | 0.0 | 3.2 | 442.9 | 62.0 |
| A0.4 (Throughput swap) | 22.9 | 23.4 | 25.7 | 54.9 | 95.5 | 22.9 | 76.1 | 26.8 | 26.7 | 31.8 | 7.4 | 7.4 | 7.4 | 44.3 | 127.0 | 94.0 |
| A2.1 (EDF) S6 kR=2 | 23.1 | 24.1 | 26.5 | 62.1 | 97.5 | 23.1 | 82.4 | 27.1 | 27.6 | 33.8 | 4.2 | 4.2 | 4.2 | 47.9 | 215.9 | 101.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 31.3 | 32.0 | 36.0 | 57.8 | 97.7 | 31.3 | 86.0 | 37.4 | 37.5 | 46.8 | 4.3 | 4.3 | 4.3 | 15.9 | 305.0 | 124.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 22.2 | 23.7 | 26.5 | 60.3 | 93.8 | 22.2 | 79.2 | 29.9 | 28.1 | 34.5 | 17.9 | 17.9 | 17.9 | 32.8 | 118.3 | 81.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 27.0 | 28.7 | 30.4 | 53.4 | 90.1 | 27.0 | 70.2 | 32.7 | 31.7 | 36.2 | 14.7 | 14.7 | 14.7 | 42.1 | 135.4 | 50.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 20.1 | 20.9 | 22.4 | 51.8 | 94.1 | 20.1 | 71.8 | 24.6 | 23.7 | 29.3 | 8.8 | 8.8 | 8.8 | 43.6 | 107.6 | 86.0 |

## H-G-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 46.2 | 53.9 | 62.7 | 82.5 | 98.3 | 46.2 | 68.3 | 72.4 | 70.7 | 74.5 | 0.0 | 0.0 | 0.0 | 1.4 | 315.9 | 84.0 |
| A0.4 (Throughput swap) | 9.3 | 10.6 | 13.8 | 77.5 | 92.1 | 9.1 | 68.7 | 20.3 | 17.5 | 22.8 | 12.6 | 11.2 | 0.0 | 84.2 | 152.5 | 71.0 |
| A2.1 (EDF) S6 kR=2 | 14.7 | 15.1 | 16.7 | 82.0 | 94.9 | 14.7 | 83.6 | 17.2 | 17.4 | 19.7 | 1.5 | 1.5 | 0.0 | 85.4 | 330.7 | 72.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 6.4 | 6.7 | 7.7 | 83.2 | 97.9 | 6.4 | 55.5 | 13.2 | 8.7 | 16.9 | 5.2 | 5.2 | 0.0 | 44.2 | 198.7 | 88.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 5.8 | 6.5 | 7.7 | 80.7 | 98.1 | 5.8 | 72.4 | 10.8 | 10.6 | 12.7 | 6.3 | 6.3 | 0.0 | 108.9 | 169.5 | 82.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 7.2 | 8.3 | 10.2 | 77.3 | 94.1 | 7.2 | 74.3 | 12.4 | 12.3 | 14.4 | 6.4 | 6.4 | 0.0 | 126.5 | 170.8 | 72.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 7.4 | 7.6 | 8.6 | 81.0 | 94.8 | 7.3 | 57.0 | 10.9 | 11.0 | 11.8 | 4.9 | 0.0 | 0.0 | 87.6 | 178.5 | 56.0 |

## H-P-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-P-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-real

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 90.0 | 92.1 | 94.6 | 76.1 | 99.4 | 89.8 | 91.2 | 94.1 | 95.4 | 95.7 | 0.0 | 0.0 | 0.0 | 0.2 | 1.0 | 88.0 |
| A0.4 (Throughput swap) | 68.7 | 72.6 | 77.5 | 61.4 | 98.5 | 68.6 | 84.3 | 80.9 | 80.7 | 84.3 | 25.2 | 25.2 | 0.0 | 0.3 | 28.2 | 57.0 |
| A2.1 (EDF) S6 kR=2 | 17.4 | 18.9 | 21.2 | 58.4 | 98.4 | 17.4 | 81.6 | 29.9 | 25.3 | 43.6 | 28.0 | 28.0 | 0.0 | 20.4 | 45.8 | 68.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 26.0 | 28.2 | 32.9 | 47.5 | 97.9 | 26.0 | 78.8 | 42.8 | 37.9 | 58.1 | 24.7 | 42.7 | 0.0 | 13.4 | 39.4 | 71.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 16.5 | 18.4 | 21.9 | 57.9 | 97.3 | 16.5 | 80.6 | 31.3 | 26.8 | 42.1 | 21.9 | 24.6 | 0.0 | 20.9 | 45.9 | 69.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 12.6 | 13.4 | 15.1 | 57.6 | 97.8 | 12.6 | 77.2 | 18.9 | 17.4 | 22.5 | 12.5 | 12.5 | 0.0 | 48.3 | 88.7 | 63.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 26.2 | 27.7 | 30.6 | 54.3 | 98.0 | 26.2 | 83.4 | 36.4 | 34.0 | 43.8 | 32.9 | 33.5 | 0.0 | 26.1 | 60.5 | 63.0 |

## H-G-0,9 rajadas

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 42.2 | 46.1 | 50.8 | 46.7 | 96.6 | 42.0 | 83.4 | 50.4 | 52.2 | 55.1 | 0.0 | 0.0 | 0.0 | 4.4 | 303.8 | 80.0 |
| A0.4 (Throughput swap) | 23.6 | 25.6 | 28.9 | 38.1 | 86.6 | 23.1 | 77.4 | 33.2 | 31.6 | 39.1 | 17.2 | 14.8 | 14.8 | 24.4 | 74.7 | 94.0 |
| A2.1 (EDF) S6 kR=2 | 22.1 | 23.5 | 26.5 | 46.7 | 88.7 | 22.0 | 79.4 | 29.4 | 28.3 | 38.2 | 12.6 | 8.6 | 8.6 | 26.6 | 97.4 | 107.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 24.7 | 26.1 | 29.4 | 38.2 | 87.9 | 23.9 | 76.8 | 33.7 | 31.9 | 42.7 | 19.0 | 7.4 | 7.4 | 22.1 | 86.7 | 95.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 25.4 | 26.5 | 29.8 | 36.7 | 87.9 | 24.5 | 82.7 | 32.1 | 31.9 | 37.2 | 23.2 | 19.8 | 19.8 | 28.7 | 115.6 | 82.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 29.9 | 31.8 | 35.1 | 41.8 | 85.6 | 28.9 | 83.4 | 38.1 | 37.7 | 42.4 | 29.8 | 8.6 | 8.6 | 30.7 | 105.0 | 60.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 26.7 | 28.1 | 30.5 | 44.6 | 88.7 | 26.4 | 79.8 | 32.7 | 32.2 | 36.4 | 15.6 | 7.4 | 7.4 | 34.9 | 113.6 | 64.0 |

## C10

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Por classe de tamanho, média das 4 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 39.0 | 1.51 | 61.4 | 1.85 | 25.0 | 0.25 | 75.0 | 1.85 |
| A0.4 (Throughput swap) | 40.6 | 2.28 | 39.0 | 1.39 | 31.8 | 0.87 | 19.9 | 2.24 |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | 36.8 | 1.70 | 45.7 | 1.47 | 29.7 | 0.90 | 15.2 | 3.26 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 36.4 | 1.78 | 44.5 | 1.38 | 28.4 | 0.78 | 22.0 | 3.16 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 26.0 | 1.37 | 35.6 | 1.20 | 24.7 | 0.76 | 25.3 | 3.83 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 34.0 | 1.76 | 39.3 | 1.28 | 21.1 | 0.87 | 33.9 | 3.35 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | — | — | — | — | — | — | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 29.3 | 1.61 | 44.6 | 1.40 | 19.0 | 0.65 | 25.0 | 3.37 |

