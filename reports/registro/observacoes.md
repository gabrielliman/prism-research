# Observações e limitações conhecidas

Fatos sobre o sistema ou o método que condicionam a leitura dos resultados, mas que não são decisões (essas ficam em `decisoes.md`) nem erros do sistema (esses ficam em `reports/erros.md`). Cada entrada diz de onde vem, o efeito, e o que fazer se for revista.

## O1 — Todas as execuções rodam sem CUDA graphs (2026-11-04)

**O que é:** todo servidor das nossas execuções sobe com `--disable-cuda-graph`, desde outubro (`polyaxon/run_examples.sh`). **Fica assim, por decisão do Gabriel (2026-11-04): não ativar.**

**De onde vem:**
- **Código:** o padrão do código é com CUDA graphs ligados (`disable_cuda_graph: bool = False`, `python/sglang/multi_model/multi_model_server_args.py:194`).
- **Repositório:** os três modos de exemplo do `README.md` do Prism, inclusive o "Full Prism", desligam CUDA graphs (linhas 131, 162 e 194). Os nossos flags copiam esses exemplos.
- **Artigo:** diz só que o kvcached é "fully compatible with CUDA graph optimizations commonly used in LLM serving frameworks" (§5.2, D4). Não diz se a avaliação usou CUDA graphs.

**Efeito medido e esperado:**
- **Decode mais lento.** Um passo de decode do 8B com lote 1 leva 14,9 ms sem CUDA graph e 8,7 ms com, cerca de 40% menos (sonda do nó, `reports/2026-10-30 Variação de desempenho do nó GPU do cluster.md`, seção 3).
- **Sensibilidade à CPU.** Sem CUDA graphs, cada passo de decode lança os kernels pela CPU. Por isso o TPOT é sensível à disputa de CPU no nó. É a causa provável:
  - do CV de 48% na `f2-iso` (D18);
  - da dispersão do P95 nas bases dedicadas (D21).
- **Saturação mais cedo.** A capacidade de computação por GPU é menor do que seria com CUDA graphs. No C5, um 8B sozinho a ~25 req/s já fica no limite e a fila não se desfaz (D21).
- **Não medido:** ligar CUDA graphs obrigaria cada ativação de modelo a capturar os grafos de novo. Isso aumentaria `Ĉ_at` e a memória por modelo. É o mais provável motivo de o repositório desligar.

**Como ler os resultados:**
- as latências absolutas (TPOT, TTFT, bases do S2/S2M) e a capacidade por GPU valem **para esta configuração**, não para o hardware;
- a comparação entre políticas é justa, porque todas rodam com a mesma configuração.

**Se for revista:**
- seria uma mudança de configuração do sistema;
- invalida a comparação com outubro, a F0 e a F1;
- obriga a medir de novo as bases (`latencia_ded.json`), o `Ĉ_at` e o `p̂`.

Um teste separado, que não muda a configuração principal, pode medir o custo de ativação e o TPOT com CUDA graphs. Ele só roda se o Gabriel pedir.

## O2 — A base do S2/S2M do C5 é dominada pela fila do próprio modelo (2026-11-04)

**O que é:** no C5 (`ovl_compute`), cada 8B recebe ~25 req/s. Na execução dedicada, isso já satura a GPU (ver O1).
- No `model_1`, a fila não se desfez: o TTFT mediano foi de 14,6 s, contra 63 ms no `model_2`.
- A base junta ficou em:
  - TTFT P50 0,87 s / P95 15,3 s;
  - TPOT P50 45 ms / P95 70 ms.
- Ela mede a fila e o decode com lote grande, não o tempo de atendimento sem fila.

**Decisão (Gabriel, 2026-11-04):** fica como está. O critério da base é o mesmo para todas as cargas (D20, D21), sem exceção por cenário.

**Como ler os resultados:**
- no C5, o SLO S2/S2M é muito frouxo no TTFT: `k_T = 2` com a base P95 dá ~30 s;
- por isso, o S2/S2M quase não discrimina as políticas pelo TTFT;
- os resultados do C5 devem ser lidos pelo S1, que é sempre reportado junto, e pela vista só TPOT;
- todo relatório que use o C5 com S2/S2M declara essa limitação.

## O3 — As linhas de base usam o SLO enviado, só na ordem de ativação (2026-11-04)

**O que é:** a política padrão (`simple_global.py`, passo 3) ordena os modelos inativos com fila pela proporção de requisições com orçamento de tempo esgotado (`remaining_time_budget = slo − espera`) nos últimos 3 s; a fila do GPU scheduler (`request_queue.py`) ordena por `chegada + slo − prefill`. Com `--slo-spec` (F6a.1), o SLO enviado muda por família e nível.

**Efeito:** com modelos idênticos (C1, T1: todos Llama-3.1-8B, base junta, D21) o SLO é o mesmo para todos os modelos, então a fila do GPU scheduler não muda de ordem. A ordem de ativação da A0.x pode mudar um pouco (a proporção de violadas depende do SLO). Por isso as linhas de base rodam com o S1 (1 s) enviado, como até aqui, e as curvas de outras famílias são calculadas depois (seção 5.4); a diferença de comportamento que um SLO enviado diferente causaria na A0.x não é medida. O abort por SLO (`--abort-exceed-slos`) está desligado em todas as execuções.

## O4 — Com modelos grandes, a folga fixa de ativação não basta: duas ativações no mesmo ciclo esgotam a GPU (2026-11-11, F14.1)

**O que é:** a checagem de ativação (`simple_global.py:1399`, R2.1) compara `pesos + 1 GB` de cada modelo com a memória
livre **medida** (`get_available_gpu_memory`) menos as ativações pendentes. O que um modelo ocupa além dos pesos (contexto
CUDA, buffers de ativação) e o KV ainda não alocado (kvcached aloca as páginas sob demanda até `max_memory_pool_size`) não
entram. No smoke da F14.1 (job `72e0a312`, A0.1, Qwen-7B, Nemo, 8B, 14B, 32B), às 13:30:27Z a política viu 91,02 GB livres
e ativou o 14B (28,5 GB) e o 32B (62,0 GB) no mesmo ciclo, 0,5 GB de sobra; o 32B sozinho ocupa pesos + 1,6 GB (62,6 GB,
13:30:42Z). A GPU encheu (143.068 de 143.771 MiB) e o `cuMemCreate` do kvcached falhou: K1 com **um** job no nó, ou seja,
não é a falha de driver da regra 2. Com só 8B (até a F6), duas ativações grandes no mesmo ciclo não aconteciam.

**Contorno no smoke:** `PRISM_ACTIVATION_HEADROOM_GB=3` (o contorno do `pitfalls.md`); reexecução `430ce2af` VALIDA, sem K1.

**Pendente (decisão do Gabriel, F14.2):** (a) medir na F14.2 o custo além dos pesos de cada modelo e usá-lo na checagem
de ativação (mudança de comportamento: literatura e aprovação antes); ou (b) folga fixa de 3 GB em todos os braços da
F14.5. Até a decisão, toda execução com a `mix15` usa (b).

## O5 — Smoke da F14.1: os três modelos novos funcionam no SGLang 0.3.4 (2026-11-11)

Jobs `430ce2af` (Qwen2.5-7B, Mistral-Nemo; suíte `polyaxon/configs/f14_1_smoke_suite.tsv`) e `597c7bef` (Llama-3.2-1B;
`f14_1_smoke_1b_suite.tsv`), A0.1, folga 3 GB, 2 níveis cada, 4/4 VALIDA (`reports/data/F14/f141/validador/`). Em 0,1 req/s
por modelo, todos atenderam e foram desativados e reativados: Qwen-7B 19/24 ok, 3 ciclos; Nemo 29/34, 3 desativações e 2
reativações; 1B (2 cópias) 19/24 e 31/34, 3 ciclos cada; 32B 20/26 e 40/45. Nenhuma falha de requisição. Em 0,3 req/s, o
32B ficou ACTIVE com fila e sem atender (9/96 e 0/87): é o congelamento T1 da A0.1 pura (GPU com 6,5 GB livres, abaixo do
piso de 5% do kvcached; ninguém ocioso, nada despejado), não defeito do modelo; a F14.5 roda com as restrições A1.
Nenhum modelo sai da lista. Downloads: `96ccde25` (Qwen-7B, Nemo; sem o `consolidated.safetensors` do Nemo) e
`8532745d` (1B, com o token da D62; o arquivo do token não ficou no upload nem nas saídas).

## O6 — Execuções secas da F14.3: todas as cargas forçam trocas; com a A0.4, o 32B passa fome mesmo sendo o mais pedido (2026-11-11)

Jobs `0904443e` (A0.4 sem preempção) e `6fcfa786` (com preempção), H-unif, H-G-0,9, H-P-0,9, H-real em R = 2 e 4,
1 repetição, folga de ativação 3 GB; 16/16 VALIDA (`reports/data/F14/f143/validador/`). Todos os níveis trocam modelos
(34–163 desativações por troca de throughput por nível; seção 0.9). Quase tudo termina dentro do prazo final, mas o TTFT
cresce com o tamanho. Sem preempção (mediana / p90 do TTFT, s):

| Carga, R = 4 | 1–3B | 4–8B | 9–30B | 32B |
| --- | --- | --- | --- | --- |
| H-unif | 0,1 / 8,6 | 8,1 / 68,7 | 52,0 / 165,7 | 359,5 / 600,3 |
| H-G-0,9 | 0,2 / 30,1 | 12,5 / 45,5 | 23,9 / 90,8 | 387,2 / 571,5 |
| H-P-0,9 | 0,1 / 0,4 | 11,9 / 54,2 | 28,4 / 125,5 | 193,6 / 437,2 |
| H-real | 5,4 / 41,2 | 0,2 / 56,3 | 0,2 / 18,5 | 78,2 / 173,4 |

Na H-G-0,9 o 32B é o modelo mais pedido e ainda assim tem a pior espera (hipótese H1 da F14: a troca por throughput/GB
tira o grande). Com preempção, o 32B melhora em R = 2 (H-G: mediana 228 → 38 s) e piora em R = 4 (602 s, 225 de 623
requisições sem atendimento). Uma repetição só; leitura qualitativa. Script: `dry_summary`/`dry_ttft` (a portar para
`polyaxon/` com a análise da F14.4).

## O7 — `extract_ovl.py` não lia os pedidos de ativação no formato de log da D59; custo da troca e memória além dos pesos por modelo (2026-11-11, F14.2)

**Defeito (corrigido):** desde a D59 o GPU scheduler escreve `Received activate request for model_8, model_states: {...}`;
antes era `... for model model_9`. A expressão `for model (\S+)` não casava o formato novo, então nenhum `act_req` era
extraído das execuções com o código da D59 (smoke da D59 e toda a F14): `swap_cost.py` dava 0 rotações `ok` (todas
"lapsed"). Corrigido para `for (?:model )?([^\s,]+)` (os dois formatos). As análises da F5/F6 (formato antigo) não mudam.

**Custo da troca sem preempção, código atual** (`swap_cost.py` sobre os níveis secos sem preempção e de estresse, 14
níveis, 396 de 429 rotações `ok`; `reports/data/F14/f142/swap_cost/resumo.md`), mediana decisão → pronto: 1B 5,4 s; 3B
5,8; 8B 6,6; Nemo 7,7; 14B 8,7; 32B 11,2 s. A espera pelo ciclo do controlador (~4,4 s) domina; a carga vai de 0,4 s (1B)
a 3,7 s (32B). A tabela atual de `c_rot.json` (F5, código anterior) tem 15,7 s no 8B e 73,7 s no 32B. **Rotações para o
32B falham em 27 de 46** (as vítimas saem e o 32B não é ativado em 120 s), contra 0–4% nos outros tamanhos: é o mecanismo
da fome do O6; a mediana de 11,2 s conta só as que deram certo.

**Memória além dos pesos na ativação** (`polyaxon/activation_footprint.py`, ativações isoladas; `footprint.md`),
p50 / p90: 1B 0,9 / 2,7 GB; 3B 1,4 / 2,5; Qwen-7B 1,7 / 4,0; 8B 2,0 / 2,9; Nemo 2,7 / 3,3; 14B 3,6 / 5,4; 32B 4,7 / 6,9.
A folga fixa de 3 GB fica abaixo do necessário no 14B e no 32B (o K1 do O4) e acima nos pequenos. Insumo da D63 (a).
