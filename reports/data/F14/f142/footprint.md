# F14.2 — Memória além dos pesos na ativação, por modelo

Gerado por `polyaxon/activation_footprint.py` sobre `reports/data/F14/f142/swap_cost/levels`. Ativações isoladas (nenhuma outra ativação ou desativação a ±3 s); extra = usado(ok + 1 s) − usado(pedido − 1 s) − pesos.

| modelo | classe | pesos (GB) | n | extra p50 (GB) | extra p90 (GB) | extra máx (GB) | carga p50 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Llama-3.2-1B | 1-3B | 2.31 | 83 | 0.89 | 2.72 | 6.11 | 0.4 |
| Llama-3.2-3B | 1-3B | 5.98 | 154 | 1.36 | 2.53 | 7.33 | 0.7 |
| Qwen2.5-7B | 4-8B | 14.19 | 27 | 1.71 | 4.03 | 4.96 | 1.2 |
| Llama-3.1-8B | 4-8B | 14.96 | 36 | 1.95 | 2.94 | 7.47 | 1.2 |
| Mistral-Nemo-12B | 9-30B | 22.82 | 19 | 2.66 | 3.28 | 3.61 | 1.8 |
| Qwen2.5-14B | 9-30B | 27.51 | 21 | 3.62 | 5.42 | 5.78 | 2.1 |
| Qwen2.5-32B | 31-70B | 61.02 | 14 | 4.74 | 6.86 | 7.13 | 3.6 |
