# F14 — Modelos heterogêneos: políticas cientes do tamanho e do tempo de ativação

Data de início / fim: 2026-11-11 (F14.0) / 2026-11-23 (D86)
Commits (branch de trabalho `worktree-f14-no32b`, a integrar em `scheduling-research`): `177c95b` F14.0 fontes; `3aed59f`
F14.1 modelos; `7d1584c` F14.3 cargas H; `0ea27b4` tabela `Ĉ_rot` por modelo; `0f68a2b` D69 retenção da troca;
`1d7e1ff` D71 mistura `mix15p`; `6da2ebe`/`fdee00b` campanha 4 req/s; `e1d006d` campanha 2 req/s; `1afe888` D75 (P18,
A14.2, A14.3); `2229f22` desaceleração nas fases F5/F6; `a188e1e` D84 re-arm; `6a8d02e` D85; `4a1155f` relatório
2026-11-23.

Relatórios datados desta fase (detalhe e tabelas completas):
`reports/2026-11-17 F14 Modelos de tamanhos diferentes numa GPU (SGLang).md` (campanhas a 4 e 2 req/s, com erratas),
`reports/2026-11-17 APRESENTAÇÃO Modelos de tamanhos diferentes no Prism (SGLang).md`,
`reports/2026-11-19 APRESENTAÇÃO Desaceleração por modelo com tamanhos diferentes no Prism (SGLang).md`,
`reports/2026-11-23 Desaceleração por modelo, reservas presas e re-arm (SGLang).md` (D82, D84, D85).

## Objetivo

Saber se as melhores políticas da F6 continuam justas com modelos de 1B a 32B na mesma GPU e popularidades diferentes,
e se adaptá-las ao tamanho e ao tempo de ativação de cada modelo melhora a justiça entre modelos e entre classes de
tamanho sem grande perda de atendimento.

Durante a fase o alvo mudou duas vezes, por decisão do Gabriel:
- **D74 (2026-11-17):** "nenhum modelo fica sem atendimento" no prazo relativo S3 `k_A`=5 (primeiro token até 5 × o
  tempo de ativação do modelo).
- **D81 (2026-11-19):** **desaceleração por modelo** contra o modelo sozinho na GPU. **ANTT** = média das
  desacelerações dos modelos (R24, menor é melhor); **pior modelo** = a maior. Sempre ao lado de TTFT p90/p99 (D82).
  A fase terminou com uma política nova guiada por essa métrica e com a escolha da que segue (D86).

## Hipóteses (o que esperávamos e o que aconteceu)

| hipótese | resultado |
| --- | --- |
| H1: a *Throughput swap* favorece os pequenos e deixa os grandes com fome quando são os populares, tanto mais quanto maior o α | **Confirmada em parte.** O 32B fica 20,7% no S3 (4 req/s). Na desaceleração o caso grave é o inverso: em g21 (32B com 66% do tráfego) ela abandona um 1B (188× mais lento que sozinho) |
| H2: a *Residency-aware VLT* sem `Ĉ_rot` por modelo erra o ganho dos grandes | **Confirmada.** Com o `Ĉ_rot` medido por modelo (prazo S6) ela passa a ser a mais equilibrada; o defeito restante eram as reservas presas (D84) |
| H3: limiar de ociosidade igual para todos despeja e recarrega o 32B como um 1B | **Confirmada, sem adaptação.** A *Idle eviction 10 s* deixa o 32B ou o 14B com 0% em vários cenários; não foi adaptada (D80: ela é a linha de base intocada) |
| H4: as adaptações A14 reduzem a diferença entre classes sem perda total além do combinado | **Negativa para as adaptações A14.2–A14.8; positiva para a política nova com a correção** (ver Resultados) |

## Mudanças de código (arquivo, função, variável de ambiente, padrão)

Tudo atrás de `PRISM_*`, com padrão igual ao comportamento anterior salvo onde indicado.

| mudança | onde | variável | padrão |
| --- | --- | --- | --- |
| Cargas H (popularidade por rank^−α, ordens G/P, H-real, rajadas) | `polyaxon/workloads.py`, `polyaxon/f14_popularity.py`, `h_workloads.json` | passos `ovl_h_*` | — |
| `Ĉ_rot` por modelo (prazo S6 no cliente e nas políticas) | `polyaxon/crot_table.py` → `reports/registro/c_rot_f14.json` | `PRISM_CROT_FILE` | sem arquivo |
| Retenção da memória para o modelo da troca (D69) | `simple_global.py`, `policy/deadline.py` (`_place`) | `PRISM_HOLD_SWAP` | **1 (mudou o padrão)** |
| P18: retenção da *Throughput swap* vazava para outros alvos (D75) | `simple_global.py` (`_throughput_swaps`) | — | corrigido |
| A14.5 reserva com backfilling; A14.6 vítimas por melhor encaixe | `policy/structural.py`, `policy/sizeaware.py` | `PRISM_RESERVE*`, `PRISM_VICTIM_BESTFIT` | 0 (só reprodução) |
| A14.2 *Size-aware residency-aware VLT*; A14.3 *EDF with swap-time slack* | `policy/deadline.py` | `PRISM_LVF_SIZE_AWARE`, `PRISM_EDF_COST_AWARE` | 0 |
| A14.8 *Starvation-aware Throughput swap* (v1–v3) | `simple_global.py` | `PRISM_SWAP_AGING=hrrn`, `PRISM_SWAP_STARVE_S` | desligado (só reprodução) |
| A14.9 *Max-slowdown swap* | `policy/deadline.py` (`slowdown_select`) | `PRISM_EVICTION=slowdown` | — |
| Re-arm das reservas presas (D84) | `simple_global.py` (`_end_reservations`) | `PRISM_SWAP_REARM` | 0 |
| Retenção também contra o KV dos residentes (D85, não adotada) | `memory_arbiter.py`, `kvcached_patches.py`, `simple_global.py` | `PRISM_KV_HOLD` | 0 |
| Fim do corte de 300 s: a carga é servida até o fim (D82) | `polyaxon/run_examples.sh` | `PRISM_OVL_DRAIN=3600` | suítes novas |

Testes (`tests/policy/`): `test_sizeaware.py` (A14.5, A14.6, D69, P18), `test_slowdown.py` (A14.9, `Rearm`, `KvHold`), e
`test/multi-model/test_memory_robustness.py` (`test_kv_hold_*`). Todos passam (163 de política, 14 de controlador e
robustez, 11 de kvcached com `KVCACHED_SRC=/mnt/scratch/scheduler/kvcached`).

## Configurações executadas

**Modelos (D71, mistura `mix15p`):** a Tabela 3 do Prism (R1) escalada para 15 modelos: 5 × Llama-3.2-1B, 6 ×
Llama-3.2-3B, Qwen2.5-7B, Llama-3.1-8B, Qwen2.5-14B, Qwen2.5-32B. São 165 GB de pesos numa H200 de 140 GB
(`ρ_mem` 1,18).

**Cargas (D64):** 4 req/s, tamanhos do trace do Azure LLM, 600 s de carga. H-unif, g09/g21 (grandes populares α 0,9/2,1),
p09/p21 (pequenos populares), real (LMSYS, o 14B recebe 84%), g09b (g09 com pequenos em rajadas), C10 (controle,
8 modelos). Na base nova (D82): g09, g21, g09b, real e duas cargas de 8B iguais da F5/F6 (C1n10, T1). Toda carga força
trocas: checagem `f14p-swapcheck`, 20–49 desativações por nível.

**Políticas:** linhas de base *Idle eviction 10 s* (A0.2+A1) e *Throughput swap* (A0.4); por prazo *Residency-aware VLT*
(A9.2) e *EDF* (A2.1). Adaptações A14.2, A14.3, A14.5, A14.6, A14.7, A14.8; política nova *Max-slowdown swap* (A14.9);
re-arm; *Idle eviction 50 s* (padrão do Prism, D84). Restrições A1 em todos os braços, sem preempção (D68). Suítes em
`polyaxon/f14_suites.sh`, uma carga por job com os braços intercalados e a ordem rodada.

## Execuções

| campanha | o quê | jobs | níveis VALIDA | observação |
| --- | --- | --- | --- | --- |
| F14.1–F14.3 | smoke dos modelos; secas; bases dedicadas das 7 cargas H | — | smoke 4/4, secas 16/16, bases 105/105 | bases refeitas para a `mix15p` na D71 (smoke 4/4, checagem de trocas 7/7); 1 nível K1 no smoke da `mix15` (D62) |
| 4 req/s (rep. 1 e 2) | 8 braços × 8 cargas, depois 5 braços | 16 | 104/104 | `f14p-*-r1`, `-r2`; D70, D73 |
| 2 req/s | 5 braços × 8 cargas | 8 | 40/40 | `f14r2-*-r1`; D74 |
| D75 smoke, A14.7, A14.8 v2/v3 | smokes | 5 | 13/13 | A14.7 descartada (D80) |
| D77 sem o 32B | 7 braços × 4 cargas | 4 | 27/28 | 1 INVALIDA_SISTEMA (V12: sem sobrecarga na real sem o 32B), esperado |
| D76 | 7 braços × 8 cargas, 1 rep. | 5 | 28 + 5 | cortada na D81 (4 cargas completas, unif parcial) |
| A14.9 smoke | 2 braços | 1 | 2/2 | |
| D82 base nova | 6 braços × 6 cargas × 2 rep. | 12 | 72/72 | |
| D84 re-arm | 6 braços × 6 cargas × 2 rep. | 12 | 72/72 | |
| D85 | 3 braços × g09 × 2 rep. | 2 | 6/6 | 1 nível num episódio lento do nó, fora da comparação (regra 3) |

Lista de jobs e uuids: `reports/data/F14/*/jobs.tsv` e os relatórios datados; validador em `reports/data/F14/*/validador/`.

## Resultados (só execuções VALIDAS)

**1. Fome por tamanho (4 req/s, alvo D74).** A *Idle eviction 10 s* tem o maior atendimento total (75% no S3), mas deixa
o 32B com 0% em 4 de 8 cenários e o 14B com 0% nos 3 em que o 32B é popular. A reserva com backfilling (A14.5) acaba com
a fome (32B 86%), mas custa metade do atendimento dos 1–3B e fica ~80% do tempo parada, segurando memória sem despejar
ninguém. As políticas por prazo caem para 38–45%, com 12,6–16,8 GB da GPU sempre em transição (relatório de 2026-11-17).

**2. Troca de métrica (D81).** Com a desaceleração por modelo, nenhuma adaptação A14 ganha em geral. O problema se
concentra no 32B, e forçar atendimento a ele custa muitos outros modelos. Ficaram a A14.3 e a política nova; A14.6 e
A14.8 pararam (D81); A14.5 e A14.7 saíram por serem adaptações da linha de base (D80).

**3. Base nova com a correção (D84).** Médias por carga (2 rep.) e depois pelas cargas do grupo. ANTT e pior modelo em
×; TTFT em s, com as requisições não atendidas contadas até o fim da execução.

| política | ANTT com o 32B | pior modelo | TTFT p90 / p99 | ANTT 8B iguais | pior modelo | TTFT p90 / p99 |
| --- | --- | --- | --- | --- | --- | --- |
| *Max-slowdown swap* + re-arm | 13,7 | 30,5 | 190 / 255 | 9,1 | 13,0 | 54 / 86 |
| ***Residency-aware VLT* + re-arm** | **16,6** | **34,8** | **117 / 159** | **8,2** | **11,2** | **45 / 63** |
| *Throughput swap* | 18,8 | 65,5 | 119 / 169 | 8,3 | 12,3 | 33 / 58 |
| *EDF* + re-arm | 19,3 | 72,7 | 243 / 303 | 9,8 | 20,0 | 45 / 120 |
| *EDF with swap-time slack* + re-arm | 21,1 | 73,9 | 183 / 327 | 9,0 | 17,1 | 38 / 101 |
| *Idle eviction 10 s* (D82) | 35,3 | 122,1 | 260 / 561 | 16,7 | 56,7 | 113 / 302 |
| *Idle eviction 50 s* (padrão do Prism) | 131,1 | 416,5 | 417 / 661 | 28,9 | 88,3 | 241 / 385 |

A comparação entre D82 e D84 vale porque a *Throughput swap* deu o mesmo resultado nas duas campanhas: ANTT dentro do
ruído e TPOT −6% a +2% (regra 3).

**4. Pareado contra a *Throughput swap* no mesmo job (D84), IC 95% por bootstrap estratificado por carga**
(`polyaxon/d84_pareado.py`; \* = IC não cruza zero; 2 pares por carga, IC frágil):

| política | pares | Δ ANTT | Δ pior modelo | Δ TTFT p99 (s) |
| --- | --- | --- | --- | --- |
| *Residency-aware VLT* + re-arm, com o 32B | 8 | −2,2\* [−2,7; −1,6] | −30,8\* [−36,2; −25,3] | −10 [−34; +15] |
| *Max-slowdown swap* + re-arm, com o 32B | 8 | −5,0\* [−5,8; −4,2] | −35,0\* [−37,8; −32,2] | +86\* [+62; +110] |
| *Residency-aware VLT* + re-arm, 8B iguais | 4 | −0,1 [−0,4; +0,3] | −1,1\* [−1,5; −0,7] | +5\* [+2; +8] |
| *Max-slowdown swap* + re-arm, 8B iguais | 4 | +0,8\* [+0,4; +1,3] | +0,7\* [+0,1; +1,3] | +27\* [+23; +32] |

Com o 32B, a *Residency-aware VLT* + re-arm é melhor que a *Throughput swap* na média e no pior modelo, sem piorar a
cauda. A *Max-slowdown swap* + re-arm ganha mais, mas a cauda piora: 86 s a mais no p99.

**5. Modelos de tamanho igual (F5, F6).** Lá também a *Residency-aware VLT* tinha o menor pior modelo: −9× a −12× contra a
*Throughput swap* na F6.15, IC não cruza zero. As ordens por SLO e por ANTT discordam (ρ ≈ 0 na F6), e a *Idle eviction
10 s* é a melhor pelo SLO e a pior pela ANTT (`reports/data/F06/desaceleracao/tabelas.md`).

**6. Política que segue (D86): *Residency-aware VLT* + re-arm.** Correção adotada: só o re-arm (D85 item 5).

## Anomalias e investigações

| anomalia | causa | correção / verificação |
| --- | --- | --- |
| K1 (driver CUDA sem memória) com 14B + 32B ativados no mesmo ciclo (O4) | memória além dos pesos não contada | folga temporária de 3 GB; depois retenção da troca + piso de 5% do kvcached (D63, D69); sem K1 nas campanhas |
| K1 com dois jobs de 15 modelos no nó (D72) | 30+ workers kvcached no nó | um job de 15 modelos por vez (`F4_MAX_BIG=1`) |
| Memória liberada para o 32B ocupada por modelos menores | a "reserva" da troca só dava prioridade na fila | retenção por padrão (D69); testes `HoldForSwapTarget` |
| P18: retenção da *Throughput swap* vazava | um alvo sem vítimas tomava a memória retida por outro | corrigido (D75), smoke `0ea0a529` sem vazamento |
| Reserva A14.5 parada ~80% do tempo | só despeja ociosos; os residentes estão sempre ocupados | diagnóstico `f14_diag_stall.py`; A14.7 (reserva planejada) corrigiu no smoke e saiu na D80 |
| Rótulos errados nas bases dedicadas do 7B/14B/32B | troca de rótulos na extração | corrigido (D82 item 6), errata no relatório de 2026-11-17 (D83) |
| Reservas presas nas políticas por prazo (D82, `f14d82-real-r1`) | a reserva só acabava com a ativação ou após 120 s; o modelo não cabia | re-arm (D84): 0 reservas a 120 s; D85 mostrou que a espera que sobra é das vítimas terminando o lote |
| Nível só re-arm da D85 r1 com TPOT ×2 | episódio lento do nó, com outro job de 112 CPUs no nó | fora da comparação (regra 3) |

## Critérios de aceitação

| critério | situação | evidência |
| --- | --- | --- |
| Todos os modelos da lista final com base dedicada e `Ĉ_rot` medidos | **OK** | `latencia_ded.json` (7 cargas H + C1n10/T1, rótulos corrigidos na D82); `c_rot_f14.json` (medido nas secas da F14.3) |
| Dry runs válidos | **OK** | secas da F14.3 (16/16) e checagem de trocas (7/7) VALIDA |
| Resultados por modelo e por classe de tamanho, nas três vistas, com justiça | **OK** | relatório de 2026-11-17 (classes, S3/S6, tabela padrão D56); 2026-11-23 (desaceleração por modelo e por classe, tabela padrão) |
| IC 95% pareado | **PARCIAL** | só na comparação final (D84 contra a *Throughput swap*, 2 pares por carga, IC frágil); as triagens de 1 rep. não têm IC |
| Toda diferença grande explicada pelos logs de decisão | **OK** | diagnósticos da reserva, da ocupação, das reservas presas e da D85 (`f14_diag_*.py`, `d82_reservas_presas.py`, `d85_folga_rearm.py`) |
| Limitações declaradas | **OK** | 70B fora (não cabe em BF16); Mistral-Nemo fora (D71); viés da H-real (14B com 84%, herdado do modelo padrão do LMSYS); uma GPU; sem preempção |

**Não feito do roteiro original:** a confirmação com 5 repetições (F14.9). A D81 trocou a sequência triagem →
confirmação pela métrica nova e mandou rodar só o necessário. A política escolhida tem 2 repetições por carga.

## Decisão do gate: AGUARDANDO REVISÃO

Para o Gabriel decidir:

1. **Aprovar o gate da F14** com os critérios acima, sendo o IC pareado parcial e sem a confirmação de 5 repetições.
2. **Ordem das fases seguintes** (F13, F15, F8). Proposta do agente:
   - **F15 primeiro, absorvendo a confirmação de 5 repetições:** *Residency-aware VLT* + re-arm contra a *Throughput swap*
     e a *Idle eviction 10 s*, nas cargas novas (C7, C2, T2) e nas da F14.
   - **Reavaliar a F13 antes de começar.** O objetivo dela (a *Throughput swap* com a justiça da VLT) foi atingido pela
     *Residency-aware VLT* + re-arm na desaceleração.
   - **F8 depois.**

## Pendências que passam para fases seguintes

- Confirmação da *Residency-aware VLT* + re-arm com 5 repetições e IC pareado não frágil.
- A espera das vítimas terminando as requisições em curso fica como limitação: sem preempção (D68, D86).
- Leituras pendentes: Eyerman e Eeckhout 2008 e Luo et al. 2001 (citados pela R24).
- A *Max-slowdown swap* + re-arm fica no código e nos dados como comparação (menor média, caudas piores).

## Reprodução

Comandos completos de suítes, driver e análise de cada campanha nos relatórios datados citados acima (seções
"Reprodução"). Do que é novo neste relatório:

```bash
PY=/mnt/scratch/scheduler/opt-env/bin/python
$PY polyaxon/f14_desaceleracao.py reports/data/F14/d84/desaceleracao.md     # desaceleracao_execucoes.csv (D82, D84, D85)
$PY polyaxon/d84_resumo.py reports/data/F14/d84/resumo_d84.md               # tabela 3
$PY polyaxon/d84_pareado.py reports/data/2026-11-23-desaceleracao-reservas/pareado_d84.md   # tabela 4
$PY polyaxon/desaceleracao_iguais.py reports/data/F06/desaceleracao         # resultado 5
```

Decisões: D59–D87 (`reports/registro/decisoes.md`). Referências: R1, R5, R7, R8, R11–R24
(`reports/registro/referencias.md`).
