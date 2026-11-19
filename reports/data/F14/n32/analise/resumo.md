# F14 — Resumo (f14n32-g09-r1, f14n32-p09-r1, f14n32-unif-r1, f14n32v2-r1, f14n32v3-r1)

Gerado por `polyaxon/f14_analysis.py`. Uma repetição: sem intervalo de confiança (triagem, D70). Atendimento em % de todas as requisições enviadas; TTFT em s das atendidas.

## Média das 3 cargas H com todos os braços

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 77.3 | 79.1 | 82.2 | 23.8 | 98.7 | 77.0 | 91.3 | 81.7 | 83.0 | 85.8 | 52.0 | 29.6 | 29.6 | 0.2 | 37.5 | 63.3 |
| A0.4 (Throughput swap) | 70.9 | 72.5 | 75.1 | 21.8 | 96.9 | 70.6 | 90.2 | 75.3 | 76.0 | 80.7 | 45.4 | 36.0 | 36.0 | 0.3 | 23.0 | 53.3 |
| A2.1 (EDF) S6 kR=2 | 58.3 | 59.8 | 64.4 | 27.7 | 97.2 | 58.2 | 93.2 | 64.8 | 66.2 | 74.8 | 58.0 | 46.6 | 46.6 | 2.4 | 31.4 | 101.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 55.4 | 57.0 | 61.1 | 24.1 | 95.2 | 55.4 | 91.0 | 61.7 | 63.3 | 72.9 | 53.1 | 45.6 | 45.6 | 3.5 | 29.5 | 96.7 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 54.4 | 56.1 | 60.3 | 25.8 | 95.5 | 54.4 | 91.0 | 60.8 | 62.0 | 70.3 | 49.4 | 46.5 | 46.5 | 3.2 | 31.5 | 102.7 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 59.8 | 62.6 | 66.6 | 31.4 | 99.4 | 59.5 | 92.2 | 65.4 | 67.5 | 74.1 | 53.6 | 39.0 | 39.0 | 0.3 | 29.1 | 90.0 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | 65.0 | 66.4 | 69.4 | 25.4 | 96.2 | 65.0 | 91.5 | 69.9 | 70.9 | 77.6 | 38.2 | 37.4 | 37.4 | 2.5 | 25.2 | 85.0 |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | 67.3 | 68.6 | 71.8 | 24.4 | 96.1 | 67.2 | 91.2 | 72.1 | 73.1 | 78.6 | 46.4 | 44.0 | 44.0 | 0.6 | 24.5 | 74.7 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 69.9 | 71.3 | 74.2 | 24.4 | 97.3 | 69.7 | 91.9 | 74.3 | 75.5 | 81.3 | 48.0 | 40.5 | 40.5 | 0.3 | 23.3 | 76.7 |

## H-unif

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 66.9 | 68.1 | 72.0 | 31.1 | 97.5 | 66.8 | 94.4 | 71.5 | 73.0 | 76.2 | 43.9 | 23.3 | 23.3 | 0.2 | 73.0 | 40.0 |
| A0.4 (Throughput swap) | 68.8 | 69.7 | 72.0 | 25.2 | 97.2 | 68.7 | 93.7 | 72.3 | 72.8 | 77.9 | 35.1 | 35.1 | 35.1 | 0.2 | 31.5 | 50.0 |
| A2.1 (EDF) S6 kR=2 | 61.2 | 62.5 | 65.9 | 34.5 | 99.0 | 61.1 | 97.7 | 66.0 | 67.1 | 73.4 | 65.0 | 47.6 | 47.6 | 0.2 | 42.9 | 76.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 56.8 | 58.5 | 62.5 | 32.1 | 99.2 | 56.8 | 97.3 | 62.4 | 64.5 | 74.1 | 53.2 | 52.3 | 52.3 | 0.3 | 29.6 | 100.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 57.6 | 59.1 | 62.9 | 34.1 | 99.1 | 57.5 | 96.7 | 62.5 | 63.9 | 71.2 | 42.7 | 42.7 | 42.7 | 0.3 | 34.8 | 86.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 54.3 | 56.3 | 60.8 | 39.0 | 99.7 | 54.2 | 98.7 | 59.4 | 61.8 | 68.3 | 49.5 | 37.3 | 37.3 | 0.4 | 35.5 | 85.0 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | 65.7 | 66.9 | 70.1 | 31.0 | 99.1 | 65.7 | 97.0 | 70.4 | 71.6 | 79.8 | 37.4 | 37.0 | 37.0 | 0.2 | 29.2 | 90.0 |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | 62.9 | 64.1 | 68.0 | 29.6 | 99.0 | 62.9 | 95.4 | 68.1 | 69.4 | 76.6 | 41.8 | 38.8 | 38.8 | 0.2 | 30.7 | 77.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 62.8 | 63.9 | 67.7 | 29.4 | 98.8 | 62.8 | 96.2 | 67.5 | 69.0 | 76.9 | 36.3 | 36.3 | 36.3 | 0.2 | 32.6 | 82.0 |

## H-G-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 72.0 | 75.8 | 79.3 | 32.2 | 98.7 | 71.3 | 80.3 | 78.7 | 80.1 | 83.4 | 56.8 | 10.1 | 10.1 | 0.3 | 39.2 | 79.0 |
| A0.4 (Throughput swap) | 53.3 | 56.8 | 61.1 | 35.4 | 93.7 | 52.6 | 77.5 | 61.6 | 62.5 | 69.6 | 50.0 | 30.1 | 30.1 | 0.6 | 37.0 | 82.0 |
| A2.1 (EDF) S6 kR=2 | 38.0 | 40.3 | 46.7 | 39.5 | 92.7 | 38.0 | 82.1 | 48.9 | 49.9 | 61.9 | 35.8 | 30.3 | 30.3 | 6.9 | 39.2 | 125.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 33.9 | 35.3 | 40.2 | 26.4 | 86.5 | 33.8 | 76.0 | 43.3 | 43.8 | 56.7 | 31.9 | 31.9 | 31.9 | 10.0 | 43.8 | 109.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 35.7 | 37.6 | 43.0 | 30.3 | 87.5 | 35.7 | 76.3 | 45.9 | 46.1 | 56.4 | 34.7 | 34.7 | 34.7 | 9.3 | 42.0 | 129.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 66.5 | 71.1 | 73.9 | 33.6 | 98.7 | 65.7 | 78.0 | 73.6 | 74.7 | 79.9 | 50.9 | 34.8 | 34.8 | 0.3 | 25.0 | 95.0 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | 39.6 | 41.6 | 46.3 | 39.5 | 89.5 | 39.5 | 77.9 | 47.5 | 48.5 | 57.7 | 30.6 | 30.6 | 30.6 | 7.3 | 45.3 | 124.0 |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | 48.5 | 50.8 | 55.1 | 39.3 | 89.5 | 48.4 | 78.7 | 55.7 | 56.7 | 64.2 | 44.7 | 44.7 | 44.7 | 1.5 | 42.2 | 104.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 55.3 | 57.8 | 61.5 | 37.9 | 93.2 | 54.6 | 79.9 | 61.9 | 63.5 | 71.2 | 58.0 | 43.7 | 43.7 | 0.5 | 37.0 | 108.0 |

## H-G-2,1

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

## H-P-0,9

| braço | TTFT<1s | <2s | <5s | TPOT 2×P95 | TPOT 5×P95 | comb 1s+5×P95 | TPOT 100ms | S3 kA5 | S6 kR1 | S6 kR2 | pior classe S3 | pior modelo S3 (≥20) | pior modelo S3 (todos) | TTFT p50 | TTFT p90 | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 92.8 | 93.5 | 95.2 | 8.1 | 100.0 | 92.8 | 99.3 | 95.1 | 96.0 | 97.6 | 55.4 | 55.4 | 55.4 | 0.1 | 0.3 | 71.0 |
| A0.4 (Throughput swap) | 90.6 | 91.0 | 92.2 | 4.9 | 99.9 | 90.5 | 99.4 | 92.1 | 92.7 | 94.6 | 51.1 | 42.9 | 42.9 | 0.1 | 0.5 | 28.0 |
| A2.1 (EDF) S6 kR=2 | 75.6 | 76.8 | 80.6 | 8.9 | 99.9 | 75.6 | 99.8 | 79.4 | 81.6 | 89.2 | 73.3 | 62.1 | 62.1 | 0.1 | 12.1 | 102.0 |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 75.5 | 77.1 | 80.7 | 13.8 | 99.9 | 75.5 | 99.7 | 79.5 | 81.5 | 88.0 | 74.1 | 52.7 | 52.7 | 0.1 | 15.3 | 81.0 |
| A9.2 (Residency-aware VLT) S6 kR=2 | 70.0 | 71.5 | 75.1 | 13.1 | 100.0 | 70.0 | 100.0 | 73.8 | 76.0 | 83.2 | 70.8 | 62.1 | 62.1 | 0.2 | 17.6 | 93.0 |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 58.5 | 60.4 | 65.2 | 21.5 | 99.8 | 58.5 | 99.9 | 63.0 | 66.0 | 74.1 | 60.3 | 44.8 | 44.8 | 0.2 | 26.8 | 90.0 |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | 89.8 | 90.6 | 91.9 | 5.8 | 99.9 | 89.8 | 99.5 | 91.8 | 92.5 | 95.1 | 46.7 | 44.6 | 44.6 | 0.1 | 1.2 | 41.0 |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | 90.3 | 91.0 | 92.5 | 4.3 | 99.9 | 90.2 | 99.5 | 92.5 | 93.2 | 95.2 | 52.6 | 48.6 | 48.6 | 0.1 | 0.7 | 43.0 |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 91.8 | 92.2 | 93.4 | 5.7 | 100.0 | 91.8 | 99.6 | 93.4 | 93.9 | 95.7 | 49.6 | 41.4 | 41.4 | 0.1 | 0.4 | 40.0 |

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

## Por classe de tamanho, média das 3 cargas H com todos os braços (S3 kA=5 TTFT; fração de GB·s contra fração de requisições)

| braço | 1-3B S3 | 1-3B GB·s/req | 4-8B S3 | 4-8B GB·s/req | 9-30B S3 | 9-30B GB·s/req | 31-70B S3 | 31-70B GB·s/req |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A0.2+A1 (Idle eviction 10 s) | 77.6 | 0.64 | 71.3 | 2.28 | 66.4 | 4.32 | — | — |
| A0.4 (Throughput swap) | 79.6 | 0.72 | 47.0 | 2.14 | 56.8 | 4.23 | — | — |
| A9.2 (Residency-aware VLT) | — | — | — | — | — | — | — | — |
| A2.1 (EDF) | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=0 | — | — | — | — | — | — | — | — |
| A0.2+A1 + A14.5 Reservation kF=2 | — | — | — | — | — | — | — | — |
| A0.4 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A9.2 + A14.6 Best-fit victims | — | — | — | — | — | — | — | — |
| A2.1 (EDF) S6 kR=2 | 65.8 | 0.63 | 65.3 | 2.61 | 61.5 | 4.99 | — | — |
| A14.3 (EDF with swap-time slack) S6 kR=2 | 65.2 | 0.65 | 57.7 | 2.56 | 56.1 | 5.07 | — | — |
| A9.2 (Residency-aware VLT) S6 kR=2 | 64.0 | 0.62 | 60.2 | 2.56 | 49.4 | 5.03 | — | — |
| A14.2 (Size-aware residency-aware VLT) S6 kR=2 | 53.6 | 0.53 | 91.0 | 3.03 | 98.7 | 5.62 | — | — |
| A14.8 v1 (Starvation-aware Throughput swap) S=5 | 77.3 | 0.70 | 45.9 | 2.32 | 38.6 | 4.62 | — | — |
| A14.8 v2 (Starvation-aware Throughput swap) S=5 | 77.9 | 0.70 | 49.4 | 2.31 | 48.4 | 4.31 | — | — |
| A14.8 v3 (Starvation-aware Throughput swap) S=5 | 77.6 | 0.68 | 50.3 | 2.25 | 52.6 | 4.53 | — | — |

