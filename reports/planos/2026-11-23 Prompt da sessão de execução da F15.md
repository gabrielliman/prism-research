Você vai executar a **F15 do projeto Prism research: a campanha de testes do artigo parcial com modelos de tamanho
igual**. Uma sessão anterior planejou tudo com o Gabriel. Você executa, valida, analisa e relata. Escreva para o Gabriel
em português; nomes de política sempre em inglês (*Idle eviction 50 s*, *Throughput swap*, *Residency-aware VLT*).

## Leia antes de qualquer ação

1. `CLAUDE.md` (regras rígidas) e a memória do projeto (`MEMORY.md`), em especial:
   - "Prism default is upstream";
   - "Re-runs: new first, then confirm";
   - "Cut sections leave no trace";
   - "Max 3 concurrent Prism jobs";
   - "Polyaxon downloads: sequential only";
   - "Paired comparisons, cluster drift".
2. **A especificação:** `reports/planos/2026-11-23 Plano do artigo parcial e da F15.md`. Siga as seções 2.1–2.7; a
   seção 1 explica o que o artigo precisa de cada experimento.
3. As decisões D88–D94 em `reports/registro/decisoes.md`, e o §6.4 do `PLANO_AGENTE.md` e a F15 do `TODO.md`.

## Ponto de partida do código

O trabalho planejado está na branch `worktree-f14-no32b` (último commit `8fe3172`). O Gabriel integra branches com
fast-forward pelo terminal dele. **Antes de submeter qualquer job**, confirme com ele que `worktree-f14-no32b` foi
integrada em `scheduling-research`, crie o seu worktree a partir de `scheduling-research` e registre o hash do commit
usado em todos os níveis. Nunca faça push.

## Escopo desta sessão

**Fase 1 completa (o inédito) e um mini-relatório; depois pare e espere o OK do Gabriel para a Fase 2.**

| exp. | o quê |
| --- | --- |
| B0 | base dedicada do C1 com 12 modelos (`ovl_mem`, `PRISM_OVL_N=12`, 0,2 req/s por modelo): cada modelo sozinho com as mesmas requisições. Meça os modelos 11 e 12; confira pelo hash que as requisições dos modelos 1–10 são as da base existente (`latencia_ded.json`, `ovl_mem`), senão meça todos. Junte em `latencia_ded.json` |
| S | smoke de 300 s no C1n12 com todos os braços do E0; confirme que cada braço age (decisões no `decisions.jsonl`) e valida |
| E0 | C1n12, 5 repetições, no mesmo job: *Prism* com correções base, *Throughput swap*, *Residency-aware VLT* + re-arm com `k_R` = 1, 2 e 4. Escolha o `k_R` pela ANTT (com pior modelo e TTFT p99 ao lado), registre a escolha e avise o Gabriel |
| E2 | C1n12, 5 repetições: janela de ociosidade 1, 5, 10, 25 e 50 s, todas com as correções base |
| E1a | T1, T2, T3, 2 repetições: *Prism* com correções base (âncora) e *Residency-aware VLT* + re-arm (`k_R` do E0) |
| E4a | C4, C5, 3 repetições: *Prism* com correções base (âncora) e *Residency-aware VLT* + re-arm |

Na Fase 1, compare com os **resultados antigos marcados** (campanha, data, código) em toda tabela:
- *Throughput swap* e *Idle eviction 50 s* com A1 da F5 (T1, T2, T3, C4, C5);
- a F6.15 (T1, T3);
- a D84 (T1).

A âncora no mesmo job permite conferir a deriva (regra 3).

## Configurações

- **Correções base (D92):** as de robustez, ligadas por padrão (`PRISM_ACTIVATION_ACCOUNTING=1`,
  `PRISM_DETECT_DEAD_WORKERS=1`; R2.x no código) + `PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30`.
- **Braços:**
  - ***Prism* com correções base** = `PRISM_IDLE_THRESHOLD=50` + as correções base, **sem** `PRISM_MIN_RESIDENCY`
    (braço novo; no Prism a residência mínima não age);
  - **varredura** = `PRISM_IDLE_THRESHOLD=k` + as mesmas correções base;
  - ***Throughput swap*** = `PRISM_EVICTION=throughput PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0` + correções
    base + `PRISM_MIN_RESIDENCY=10`;
  - ***Residency-aware VLT* + re-arm** = `PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 PRISM_SWAP_PREEMPT=0
    PRISM_ACTIVATION_HEADROOM_GB=0 PRISM_SWAP_REARM=1 PRISM_OVL_SLO_SPEC=S6:kR=<k>,kD=5` + correções base +
    `PRISM_MIN_RESIDENCY=10`.
- **Tabela de tempo de troca da VLT:** a F6.15 (8B) usou a padrão, `c_rot.json`; os braços `_RA` da D84 usam
  `PRISM_CROT_FILE=reports/registro/c_rot_f14.json`. Confira as duas para o Llama-3.1-8B, escolha, justifique e registre
  antes do smoke.
- **Cargas** (níveis da F5, `polyaxon/f5_suites.sh`):
  - C1n12: `ovl_mem` 0,2, `PRISM_OVL_N=12`;
  - T1: `ovl_trace_big` 1;
  - T2: `ovl_tr_lmsys` 1 (o trace é gerado do dataset local; não vai para o git);
  - T3: `ovl_tr_azfn` 1;
  - C4: `ovl_kv` 0,5;
  - C5: `ovl_compute` 25.
- **Drenagem:** `PRISM_OVL_DRAIN=600` em tudo (D92).
- **Sem preempção** em nada (D68, D86).
- **Suítes:** gere-as num script versionado no padrão de `polyaxon/f14_suites.sh` (braços intercalados no mesmo job,
  ordem rodada entre repetições, tag nova, por exemplo `F15`); driver por `polyaxon/f4_driver_start.sh` com um modo novo.

## Regras de operação

- **Nó:**
  - no máximo 3 jobs Prism no nó, contando os de todas as sessões (`polyaxon ops ls`);
  - orçamento de 36 workers (cargas de 12 modelos = 12 workers);
  - downloads um job por vez, com o uuid do pod conferido.
- **Validação:**
  - todo job passa pelo `polyaxon/validate_run.py`;
  - inválidos e K1 são reexecutados sem perguntar (D50), e o Gabriel é avisado com o erro.
- **Deriva:** TPOT p50 da âncora por carga entre repetições; mudança de ≥ ~10% no nó inteiro torna a comparação
  inconclusiva (regra 3).
- **Limite de 600 s (D92):** depois de cada job, confira se alguma requisição ficou sem resposta no fim da drenagem. Se
  ficou, marque o nível (`fora_do_limite`) e **avise o Gabriel**. O nível não sai das tabelas nem é reexecutado sem a
  decisão dele.
- **Métricas:**
  - desaceleração por modelo (ANTT, pior modelo e qual) com `polyaxon/desaceleracao_iguais.py` adaptado;
  - TTFT p90/p99 com as não atendidas até o fim;
  - fração atendida;
  - tabela padrão de SLO (regra 7);
  - trocas por minuto;
  - IC 95% pareado no mesmo job, com bootstrap estratificado por carga (modelo: `polyaxon/d84_pareado.py`).
- **Atribuição ao Prism:** toda afirmação sobre o Prism padrão é conferida no clone do upstream
  (`/mnt/scratch/scheduler/prism-upstream`, `595ec1f`) ou no artigo (`/mnt/scratch/scheduler/prism-research/Prism.pdf`).
  Problemas das nossas políticas (D69, P18, reservas presas) não são do Prism.
- **Código e testes:** código novo (braços, gerador de suítes, análise) com testes quando for lógica de decisão;
  commits no seu worktree (com as linhas de atribuição); `*.csv` e `*.tsv` com `git add -f`.
- **Registro:** decisões novas no `decisoes.md` (D95 em diante) e itens no `TODO.md`.

## Paradas obrigatórias (pergunte ao Gabriel e espere)

- antes do primeiro job, se a integração da branch não foi confirmada;
- qualquer nível fora do limite de 600 s;
- qualquer mudança de comportamento de política que não esteja no roteiro;
- ao terminar a Fase 1: mini-relatório e o OK para a Fase 2.

**Mini-relatório da Fase 1**, em `reports/data/F15/fase1/resumo.md`, com o resumo na mensagem:
- a escolha do `k_R`;
- C1n12 completo (E0);
- a varredura da janela (Tab. 3 do roteiro);
- VLT contra os resultados antigos nas cargas reais e nos controles, com o rótulo "antigo";
- deriva;
- níveis marcados;
- custo real de nó.

Ofereça o relatório completo da F15 só depois da Fase 2.

## Não faça

Push; preempção; rodar a Fase 2 sem o OK; a *Idle eviction 10 s* contra todas as cargas (só na varredura); cargas fora
do roteiro (C2, C6, C7, C8 foram descartadas); editar relatórios antigos.
