# F14.0 — Popularidade × tamanho (LMSYS-Chat-1M) e cargas H candidatas

Gerado por `polyaxon/f14_popularity.py`. Fonte: LMSYS-Chat-1M, 1000000 conversas, 25 modelos.

## LMSYS-Chat-1M por modelo

| modelo | parâmetros (B) | classe | conversas | fração do total | fração dos abertos |
| --- | --- | --- | --- | --- | --- |
| vicuna-13b | 13 | 9-30B | 490712 | 0.4907 | 0.5173 |
| koala-13b | 13 | 9-30B | 81586 | 0.0816 | 0.0860 |
| alpaca-13b | 13 | 9-30B | 62469 | 0.0625 | 0.0658 |
| chatglm-6b | 6.2 | 4-8B | 35660 | 0.0357 | 0.0376 |
| llama-13b | 13 | 9-30B | 32339 | 0.0323 | 0.0341 |
| vicuna-33b | 33 | 31-70B | 31111 | 0.0311 | 0.0328 |
| llama-2-13b-chat | 13 | 9-30B | 29971 | 0.0300 | 0.0316 |
| oasst-pythia-12b | 12 | 9-30B | 26239 | 0.0262 | 0.0277 |
| fastchat-t5-3b | 3 | 1-3B | 26213 | 0.0262 | 0.0276 |
| claude-1 | proprietário | — | 23217 | 0.0232 | nan |
| dolly-v2-12b | 12 | 9-30B | 23178 | 0.0232 | 0.0244 |
| vicuna-7b | 7 | 4-8B | 16601 | 0.0166 | 0.0175 |
| wizardlm-13b | 13 | 9-30B | 16564 | 0.0166 | 0.0175 |
| RWKV-4-Raven-14B | 14 | 9-30B | 15551 | 0.0156 | 0.0164 |
| mpt-7b-chat | 6.7 | 4-8B | 14650 | 0.0146 | 0.0154 |
| guanaco-33b | 33 | 31-70B | 13719 | 0.0137 | 0.0145 |
| stablelm-tuned-alpha-7b | 7 | 4-8B | 12152 | 0.0122 | 0.0128 |
| mpt-30b-chat | 30 | 9-30B | 8658 | 0.0087 | 0.0091 |
| gpt-3.5-turbo | proprietário | — | 7578 | 0.0076 | nan |
| gpt4all-13b-snoozy | 13 | 9-30B | 7538 | 0.0075 | 0.0079 |
| gpt-4 | proprietário | — | 7304 | 0.0073 | nan |
| palm-2 | proprietário | — | 5537 | 0.0055 | nan |
| claude-instant-1 | proprietário | — | 5434 | 0.0054 | nan |
| llama-2-7b-chat | 7 | 4-8B | 3778 | 0.0038 | 0.0040 |
| claude-2 | proprietário | — | 2241 | 0.0022 | nan |

Proprietários (sem tamanho publicado), fora da regra: 5.13% das conversas.

## Por classe de tamanho (só modelos abertos)

| classe | modelos | conversas | fração |
| --- | --- | --- | --- |
| 1-3B | 1 | 26213 | 0.0276 |
| 4-8B | 5 | 82841 | 0.0873 |
| 9-30B | 11 | 794805 | 0.8378 |
| 31-70B | 2 | 44830 | 0.0473 |

## Mistura `mix12`: 12 modelos, pesos 150.8 GB, ρ_mem (pesos) = 1.07

| modelo | pesos (GB) | classe |
| --- | --- | --- |
| Llama-3.2-1B#1 | 2.31 | 1-3B |
| Llama-3.2-1B#2 | 2.31 | 1-3B |
| Llama-3.2-1B#3 | 2.31 | 1-3B |
| Llama-3.2-1B#4 | 2.31 | 1-3B |
| Llama-3.2-3B#1 | 5.98 | 1-3B |
| Llama-3.2-3B#2 | 5.98 | 1-3B |
| Llama-3.2-3B#3 | 5.98 | 1-3B |
| Llama-3.2-3B#4 | 5.98 | 1-3B |
| Llama-3.1-8B | 14.96 | 4-8B |
| Qwen2.5-7B | 14.19 | 4-8B |
| Qwen2.5-14B | 27.51 | 9-30B |
| Qwen2.5-32B | 61.02 | 31-70B |

Fração do tráfego por classe de tamanho em cada carga (e do modelo mais pedido):

| carga | 1-3B | 4-8B | 9-30B | 31-70B | maior modelo (32B) | top-20% dos modelos |
| --- | --- | --- | --- | --- | --- | --- |
| H-unif | 66.7% | 16.7% | 8.3% | 8.3% | 8.3% | 16.7% |
| H-G-0.9 | 36.3% | 19.1% | 15.6% | 29.0% | 29.0% | 44.6% |
| H-G-1.5 | 18.4% | 15.5% | 17.3% | 48.9% | 48.9% | 66.1% |
| H-G-2.1 | 7.7% | 10.2% | 15.5% | 66.5% | 66.5% | 82.0% |
| H-P-0.9 | 85.9% | 7.7% | 3.4% | 3.1% | 3.1% | 44.6% |
| H-P-1.5 | 94.1% | 3.4% | 1.3% | 1.2% | 1.2% | 66.1% |
| H-P-2.1 | 98.0% | 1.2% | 0.4% | 0.4% | 0.4% | 82.0% |
| H-real | 2.8% | 8.7% | 83.8% | 4.7% | 4.7% | 89.7% |

## Mistura `mix15`: 15 modelos, pesos 181.9 GB, ρ_mem (pesos) = 1.30

| modelo | pesos (GB) | classe |
| --- | --- | --- |
| Llama-3.2-1B#1 | 2.31 | 1-3B |
| Llama-3.2-1B#2 | 2.31 | 1-3B |
| Llama-3.2-1B#3 | 2.31 | 1-3B |
| Llama-3.2-1B#4 | 2.31 | 1-3B |
| Llama-3.2-1B#5 | 2.31 | 1-3B |
| Llama-3.2-3B#1 | 5.98 | 1-3B |
| Llama-3.2-3B#2 | 5.98 | 1-3B |
| Llama-3.2-3B#3 | 5.98 | 1-3B |
| Llama-3.2-3B#4 | 5.98 | 1-3B |
| Llama-3.2-3B#5 | 5.98 | 1-3B |
| Llama-3.1-8B | 14.96 | 4-8B |
| Qwen2.5-7B | 14.19 | 4-8B |
| Mistral-Nemo-12B | 22.82 | 9-30B |
| Qwen2.5-14B | 27.51 | 9-30B |
| Qwen2.5-32B | 61.02 | 31-70B |

Fração do tráfego por classe de tamanho em cada carga (e do modelo mais pedido):

| carga | 1-3B | 4-8B | 9-30B | 31-70B | maior modelo (32B) | top-20% dos modelos |
| --- | --- | --- | --- | --- | --- | --- |
| H-unif | 66.7% | 13.3% | 13.3% | 6.7% | 6.7% | 20.0% |
| H-G-0.9 | 34.7% | 14.0% | 24.4% | 26.9% | 26.9% | 51.2% |
| H-G-1.5 | 16.3% | 10.2% | 25.9% | 47.5% | 47.5% | 73.5% |
| H-G-2.1 | 6.2% | 5.8% | 22.0% | 66.0% | 66.0% | 87.9% |
| H-P-0.9 | 86.5% | 6.0% | 5.2% | 2.3% | 2.3% | 51.2% |
| H-P-1.5 | 94.8% | 2.4% | 1.9% | 0.8% | 0.8% | 73.5% |
| H-P-2.1 | 98.4% | 0.8% | 0.6% | 0.2% | 0.2% | 87.9% |
| H-real | 2.8% | 8.7% | 83.8% | 4.7% | 4.7% | 89.7% |

## Mistura `mix15p`: 15 modelos, pesos 165.1 GB, ρ_mem (pesos) = 1.18

| modelo | pesos (GB) | classe |
| --- | --- | --- |
| Llama-3.2-1B#1 | 2.31 | 1-3B |
| Llama-3.2-1B#2 | 2.31 | 1-3B |
| Llama-3.2-1B#3 | 2.31 | 1-3B |
| Llama-3.2-1B#4 | 2.31 | 1-3B |
| Llama-3.2-1B#5 | 2.31 | 1-3B |
| Llama-3.2-3B#1 | 5.98 | 1-3B |
| Llama-3.2-3B#2 | 5.98 | 1-3B |
| Llama-3.2-3B#3 | 5.98 | 1-3B |
| Llama-3.2-3B#4 | 5.98 | 1-3B |
| Llama-3.2-3B#5 | 5.98 | 1-3B |
| Llama-3.2-3B#6 | 5.98 | 1-3B |
| Llama-3.1-8B | 14.96 | 4-8B |
| Qwen2.5-7B | 14.19 | 4-8B |
| Qwen2.5-14B | 27.51 | 9-30B |
| Qwen2.5-32B | 61.02 | 31-70B |

Fração do tráfego por classe de tamanho em cada carga (e do modelo mais pedido):

| carga | 1-3B | 4-8B | 9-30B | 31-70B | maior modelo (32B) | top-20% dos modelos |
| --- | --- | --- | --- | --- | --- | --- |
| H-unif | 73.3% | 13.3% | 6.7% | 6.7% | 6.7% | 20.0% |
| H-G-0.9 | 41.0% | 17.7% | 14.4% | 26.9% | 26.9% | 51.2% |
| H-G-1.5 | 20.6% | 15.1% | 16.8% | 47.5% | 47.5% | 73.5% |
| H-G-2.1 | 8.5% | 10.2% | 15.4% | 66.0% | 66.0% | 87.9% |
| H-P-0.9 | 89.6% | 5.5% | 2.5% | 2.3% | 2.3% | 51.2% |
| H-P-1.5 | 96.1% | 2.2% | 0.9% | 0.8% | 0.8% | 73.5% |
| H-P-2.1 | 98.9% | 0.7% | 0.3% | 0.2% | 0.2% | 87.9% |
| H-real | 2.8% | 8.7% | 83.8% | 4.7% | 4.7% | 94.5% |

## Cargas H da F14.3 (`polyaxon/configs/h_workloads.json`): ativos no início

| passo | ativos no início | pesos ativos (GB) | modelos em rajadas |
| --- | --- | --- | --- |
| ovl_h_unif | Llama-3.2-1B#1, Llama-3.2-1B#2, Llama-3.2-1B#3, Llama-3.2-1B#4, Llama-3.2-1B#5, Llama-3.2-3B#1, Llama-3.2-3B#2 | 23.5 | 0 |
| ovl_h_g09 | Llama-3.1-8B, Qwen2.5-32B | 76.0 | 0 |
| ovl_h_g21 | Llama-3.1-8B, Qwen2.5-32B | 76.0 | 0 |
| ovl_h_p09 | Llama-3.2-1B#1, Llama-3.2-1B#2, Llama-3.2-1B#3, Llama-3.2-1B#4, Llama-3.2-1B#5, Llama-3.2-3B#1, Llama-3.2-3B#2 | 23.5 | 0 |
| ovl_h_p21 | Llama-3.2-1B#1, Llama-3.2-1B#2, Llama-3.2-1B#3, Llama-3.2-1B#4, Llama-3.2-1B#5, Llama-3.2-3B#1, Llama-3.2-3B#2 | 23.5 | 0 |
| ovl_h_real | Llama-3.2-1B#1, Llama-3.1-8B, Qwen2.5-7B, Qwen2.5-14B | 59.0 | 0 |
| ovl_h_g09b | Llama-3.1-8B, Qwen2.5-32B | 76.0 | 11 |
