# Referências que apoiam decisões de política e comportamento

Cada entrada: referência, link, o trecho verificado (seção) e por que foi adicionada (qual decisão `D*` ou alternativa
`A*` ela sustenta ou contradiz). Só entra o que foi lido no texto do artigo; resumos de terceiros não bastam. Regra:
toda decisão de política/comportamento busca apoio na literatura de serving multi-modelo / escalonamento por SLO
antes de ser tomada, e cita as entradas daqui em `decisoes.md`.

PDFs: `referencias/pdf/` (R no nome do arquivo; não versionados, `referencias/fetch.sh` baixa de novo; ver
`referencias/README.md`).

| id | referência | usada em |
| --- | --- | --- |
| R1 | Prism (OSDI'26) | D45 (contexto); D46 item 3; D55 (lista inicial de modelos heterogêneos, F14); D56 (SLO de TPOT) |
| R2 | Clockwork (OSDI'20) | D45 itens 1–2; A9.2 (prioridade de carga) |
| R3 | SwapServeLLM (SC Workshops'25) | D45 item 3; A11 |
| R4 | SuperInfer (MLSys'26) | A9 (D4) |
| R5 | MuxServe (ICML'24) | D44 item 2; D46 item 2; F14.0: concentração α 0,9/2,1 das cargas H |
| R6 | Aegaeon (SOSP'25) | D46 item 3; desenho da F6.0 (hipótese do S3, D49) |
| R7 | Serverless in the Wild (ATC'20) | D46 item 3; desenho da F6.16: A2.3 |
| R8 | GreedyDual-Size (USITS'97) | A9.2 (vítima pelo custo de voltar por GB) |
| R9 | QLM (SoCC'24) | desenho da F6.16: A3.1, A10.1 (troca e despejo guiados pela estimativa de espera contra o SLO) |
| R10 | Shepherd (NSDI'23) | desenho da F6.16: A9.4 (preemptar só se o ganho for λ vezes a perda) |
| R11 | DeltaZip (EuroSys'25) | F14.0: controle uniforme e Zipf-1,5 das cargas H |
| R12 | BurstGPT (arXiv v5) | F14.0: ordem "pequenos populares" (H-P) |
| R13 | ServeGen (arXiv v3) | F14.0: popularidade real por tamanho (médio mais pedido); ordem "grandes populares" no par raciocínio |
| R14 | LMSYS-Chat-1M (ICLR'24) | D29 (T2); F14.0: H-real e o viés do modelo padrão |
| R15 | Backfilling com lookahead / LOS (Shmueli e Feitelson) | D65/D66: estratégias 1 (reserva com backfilling) e 3 (conjunto que melhor encaixa) |
| R16 | VTC — Fairness in Serving LLMs (OSDI'24) | D65/D66: estratégia 4 (limite de fome) e alvo de justiça por serviço medido |
| R17 | DRF (NSDI'11) | D65: visão de justiça por recurso (fração de GB·s × fração de requisições) |
| R18 | Elastic KV Cache (arXiv 2608.23658) | D63 (a): reservar na ativação a memória além dos pesos medida por modelo |
| R19 | Kubernetes, Pod Priority and Preemption (documentação) | A14.7 (D74 item 4; descartada na D80); D80 item 3: reter só o que falta na A14.8 (os outros continuam sendo escalonados enquanto as vítimas saem) |
| R20 | Borg (EuroSys'15) | A14.7 (descartada na D80): viabilidade conta os residentes despejáveis; menor perda; vítimas terminam o que executam |
| R21 | HRRN — Highest Response Ratio Next (Brinch Hansen, SOSP 1971; Ruschitzka 1977) | D75 item 5: envelhecimento da Throughput swap pela razão espera / custo próprio (proposta A14.8) |
| R22 | Themis (NSDI'20) | D81 itens 2–3: pior desaceleração (ρ máximo) como critério de justiça; prioridade a quem tem maior ρ estimado no momento |
| R23 | Duru — fair resource sharing in agentic LLM serving (arXiv 2611.23558) | D81 itens 2–3: desaceleração contra execução sozinha em serving de LLM; ordenar a fila pela desaceleração estimada ao vivo |
| R24 | Eyerman e Eeckhout, "Restating the Case for Weighted-IPC Metrics" (IEEE CAL 2013) | D81 item 2: ANTT = média das desacelerações contra a execução isolada = 1/Hmean das acelerações (Luo et al. 2001); usar ANTT com uma métrica de vazão |
| R25 | JointServe (arXiv 2610.19822, out. 2026) | D90: precedente mais próximo da *Throughput swap* na forma (valor por byte numa mochila), com valor = recarga evitada, não serviço prestado |
| R26 | Maestro (arXiv 2606.12950, jun. 2026) | D90: residência de modelos por LRU; envelhecimento só na fila de jobs |
| R27 | FaaSwap (arXiv 2306.03622 v2) | D90: despejo de modelos ciente do custo de recarga (grupos leve/pesado + LRU) |
| R28 | Patente US 12468637 B2 (Huawei, 2025) | D90: pontuação de despejo por tamanho, recência e posição; sem demanda nem serviço |

## R1 — Prism: Unleashing GPU Sharing for Cost-Efficient Multi-LLM Serving

Yu, Xing et al., OSDI 2026. arXiv 2505.04021 (v3): <https://arxiv.org/abs/2505.04021>

- **Verificado (v3, lido até ~75% do texto):** §6.1 reativa um modelo despejado "imediatamente" ao chegar requisição, na
  GPU de menor pressão de KV; despejo por ociosidade e pressão de recursos com limiar empírico. §6.1 (migração): "keeps
  the source instance active and continues serving requests until the target is ready". O artigo **não** descreve
  estados de transição (ativando/desativando) nem reserva de memória para o modelo que entra.
- **Por que foi adicionada:** é o sistema que estudamos. Mostra que o desenho publicado deixa implícito o intervalo entre
  decisão e carga/saída (lacuna que a D45 torna explícita) e que, na migração, o próprio Prism já espera um evento
  ("target is ready") em vez de um tempo fixo — o mesmo princípio que a D45 aplica à reserva de troca.
- **Adendo (D55, 2026-11-10, versão OSDI'26 em `Prism.pdf`):** base da lista inicial de modelos heterogêneos da F14.
  Tabela 3: 58 modelos avaliados, 43 de 1–3B, 8 de 4–8B, 3 de 9–30B, 4 de 31–70B; §7.2: 18 modelos de 1B a 8B numa GPU;
  §7.4: 32B com TP=4 e 70B com TP=4/8 (por isso o 70B fica fora numa H200); Fig. 1 (trace da Novita): Llama-3.2-1B,
  Llama-3.1-8B, Qwen2-7B, Qwen2.5-7B, Mistral-Nemo, DS-R1-Distill-Qwen-14B/32B, QwQ-32B, Llama-3.3-70B; §3.1: modelos
  grandes de uso geral com tráfego contínuo, destilados menores em rajadas esparsas (padrão da carga H2); Fig. 10 /
  §7.5: ativação de 0,7 s (1–8B), 1,3 s (14B), 1,5 s (70B) em H100.
- **Adendo (D56, 2026-11-10, `Prism.pdf` e arXiv v3):** SLO de TPOT. §7.1: "we first ran its workload on dedicated
  GPUs to measure its P95 TTFT and TPOT latencies [...] TPOT SLOs from 5.2ms to 50.9ms. We then scaled these base values
  by a factor"; §2: TPOT = latência média entre tokens; escalas de TTFT e TPOT separadas (§7.4: "SLO scale is 5 and TPOT
  SLO scale is 2.0"; Fig. 9b: "TPOT SLO Scale" 2,0–4,0); atendimentos de TTFT e de TPOT reportados separados, sem
  combinado. Sustenta a família S1D e o padrão das tabelas da D56.
- **Adendo (D71, 2026-11-12, `Prism.pdf` §7.1–7.4):** os 58 modelos da Tabela 3 só são servidos juntos no §7.4, em 32
  H100 (4 nós × 8; 32B com TP=4, 70B com TP=4/8), com os traces Hyperbolic e Arena-Chat escalados por um fator N; os
  §7.2–7.3 usam subconjuntos ("select subsets tailored to specific goals"; p.ex. 8 modelos em 2 GPUs). Nenhum
  experimento põe as quatro classes de tamanho numa só GPU. Base da mistura `mix15p` (frações da Tabela 3 escaladas
  para 15 instâncias); o texto do artigo deve dizer "segue a distribuição de tamanhos dos modelos avaliados pelo Prism",
  não "a configuração do Prism".
- **Adendo (D93, 2026-11-23, `Prism.pdf` na raiz do repositório principal, lido com `pypdf`):**
  - §3.1 (p. 5): "only a small subset is active at any moment, and this subset changes rapidly over time [...] Across
    the four traces, 23%–50% of models are active concurrently on average, and the active set changes 54–766 times per
    hour".
  - Apêndice A.1 (p. 19): Novita "still averages 54 switches per hour, meaning the active set changes almost once per
    minute"; a correlação da taxa de cada modelo entre dias consecutivos fica perto de zero.
  - Apêndice (p. 20): janela de ociosidade longa (> 80 s) faz modelos ociosos "hoard GPU memory [...] resulting in
    resource starvation"; ~45 s dá o melhor equilíbrio.

  **Por que:** sustenta que a popularidade dos modelos muda com o tempo na prática (o que T1 e T3 reproduzem, D94), e mostra que os autores tratam
  a fome como uma questão de janela, o que a varredura da janela (E2) contesta.

## R2 — Serving DNNs like Clockwork: Performance Predictability from the Bottom Up

Gujarati et al., OSDI 2020, pp. 443–462. <https://arxiv.org/abs/2006.02464>

- **Verificado:** §4.4: os workers expõem ações `LOAD`/`UNLOAD` ao controlador e "these actions also update the state
  that the controller tracks for the worker"; cada ação leva uma janela `earliest`/`latest` e é cancelada se não começar
  nela; os workers devolvem o resultado de cada ação (sucesso e tempo medido). §4.5: o controlador "tracks the
  outstanding actions and memory state at every worker" e só envia `INFER` quando o modelo está na GPU ou um `LOAD`
  vai terminar.
- **Por que foi adicionada:** sustenta a D45 itens 1–2 — o controlador central mantém o estado explícito de cada
  carga/descarga em andamento, atualizado pelo resultado reportado pelo worker (nossos eventos `model_activated` /
  `model_deactivated`), e prazos servem só como limite de segurança de uma ação (nosso `LIFECYCLE_TIMEOUT_S`), não como
  forma de inferir que ela terminou.

### R2 — adendo (2026-11-09, A9.2)

- **Verificado (PDF, §5.3, "Action scheduler"/LOAD):** a prioridade de carga de um modelo estima o trabalho não
  atendido, `p_m = d_m − Σ_g a_{m,g}·capacity_g/l_g` (`d_m` = tempo estimado das requisições pendentes); "a model that
  is not loaded on any GPUs has priority equal to its outstanding work; a model loaded on a GPU that sits mostly idle
  has negative priority"; a prioridade é atualizada, entre outros momentos, "when a request crosses the point where it
  can benefit from LOAD before its deadline"; "Clockwork uses a least-recently-used (LRU) eviction policy when
  selecting models to UNLOAD".
- **Por que foi adicionada:** sustenta o ganho `G_m` da A9.2 — ativos e inativos medidos pela mesma demanda, e só a
  demanda que ainda se beneficia depois da carga conta. A despejo do Clockwork é LRU, o mesmo defeito da A9.1 (vítima
  pelo tempo ativo); lá as cargas levam milissegundos, aqui 6–16 s, por isso a A9.2 pesa o custo da vítima (R8).

## R3 — Engine-Agnostic Model Hot-Swapping for Cost-Effective LLM Inference (SwapServeLLM)

Stoyanov, Spišaková et al., SC Workshops '25, pp. 114–125. DOI 10.1145/3731599.3767354.
<https://ora.ox.ac.uk/objects/uuid:f15d8679-07b3-467d-b27d-01e112c7b4b1>

- **Verificado:** §3.3–3.4: ao chegar requisição para um modelo parado, o scheduler pede ao task manager uma **reserva
  de memória**; o task manager mantém as reservas numa fila de prioridade e a reserva só é **concedida quando a memória
  fica de fato livre** depois dos swap-outs. §3.5: se a memória não basta, a política de preempção (fila mais curta,
  depois LRU) escolhe vítimas; após cada swap-out verifica a memória e concede a reserva quando ela basta, ou despeja a
  próxima vítima. Cada vítima é bloqueada para escrita durante o swap-out: nenhuma requisição nova vai para ela.
- **Por que foi adicionada:** sustenta a D45 item 3 — a reserva do modelo que entra dura até o evento (memória liberada
  / modelo ativado), não um tempo fixo. Também é relevante para a A11: o SwapServeLLM não reativa nem cancela uma vítima
  em saída (bloqueia novas requisições para ela durante o swap-out); é uma terceira alternativa a comparar com o
  comportamento atual (reativar noutro worker) e com o cancelamento.

## R4 — SuperInfer: SLO-Aware Rotary Scheduling and Memory Management for LLM Inference on Superchips

Yu et al., MLSys 2026 (`SuperInfer.pdf`).

- **Por que foi adicionada:** origem do Virtual Lag Time usado na A9 (incluída pelo Gabriel, D4); também inspira o limite
  de rotações em voo. Já citada no `PLANO_AGENTE.md` (A9); não reverificada nesta entrada.

## R5 — MuxServe: Flexible Spatial-Temporal Multiplexing for Multiple LLM Serving

Duan, Lu et al., ICML 2024 (PMLR 235). arXiv 2404.02015: <https://arxiv.org/abs/2404.02015>

- **Verificado (PDF do arXiv, 13 páginas, §3.1–3.3 lidas):** §3.2 e Algoritmo 2: para cada LLM, o MuxServe varia o
  número de SMs e escolhe a configuração que "meets the workload requirements while utilizing the fewest number of
  SMs" (`estimate_throughput(m, num_sm, p)` com `tpt ≥ W_m`, `W_m` = taxa de requisições do modelo). Os modelos com
  maior "computation requirement, which considers both the model scale and popularity" são colocados primeiro. §3.3:
  a medida de recurso de cada LLM é "normalized by request rates".
- **Por que foi adicionada:** sustenta a D44 item 2 (proposta do agente). A demanda de computação de um modelo é a
  fração da GPU de que a vazão **com lote** precisa para dar conta da taxa dele, não taxa × latência de cada
  requisição. Na nossa medida, isso é `λ_m` × segundos de GPU ocupada por requisição na GPU dedicada
  (`pool_gpu_s_por_req`), que já leva o lote em conta, e não `λ_m` × latência média (`pool_servico_medio_s`), que conta
  cada requisição de um lote como uma GPU inteira. Ressalva: o MuxServe mede pela vazão estimada por perfil de SMs; nós
  medimos pela utilização do `nvidia-smi`, que é mais grosseira (conta a GPU como ocupada se qualquer kernel roda).

### R1 — adendo (2026-11-07, métricas de ociosidade, D46 item 3)

- **Verificado (v3, §1 e §3.1–3.2):** no trace da Novita AI os modelos ficam "idle for over 70% of the time" e o
  compartilhamento espacial deixa "50% of GPU memory occupied but unused"; §3.2: muitos modelos com CV da taxa acima de
  1 e "40–100 idle intervals per hour".
- **Uso:** `ocio_por_modelo` (`polyaxon/gpu_idle.py`) é a fração do tempo sem requisição por modelo, a estatística do
  §3.1; `ocio_residente_total` / `ocio_residente_demanda` medem a memória "occupied but unused" por modelos parados.

## R6 — Aegaeon: Effective GPU Pooling for Concurrent LLM Serving on the Market

Xiang et al. (Alibaba Group e Universidade de Pequim), SOSP 2025. PDF: <https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf>

- **Verificado (PDF, §1, §3.1, Apêndice A.1, §8):** §3.1 define o "active model count" `m`, "the number of models that
  have at least one request being served at a given time", e mostra (Teorema 3.1, prova no A.1) que, com chegadas de
  Poisson de taxa `λ` por modelo e tempo médio de serviço `T`, `E[m] = M·(1 − e^(−λT))`. Com `λ` = 0,037 e `T` = 16,79 s,
  46,55 de 100 modelos estão ativos em média, e um sistema que troca modelos por requisição precisa de ~`E[m]` GPUs
  reservadas; reservar menos causa bloqueio na cabeça da fila ("head-of-line blocking"). §8 reporta a utilização da
  GPU antes e depois da implantação (13,3–33,9% → 48,1%).
- **Por que foi adicionada:** dá a métrica `modelos_ativos_medio` (observado) contra `modelos_ativos_esperado`
  (`Σ_m (1 − e^(−λ_m T_m))`, a fórmula com taxa por modelo) e `modelos_residentes_medio`: quando cabem menos modelos do
  que os ativos, alguém espera troca. Mede o tamanho da sobrecarga de memória por política, ao lado do `ρ_mem`.

### R6 — adendo (2026-11-09, preempção com prazo curto; desenho da F6.0, hipótese do S3 da D49)

- **Verificado (PDF, §2 "Head-of-line blocking" e "Our approach", §4, §5):** trocar de modelo só na granularidade da
  requisição faz as requisições de outros modelos esperarem o fim das que estão rodando ("severe head-of-line (HOL)
  blocking ... prohibitively long TTFT and SLO violations for the waiting models"); a solução do Aegaeon "mitigates HOL
  blocking by preemptively scaling down active models and scaling up pending models". Mas isso só compensa com a troca
  barata: o §5 reduz o custo da troca em 97% (reuso de componentes, KV movido para a CPU em paralelo, sem recomputar),
  e o §4 agrupa prefills do mesmo modelo para evitar "excessive preemptive auto-scaling" sob carga alta.
- **Por que foi adicionada:** apoia a hipótese do Gabriel (D49) de que um prazo de TTFT menor que uma troca sem
  preempção (S3 `k_A` = 5) só é alcançável preemptando, e ao mesmo tempo mostra a condição que nós não temos: aqui a
  preempção recomputa o que estava rodando e a troca leva 13–17 s (F5.0a). Por isso a F6.0 mede a diferença com e sem
  preempção em cada nível de SLO, em vez de assumir o sinal; a F5 já mostrou a troca por throughput com preempção
  (A0.4p) pior que sem (A0.4) em todos os níveis.

## R7 — Serverless in the Wild: Characterizing and Optimizing the Serverless Workload at a Large Cloud Provider

Shahrad et al., USENIX ATC 2020. arXiv 2003.03423: <https://arxiv.org/abs/2003.03423>

- **Verificado (PDF, §5.1 e Figura 15):** o simulador soma o "wasted memory time for the application, i.e. the time
  when the application's image was kept in memory without actually executing any functions"; as políticas de
  keep-alive são comparadas numa curva de Pareto entre partidas a frio ("cold starts") e tempo de memória desperdiçada
  (Fig. 15).
- **Por que foi adicionada:** `ocio_residente_total` é esse tempo de memória desperdiçada (GB·s de modelos carregados
  sem requisição, sobre os GB·s da GPU), e a forma de comparar políticas sugerida é a mesma: SLO ou trocas por minuto
  contra memória desperdiçada, por política (o limiar de ociosidade da A0.1/A0.2 é um keep-alive fixo). Diferença: no
  FaaS a memória ociosa custa dinheiro; aqui ela custa SLO de quem espera, por isso `ocio_residente_demanda` (só
  quando há fila) continua como a métrica principal.

### R7 — adendo (2026-11-10, A2.3)

- **Verificado (PDF, §4.2 "Hybrid Histogram Policy"):** por aplicação, um histograma dos tempos ociosos (ITs) entre
  invocações; "We use the head to select the pre-warming window for the application, and the tail to select the
  keep-alive window", com cabeça e cauda "by default [at] the 5th- and 99th-percentiles of the IT distribution" e "a 10%
  'margin'"; quando o histograma não é representativo (poucos ITs ou comportamento mudando), volta a um keep-alive
  padrão; previsão por série temporal (ARIMA) quando a maioria dos ITs cai fora do histograma.
- **Por que foi adicionada:** sustenta a A2.3 (residência preditiva): decidir quanto manter um modelo carregado pelo
  padrão de chegadas do próprio modelo, e não por um limiar fixo (os 10 s da A0.2). Diferença: lá a carga é barata e a
  memória sobra; aqui a decisão só importa sob disputa de memória, por isso a A2.3 entra no custo de despejo, não como
  pré-aquecimento.

## R8 — Cost-Aware WWW Proxy Caching Algorithms (GreedyDual-Size)

Cao e Irani, USENIX USITS 1997, pp. 193–206.
<https://www.usenix.org/publications/library/proceedings/usits97/full_papers/cao/cao_html/node8.html>

- **Verificado (seção 4, "GreedyDual-Size Algorithm", e a Figura 5):** o GreedyDual original dá a cada página `H` =
  "the cost of bringing the page into the cache", despeja a de menor `H` e restaura `H` num acesso; o GreedyDual-Size
  usa `H = L + c(p)/s(p)` (custo por tamanho) e despeja a de menor `H`, com `L` subindo para o `H` despejado.
- **Por que foi adicionada:** sustenta a escolha de vítima da A9.2: despejar primeiro o modelo cujo retorno custa
  menos por GB liberado (`K_v / GB`); um modelo sem nada para fazer custa 0 e sai primeiro. Diferença declarada: não
  usamos o envelhecimento `L`, porque `K_v` já cresce com o atraso das requisições do modelo.

## R9 — Queue Management for SLO-Oriented Large Language Model Serving (QLM)

Patke et al., ACM SoCC 2024. <https://arxiv.org/abs/2407.00047> (versão HTML v2 lida).

- **Verificado (§2.4, §3.1, §5, §6, §7):** um estimador de espera (RWT) estima "the waiting time ... by dividing the total
  number of output tokens for the pending requests" e um limite superior do tempo de conclusão; "Request eviction is
  invoked when the RWT estimator detects an SLO violation" e as requisições em execução voltam à fila global (o KV vai
  para a CPU); grupos de requisições do mesmo modelo e SLO numa fila virtual por instância, reordenados por um programa
  linear para maximizar o SLO, com penalidade "the difference between the waiting time and the SLO value"; o modelo da
  cabeça da fila fica na GPU e o custo de troca entra como "swap times associated with transferring model weights into
  GPU memory". Não há regra explícita de quando trocar além da ordem da fila.
- **Por que foi adicionada:** apoia A3.1 e A10.1: decidir troca e despejo pela espera estimada contra o prazo de cada
  requisição, contando o custo real da troca. Diferença: o QLM ordena grupos por um LP; nós usamos regras gulosas por
  ciclo (5 s) com o custo medido da troca.
- **Adendo (D90, 2026-11-23, HTML v2; §2.4 no texto, §5–7 por resumo da ferramenta):** a troca de modelo é iniciada
  "for models at the head of the virtual queue" (§5); o LP da §7 cobra o tempo de troca S por mudança de modelo e
  minimiza a penalidade por violação de SLO. **Não há regra de escolha da vítima** (o modelo carregado é substituído pelo
  da cabeça da fila), nem métrica por GB, nem envelhecimento. Insight #3 (§2.4, no texto): o EDF "assumes that the model
  swapping cost is negligible" e trocas frequentes causam "thrashing".

## R10 — SHEPHERD: Serving DNNs in the Wild

Zhang, Tang, Khandelwal e Stoica, USENIX NSDI 2023, pp. 787–808. <https://www.usenix.org/conference/nsdi23/presentation/zhang-hong>

- **Verificado (PDF, §3.1, §5, Theorem 5.1, Theorem 5.2):** "preempting a scheduled batch requires carefully weighing the
  utility brought by the scheduled batch of requests against the utility of the new batch"; regra do FLEX: "If the
  generated batch is λ times larger than currently running batch, the current batch is preempted"; as requisições
  preemptadas que ainda cumprem o SLO voltam à fila; "the preempted work does not contribute to system goodput"; o λ
  ótimo para a razão competitiva é "λ ≈ 3.03"; Theorem 5.1: nenhum algoritmo determinístico sem preempção tem razão
  competitiva constante.
- **Por que foi adicionada:** sustenta a regra de preemptar por troca da A9.4: preemptar só quando o que se salva com a
  preempção é λ vezes o que se perde (as requisições em execução da vítima, que recomeçam do prompt), com λ = 3 como
  padrão.

### R5 — adendo (2026-11-11, F14.0: concentração das cargas H)

- **Verificado (PDF do arXiv v2, §4.1–4.3, Tabela 1, Fig. 6; código `benchmark/end_to_end/plot_alpha_rate_dist.py`):**
  §4.2: "we first generate request rates for each LLM using power-law distribution with an exponent α, then sample the
  arrival time of each request with poisson processes [...] Typically, α = 0.9 or 2.1 represent 20% LLMs receives 50% or
  90% of the total request rates." O plano citava o §5; o trecho está no §4.2. Tabela 1: 19 LLMs (12 de 4–8B, 4 de
  8–21B, 2 de 21–41B, 1 de 41–70B). §4.3 (trace ChatLMSYS, 16 LLMs): "20% popular LLMs get 50% request traffic". No
  código, `gen_power_law_dis`: `rates = [(x + 1)**(-alpha) for x in range(num_models)]`, normalizado, determinístico;
  as taxas vão para índices, **sem relação com o tamanho** (linha comentada: "19 # 12 x 7B; 4 x 13B; 2 x 30B; 1 x 65B").
- **Conferência (`polyaxon/f14_popularity.py`):** com taxa ∝ rank^−α, os 20% mais pedidos levam 54%/91% com N = 19
  (α 0,9/2,1), 64%/98% com N = 100 (o código da Fig. 6) e 51%/88% com os 15 modelos da `mix15`. "50%/90%" é
  aproximado ("typically").
- **Por que foi adicionada:** sustenta a fórmula e os dois níveis de concentração das cargas H-G-α e H-P-α. Como o
  MuxServe não liga a popularidade ao tamanho, a ordem (quem é popular) entra como fator separado, apoiado em R1, R12,
  R13 e R14.

## R11 — DeltaZip: Efficient Serving of Multiple Full-Model-Tuned LLMs

Yao, Hu, Klimovic et al., EuroSys 2025. arXiv 2312.05215 (v3): <https://arxiv.org/abs/2312.05215>

- **Verificado (PDF do arXiv v3, §1, §6.1, §6.3, §6.5):** §6.1: "We consider three types of model popularity
  distribution: 1) Uniform: all models are equally popular. 2) Skewed: model popularity follows a Zipf-𝛼 distribution.
  In other words, the popularity of the 𝑖-th model is proportional to 1/𝑖^𝛼. We set 𝛼 = 1.5 for the skewed
  distribution. 3) Azure trace [...]"; 32 variantes **de um mesmo modelo base** (todas do mesmo tamanho); chegadas de
  Poisson para o sistema todo. §6.5 usa Zipf de 3,0 a 5,0 numa microavaliação. §1 (OpenRouter): o modelo base
  (Llama-3.1-70B) com ~1 bilhão de tokens/dia contra ~100 milhões e < 10 milhões das variantes ajustadas, todas 70B.
  §6.3: o ganho é maior "when the arrival rate is relatively light and more skewed".
- **Por que foi adicionada:** sustenta o controle uniforme (H-unif) e o α = 1,5 opcional, com a mesma fórmula do R5.
  **Não** dá evidência sobre popularidade × tamanho: todos os modelos do DeltaZip têm o mesmo tamanho.

## R12 — BurstGPT: A Real-World Workload Dataset to Optimize LLM Serving Systems

Wang, Chen et al., arXiv 2401.17644 (v5, 2025-05-26): <https://arxiv.org/abs/2401.17644>

- **Verificado (PDF do arXiv v5, §1, §3.1):** "10.31 million traces from regional Azure OpenAI GPT services over 213
  days"; "8.69 million traces of ChatGPT and 0.95 million GPT-4 traces using API services, and 0.30 million ChatGPT traces
  and 0.16 million traces of GPT-4 using conversational services"; §3.1: "GPT-4's overall usage is lower compared to
  ChatGPT". No total, ChatGPT 8,99 M (89%) × GPT-4 1,11 M (11%). **Correção do plano:** os números "4,81 M × 0,24 M (v3)"
  da seção 5.3 vieram de uma busca e não batem com a v5 lida; vale a v5.
- **Ressalva:** o artigo não publica o tamanho dos modelos. "ChatGPT menor que GPT-4" é inferência pelo preço e pela
  geração, não um número de parâmetros.
- **Por que foi adicionada:** sustenta a ordem "pequenos populares" (H-P): num serviço real com dois modelos, o mais
  barato recebeu ~8× as requisições do maior.

## R13 — ServeGen: Workload Characterization and Generation of Large Language Model Serving in Production

Xiang, Li et al. (Peking University e Alibaba Group), arXiv 2505.09999 (v3, 2026-05-11): <https://arxiv.org/abs/2505.09999>

- **Verificado (PDF do arXiv v3, §1, Tabela 1, §3.1, §5.2):** dados de produção (Alibaba). Tabela 1, um mês:
  "M-large General model (310B) Largest [...] 240M requests", "M-mid General model (72B) Balanced [...] 2.1B requests",
  "M-small General model (14B) Cheapest [...] 767M requests", ou seja, 72B 68%, 14B 25%, 310B 8% entre os três de uso
  geral. Raciocínio (uma semana): deepseek-r1-671B 14,0 M × deepseek-r1-distill-qwen-32B 4,8 M (74% × 26%). §3.1:
  M-large "continuously bursty for two days [...] before turning stable"; o M-small pode ser modelado por chegadas
  exponenciais. §5.2: as chegadas dos dois modelos de raciocínio são "roughly modeled by Poisson processes".
- **Por que foi adicionada:** é a única fonte lida com contagens reais por modelo de tamanho conhecido num serviço de
  produção. Mostra que a popularidade **não é monótona no tamanho**: entre os de uso geral ganha o médio ("balanced"); no
  par de raciocínio ganha o maior (o completo contra o destilado), como no §3.1 do Prism (R1). Apoia manter a ordem real
  (H-real) ao lado das duas ordens monótonas. Ressalva: os tamanhos (14–671B) estão acima dos nossos; a ordem relativa é
  o que se aproveita.

## R14 — LMSYS-Chat-1M: A Large-Scale Real-World LLM Conversation Dataset

Zheng, Chiang, Sheng et al., ICLR 2024. arXiv 2309.11998: <https://arxiv.org/abs/2309.11998>

- **Verificado (PDF do arXiv, §2, §3.1, Fig. 1):** "collected on our website from April to August 2023"; três
  interfaces: "chat with a single model, chat with two randomly selected anonymous models side-by-side, or chat with two
  self-selected models side-by-side"; "25 models"; §3.1: "Vicuna receives the most conversations because it is the
  default model on our website." O conjunto não diz de qual interface veio cada conversa.
- **Contagem nos dados (`polyaxon/f14_popularity.py`, `reports/data/F14/f140/popularidade.md`):** 1.000.000 conversas,
  vicuna-13b 49,1%. Proprietários (claude-*, gpt-*, palm-2), sem tamanho publicado: 5,1%, fora da regra. Entre os
  abertos, pelas classes da Tabela 3 do Prism: 1–3B 2,8%, 4–8B 8,7%, 9–30B 83,8%, 31–70B 4,7%.
- **Por que foi adicionada:** é a fonte da H-real (e do T2, D29). Ressalva que a H-real tem que declarar: parte da
  popularidade vem da plataforma (o modelo padrão e o sorteio da arena), não da escolha dos usuários, e os modelos
  entraram em datas diferentes (o Llama-2 só em julho). Ainda assim, o padrão "médio mais pedido" coincide com o do R13.

## R15 — Backfilling with Lookahead to Optimize the Packing of Parallel Jobs (LOS)

Shmueli e Feitelson. Relatório técnico da Hebrew University (`LOS04TR.pdf`, <https://www.cs.huji.ac.il/~feit/papers/LOS04TR.pdf>);
versão preliminar no JSSPP 2003 (nota de rodapé da p. 1).

- **Verificado (PDF, resumo, §1, §2, §3–3.1):** resumo: "The common solution is to use backfilling, which combines a
  reservation for the first job in the interest of progress with packing of later jobs to fill in holes"; §2: "The
  problem with all the above algorithms is that jobs may suffer from starvation"; sobre o EASY (Lifka): "any job can be
  backfilled provided it does not delay the first job in the queue. This means that starvation cannot occur"; o
  conservador "makes reservations for all queued jobs rather than only for the first one"; o backfilling seletivo
  (Srinivasan et al.) dá reserva "selectively only to jobs whose expected slowdown exceeds some threshold"; Mu'alem e
  Feitelson acharam o EASY melhor que o conservador "for most cases". §1/§3: o LOS faz reserva para o primeiro job que não
  cabe "so as to prevent the risk of starvation" e escolhe por programação dinâmica o conjunto de jobs que maximiza a
  utilização "and will not violate the reservation for the first waiting job"; o empacotamento é NP-completo em geral,
  tratável aqui pelo repertório limitado de tamanhos (§3.4).
- **Não lidos no texto:** o artigo original do EASY (Lifka, JSSPP 1995, pago) e Mu'alem e Feitelson (TPDS 2001; o PDF do
  autor usa fontes Type 3 sem mapeamento de texto). As regras do EASY e o resultado de Mu'alem e Feitelson entram aqui só
  como descritos no §2 deste artigo.
- **Por que foi adicionada:** é o problema da F14 em outro domínio: jobs largos (aqui, modelos grandes) passam fome porque
  os pequenos ocupam cada pedaço livre. Sustenta a estratégia 1 (reservar a memória liberada para o modelo à frente que
  não cabe; os outros só usam o que sobra além da reserva) e a 3 (escolher o conjunto de modelos — ou de vítimas — por
  programação dinâmica, com ≤ 15 modelos, em vez de um a um). Diferença declarada: no backfilling, os jobs terminam e o
  tempo de término estimado define se um backfill atrasa a reserva; aqui um modelo ativo não termina sozinho, então a
  reserva tem que ser de memória (estilo conservador), não de horário.

## R16 — Fairness in Serving Large Language Models (VTC)

Sheng, Cao, Li, Zhu, Li, Zhuo, Gonzalez e Stoica, OSDI 2024. arXiv 2401.00588 (v2): <https://arxiv.org/abs/2401.00588>

- **Verificado (PDF do arXiv v2, §3.1, §3.2, §4.1, Teorema 4.4, §4.3):** o serviço de um cliente é uma soma ponderada de
  tokens, `W = wp·np + wq·nq` (§3.1), generalizável a `h(np, nq)`; justiça max-min com três propriedades: clientes
  "continuously backlogged [...] should receive the same service", quem está com fila não recebe menos que quem não está,
  e conservação de trabalho (§3.2). O VTC mantém um contador por cliente, serve o de menor contador e faz um "counter
  lift" quando um cliente volta à fila, para que "credits [...] cannot be carried over or accumulated" (§4.1). Teorema
  4.4: a diferença de serviço entre dois clientes com fila é limitada por `2·max(wp·Linput, wq·M)`, independente da
  duração. §4.3: pesos por cliente (`ci ← ci + Δh / wi`).
- **Por que foi adicionada:** dá a forma do limite de fome (estratégia 4) como garantia de serviço e não de espera:
  modelos no lugar de clientes, um contador de serviço por modelo e prioridade ao de menor contador, com "lift" ao voltar
  à fila. O custo `h` pode pesar o tamanho do modelo (um token de um 32B custa mais GPU que um de 1B), o que liga o alvo
  de justiça à pergunta da D65 (latência igual × parcela justa). Diferença declarada: o VTC escolhe requisições dentro de
  um modelo já carregado; aqui a decisão é qual modelo ocupa a memória, com custo de troca.

## R17 — Dominant Resource Fairness: Fair Allocation of Multiple Resource Types (DRF)

Ghodsi, Zaharia, Hindman, Konwinski, Shenker e Stoica, NSDI 2011. Relatório técnico UCB/EECS-2011-18:
<https://www2.eecs.berkeley.edu/Pubs/TechRpts/2011/EECS-2011-18.pdf>

- **Verificado (PDF do relatório técnico, §1):** "the allocation of a user should be determined by the user's dominant
  share, which is the maximum share that the user has been allocated of any resource. In a nutshell, DRF seeks to
  maximize the minimum dominant share across all users"; com um recurso só, "DRF reduces to max-min fairness"; propriedades:
  incentivo a compartilhar, à prova de estratégia, Pareto-eficiente e sem inveja.
- **Por que foi adicionada:** sustenta a métrica de diagnóstico da D65 (fração de memória × tempo de cada modelo contra a
  fração das requisições): um 32B ocupa ~4× a memória de um 8B, e a pergunta "o grande recebeu a sua parte?" pode ser
  feita sobre GB·s (o recurso dominante aqui é a memória). Usada como métrica, não como política.

## R18 — Elastic KV Cache for LLM Serving: A Working Reclamation Mechanism, and Why Chunked Prefill Already Closes the Gap

Sivashanmugam (Amazon Web Services), arXiv 2608.23658 (v1, 2026-08-24): <https://arxiv.org/abs/2608.23658>

- **Verificado (PDF do arXiv v1, resumo e §1):** motores como o vLLM dividem a GPU no início em "model weights, a CUDA-graph
  pool, a small activation working set, and everything left over becomes the KV cache"; antes de dimensionar o KV, "the
  engine profiles a worst-case forward pass and sets aside enough memory to run the largest prefill it will ever
  schedule"; a reserva cresce com o tamanho do bloco de prefill; "a static commit of the reserve crashes on prefill
  bursts".
- **Por que foi adicionada:** sustenta a opção (a) da O4/D63: a memória que um modelo precisa além dos pesos é uma
  quantidade medida por modelo (lá, por um passo de perfil; aqui, pela ativação real nas execuções secas, O7), e
  subestimá-la derruba o servidor (o K1 do O4). Diferença declarada: lá a reserva é dimensionada uma vez por motor; aqui
  ela entra na checagem de ativação de cada modelo, que divide a GPU com outros.

## R19 — Kubernetes: Pod Priority and Preemption (documentação oficial)

<https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/> (fonte lida:
`content/en/docs/concepts/scheduling-eviction/pod-priority-preemption.md` do repositório `kubernetes/website`, ramo `main`,
2026-11-18). Documentação de sistema, não artigo revisado.

- **Verificado (seções "Preemption", "User exposed information", "Graceful termination of preemption victims",
  "Inter-Pod affinity on lower-priority Pods", "Interactions between Pod priority and quality of service"):**
  "Preemption logic tries to find a Node where removal of one or more Pods with lower priority than P would enable P to be
  scheduled on that Node. If such a Node is found, one or more lower priority Pods get evicted from the Node"; um nó só é
  considerado se a resposta a "If all the Pods with lower priority than the pending Pod are removed from the Node, can the
  pending Pod be scheduled on the Node?" for sim; "If the pending Pod can be scheduled by removing fewer than all
  lower-priority Pods, then only a portion of the lower-priority Pods are removed"; o campo `nominatedNodeName` "helps the
  scheduler track resources reserved for Pod P"; "After victim Pods are preempted, they get their graceful termination
  period [...] In the meantime, the scheduler keeps scheduling other pending Pods"; a preempção "attempts to choose a set
  of targets with the lowest priority".
- **Por que foi adicionada:** sustenta a A14.7 (reserva planejada, D74 item 4): o conjunto de vítimas é escolhido
  **antes** de reservar, e só se ele existir (nó viável); as vítimas são despejadas de uma vez, com término gracioso (aqui:
  sem preempção, o lote em execução termina, D68); a reserva é a memória do modelo nomeado, e os outros continuam sendo
  escalonados no que sobra. Diferença declarada: lá a vítima é escolhida pela prioridade estática do pod; aqui pela perda
  estimada (fila + taxa × Ĉ_rot), e o modelo reservado não tem prioridade fixa, só a espera (fome).

## R20 — Large-scale cluster management at Google with Borg

Verma, Pedrosa, Korupolu, Oppenheimer, Tune e Wilkes, EuroSys 2015. <https://research.google.com/pubs/archive/43438.pdf>

- **Verificado (PDF, §2.3 e §3.2):** §3.2: na checagem de viabilidade, o escalonador acha máquinas com "enough
  'available' resources – which includes resources assigned to lower-priority tasks that can be evicted"; a pontuação é
  "mostly driven by built-in criteria such as minimizing the number and priority of preempted tasks"; "If the machine
  selected by the scoring phase doesn't have enough available resources to fit the new task, Borg preempts (kills)
  lower-priority tasks [...] until it does. We add the preempted tasks to the scheduler's pending queue, rather than
  migrate or hibernate them". §2.3: as tarefas podem ser avisadas por SIGTERM antes do SIGKILL "so they have time to
  clean up, save state, finish any currently-executing requests, and decline new ones".
- **Por que foi adicionada:** sustenta a A14.7: a viabilidade conta a memória dos residentes ocupados que podem sair (não
  só a livre e a dos ociosos, como na A14.5); escolhe-se o conjunto de vítimas que menos perde; as vítimas terminam as
  requisições em execução e as que esperavam voltam à fila (o nosso `evict_waiting_requests`, sem preempção, D68).
  Diferença declarada: o Borg mata as vítimas em ordem de prioridade até caber; aqui o conjunto é escolhido por
  enumeração exata (A14.6, R15) e despejado inteiro no mesmo ciclo.
## R21 — Highest Response Ratio Next (HRRN)

Per Brinch Hansen, "Short-term scheduling in multiprogramming systems", 3rd ACM SOSP, 1971 (DOI 10.1145/850614.850633);
análise formal em M. Ruschitzka, relatório técnico da Rutgers, 1977.

- **Verificado (fontes secundárias; o texto original não foi lido):** o HRRN é uma modificação do *shortest job next*
  para evitar a fome: em vez do trabalho mais curto, roda o de maior razão de resposta, `(espera + serviço) / serviço`
  (Ruschitzka: "tempo no sistema" ÷ "necessidade de serviço"); como a razão cresce com a espera, um trabalho longo que
  espera acaba sendo o próximo. Fontes: Wikipedia "Highest response ratio next" (cita Stallings, *Operating Systems*,
  4ª ed.) e o resumo do relatório de Ruschitzka (Rutgers).
- **Por que foi adicionada:** base da proposta A14.8 (D75 item 5): a fome de um modelo medida em múltiplos do custo de
  trazê-lo (`espera / Ĉ_rot(m)`), e o valor da troca crescendo com ela. Diferença declarada: no HRRN o "serviço" é o tempo
  de execução do trabalho; aqui é o tempo de troca do modelo, e a razão multiplica a demanda em vez de ordenar sozinha.
- Leitura pendente: o artigo original (cópia digitalizada no aminer.org) antes de citar a fórmula como dele.

## R22 — Themis: Fair and Efficient GPU Cluster Scheduling

Mahajan, Balasubramanian, Singhvi, Venkataraman, Akella, Phanishayee e Chawla, NSDI 2020.
<https://www.usenix.org/conference/nsdi20/presentation/mahajan>

- **Verificado (PDF, §3.2, §3.3, §4.3.1, §6.1):** §3.2 define a *finish-time fairness* "ρ = T_sh / T_id", com T_sh o
  término no cluster compartilhado ("encompasses the slowdown due to the placement and any queuing delays") e T_id o
  término "in its own independent and exclusive 1/N share of the cluster"; o incentivo a compartilhar vale se ρ ≤ 1.
  §3.3 (Pseudocódigo 1 e "Round-by-Round Filtering"): a cada rodada, os leilões ficam restritos à fração 1 − f dos apps
  "with the greatest values of current estimate of their finish-time fair metric ρ", isto é, aos que correm risco de
  perder o incentivo; a alocação dentro da rodada maximiza o produto dos 1/ρ (justiça proporcional). §4.3.1 (Eq. 1): ρ é
  estimado ao vivo, T_sh = tempo já decorrido (inclui fila e fome) + iterações restantes × tempo por iteração com a
  alocação. §6.1: avalia-se a distribuição de ρ e "the maximum value across apps"; mais baixo é melhor.
- **Por que foi adicionada:** D81: a pior desaceleração por modelo entra ao lado da ANTT na métrica-alvo (item 2), e a
  política nova dá a GPU ao modelo com maior desaceleração estimada no momento (item 3), como o filtro da Themis.
  **Diferença declarada:** na Themis o denominador é o término numa fatia exclusiva 1/N do cluster; aqui é o modelo
  sozinho numa GPU inteira (bases dedicadas), então os nossos valores são bem maiores que 1 e não há o limiar ρ ≤ 1.

## R23 — Towards Fair Resource Sharing in Agentic LLM Serving (Duru)

Lee, Xia, Hong, Hu, Pandey, Zhao, Nayak e Talati, arXiv 2611.23558 (cs.OS, 17/11/2026). <https://arxiv.org/abs/2611.23558>

- **Verificado (HTML, §3, §5.1, §5.3–5.5; últimos ~30% do texto não lidos):** Def. 3.1 (Eq. 1): desaceleração da sessão
  S_i = (T_i^shared + T_i^queue) / T_i^alone ≥ 1. Def. 3.3: desaceleração normalizada U_j = (1/T_j^alone) ∫ ρ_j(t) dt
  sobre o intervalo da sessão, com ρ_j a fatia de direito sob *processor sharing* ideal; U = 1 é a fatia justa.
  T^alone é estimado por medições offline de prefill e decode isolados (decode interpolado pelo tamanho do cache KV;
  erro < ~4,2%). §5.1 (Eq. 6): objetivo minimizar o p99 de U sob restrição de vazão. §5.3–5.4 (Alg. 1): roteador e
  runtime consideram os candidatos em ordem decrescente da desaceleração estimada ao vivo Ū_a (chegadas novas com
  estimativa de 5 iterações à frente); quem não cabe é pulado e outro preenche (*backfill*). §5.5: admissão forçada de
  quem não cabe se Ū_a ≥ α (α = 1).
- **Por que foi adicionada:** D81: trabalho de serving de LLM que mede a justiça pela desaceleração contra a execução
  sozinha (item 2) e escalona pela desaceleração estimada ao vivo, maior primeiro (item 3). Diferença declarada: o Duru
  escalona requisições/agentes dentro de uma instância; aqui a decisão é qual modelo fica na GPU, com custo de troca.

## R24 — Restating the Case for Weighted-IPC Metrics to Evaluate Multiprogram Workload Performance

Eyerman e Eeckhout, IEEE Computer Architecture Letters, 2013. <https://users.elis.ugent.be/~leeckhou/papers/cal13.pdf>

- **Verificado (PDF, texto inteiro):** §1: "Luo et al. [3] proposed the harmonic mean of the speedups [...] Because the
  harmonic mean tends to be lower when there is much variance, it incorporates a notion of fairness." §2: as métricas
  ponderadas dividem o desempenho de cada programa no experimento multiprograma pelo desempenho dele isolado; "The
  harmonic mean of weighted IPCs is the reciprocal of the average normalized turnaround time (ANTT), i.e., the average
  slowdown of each program in the multiprogram workload versus isolated execution" (e STP, a soma, mede vazão; as duas
  vêm do artigo [2] dos autores). O isolado deve cobrir o mesmo trabalho executado no experimento. §3 (Tabela 1): STP e
  ANTT medem aspectos diferentes (máquina com mais vazão pode ter ANTT pior); §7: usar STP e ANTT, e uma métrica de
  justiça específica quando necessário.
- **Por que foi adicionada:** D81 item 2: ANTT (média das desacelerações por modelo) e Hmean das acelerações = 1/ANTT.
  Aqui "desempenho" é o tempo de resposta médio das mesmas requisições do modelo sozinho (`servico_medio_s`), o que
  segue a regra do "mesmo trabalho".
- **Leitura pendente (textos não encontrados abertos):** [2] S. Eyerman e L. Eeckhout, "System-level performance
  metrics for multiprogram workloads", IEEE Micro 28(3):42–53, 2008 (DOI 10.1109/MM.2008.44), e [3] K. Luo,
  J. Gummaraju e M. Franklin, "Balancing throughput and fairness in SMT processors", ISPASS 2001, pp. 164–171. Só são
  citados aqui pelo que a R24 diz deles; ganham entrada própria quando o texto for lido.

## R25 — JointServe: Serving Multi-Model Agents on Memory-Constrained GPUs

Daijin Hu (Beihang University), arXiv 2610.19822v1, 14 out. 2026. <https://arxiv.org/html/2610.19822>

- **Verificado (HTML, intro, §2, §3.1–3.3 no texto; §3.4 em diante só por resumo da ferramenta):** escolhe o que fica
  residente (fatias de pesos e blocos de KV) por uma mochila: maximizar Σ u_i com u_i = p̂_i · ĉ_i (probabilidade de reuso
  × custo de recuperação), ordenando pela densidade u_i / s_i ("ranks them by estimated avoided recovery per byte").
  Entradas: intenção explícita do agente, modelo de Markov da sessão, popularidade/LRU; custo de recarga pela banda.
  Não usa fila, taxa, espera, folga de SLO nem tokens/s; sem margem entre quem entra e as vítimas; sem envelhecimento;
  sem desaceleração por modelo.
- **Por que foi adicionada:** D90, busca de precedentes da *Throughput swap*. É o mais próximo na forma (valor por byte),
  mas o valor é a recarga evitada (cache), não o serviço que o residente presta nem a demanda de quem espera; tem de ser
  citado e diferenciado no artigo.

## R26 — Maestro: Workload-Aware Cross-Cluster Scheduling for LLM-Based Multi-Agent Systems

Wang, Zhou, Sun et al. (Beihang University, University of Leeds), arXiv 2606.12950v1, 11 jun. 2026.
<https://arxiv.org/html/2606.12950>

- **Verificado (HTML completo):** Algoritmo 1: enquanto falta memória da GPU, descarrega a cauda do LRU ("the least
  recently used model is offloaded to host memory"); o tamanho entra só na checagem de caber e no tempo de ativação.
  Envelhecimento só para jobs em fila ("aging gradually increases the effective priority of long-waiting background
  jobs"); histerese só na preempção de estágios. Sem valor por GB, sem comparação de demanda com as vítimas, sem
  desaceleração por modelo.
- **Por que foi adicionada:** D90: sistema recente de multiplexação temporal de modelos; a escolha da vítima é LRU.

## R27 — FaaSwap: SLO-Aware, GPU-Efficient Serverless Inference via Model Swapping

Yu et al. (HKUST e colaboradores), arXiv 2306.03622 v2, 8 fev. 2024. <https://arxiv.org/html/2306.03622v2>

- **Verificado (HTML; §4.3 no texto, §5.3–5.4 por resumo da ferramenta):** mantém cópia de todo modelo no host e só
  invalida a região da GPU no despejo (§4.3). Despejo em grupos: modelos "pesados" (a transferência domina a execução) com
  uma só cópia ficam por último, o resto sai antes; LRU dentro do grupo ("tends to cache heavy models in GPUs and evict
  light ones"). Uma requisição por GPU por vez. Sem vazão por GB, sem comparação da demanda de quem entra com o valor
  das vítimas.
- **Por que foi adicionada:** D90: exemplo de despejo de modelos ciente do custo de recarga, não do serviço.

## R28 — Patente US 12468637 B2, "Method and apparatus for providing artificial intelligence model swapping to support foundation models"

Thangarajah, Chang, Zhang, Chen, Hassan (Huawei Technologies), depósito 2024-01-31, concedida 2025-11-11.
<https://patents.google.com/patent/US12468637>

- **Verificado (página do Google Patents, primeiros ~40 mil caracteres; reivindicações só por resumo):** a pontuação de
  despejo soma termos com peso igual (100) de tamanho do modelo, último uso na lista L1 e posição na lista L2 ("If an AI
  model has a small size, the AI model gets a high score"); quanto maior a pontuação, mais provável ser trocado. Não usa
  taxa, fila, vazão, tokens/s, custo de troca nem SLO (o SLO aparece só como motivação); sem normalização por GB; sem
  comparação com quem entra; sem envelhecimento. A fórmula exata com sinais não foi confirmada no texto (o resumo da
  ferramenta contradiz as frases do texto).
- **Por que foi adicionada:** D90: precedente industrial de pontuação para escolher o modelo trocado; mostra que a
  pontuação conhecida é de cache (tamanho e recência), não de serviço.
