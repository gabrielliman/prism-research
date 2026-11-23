# Plano do artigo parcial (modelos de tamanho igual) e da F15 (2026-11-23)

**Estado: proposta do agente; decisões D-1 a D-7 tomadas pelo Gabriel (D92, D93); falta só a D-4b (C6, seção 3).** Este documento é o roteiro para a sessão que vai
executar a campanha e depois escrever o artigo. Ele não roda nada; as decisões marcadas **[HUMANO]** (seção 7) vêm antes
de qualquer execução.

Base: D88 (gate da F14), D89 (artigo parcial com tamanho igual; F15 a seguir), D90 (visão do artigo; *Throughput swap*
como contribuição), e as orientações do Gabriel de 2026-11-23:
- os erros a relatar são os **do Prism padrão**, não os das nossas modificações;
- o Prism padrão é o repositório público e o artigo, não o nosso fork;
- nas comparações, o Prism entra **com as correções base**, dito explicitamente, para não haver execuções inválidas;
- a janela de ociosidade é variada em poucos (ou um) workloads, não contra tudo.

Regras do `CLAUDE.md` valem para toda a execução: no máximo 3 jobs Prism no nó; downloads um por vez; validador em todo
job; deriva lida pelo TPOT (regra 3); nomes de política em inglês; sem preempção (D68, D86); relatórios em português.

---

## 1. O artigo

### 1.1 Tese

Com vários LLMs disputando a memória de **uma** GPU em sobrecarga, a política de residência do Prism tem dois problemas
inerentes:
- **impasse:** a GPU enche de pesos e para;
- **fome:** um modelo com demanda contínua nunca sai, e quem está fora espera até a carga acabar.

Ajustar a janela de ociosidade não resolve a fome. As métricas de SLO escondem esse problema, porque contam requisições,
não modelos. Propomos restrições estruturais que eliminam o impasse e duas políticas de troca que acabam com a fome sem
perder vazão. Medimos o resultado com a desaceleração por modelo, uma métrica de justiça que vem da literatura de
processadores multiprograma.

### 1.2 Contribuições

1. **Caracterização das limitações do Prism sob sobrecarga numa GPU** (impasse, fome, janela fixa), com o mecanismo
   ligado ao código público e reproduzido nas nossas cargas.
2. **Correções base que tornam o Prism comparável sob sobrecarga** (as falhas de robustez da seção 1.3, tabela B).
3. **Restrições estruturais contra o impasse:** reserva de KV na ativação, detector de impasse, residência mínima (A1).
4. **Duas políticas de troca:**
   - ***Throughput swap*** (contribuição, D90): a vítima é escolhida pelo serviço que presta por GB (tokens/s ÷ GB)
     contra a demanda envelhecida de quem espera, com margem. Nenhum trabalho lido faz isso (R25–R28);
   - ***Residency-aware VLT*** + re-arm: o *Virtual Lag Time* do SuperInfer (R4), adaptado com custo de residência e de
     troca; vítima pelo custo de voltar por GB (R8); reservas de troca terminadas por evento, com re-arm (D84).
5. **Medida de fome:** desaceleração por modelo contra o modelo sozinho:
   - ANTT = média das desacelerações (R24, Eyerman e Eeckhout);
   - pior modelo = a maior desaceleração (R22, Themis);
   - análise de como o SLO esconde a fome.

### 1.3 O que é do Prism padrão (verificar no upstream antes de escrever)

**Referência:** `https://github.com/Multi-LLM/prism-research`, `main` em `595ec1f`, clonado em
`/mnt/scratch/scheduler/prism-upstream`, e o artigo (R1, `/mnt/scratch/scheduler/prism-research/Prism.pdf`). O `prism-base` (`c86d528`) usado
nas medições de outubro é igual ao upstream no caminho de uma GPU com SGLang; as diferenças são só o backend vLLM e o TP.

**Tabela A: limitações da política (o núcleo do artigo).** Conferidas no código upstream em 2026-11-23:

| # | limitação | mecanismo no código upstream | evidência que já temos | papel no artigo |
| --- | --- | --- | --- | --- |
| L1 | **Impasse (T1)** | a ativação checa só os pesos contra a memória livre medida, sem KV (`simple_global.py` `_place_inactive_model`, l. 721/741; necessidade = `model_size`, l. 80/101); com a GPU cheia de pesos, nenhum prefill acha KV, ninguém termina, ninguém fica ocioso, nada é despejado | F5: a política do Prism sem A1 trava em 33 de 48 níveis com disputa (69%), em 100% com 14 e 19 modelos, e atende 39% (`F05_linhas_de_base.md`); pilhas dos workers no impasse em `erros.md` T1 (F1.1) | seção de limitações + exemplo com linha do tempo |
| L2 | **Fome por despejo só de ociosos** | só sai quem está ocioso há mais de 50 s **e** sem requisição na fila ou rodando (l. 286); um modelo com demanda contínua nunca sai | relatório de 2026-10-28: no C1 4 modelos esperam ~350 s; no T1 (trace do próprio Prism) o `model_12` espera ~650 s; F5, com A1 (sem impasse): espera máxima acima de 640 s em 10 das 16 cargas com disputa (até 1099 s no C8) | limitação principal; tabela principal |
| L3 | **Janela fixa de 50 s** | `MODEL_IDLE_THRESHOLD = 50` fixo (l. 181); o artigo do Prism (apêndice, p. 20) diz que janela longa (> 80 s) faz modelos ociosos "hoard GPU memory [...] resulting in resource starvation" e escolhe ~45 s como equilíbrio: os autores tratam a fome como questão de janela | 2026-10-28: limiares de 0,5–10 s resolvem a troca de grupos, mas não a fome quando todos têm demanda (C1) | tabela da varredura (E2): a janela não resolve a fome |
| L4 | **Arbitragem por folga descrita no artigo, ausente no código** | Moore-Hodgson citado no artigo do Prism, não está no código aberto (`F00_inventario.md` §4) | F0.2 | nota na seção de fundamentos (com cuidado no tom) |

**Tabela B: falhas de robustez da base (motivam as "correções base").** Fonte: relatório
`2026-10-28 Limites de carga do Prism base e correções por erro (SGLang).md` (base `c86d528` contra a versão corrigida,
54 níveis). Antes de citar, conferir cada linha no upstream `595ec1f`:

| id | falha | onde a base quebra | correção (o que entra nas "correções base") |
| --- | --- | --- | --- |
| P1 | o controlador conta duas vezes a mesma memória livre (ativações em andamento não descontadas) | `ovl_mem` em todas as taxas (12/12) | R2.1 (`PRISM_ACTIVATION_ACCOUNTING`) |
| P3/S3 | `torch` OOM ao ativar derruba o servidor | `ovl_mem` 9/12 | desfazer a ativação (`ActivationOutOfMemory`) |
| S2 | exceção num worker derruba o servidor inteiro (`kill_parent_process`, `scheduler.py`; conferido no upstream) | todo OOM; 10.318 requisições falharam por conexão | R2.2: só o worker sai |
| K1 | `abort()` do kvcached mata o worker | 6/12 | evitado pela R2.1; detectado pela detecção de mortes |
| P2/P4 | worker morto não detectado (nada no upstream detecta) | até 1.023 requisições presas num nível | detecção de workers mortos |
| S1 | falta de KV no prefill → `pretty_print` → worker cai | campanhas de outubro | R2.2 (`PrefillKVFull`) |
| S4 | término vazio / TTFT sobrescrito de requisição retirada | 1 em 150 níveis | R2.5 |
| P5 | corrida desativar/reativar | aparece com limiares curtos (1 s), não com 50 s | R2.3 (necessária na varredura E2) |

**Não atribuir ao Prism** (problemas das nossas políticas, corrigidos nelas):
- memória liberada indo para o modelo errado (D69);
- vazamento da retenção da troca (P18);
- reservas de troca presas (D84);
- P13 (drenagem), P16 (preempção), P15 (workspace do flashinfer com Qwen 14B/32B, só heterogêneo).

### 1.4 O Prism nas comparações: "Prism com correções base"

As comparações usam o Prism com a política dele intacta (despejo por ociosidade de 50 s) e as correções base. Proposta:

- **Correções base (D92, D-1)** = tabela B (R2.1–R2.5, desfazer ativação, detecção de mortes) + as duas restrições
  contra o impasse:
  - reserva de KV na ativação: `PRISM_KV_RESERVE_REQS=4`, com o piso de 5% do kvcached;
  - detector de impasse: `PRISM_DEADLOCK_S=30`.

  **Sem residência mínima:** o Prism só despeja quem está ocioso há 50 s, então a residência mínima de 10 s nunca age
  nele. As nossas políticas de troca mantêm `PRISM_MIN_RESIDENCY=10`, porque nelas um modelo pode sair ocupado.
  - Sem essas restrições, 69% dos níveis travam. Isso não invalida o nível, mas faz a comparação medir o impasse, não a
    decisão de despejo; o impasse é mostrado à parte, no E3.
  - Com as mesmas correções base nas nossas políticas, a diferença medida é a decisão de quem sai.

### 1.5 Políticas

| nome no artigo | config. | papel | onde roda |
| --- | --- | --- | --- |
| *Prism* (Idle eviction 50 s, com correções base) | `PRISM_IDLE_THRESHOLD=50 PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30` (novo braço, sem residência mínima) | linha de base | E1, E2, E4, E5 |
| *Idle eviction* com janela 1 / 5 / 10 / 25 s (com correções base) | `PRISM_IDLE_THRESHOLD=k` + as mesmas correções base | varredura da janela | só E2 |
| ***Throughput swap*** | `A0.4` | contribuição | E1, E4, E5 |
| ***Residency-aware VLT*** + re-arm | `A9.2_S6k<k>_RA`, com `k` escolhido no E0 | proposta | E0, E1, E4, E5 |
| *Prism* sem A1 (só correções de robustez) | `A0.1` | exemplo do impasse | só E3 |
| *Prism* código upstream (`595ec1f`) | — | exemplo das quedas | E3u (Fase 2, D93) |

**Prazo da *Residency-aware VLT* (D92, D-2): decidido por teste.** O prazo S6 é `k_R` × o tempo de troca medido do
modelo (`Ĉ_rot`, `c_rot.json`): com `k_R`=2, o primeiro token do modelo que está fora deve sair em até 2 trocas. O E0
compara `k_R` ∈ {1, 2, 4} numa carga só (C1n12) e escolhe o valor do E1. Evidência anterior (F6.15, 5 rep., sem re-arm): `k_R`=1
deu a menor ANTT (C1n10 15,2× contra 17,8× com 2; T1 14,9× contra 18,0×), então o 2× da campanha heterogênea não deve
ser assumido.

### 1.6 Métricas

- **Principais:** ANTT e pior modelo (qual, e quanto), sobre o tempo de resposta médio das mesmas requisições com o
  modelo sozinho (`latencia_ded.json`); TTFT p90 e p99 de todas as enviadas (não atendida conta até o fim da execução);
  fração atendida.
- **Secundárias:**
  - tabela padrão de SLO (regra 7: só TTFT a 1/2/5 s; só TPOT a 2× e 5× o P95 dedicado; combinado; TPOT < 100 ms);
  - trocas por minuto;
  - ociosidade da GPU (F5.0d);
  - TPOT p50 (controle de deriva).
- **"O SLO esconde a fome":**
  - por carga, ordenar as políticas por ANTT e por SLO e medir a concordância (ρ de Spearman);
  - mostrar o caso em que a política melhor no SLO tem o pior modelo mais lento. Na F6 a *Idle eviction 10 s* é a melhor
    no SLO e a pior na ANTT (ρ ≈ 0);
  - decompor: o SLO conta requisições, e os modelos com fome têm poucas.

### 1.7 Tabelas e figuras do artigo (fonte de cada uma)

| id | conteúdo | fonte |
| --- | --- | --- |
| Tab. 1 | limitações do Prism: L1–L4 com mecanismo e linha do código upstream | seção 1.3 + E3 |
| Tab. 2 | falhas de robustez e correções base (tabela B, resumida) | relatório de limites de 2026-10-28 (reaproveitado; conferir no upstream) |
| Fig. 1 | linha do tempo de 3 painéis (memória da GPU, memória livre vista pelo controlador, estado de cada modelo) do impasse no Prism sem A1 | E3 |
| Fig. 2 | linha do tempo da fome no Prism com correções base no T1 (um modelo esperando centenas de segundos) contra a *Throughput swap* no mesmo job | E1 |
| Tab. 3 | varredura da janela de ociosidade em C1n12: ANTT, pior modelo, espera máxima, atendidas, TTFT < 1 s | E2 |
| Tab. 4 | **principal:** por carga × política: ANTT, pior modelo, TTFT p90/p99, atendidas, trocas/min | E1 |
| Tab. 5 | diferença pareada contra o Prism com correções base (mesmo job), IC 95% por bootstrap estratificado por carga | E1 |
| Fig. 3 | SLO (TTFT < 1 s) × ANTT por política e carga; concordância das ordens | E1 + E2 |
| Tab. 6 | tabela padrão de SLO (regra 7), apêndice | E1 |
| Tab. 7 | controles sem disputa de residência (C4, C5): as políticas não pioram quando não há sobrecarga | E4 |
| Fig. 4 (opcional) | intensidade de memória (ρ_mem 1,07 / 1,49 / 2,03): ANTT e pior modelo | E5 |

### 1.8 Estrutura do texto

1. **Introdução:** serving de vários LLMs numa GPU, sobrecarga, Prism; o problema (impasse e fome) e por que o SLO não
   mostra; contribuições.
2. **Fundamentos:** Prism (kvcached, ativação/desativação, despejo por ociosidade); o que o artigo descreve e o que o
   código faz.
3. **Limitações do Prism sob sobrecarga** (Tab. 1, Fig. 1, Tab. 3): impasse, fome, a janela não resolve.
4. **Medindo a fome:** desaceleração por modelo, ANTT e pior modelo; como o SLO esconde (Fig. 3).
5. **Desenho:** correções base (Tab. 2) e restrições estruturais; *Throughput swap*; *Residency-aware VLT* + re-arm;
   retenção da memória da troca.
6. **Avaliação:** método (mesmo job, ordem rodada, 5 repetições, deriva), cargas, resultados (Tab. 4, 5, Fig. 2),
   controles (Tab. 7), custo (trocas/min, ociosidade da GPU).
7. **Trabalhos relacionados:** Prism; SwapServeLLM; QLM; Aegaeon; MuxServe; FaaSwap; JointServe; Maestro; patente
   US 12468637; VTC e Themis; GreedyDual-Size; HRRN; métricas de multiprograma (R24).
8. **Limitações e ameaças:**
   - uma GPU; modelos de tamanho igual (8B);
   - SGLang 0.3.4; sem preempção;
   - deriva do nó (D61);
   - a busca de precedentes da *Throughput swap* não é exaustiva (refazer antes da submissão).
9. **Conclusão.** Modelos de tamanhos diferentes ficam como trabalho futuro (artigo posterior, D89).

---

## 2. A campanha (F15 reformulada: execução dos testes do artigo)

### 2.1 Princípios

- **Do zero:**
  - integrar o worktree `f14-no32b` no `scheduling-research` e registrar o hash do commit usado (sem tag por ora, D-7);
  - imagem `gabrielliman/prism:sglang0.3.4-cu121` sem mudança;
  - registrar commit e imagem no relatório.

  Nenhum dado antigo entra nas tabelas do artigo, só como contexto e conferência.
- **Pareamento:** cada job roda uma carga com todos os braços do experimento, intercalados, com a ordem rodada entre
  repetições (`f14_suites.sh` faz isso; para as cargas de tamanho igual, gerar suítes no mesmo padrão).
- **Repetições:** 5 nas comparações principais; 3 nos exemplos e controles.
- **Fim da execução uniforme (D92, D-3):** `PRISM_OVL_DRAIN=600` em **todos** os braços e experimentos, inclusive no E3.
  - Depois de cada job, conferir se alguma requisição ficou sem resposta no limite (`nao_atendidas` > 0, ou a última
    resposta encostada no fim da drenagem).
  - Se ficar: **marcar o nível** (coluna `fora_do_limite` na tabela da campanha e nota no `jobs.tsv`) e **avisar o
    Gabriel**, que decide o que fazer com ele. O nível não sai das tabelas nem é reexecutado sem essa decisão.
  - Nos níveis marcados, a ANTT é limite inferior (a não atendida conta até o fim), o que é declarado.
- **Bases dedicadas:**
  - reutilizar `latencia_ded.json` (D61: não se remede por mudança de dia);
  - conferir que o hash das requisições de cada carga é o do catálogo (`reports/registro/cargas.md`);
  - remedir só se o hash ou o caminho dedicado tiver mudado.
- **Validação e deriva:**
  - todo job passa pelo `polyaxon/validate_run.py`;
  - TPOT p50 da *Prism* com correções base por carga entre repetições;
  - um episódio lento do nó (regra 3) leva a reexecutar só aquele job (D50).
- **Orçamento do nó:** 3 jobs ao mesmo tempo com 10–12 modelos cada (30–36 workers, D47). C1n14 e C1n19 rodam sozinhos
  no nó (D48).

### 2.2 Cargas (D93)

**Critério:** cada carga do artigo tem de representar um caso real, com fonte. As principais têm 12 modelos de 8B numa
GPU onde cabem ~6 com KV, **o dobro do que cabe**, o que é simples de explicar no texto.

| carga | o que é | caso real que representa (fonte) | Prism (F5, 3 rep.) | papel | situação |
| --- | --- | --- | --- | --- | --- |
| **C1n12** `ovl_mem` | 12 × 8B, todos com demanda contínua (0,2 req/s cada, 300 s) | o limite do "conjunto ativo" do Prism (§3.1): todos os modelos ativos ao mesmo tempo; o caso que isola a fome sem ociosidade | **inédita** (a F5 tem 10, 14 e 19 modelos; com 10, 4 modelos esperam ~350 s) | principal; E0; E2 | aprovada; **base dedicada nova** (modelos 11 e 12, e conferir o hash dos 10 primeiros) |
| **T1** `ovl_trace_big` | trace do benchmark do Prism (`real_trace.pkl`), 12 × 8B | a carga do próprio Prism | não trava; o `model_12` espera ~650 s | principal | aprovada |
| **T2** `ovl_tr_lmsys` | popularidade real dos 12 modelos mais usados do LMSYS-Chat-1M | uso real de um serviço com muitos modelos (R14) | 649 s de espera máxima | principal | aprovada; o trace não pode ser redistribuído (gerar do dataset no repositório do artigo) |
| **T3** `ovl_tr_azfn` | invocações reais por minuto de 12 funções HTTP do Azure Functions 2019 | chegadas reais de serverless (Shahrad et al., ATC'20) | sem correções trava 3/3 (19% atendidas); com correções, 668 s | principal; E3 | aprovada |
| **C6** `ovl_zipf` | popularidade Zipf cuja ordem troca a cada 60 s | o conjunto ativo que muda: no artigo do Prism, 54–766 trocas por hora nos quatro traces de produção, "almost once per minute" no mais calmo, e correlação entre dias ≈ 0 (§3.1, apêndice A.1) | com 10 modelos: sem correções trava 3/3 (15%); com correções, 725 s | principal, se aprovada | **pendente (D-4b)**; se entrar, com 12 modelos (base dedicada nova) |
| **C4** `ovl_kv`, **C5** `ovl_compute` | sem disputa de residência (todos cabem) | o caso normal, sem sobrecarga de memória | não trava | controles (E4) | aprovadas |
| C1n14 | o C1 com 14 modelos (ρ_mem 1,49) | exemplo extremo do impasse | sem correções trava 3/3 | E3 (e E5) | exemplo |

**Fora (D93):** C2 `ovl_phases` (artificial demais), C7 `ovl_bursty`, C8 `ovl_diurnal`, e ainda C3 (tamanhos
misturados), C9 (classes, F8) e C10 (tamanhos, artigo heterogêneo).

### 2.3 Experimentos (D93: o inédito primeiro, depois a confirmação)

**Regra (Gabriel, D93):** primeiro roda o que nunca medimos e compara com os resultados que já temos, marcados como
**resultado antigo** (campanha, data, código) em toda tabela e figura. Depois, roda de novo o que já tínhamos, para
confirmar no código atual. Todo job da Fase 1 leva o braço *Prism* com correções base como âncora, para a comparação
com os resultados antigos passar pela conferência de TPOT da regra 3.

**Fase 1: inédito**

| exp. | o quê | carga | braços (no mesmo job) | rep. | níveis | jobs |
| --- | --- | --- | --- | --- | --- | --- |
| **B0** | base dedicada do C1n12 (cada modelo sozinho, mesmas requisições) | C1n12 | modelos 11 e 12 (+ conferência dos 10 primeiros) | 1 | 2–12 | 1 |
| **S** | smoke (300 s), conferir que todos os braços agem e validam | C1n12 | os 5 do E0 | 1 | 5 | 1 |
| **E0** | prazo da VLT, e ao mesmo tempo o E1 do C1n12 | C1n12 | *Prism* base, *Throughput swap*, VLT + re-arm com `k_R` = 1, 2, 4 | 5 | 25 | 5 |
| **E2** | varredura da janela de ociosidade (com correções base) | C1n12 | janela 1, 5, 10, 25, 50 s | 5 | 25 | 5 |
| **E1a** | VLT + re-arm (`k_R` do E0) nas cargas reais, contra os resultados antigos | T1, T2, T3 (+ C6 se D-4b) | *Prism* base (âncora), VLT + re-arm | 2 | 12–16 | 6–8 |
| **E4a** | VLT + re-arm nos controles | C4, C5 | *Prism* base (âncora), VLT + re-arm | 3 | 12 | 6 |

Resultados antigos para comparar na Fase 1 (sempre marcados): *Throughput swap* e *Prism* com A1 da F5 (T1, T2, T3, C4,
C5; 3 rep.); F6.15 (T1, T3; 5 rep.); D84 (T1; 2 rep.). O *Prism* base novo difere do antigo só pela residência mínima,
que não age nele; a âncora confere isso.

**Fase 2: confirmação (o que já tínhamos)**

| exp. | o quê | cargas | braços (no mesmo job) | rep. | níveis | jobs |
| --- | --- | --- | --- | --- | --- | --- |
| **E1** | comparação principal completa (fonte das tabelas do artigo) | T1, T2, T3 (+ C6) | *Prism* base, *Throughput swap*, VLT + re-arm | 5 | 45–60 | 15–20 |
| **E4** | controles completos | C4, C5 | os 3 do E1 | 3 | 18 | 6 |
| **E3** | exemplos das limitações: Prism sem as correções contra o impasse | T3, C1n14 | `A0.1` (só robustez) e *Prism* base | 3 | 12 | 6 (C1n14 sozinho no nó) |
| **E3u** | quedas do código upstream (`595ec1f`, via `PRISM_PYTHON_SRC`) | C1n12 a 0,2 req/s | Prism upstream | 3 | 3 | 3, sozinho no nó |
| **E5** | intensidade de memória, só se sobrar tempo (D92) | C1n14, C1n19 | os 3 do E1 | 3 | 18 | 6, sozinhos no nó |

Notas:
- As tabelas do artigo saem dos jobs completos (C1n12: E0; demais cargas: E1 da Fase 2), sempre pareados no mesmo job.
  As 2 repetições do E1a ficam como leitura antecipada e conferência.
- **E3:** as execuções sem as correções que travam são VALIDAS (é o comportamento da política), mas não entram nas
  comparações; servem à Fig. 1 e à Tab. 1.
- **E3u:** os níveis que caírem serão INVALIDA_SISTEMA de propósito; nunca entram em comparação.
- **Drenagem de 600 s em tudo (D92).** Nível com requisição fora do limite: marcar e avisar o Gabriel.

### 2.4 Custo estimado

- **Tempo por nível:** um nível leva ~15–23 min (subida, 300–600 s de carga, até 600 s de drenagem).
- **Fase 1:** ~26 jobs-hora, ~11 h de nó com 3 jobs em paralelo (incluindo a base dedicada).
- **Fase 2:** ~30 jobs-hora mais as partes sozinhas no nó (E3 com C1n14, E3u), ~15 h.
- **Total:** ~1–1,5 dia de nó, sem o E5. Com as esperas de fila de novembro, contar **3–5 dias**.

### 2.5 Ordem de execução

1. Integrar o código no `scheduling-research` e registrar o hash; gerar as suítes (`F15_TAG`).
2. **Fase 1:**
   - B0 → S → E0. Escolher `k_R` pela ANTT, com pior modelo e TTFT p99 ao lado, e registrar.
   - E2 → E1a → E4a.
   - **Mini-relatório da Fase 1 para o Gabriel:** o inédito contra os resultados antigos marcados.
3. **Fase 2:** E1 → E4 → E3 → E3u; E5 só se sobrar tempo.
4. Análise e relatório da F15 (`reports/fases/F15_*.md`), com o gate antes de escrever o artigo.

### 2.6 Análise (o que reutilizar)

- **Extração por nível e validação:**
  - `polyaxon/f60_analysis.py` / `polyaxon/f14_analysis.py`: tabela padrão, TTFT, trocas;
  - `polyaxon/validate_run.py`.
- **Desaceleração por modelo:** `polyaxon/desaceleracao_iguais.py` (já trata T1, T2, T3 e C6 com a base; o C1n12 usa a base nova do B0; confere que as
  requisições batem com a base).
- **Pareado com IC:** o modelo de `polyaxon/d84_pareado.py` (bootstrap estratificado por carga), contra o *Prism* com
  correções base.
- **Linhas do tempo:** `polyaxon/plot_suite.py` / `ovl_plots.linha_do_tempo`.
- **Concordância SLO × ANTT:** a seção de concordância do `desaceleracao_iguais.py`.

A sessão de execução adapta esses scripts ao rótulo novo (`F15_TAG`); nenhum script desta lista foi alterado nesta
sessão.

### 2.7 Critérios de aceitação da F15

- E1, E2 e E4 completos, com todos os níveis VALIDA e TPOT da linha de base dentro de ~10% entre repetições; níveis
  fora disso reexecutados (D50).
- Tab. 4 e 5 com IC 95% pareado por carga e no conjunto.
- Toda diferença grande explicada pelos registros de decisão (ex.: quem ficou com fome e por quê).
- Cada linha da Tab. 1 e da Tab. 2 conferida no upstream `595ec1f` (arquivo e linha) ou no artigo (seção).
- Limitações declaradas (seção 1.8, item 8). **Gate [HUMANO].**

---

## 3. Decisões do Gabriel

| id | decisão | situação |
| --- | --- | --- |
| D-1 | correções base do Prism | **decidido (D92):** robustez + reserva de KV + detector de impasse; sem residência mínima |
| D-2 | prazo da *Residency-aware VLT* | **decidido (D92):** testar `k_R` ∈ {1, 2, 4} numa carga (E0, C1n12) antes do resto |
| D-3 | drenagem | **decidido (D92):** 600 s em tudo; nível com requisição fora do limite é marcado e o Gabriel é avisado |
| D-4 | cargas | **decidido (D93):** C1n12 (12 modelos, o dobro do que cabe), T1, T2, T3; controles C4, C5; fora C2, C7, C8 |
| D-4b | C6 (popularidade que gira) | **pendente:** o artigo do Prism (§3.1, apêndice A.1) mede o conjunto ativo mudando 54–766 vezes por hora; se entrar, com 12 modelos |
| D-5 | código upstream | **decidido (D93):** rodar de novo (E3u, Fase 2) |
| D-6 | E5 (intensidade de memória) | **decidido (D92):** só se sobrar tempo |
| D-7 | tag do código | **decidido (D92):** sem tag; depois do artigo, um repositório limpo e talvez um *pull request* para o Prism |
