# Plano do artigo parcial (modelos de tamanho igual) e da F15 (2026-11-23)

**Estado: proposta do agente; decisões D-1, D-2, D-3, D-6 e D-7 tomadas pelo Gabriel (D92); D-4 e D-5 pendentes.** Este documento é o roteiro para a sessão que vai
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
`/mnt/scratch/scheduler/prism-upstream`, e o artigo (R1, `referencias/pdf/Prism.pdf`). O `prism-base` (`c86d528`) usado
nas medições de outubro é igual ao upstream no caminho de uma GPU com SGLang; as diferenças são só o backend vLLM e o TP.

**Tabela A: limitações da política (o núcleo do artigo).** Conferidas no código upstream em 2026-11-23:

| # | limitação | mecanismo no código upstream | evidência que já temos | papel no artigo |
| --- | --- | --- | --- | --- |
| L1 | **Impasse (T1)** | a ativação checa só os pesos contra a memória livre medida, sem KV (`simple_global.py` `_place_inactive_model`, l. 721/741; necessidade = `model_size`, l. 80/101); com a GPU cheia de pesos, nenhum prefill acha KV, ninguém termina, ninguém fica ocioso, nada é despejado | F5: a política do Prism sem A1 trava em 33 de 48 níveis com disputa (69%), em 100% com 14 e 19 modelos, e atende 39% (`F05_linhas_de_base.md`); pilhas dos workers no impasse em `erros.md` T1 (F1.1) | seção de limitações + exemplo com linha do tempo |
| L2 | **Fome por despejo só de ociosos** | só sai quem está ocioso há mais de 50 s **e** sem requisição na fila ou rodando (l. 286); um modelo com demanda contínua nunca sai | relatório de 2026-10-28: no C1 4 modelos esperam ~350 s; no T1 (trace do próprio Prism) o `model_12` espera ~650 s; F5, com A1 (sem impasse): espera máxima acima de 640 s em 10 das 16 cargas com disputa (até 1099 s no C8) | limitação principal; tabela principal |
| L3 | **Janela fixa de 50 s** | `MODEL_IDLE_THRESHOLD = 50` fixo (l. 181) | 2026-10-28: limiares de 0,5–10 s resolvem a troca de grupos (C2), mas não a fome quando todos têm demanda (C1) | tabela da varredura (E2) |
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
| *Prism* código upstream (`595ec1f`) | — | exemplo das quedas | só E3, opcional |

**Prazo da *Residency-aware VLT* (D92, D-2): decidido por teste.** O prazo S6 é `k_R` × o tempo de troca medido do
modelo (`Ĉ_rot`, `c_rot.json`): com `k_R`=2, o primeiro token do modelo que está fora deve sair em até 2 trocas. O E0
compara `k_R` ∈ {1, 2, 4} numa carga só e escolhe o valor do E1. Evidência anterior (F6.15, 5 rep., sem re-arm): `k_R`=1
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
| Tab. 3 | varredura da janela de ociosidade em C1n10 (e C2): ANTT, pior modelo, espera máxima, atendidas, TTFT < 1 s | E2 |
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

### 2.2 Cargas (relevância, seção 0.9 do plano)

Evidência da F5 com o Prism (média de 3 repetições). "Trava" = níveis com impasse sem A1; "espera máx." = com A1.

| carga | o que estressa | Prism sem A1: trava / atendidas | Prism com A1: espera máx. | papel |
| --- | --- | --- | --- | --- |
| **C1n10** `ovl_mem` 0,2 | todos com demanda o tempo todo (fome sem ociosidade) | 0/3, 100% | 371 s | **principal**; **varredura da janela (E2)** |
| **C2** `ovl_phases` 0,5 | dois grupos que se alternam (a janela curta ajuda) | 0/3, 100% | 73 s | **principal**; **varredura (E2)**, contraste honesto: onde a janela resolve |
| **C6n10** `ovl_zipf` 2 | popularidade que gira | 3/3, 15% | 725 s | **principal** |
| **C7** `ovl_bursty` 0,2 | rajadas por modelo | 3/3, 25% | 661 s | **principal** |
| **T1** `ovl_trace_big` | trace do próprio Prism, 12 modelos | 0/3, 100% | 661 s | **principal** (argumento forte: a carga do próprio Prism) |
| **T2** `ovl_tr_lmsys` | popularidade real (LMSYS) | 0/3, 100% | 649 s | **principal** |
| **T3** `ovl_tr_azfn` | trace do Azure Functions | 3/3, 19% | 668 s | **principal** |
| C8 `ovl_diurnal` 2 | sobrecarga que entra e sai | 3/3, 13% | 1099 s | opcional (a maior espera; janela longa) |
| C1n14 / C1n19 | ρ_mem 1,49 / 2,03 | 3/3, 16% / 0% | 438 / 474 s | **exemplo pontual** do impasse (E3) e intensidade (E5, opcional); sozinhos no nó |
| C4 `ovl_kv`, C5 `ovl_compute` | sem disputa de residência | 0/3, 100% | — | **controles (E4)** |
| C3 `ovl_mix` (8B + 3B) | tamanhos misturados | 3/3, 2% | 345 s | fora (não é tamanho igual) |
| C9 (classes), C10 (tamanhos) | classes de SLO; 3B–32B | — | — | fora (F8; artigo heterogêneo) |

**[HUMANO] D-4:** confirmar as 7 cargas principais e se o C8 entra.

### 2.3 Experimentos

| exp. | o quê | cargas | braços (no mesmo job) | rep. | níveis | jobs |
| --- | --- | --- | --- | --- | --- | --- |
| **S** | smoke: todos os braços por 300 s, só para conferir que agem e validam | C1n10 | *Prism* com correções base, *Throughput swap*, VLT `k_R`=1/2/4, `A0.1` | 1 | 6 | 1 |
| **E0** | prazo da *Residency-aware VLT* (D-2) | C1n10 (300 s de carga; proposta) | VLT + re-arm com `k_R` = 1, 2, 4 | 5 | 15 | 5 |
| **E1** | comparação principal | as cargas aprovadas na D-4 (proposta: C1n10, C2, C6n10, C7, T1, T2, T3) | *Prism* com correções base, *Throughput swap*, *Residency-aware VLT* + re-arm (`k_R` do E0) | 5 | 105 | 35 |
| **E2** | varredura da janela de ociosidade (com correções base) | C1n10 (obrigatória), C2 (contraste) | janela 1, 5, 10, 25, 50 s | 5 (C1n10), 3 (C2) | 40 | 8 |
| **E3** | exemplos das limitações do Prism | C6n10, T3, C1n14 | `A0.1` (só correções de robustez) e *Prism* com correções base | 3 | 18 | 9 |
| **E3u** (opcional) | quedas do código upstream (`595ec1f`, via `PRISM_PYTHON_SRC`) | C1n10 a 0,2 | Prism upstream | 3 | 3 | 3, sozinho no nó |
| **E4** | controles | C4, C5 | os 3 de E1 | 3 | 18 | 6 |
| **E5** (só se sobrar tempo, D92) | intensidade de memória | C1n14, C1n19 | os 3 de E1 | 3 | 18 | 6, sozinhos no nó |

Notas:
- **E2:** a janela de 50 s entra no mesmo job da varredura (pareada), não vem do E1. Não se roda a *Idle eviction 10 s*
  contra tudo (orientação do Gabriel).
- **E3:** as execuções sem A1 que travam são VALIDAS (o impasse é o comportamento da política), mas não entram nas
  tabelas comparativas. Servem à Fig. 1 e à Tab. 1.
- **E3u:** os níveis que caírem serão INVALIDA_SISTEMA de propósito. Servem só para mostrar que o código público não
  completa a carga; nunca entram em comparação. Pode ser trocado pelos dados do relatório de limites de 2026-10-28
  (**[HUMANO] D-5**).

### 2.4 Custo estimado

- **Tempo por nível:** um nível de tamanho igual leva ~15–25 min (subida 2–3 min, carga de 300–600 s, drenagem até
  servir tudo). Um job de 3 braços leva ~1–1,3 h.
- **Por experimento**, com 3 jobs em paralelo:
  - E1: ~12–15 h;
  - E2: ~4 h;
  - E4: ~2 h;
  - E3: ~4 h, com C1n14 sozinho;
  - E5: ~6 h sozinho;
  - E3u: ~2 h sozinho.
- **Total de nó:** ~1,5 dia sem os opcionais, ~2 dias com eles. Com as esperas de fila vistas em novembro (até ~9 h por
  job quando outros usuários ocupam o nó), contar **3–5 dias**.

### 2.5 Ordem de execução

1. Integrar o código, marcar o commit, regenerar suítes (`F15_TAG`), smoke **S** e conferência (os braços agem;
   validação; TPOT normal).
2. **E0** (prazo da VLT): escolher `k_R` pela ANTT, com pior modelo e TTFT p99 ao lado; registrar a escolha.
3. **E1**, as repetições 1 de todas as cargas primeiro, depois as 2–5 (se o nó cair no meio, já há uma visão completa).
4. **E2**, depois **E4**.
5. **E3**, os de C1n14 sozinhos no nó.
6. E5 só se sobrar tempo; E3u conforme a D-5.
7. Análise e relatório da F15 (`reports/fases/F15_*.md`), com o gate antes de escrever o artigo.

### 2.6 Análise (o que reutilizar)

- **Extração por nível e validação:**
  - `polyaxon/f60_analysis.py` / `polyaxon/f14_analysis.py`: tabela padrão, TTFT, trocas;
  - `polyaxon/validate_run.py`.
- **Desaceleração por modelo:** `polyaxon/desaceleracao_iguais.py` (já trata C1n10, C2, C6n10, C7, T1, T2, T3 com a base
  dedicada; confere que as requisições batem com a base).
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
| D-1 | correções base do Prism | **decidido (D92):** robustez + reserva de KV + detector de impasse; sem residência mínima (não age com o despejo por ociosidade) |
| D-2 | prazo da *Residency-aware VLT* | **decidido (D92):** testar `k_R` ∈ {1, 2, 4} numa carga (E0) antes do E1 |
| D-3 | drenagem | **decidido (D92):** 600 s em tudo; nível com requisição fora do limite é marcado e o Gabriel é avisado |
| D-4 | cargas do E1 | **pendente:** explicação de cada carga pedida pelo Gabriel |
| D-5 | rodar o código upstream (E3u) ou reaproveitar o relatório de limites de 2026-10-28 | **pendente:** explicação pedida |
| D-6 | E5 (intensidade de memória) | **decidido (D92):** só se sobrar tempo |
| D-7 | tag do código | **decidido (D92):** sem tag agora; depois do artigo, um repositório novo e limpo só com as mudanças dele, e talvez um *pull request* das políticas e correções para o Prism (a decidir depois) |
