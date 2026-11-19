# Tabelas da apresentação da F14 (geradas por `polyaxon/f14_apresentacao_tabelas.py`)

Cargas com o 32B na campanha da D76 até agora: Grandes populares 0,9, Grandes populares 2,1, Popularidade real.

## A. Linhas de base
### A1. Com o 32B, 7 cenários (campanha F14, 2 repetições; EDF e VLT 1 repetição, prazo interno S3)

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 77,9 | 65,2 | 72,5 | 65,1 | 10,7 | 1,2 | 2,0 s | 172,8 s | 78 | 14 |
| Throughput swap | 69,0 | 59,0 | 62,1 | 58,6 | 19,2 | 0,2 | 26,2 s | 179,6 s | 67 | 14 |
| EDF | 52,6 | 38,6 | 43,4 | 38,6 | 23,8 | 0,1 | 25,4 s | 106,6 s | 90 | 7 |
| Residency-aware VLT | 44,7 | 33,0 | 37,4 | 32,9 | 22,9 | 0,1 | 38,0 s | 78,3 s | 105 | 7 |

### A2. Por classe de tamanho, com o 32B (prazo 2× troca)

| Política | 1-3B | 4-8B | 9-30B | 31-70B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,6 | 70,4 | 45,7 | 55,5 |
| Throughput swap | 83,6 | 66,0 | 47,1 | 21,8 |
| EDF | 62,6 | 60,0 | 44,6 | 27,1 |
| Residency-aware VLT | 55,8 | 50,9 | 40,3 | 30,0 |

### A3. O 32B por cenário (prazo 2× troca)

| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Uniforme (6,5%) | 0,0 | 0,0 | 11,6 | 12,9 |
| Grandes populares 0,9 (26,3%) | 100,0 | 3,4 | 1,8 | 1,8 |
| Grandes populares 2,1 (66,6%) | 99,8 | 23,9 | 1,5 | 1,5 |
| Pequenos populares 0,9 (2,4%) | 0,0 | 5,4 | 41,1 | 42,9 |
| Pequenos populares 2,1 (0,4%) | 88,9 | 88,9 | 88,9 | 88,9 |
| Popularidade real (4,3%) | 0,0 | 24,3 | 24,3 | 48,5 |
| Grandes populares 0,9 com rajadas (26,9%) | 100,0 | 6,6 | 20,4 | 13,3 |

### A4. O 14B por cenário (prazo 2× troca)

| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Uniforme (7,0%) | 92,7 | 26,1 | 54,5 | 48,5 |
| Grandes populares 0,9 (13,4%) | 0,0 | 12,7 | 36,7 | 28,5 |
| Grandes populares 2,1 (14,7%) | 0,0 | 30,9 | 23,6 | 27,6 |
| Pequenos populares 0,9 (2,2%) | 51,9 | 52,8 | 47,2 | 43,4 |
| Pequenos populares 2,1 (0,2%) | 75,0 | 75,0 | 75,0 | 75,0 |
| Popularidade real (84,2%) | 100,0 | 88,2 | 49,4 | 18,3 |
| Grandes populares 0,9 com rajadas (13,6%) | 0,0 | 43,9 | 26,1 | 40,8 |

### A5. Sem o 32B, 3 cenários (1 repetição)

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 85,8 | 77,3 | 82,2 | 77,2 | 33,5 | 0,0 | 0,2 s | 37,5 s | 63 | 3 |
| Throughput swap | 80,7 | 70,9 | 75,1 | 70,8 | 44,0 | 0,0 | 0,3 s | 23,0 s | 53 | 3 |
| EDF (prazo 2× troca) | 74,8 | 58,3 | 64,4 | 58,2 | 59,5 | 0,0 | 2,4 s | 31,4 s | 101 | 3 |
| Residency-aware VLT (prazo 2× troca) | 70,3 | 54,4 | 60,3 | 54,4 | 54,0 | 0,0 | 3,2 s | 31,5 s | 103 | 3 |

### A6. Sem o 32B, por classe (prazo 2× troca)

| Política | 1-3B | 4-8B | 9-30B | 31-70B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 83,2 | 74,8 | 70,4 | — |
| Throughput swap | 85,1 | 55,9 | 62,5 | — |
| EDF (prazo 2× troca) | 76,8 | 73,3 | 70,7 | — |
| Residency-aware VLT (prazo 2× troca) | 73,9 | 69,2 | 57,7 | — |

### A7. Sem o 32B: o 14B por cenário

| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | EDF (prazo 2× troca) | Residency-aware VLT (prazo 2× troca) |
| --- | --- | --- | --- | --- |
| Uniforme (7,2%) | 45,0 | 40,4 | 77,8 | 50,3 |
| Grandes populares 0,9 (26,8%) | 100,0 | 77,9 | 45,2 | 42,9 |
| Pequenos populares 0,9 (2,7%) | 66,2 | 69,2 | 89,2 | 80,0 |

### A8. Sem o 32B, total por cenário (prazo 2× troca)

| Cenário | Idle eviction 10 s | Throughput swap | EDF (prazo 2× troca) | Residency-aware VLT (prazo 2× troca) |
| --- | --- | --- | --- | --- |
| Uniforme | 76,2 | 77,9 | 73,4 | 71,2 |
| Grandes populares 0,9 | 83,4 | 69,6 | 61,9 | 56,4 |
| Pequenos populares 0,9 | 97,6 | 94,6 | 89,2 | 83,2 |

## B. Reserva de memória (Idle eviction 10 s)
### B1. Com o 32B, 7 cenários, 2 repetições

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 77,9 | 65,2 | 72,5 | 65,1 | 10,7 | 1,2 | 2,0 s | 172,8 s | 78 | 14 |
| Idle eviction 10 s + Memory reservation k=0 | 65,2 | 53,1 | 59,1 | 53,0 | 15,6 | 3,2 | 27,9 s | 184,9 s | 50 | 14 |
| Idle eviction 10 s + Memory reservation k=2 | 65,4 | 52,8 | 58,6 | 52,7 | 18,3 | 2,3 | 25,4 s | 180,2 s | 51 | 14 |

### B2. Por classe

| Política | 1-3B | 4-8B | 9-30B | 31-70B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,6 | 70,4 | 45,7 | 55,5 |
| Idle eviction 10 s + Memory reservation k=0 | 33,9 | 36,5 | 62,8 | 86,3 |
| Idle eviction 10 s + Memory reservation k=2 | 36,7 | 44,1 | 59,4 | 74,4 |

### B3. O 32B por cenário

| Cenário (% das requisições para ele) | Idle eviction 10 s | Idle eviction 10 s + Memory reservation k=0 | Idle eviction 10 s + Memory reservation k=2 |
| --- | --- | --- | --- |
| Uniforme (6,5%) | 0,0 | 61,9 | 51,0 |
| Grandes populares 0,9 (26,3%) | 100,0 | 97,2 | 84,7 |
| Grandes populares 2,1 (66,6%) | 99,8 | 99,1 | 97,4 |
| Pequenos populares 0,9 (2,4%) | 0,0 | 60,7 | 51,8 |
| Pequenos populares 2,1 (0,4%) | 88,9 | 100,0 | 88,9 |
| Popularidade real (4,3%) | 0,0 | 85,0 | 52,9 |
| Grandes populares 0,9 com rajadas (26,9%) | 100,0 | 100,0 | 94,3 |

## C. Best-fit victims (campanha F14, repetição 1)
### C1. Com o 32B, 7 cenários, repetição 1

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | 68,9 | 58,1 | 61,0 | 57,7 | 19,3 | 0,3 | 21,2 s | 176,0 s | 68 | 7 |
| Throughput swap + Best-fit victims | 67,5 | 60,0 | 62,5 | 59,5 | 19,2 | 0,1 | 28,3 s | 203,7 s | 64 | 7 |
| Residency-aware VLT | 44,7 | 33,0 | 37,4 | 32,9 | 22,9 | 0,1 | 38,0 s | 78,3 s | 105 | 7 |
| Residency-aware VLT + Best-fit victims | 47,0 | 36,3 | 39,8 | 36,3 | 26,2 | 0,3 | 32,3 s | 84,8 s | 77 | 7 |

## D. Throughput swap com a retenção corrigida (P18) e Starvation-aware Throughput swap
### D1. Antes (campanha F14), mesmos cenários da D76

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,3 | 55,1 | 65,8 | 55,0 | 0,0 | 1,8 | 3,2 s | 241,2 s | 78 | 6 |
| Throughput swap | 53,3 | 39,1 | 43,6 | 39,0 | 17,2 | 0,0 | 58,1 s | 231,5 s | 70 | 6 |

### D2. Depois (campanha D76), com o 32B

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,8 | 59,8 | 69,5 | 59,8 | 0,0 | 2,0 | 1,6 s | 253,3 s | 78 | 3 |
| Throughput swap | 46,3 | 33,6 | 39,0 | 33,6 | 15,3 | 0,0 | 42,9 s | 102,6 s | 74 | 3 |
| Starvation-aware Throughput swap v3 | 28,3 | 17,9 | 20,5 | 17,9 | 3,3 | 2,0 | 52,4 s | 115,5 s | 68 | 3 |

### D3. D76: o 32B por cenário

| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- |
| Grandes populares 0,9 (26,3%) | 100,0 | 7,4 | 9,9 |
| Grandes populares 2,1 (66,6%) | 100,0 | 21,5 | 4,9 |
| Popularidade real (4,3%) | 0,0 | 25,2 | 49,5 |

### D4. D76: o 14B por cenário

| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- |
| Grandes populares 0,9 (13,4%) | 0,0 | 16,3 | 21,6 |
| Grandes populares 2,1 (14,7%) | 0,0 | 16,7 | 10,9 |
| Popularidade real (84,2%) | 100,0 | 88,0 | 41,2 |

### D5. Sem o 32B (v2 e v3 em jobs à parte)

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 85,8 | 77,3 | 82,2 | 77,2 | 33,5 | 0,0 | 0,2 s | 37,5 s | 63 | 3 |
| Throughput swap | 80,7 | 70,9 | 75,1 | 70,8 | 44,0 | 0,0 | 0,3 s | 23,0 s | 53 | 3 |
| Starvation-aware Throughput swap v1 | 77,6 | 65,0 | 69,4 | 65,0 | 46,4 | 0,0 | 2,5 s | 25,2 s | 85 | 3 |
| Starvation-aware Throughput swap v2 | 78,6 | 67,3 | 71,8 | 67,2 | 49,6 | 0,0 | 0,6 s | 24,5 s | 75 | 3 |
| Starvation-aware Throughput swap v3 | 81,3 | 69,9 | 74,2 | 69,9 | 47,3 | 0,0 | 0,3 s | 23,3 s | 77 | 3 |

### D6. Sem o 32B, por classe

| Política | 1-3B | 4-8B | 9-30B | 31-70B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 83,2 | 74,8 | 70,4 | — |
| Throughput swap | 85,1 | 55,9 | 62,5 | — |
| Starvation-aware Throughput swap v1 | 85,8 | 56,1 | 48,5 | — |
| Starvation-aware Throughput swap v2 | 85,1 | 58,6 | 56,1 | — |
| Starvation-aware Throughput swap v3 | 86,0 | 58,7 | 62,2 | — |

### D7. Sem o 32B, total por cenário

| Cenário | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v1 | Starvation-aware Throughput swap v2 | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- | --- | --- |
| Uniforme | 76,2 | 77,9 | 79,8 | 76,6 | 76,9 |
| Grandes populares 0,9 | 83,4 | 69,6 | 57,7 | 64,2 | 71,2 |
| Pequenos populares 0,9 | 97,6 | 94,6 | 95,1 | 95,2 | 95,7 |

## E. Políticas por prazo com o prazo de troca e as adaptações ao tamanho
### E1. Antes (prazo S3, campanha F14), mesmos cenários da D76

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF | 32,1 | 16,6 | 20,4 | 16,5 | 8,7 | 0,3 | 49,0 s | 166,5 s | 83 | 3 |
| Residency-aware VLT | 21,8 | 12,6 | 15,2 | 12,6 | 5,3 | 0,3 | 71,6 s | 118,0 s | 94 | 3 |

### E2. Depois (D76), com o 32B

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF (prazo 2× troca) | 32,4 | 18,4 | 21,5 | 18,4 | 1,9 | 0,3 | 51,2 s | 197,5 s | 80 | 3 |
| EDF with swap-time slack | 40,6 | 21,2 | 25,5 | 21,2 | 1,5 | 0,7 | 24,5 s | 181,0 s | 94 | 3 |
| Residency-aware VLT (prazo 2× troca) | 29,8 | 14,8 | 18,7 | 14,8 | 11,9 | 0,3 | 54,2 s | 111,2 s | 77 | 3 |
| Size-aware residency-aware VLT | 24,4 | 15,6 | 18,6 | 15,6 | 6,6 | 1,3 | 72,3 s | 131,6 s | 62 | 3 |

### E3. Sem o 32B

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF (prazo 2× troca) | 74,8 | 58,3 | 64,4 | 58,2 | 59,5 | 0,0 | 2,4 s | 31,4 s | 101 | 3 |
| EDF with swap-time slack | 72,9 | 55,4 | 61,1 | 55,4 | 56,0 | 0,0 | 3,5 s | 29,5 s | 97 | 3 |
| Residency-aware VLT (prazo 2× troca) | 70,3 | 54,4 | 60,3 | 54,4 | 54,0 | 0,0 | 3,2 s | 31,5 s | 103 | 3 |
| Size-aware residency-aware VLT | 74,1 | 59,8 | 66,6 | 59,7 | 51,7 | 0,0 | 0,3 s | 29,1 s | 90 | 3 |

### E4. Sem o 32B, por classe

| Política | 1-3B | 4-8B | 9-30B | 31-70B |
| --- | --- | --- | --- | --- |
| EDF (prazo 2× troca) | 76,8 | 73,3 | 70,7 | — |
| EDF with swap-time slack | 77,1 | 66,4 | 68,8 | — |
| Residency-aware VLT (prazo 2× troca) | 73,9 | 69,2 | 57,7 | — |
| Size-aware residency-aware VLT | 65,2 | 93,9 | 99,4 | — |

## F. Tabela final: linhas de base contra as estratégias modificadas
### F1. Sem o 32B (3 cenários)

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 85,8 | 77,3 | 82,2 | 77,2 | 33,5 | 0,0 | 0,2 s | 37,5 s | 63 | 3 |
| Throughput swap | 80,7 | 70,9 | 75,1 | 70,8 | 44,0 | 0,0 | 0,3 s | 23,0 s | 53 | 3 |
| EDF (prazo 2× troca) | 74,8 | 58,3 | 64,4 | 58,2 | 59,5 | 0,0 | 2,4 s | 31,4 s | 101 | 3 |
| Residency-aware VLT (prazo 2× troca) | 70,3 | 54,4 | 60,3 | 54,4 | 54,0 | 0,0 | 3,2 s | 31,5 s | 103 | 3 |
| EDF with swap-time slack | 72,9 | 55,4 | 61,1 | 55,4 | 56,0 | 0,0 | 3,5 s | 29,5 s | 97 | 3 |
| Size-aware residency-aware VLT | 74,1 | 59,8 | 66,6 | 59,7 | 51,7 | 0,0 | 0,3 s | 29,1 s | 90 | 3 |
| Starvation-aware Throughput swap v1 | 77,6 | 65,0 | 69,4 | 65,0 | 46,4 | 0,0 | 2,5 s | 25,2 s | 85 | 3 |
| Starvation-aware Throughput swap v2 | 78,6 | 67,3 | 71,8 | 67,2 | 49,6 | 0,0 | 0,6 s | 24,5 s | 75 | 3 |
| Starvation-aware Throughput swap v3 | 81,3 | 69,9 | 74,2 | 69,9 | 47,3 | 0,0 | 0,3 s | 23,3 s | 77 | 3 |

### F2. Com o 32B, campanha D76 (3 cenários até agora)

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,8 | 59,8 | 69,5 | 59,8 | 0,0 | 2,0 | 1,6 s | 253,3 s | 78 | 3 |
| Throughput swap | 46,3 | 33,6 | 39,0 | 33,6 | 15,3 | 0,0 | 42,9 s | 102,6 s | 74 | 3 |
| EDF (prazo 2× troca) | 32,4 | 18,4 | 21,5 | 18,4 | 1,9 | 0,3 | 51,2 s | 197,5 s | 80 | 3 |
| Residency-aware VLT (prazo 2× troca) | 29,8 | 14,8 | 18,7 | 14,8 | 11,9 | 0,3 | 54,2 s | 111,2 s | 77 | 3 |
| EDF with swap-time slack | 40,6 | 21,2 | 25,5 | 21,2 | 1,5 | 0,7 | 24,5 s | 181,0 s | 94 | 3 |
| Size-aware residency-aware VLT | 24,4 | 15,6 | 18,6 | 15,6 | 6,6 | 1,3 | 72,3 s | 131,6 s | 62 | 3 |
| Starvation-aware Throughput swap v3 | 28,3 | 17,9 | 20,5 | 17,9 | 3,3 | 2,0 | 52,4 s | 115,5 s | 68 | 3 |

### F3. Com o 32B, campanha F14, os mesmos cenários

| Política | Prazo 2× troca | TTFT < 1 s | TTFT < 5 s | 1 s e geração 5×P95 | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações | Níveis |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,3 | 55,1 | 65,8 | 55,0 | 0,0 | 1,8 | 3,2 s | 241,2 s | 78 | 6 |
| Throughput swap | 53,3 | 39,1 | 43,6 | 39,0 | 17,2 | 0,0 | 58,1 s | 231,5 s | 70 | 6 |
| EDF | 32,1 | 16,6 | 20,4 | 16,5 | 8,7 | 0,3 | 49,0 s | 166,5 s | 83 | 3 |
| Residency-aware VLT | 21,8 | 12,6 | 15,2 | 12,6 | 5,3 | 0,3 | 71,6 s | 118,0 s | 94 | 3 |
| Idle eviction 10 s + Memory reservation k=0 | 68,2 | 49,2 | 58,7 | 49,2 | 0,0 | 5,7 | 22,9 s | 202,7 s | 32 | 6 |
| Idle eviction 10 s + Memory reservation k=2 | 66,9 | 45,0 | 54,3 | 44,7 | 0,6 | 3,3 | 21,4 s | 195,2 s | 34 | 6 |
| Throughput swap + Best-fit victims | 48,9 | 40,7 | 43,7 | 40,6 | 14,0 | 0,0 | 63,8 s | 285,1 s | 64 | 3 |
| Residency-aware VLT + Best-fit victims | 26,5 | 16,9 | 19,5 | 16,9 | 11,4 | 0,7 | 62,7 s | 130,1 s | 68 | 6 |

