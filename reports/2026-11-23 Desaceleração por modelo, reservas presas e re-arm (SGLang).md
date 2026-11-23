# Desaceleração por modelo, reservas de troca presas e re-arm, SGLang (2026-11-23)

Relatório das campanhas D82 (base nova com a *Max-slowdown swap*), D84 (correção das reservas presas, "re-arm", e a
*Idle eviction 50 s* do Prism) e D85 (teste curto da causa raiz), com as decisões D85 item 5 e D86. Fase F14.13
(desaceleração por modelo como métrica-alvo, D81). Nomes de política em inglês (regra 7); os códigos A*, D*, R* estão
explicados onde aparecem.

## Resumo

- **Métrica:** desaceleração por modelo = tempo médio de resposta das requisições do modelo na execução compartilhada
  ÷ o mesmo com o modelo sozinho numa GPU; **ANTT** = média das desacelerações dos modelos (menor é melhor; R24);
  **pior modelo** = a maior desaceleração. Toda tabela traz TTFT p90/p99 de todas as requisições enviadas (não atendida
  conta até o fim da execução).
- **Reservas presas (D82):** nas quatro políticas por prazo, uma troca podia ficar esperando até o limite de 120 s por
  um modelo que já não cabia, e com o orçamento de uma troca em voo nada mais trocava. Em média 180–290 s por execução
  de ~650 s com uma reserva em voo e o modelo sem caber, nas cargas com o 32B.
- **Correção (D84, `PRISM_SWAP_REARM=1`, "re-arm"):** quando todas as vítimas já saíram e o modelo ainda não está
  ativo, a reserva termina na hora e a troca pode ser replanejada. Nenhuma reserva bateu os 120 s depois dela (10 nas 48
  execuções por prazo da D82). Nas cargas com o 32B a ANTT cai de 24,2× para 16,6× na *Residency-aware VLT* e de 20,0×
  para 13,7× na *Max-slowdown swap*; na *EDF* de 23,6× para 19,3×; a *EDF with swap-time slack* não melhora (20,7× →
  21,1×). O custo: 18–46% mais desativações.
- **Causa raiz (D85):** reter a memória liberada também contra o crescimento do KV dos residentes (pelo árbitro de
  memória ou por uma leitura sem lock no kvcached) não mudou o resultado além do ruído. No instante do re-arm o modelo
  já cabia (14–21 GB de folga, mediana): a espera é sobretudo das vítimas terminando as requisições em curso (sem
  preempção, D68). **Fica só o re-arm** (D85 item 5).
- **Política que segue (D86): *Residency-aware VLT* + re-arm.** Com o 32B: ANTT 16,6×, pior modelo 34,8×, TTFT p99
  159 s (as melhores caudas). A *Max-slowdown swap* + re-arm tem a menor média (13,7×) e o menor pior modelo (30,5×), mas
  caudas piores (p99 255 s). A *Throughput swap* fica em 18,8× (pior modelo 65,5×: abandona um 1B em g21, 188×); sem a
  g21 ela empata (13,9× contra 15,0× da VLT).
- **O padrão do Prism é o pior:** *Idle eviction 50 s* = 131× com o 32B (um 1B fica 1.100× mais lento em g21).
- **Visão por SLO × desaceleração:** a ordem por SLO (TTFT < 1 s) e a ordem por ANTT discordam. A *Idle eviction 10 s*
  lidera pelo SLO e é a pior pela ANTT, aqui e nas fases F5/F6 (ρ de Spearman ≈ 0 na F6): ela atende muito bem quem já
  está residente e deixa os outros esperando.

## 1. Pergunta e contexto

A F14 mostrou que, com modelos de 1B a 32B na mesma GPU, as políticas deixam modelos inteiros sem atendimento. A D81
trocou a métrica-alvo de "fração de requisições no SLO" para **desaceleração por modelo** (Themis R22, Duru R23; ANTT
de Eyerman e Eeckhout R24) e aprovou uma política guiada por ela, a *Max-slowdown swap* (A14.9). A D82 montou uma base
nova com as seis políticas em seis cargas, 2 repetições. Na D82 apareceu um defeito comum às políticas por prazo
(reservas presas, §4); a D84 corrigiu e repetiu a campanha; a D85 testou se valia atacar a causa raiz.

Perguntas: (1) qual política dá menos desaceleração por modelo, sem piorar as caudas? (2) a correção das reservas
presas funciona, e o que sobra? (3) a métrica nova concorda com a visão por SLO das fases anteriores?

## 2. Configuração

**GPU e Prism:** uma H200 (140 GB) por job, SGLang 0.3.4 com kvcached, imagem `gabrielliman/prism:sglang0.3.4-cu121`;
restrições estruturais A1 em todos os braços (reserva de KV para 4 requisições + piso de 5% do kvcached, desbloqueio de
impasse em 30 s, residência mínima de 10 s); sem preempção (`PRISM_SWAP_PREEMPT=0`, D68); `PRISM_OVL_DRAIN=3600` (a
carga de 600 s é servida até o fim).

**Modelos (cargas com o 32B):** 15 modelos, 5 × Llama-3.2-1B, 6 × Llama-3.2-3B, Llama-3.1-8B, Qwen2.5-7B, Qwen2.5-14B,
Qwen2.5-32B. **Cargas** (4 req/s, tamanhos do trace do Azure LLM; detalhes no relatório da F14 de 2026-11-17, §3):

| carga | o que é | % das requisições 1–3B / 4–8B / 9–30B / 32B |
| --- | --- | --- |
| g09 | grandes populares, moderado (`ovl_h_g09`) | 41 / 18 / 14 / 27 |
| g21 | grandes populares, extremo (`ovl_h_g21`) | 9 / 10 / 15 / 66 |
| g09b | g09 com os pequenos em rajadas (`ovl_h_g09b`) | 41 / 18 / 14 / 27 |
| real | popularidade real do LMSYS (`ovl_h_real`) | 3 / 9 / 84 / 5 |
| C1n10 | 10 × Llama-3.1-8B, carga de memória da F5/F6 (`ovl_mem`, 0,2 req/s por modelo) | só 8B |
| T1 | 12 × Llama-3.1-8B, trace (`ovl_trace_big`, 1 req/s) | só 8B |

**Políticas** (códigos dos braços entre parênteses):

| política | o que faz |
| --- | --- |
| *Idle eviction 10 s* (A0.2_A1) | linha de base: tira um modelo só depois de 10 s ocioso (regra do Prism com limiar 10 s) |
| *Idle eviction 50 s* (A0.1_A1) | o limiar padrão do Prism (50 s), só com as restrições A1 para não travar (D84 item 3) |
| *Throughput swap* (A0.4) | troca quando o modelo que entra serve mais tokens/s por GB do que as vítimas |
| *EDF* (A2.1_S6k2) | entra o modelo com o prazo de TTFT mais próximo; prazo = 2 × o tempo de troca do modelo (S6 `k_R`=2) |
| *EDF with swap-time slack* (A14.3_S6k2) | *EDF* que só troca se a folga do prazo cobre o tempo da troca |
| *Residency-aware VLT* (A9.2_S6k2) | atraso virtual (*virtual lag time*): entra quem mais atrasou, descontando o custo de residência e de troca |
| *Max-slowdown swap* (A14.9) | troca quando a desaceleração estimada de quem entra, depois da troca, passa a das vítimas |
| + re-arm (`_RA`) | a correção das reservas presas (§4), só nas quatro por prazo |

**Execuções:** D82 = 6 braços × 6 cargas × 2 rep. (72 níveis), D84 = 6 braços × 6 cargas × 2 rep. (72 níveis), D85 =
3 braços × g09 × 2 rep. (6 níveis); todos os níveis VALIDA pelo validador (`polyaxon/validate_run.py`). Os braços de um
job rodam um depois do outro, com a ordem rodada entre repetições. A *Throughput swap* roda nas duas campanhas e serve
de âncora (§3.4).

## 3. Resultados: D84 (com re-arm) contra D82 (sem)

Cada célula: média das 2 repetições por carga e depois das cargas do grupo; "desativações" = trocas por execução.

### 3.1 Cargas com o 32B (g09, g21, g09b, real)

<!-- tabela:grupo_g32 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | ANTT g09 | ANTT g21 | ANTT g09b | ANTT real |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Max-slowdown swap + re-arm | 13,7× | 30,5× | 190 | 255 | 119 | 13,5× | 17,3× | 15,4× | 8,8× |
| Residency-aware VLT + re-arm | 16,6× | 34,8× | 117 | 159 | 103 | 17,5× | 21,4× | 16,5× | 11,1× |
| Throughput swap (D82) | 18,7× | 66,8× | 119 | 174 | 82 | 16,9× | 33,5× | 16,5× | 8,1× |
| Throughput swap (D84) | 18,8× | 65,5× | 119 | 169 | 82 | 16,8× | 33,6× | 15,8× | 9,0× |
| EDF + re-arm | 19,3× | 72,7× | 243 | 303 | 99 | 18,6× | 25,7× | 23,3× | 9,8× |
| Max-slowdown swap | 20,0× | 39,1× | 131 | 188 | 96 | 15,3× | 25,3× | 17,5× | 21,8× |
| EDF with swap-time slack | 20,7× | 57,8× | 121 | 266 | 87 | 22,9× | 22,2× | 25,1× | 12,7× |
| EDF with swap-time slack + re-arm | 21,1× | 73,9× | 183 | 327 | 106 | 15,4× | 40,2× | 19,3× | 9,4× |
| EDF | 23,6× | 59,2× | 197 | 262 | 84 | 22,4× | 27,2× | 29,9× | 15,0× |
| Residency-aware VLT | 24,2× | 44,0× | 127 | 170 | 84 | 21,7× | 31,0× | 26,9× | 17,1× |
| Idle eviction 10 s | 35,3× | 122,1× | 260 | 561 | 79 | 62,6× | 34,1× | 35,9× | 8,7× |
| Idle eviction 50 s | 131,1× | 416,5× | 417 | 661 | 24 | 126,1× | 278,0× | 111,5× | 8,9× |
<!-- /tabela -->

### 3.2 Cargas com 8B iguais (C1n10, T1)

<!-- tabela:grupo_g8 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações | ANTT C1n10 | ANTT T1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 8,2× | 11,2× | 45 | 63 | 55 | 8,3× | 8,1× |
| Throughput swap (D84) | 8,3× | 12,3× | 33 | 58 | 48 | 7,5× | 9,0× |
| Throughput swap (D82) | 8,6× | 13,9× | 36 | 68 | 48 | 7,9× | 9,2× |
| Residency-aware VLT | 8,9× | 12,5× | 57 | 84 | 42 | 8,7× | 9,1× |
| EDF with swap-time slack + re-arm | 9,0× | 17,1× | 38 | 101 | 63 | 8,3× | 9,6× |
| Max-slowdown swap + re-arm | 9,1× | 13,0× | 54 | 86 | 70 | 9,2× | 9,0× |
| Max-slowdown swap | 9,3× | 14,0× | 59 | 92 | 48 | 9,2× | 9,4× |
| EDF with swap-time slack | 9,4× | 15,5× | 52 | 124 | 50 | 9,4× | 9,3× |
| EDF | 9,7× | 18,6× | 53 | 140 | 44 | 10,3× | 9,2× |
| EDF + re-arm | 9,8× | 20,0× | 45 | 120 | 60 | 10,0× | 9,7× |
| Idle eviction 10 s | 16,7× | 56,7× | 113 | 302 | 40 | 15,7× | 17,7× |
| Idle eviction 50 s | 28,9× | 88,3× | 241 | 385 | 12 | 17,6× | 40,1× |
<!-- /tabela -->

Leitura:

- **O re-arm ajuda três das quatro políticas por prazo** com o 32B: *Residency-aware VLT* 24,2× → 16,6×,
  *Max-slowdown swap* 20,0× → 13,7×, *EDF* 23,6× → 19,3×. A *EDF with swap-time slack* fica igual (20,7× → 21,1×) e
  piora em g21 (22,2× → 40,2×): os re-arms abrem espaço para o 32B (desaceleração 6×) à custa dos pequenos.
- ***Max-slowdown swap* + re-arm** tem a menor média e o menor pior modelo com o 32B, mas a cauda mais longa entre as
  boas (p99 255 s contra 159 s da VLT) e o maior número de trocas (119). O ganho vem dos modelos mais prejudicados, e
  as requisições mais lentas esperam mais.
- ***Residency-aware VLT* + re-arm** é a mais equilibrada: segunda média com o 32B, melhores caudas, e empata com a
  *Throughput swap* nas cargas de 8B (8,2× contra 8,3×).
- ***Throughput swap*** tem caudas boas, mas o pior modelo é 65,5× com o 32B: em g21 um 1B fica 188× mais lento que
  sozinho. Sem a g21, a média dela (13,9×) passa a da VLT + re-arm (15,0×) e o pior modelo empata (24,9× contra 27,3×).
- ***Idle eviction 50 s*** (padrão do Prism): 131× com o 32B, pior modelo 416×; mantém modelos ociosos 50 s e quem
  espera não entra (24 desativações por execução contra ~100 das outras). Só em real (8,9×) ela é competitiva.

### 3.3 Tabela padrão por SLO (regra 7, D56)

Porcentagem das requisições enviadas: só TTFT a 1/2/5 s; só TPOT a 2× e 5× o P95 do modelo em GPU dedicada (S1D);
combinado TTFT < 1 s e TPOT ≤ 5×P95; TPOT < 100 ms como referência secundária (bases em
`reports/registro/latencia_ref.md`).

Com o 32B:

<!-- tabela:padrao_g32 -->
| política | TTFT < 1 s | < 2 s | < 5 s | TPOT ≤ 2×P95 | ≤ 5×P95 | 1 s e 5×P95 | TPOT < 100 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Max-slowdown swap + re-arm | 17,7 | 19,3 | 23,4 | 57,5 | 95,0 | 17,4 | 75,9 |
| Residency-aware VLT + re-arm | 11,9 | 12,9 | 15,2 | 58,3 | 93,8 | 11,7 | 71,6 |
| Throughput swap (D82) | 30,6 | 32,3 | 35,3 | 57,7 | 93,7 | 30,4 | 74,3 |
| Throughput swap (D84) | 32,4 | 34,4 | 37,5 | 59,7 | 93,6 | 32,2 | 76,5 |
| EDF + re-arm | 17,6 | 18,8 | 21,6 | 60,0 | 95,6 | 17,4 | 82,8 |
| Max-slowdown swap | 22,3 | 23,6 | 26,9 | 58,5 | 93,3 | 22,1 | 76,5 |
| EDF with swap-time slack | 15,6 | 16,6 | 19,8 | 55,8 | 93,9 | 15,4 | 66,7 |
| EDF with swap-time slack + re-arm | 16,6 | 18,3 | 23,0 | 58,5 | 95,7 | 16,3 | 74,4 |
| EDF | 18,4 | 19,4 | 21,8 | 58,6 | 92,6 | 18,2 | 77,2 |
| Residency-aware VLT | 15,8 | 16,9 | 19,2 | 55,4 | 93,2 | 15,5 | 76,9 |
| Idle eviction 10 s | 51,8 | 55,9 | 61,3 | 67,4 | 97,9 | 51,7 | 80,7 |
| Idle eviction 50 s | 31,5 | 33,0 | 34,9 | 66,7 | 96,2 | 31,4 | 90,0 |
<!-- /tabela -->

8B iguais:

<!-- tabela:padrao_g8 -->
| política | TTFT < 1 s | < 2 s | < 5 s | TPOT ≤ 2×P95 | ≤ 5×P95 | 1 s e 5×P95 | TPOT < 100 ms |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 49,1 | 50,4 | 53,7 | 83,5 | 99,9 | 49,0 | 99,6 |
| Throughput swap (D84) | 55,1 | 56,7 | 60,3 | 71,7 | 99,5 | 54,7 | 99,3 |
| Throughput swap (D82) | 55,7 | 57,1 | 60,5 | 75,6 | 99,8 | 55,5 | 99,4 |
| Residency-aware VLT | 53,2 | 54,2 | 57,1 | 78,2 | 99,7 | 53,0 | 99,7 |
| EDF with swap-time slack + re-arm | 48,5 | 49,9 | 53,6 | 81,7 | 100,0 | 48,5 | 99,9 |
| Max-slowdown swap + re-arm | 41,1 | 42,8 | 47,2 | 80,2 | 99,5 | 40,9 | 99,1 |
| Max-slowdown swap | 51,7 | 53,0 | 56,0 | 74,2 | 99,1 | 51,3 | 98,0 |
| EDF with swap-time slack | 52,8 | 54,0 | 57,5 | 68,9 | 99,4 | 52,4 | 99,2 |
| EDF | 54,0 | 55,7 | 59,3 | 65,0 | 99,1 | 53,6 | 98,2 |
| EDF + re-arm | 44,5 | 45,7 | 49,9 | 73,6 | 99,9 | 44,4 | 99,5 |
| Idle eviction 10 s | 68,0 | 68,7 | 70,5 | 48,8 | 99,7 | 67,9 | 98,8 |
| Idle eviction 50 s | 73,3 | 73,7 | 73,8 | 70,1 | 99,6 | 73,0 | 99,5 |
<!-- /tabela -->

Pela fração de TTFT < 1 s, a *Idle eviction 10 s* lidera (52% com o 32B) e a *Residency-aware VLT* + re-arm é a
última (12%). Isso não contradiz §3.1: uma política que deixa os residentes servindo e quase não troca põe muitas
requisições abaixo de 1 s, e as dos modelos de fora esperam minutos (pior modelo 122× na *Idle eviction 10 s*). As que
trocam mais pagam o tempo de carga em muitas requisições (TTFT de alguns segundos) e não deixam modelo para trás. O TPOT
fica parecido entre as políticas (93–98% abaixo de 5×P95 com o 32B). O §6 mostra a mesma discordância nas fases
anteriores.

### 3.4 Âncora entre campanhas (regra 3)

A *Throughput swap* não mudou entre D82 e D84; a comparação entre campanhas só vale se ela der o mesmo resultado e o nó
estiver na mesma velocidade (TPOT dentro de ~10%).

<!-- tabela:ancora -->
| carga | ANTT D82 | ANTT D84 | TPOT p50 D82 (ms) | TPOT p50 D84 (ms) | ΔTPOT |
| --- | --- | --- | --- | --- | --- |
| g09 | 16,9× | 16,8× | 52,6 | 49,7 | -6% |
| g21 | 33,5× | 33,6× | 86,6 | 83,4 | -4% |
| g09b | 16,5× | 15,8× | 50,0 | 51,0 | +2% |
| real | 8,1× | 9,0× | 59,9 | 56,1 | -6% |
| C1n10 | 7,9× | 7,5× | 44,5 | 45,0 | +1% |
| T1 | 9,2× | 9,0× | 45,9 | 46,8 | +2% |
<!-- /tabela -->

ANTT e TPOT da âncora dentro do ruído em todas as cargas (TPOT −6% a +2%): as diferenças de §3.1–3.2 entre D82 e D84 são
das políticas, não do nó.

### 3.5 Por carga

Média [mín–máx] das 2 repetições; entre parênteses, o tamanho do pior modelo.

**g09**

<!-- tabela:carga_g09 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 17,5 [16,2–18,7]× | 30,6 [25,0–36,3]× (1B) | 122 [111–133] | 193 [153–232] | 112 [96–128] |
| Residency-aware VLT | 21,7 [17,4–26,1]× | 37,2 [25,8–48,7]× (1B/3B) | 148 [139–156] | 204 [182–226] | 98 [89–107] |
| Max-slowdown swap + re-arm | 13,5 [13,2–13,8]× | 30,5 [26,9–34,1]× (32B) | 220 [192–249] | 341 [290–393] | 146 [144–149] |
| Max-slowdown swap | 15,3 [14,9–15,7]× | 23,8 [23,3–24,3]× (14B/32B) | 156 [150–162] | 223 [221–226] | 120 [118–121] |
| EDF with swap-time slack + re-arm | 15,4 [12,7–18,1]× | 47,4 [36,4–58,4]× (1B/32B) | 279 [126–433] | 406 [209–603] | 140 [121–158] |
| EDF with swap-time slack | 22,9 [20,4–25,5]× | 48,8 [47,1–50,6]× (3B) | 148 [140–156] | 261 [210–311] | 95 [89–101] |
| EDF + re-arm | 18,6 [12,7–24,5]× | 57,6 [54,0–61,3]× (32B/3B) | 306 [203–409] | 429 [285–573] | 138 [118–159] |
| EDF | 22,4 [17,0–27,9]× | 51,6 [33,4–69,7]× (1B/3B) | 201 [195–208] | 326 [311–342] | 100 [86–114] |
| Throughput swap (D84) | 16,8 [16,6–17,1]× | 29,5 [29,2–29,7]× (7B) | 153 [150–155] | 206 [205–207] | 96 [95–98] |
| Throughput swap (D82) | 16,9 [15,5–18,3]× | 29,0 [28,8–29,2]× (3B/7B) | 146 [144–147] | 217 [201–234] | 96 [91–102] |
| Idle eviction 10 s | 62,6 [57,7–67,5]× | 166,7 [160,6–172,8]× (3B) | 411 [378–443] | 618 [615–622] | 64 [60–69] |
| Idle eviction 50 s | 126,1 [116,3–135,9]× | 297,6 [272,2–322,9]× (1B) | 537 [498–576] | 666 [625–706] | 16 [15–16] |
<!-- /tabela -->

**g21**

<!-- tabela:carga_g21 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 21,4 [19,8–23,0]× | 57,1 [54,9–59,2]× (1B) | 179 [136–222] | 188 [143–233] | 91 [84–98] |
| Residency-aware VLT | 31,0 [25,9–36,1]× | 49,5 [44,3–54,7]× (1B/3B) | 184 [172–196] | 198 [186–210] | 73 [66–80] |
| Max-slowdown swap + re-arm | 17,3 [16,3–18,3]× | 45,3 [43,5–47,1]× (1B) | 306 [261–351] | 324 [271–377] | 107 [104–110] |
| Max-slowdown swap | 25,3 [24,9–25,6]× | 49,3 [41,6–57,1]× (1B) | 208 [191–225] | 235 [225–244] | 89 [86–92] |
| EDF with swap-time slack + re-arm | 40,2 [32,6–47,7]× | 180,5 [138,7–222,3]× (14B/1B) | 225 [180–270] | 523 [423–623] | 80 [77–84] |
| EDF with swap-time slack | 22,2 [20,9–23,6]× | 102,0 [89,1–115,0]× (14B) | 188 [154–222] | 527 [485–570] | 84 [83–86] |
| EDF + re-arm | 25,7 [15,0–36,4]× | 136,1 [70,3–201,8]× (1B) | 484 [432–537] | 510 [459–561] | 63 |
| EDF | 27,2 [26,5–28,0]× | 49,2 [45,5–52,9]× (1B) | 415 [360–469] | 441 [400–481] | 65 [63–67] |
| Throughput swap (D84) | 33,6 [32,8–34,3]× | 187,5 [179,0–196,0]× (1B) | 171 [161–181] | 191 [183–199] | 74 [70–79] |
| Throughput swap (D82) | 33,5 [33,2–33,8]× | 193,2 [188,9–197,5]× (1B) | 189 [154–223] | 208 [175–242] | 74 [69–78] |
| Idle eviction 10 s | 34,1 [31,7–36,5]× | 145,4 [129,0–161,8]× (14B/7B) | 319 [300–338] | 612 [599–625] | 80 [80–81] |
| Idle eviction 50 s | 278,0 [261,1–295,0]× | 1103,5 [943,8–1263,2]× (1B) | 596 [595–597] | 847 [806–889] | 15 [14–16] |
<!-- /tabela -->

**g09b**

<!-- tabela:carga_g09b -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 16,5 [16,3–16,7]× | 31,8 [23,2–40,4]× (1B/3B) | 112 [105–120] | 192 [152–231] | 118 [110–125] |
| Residency-aware VLT | 26,9 [26,6–27,3]× | 53,5 [52,8–54,2]× (1B) | 126 [124–128] | 194 [182–206] | 82 [71–94] |
| Max-slowdown swap + re-arm | 15,4 [13,9–16,9]× | 31,0 [28,0–34,0]× (32B) | 200 [183–216] | 282 [268–297] | 134 [132–136] |
| Max-slowdown swap | 17,5 [16,0–19,0]× | 23,5 [21,7–25,3]× (1B/8B) | 122 [113–130] | 179 [177–181] | 110 [105–114] |
| EDF with swap-time slack + re-arm | 19,3 [17,9–20,7]× | 53,0 [50,1–55,9]× (1B/3B) | 200 [123–278] | 321 [220–423] | 116 [108–123] |
| EDF with swap-time slack | 25,1 [21,9–28,3]× | 52,4 [43,4–61,5]× (1B) | 112 [92–131] | 199 [174–224] | 88 [84–93] |
| EDF + re-arm | 23,3 [22,6–24,0]× | 76,1 [42,4–109,9]× (1B/3B) | 144 [130–157] | 199 [177–221] | 107 [106–108] |
| EDF | 29,9 [26,7–33,1]× | 89,9 [88,6–91,1]× (1B) | 123 [118–128] | 190 [168–213] | 92 [89–95] |
| Throughput swap (D84) | 15,8 [14,7–16,9]× | 26,4 [25,0–27,8]× (7B/8B) | 125 [112–138] | 184 [169–200] | 97 |
| Throughput swap (D82) | 16,5 [15,9–17,0]× | 27,7 [25,2–30,2]× (14B/3B) | 107 [99–116] | 169 [133–205] | 98 [96–101] |
| Idle eviction 10 s | 35,9 [35,9–36,0]× | 119,7× (14B) | 308 [303–313] | 598 [597–598] | 83 [82–84] |
| Idle eviction 50 s | 111,5 [111,1–111,9]× | 198,4 [198,3–198,6]× (3B) | 534 [533–534] | 652 [651–652] | 20 [19–20] |
<!-- /tabela -->

**real**

<!-- tabela:carga_real -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 11,1 [10,5–11,8]× | 19,6 [14,2–25,0]× (1B/3B) | 56 [49–62] | 65 [60–71] | 92 [90–93] |
| Residency-aware VLT | 17,1 [15,4–18,9]× | 35,8 [35,4–36,1]× (3B) | 50 [47–54] | 83 [70–96] | 83 |
| Max-slowdown swap + re-arm | 8,8 [8,6–9,0]× | 15,2 [13,4–17,0]× (1B) | 36 | 72 [62–81] | 89 |
| Max-slowdown swap | 21,8 [20,0–23,6]× | 59,7 [43,9–75,6]× (3B) | 38 [37–39] | 114 [111–116] | 68 [59–76] |
| EDF with swap-time slack + re-arm | 9,4 [8,8–10,1]× | 14,7 [13,3–16,1]× (3B) | 28 [27–29] | 56 [56–56] | 88 [88–89] |
| EDF with swap-time slack | 12,7 [11,3–14,2]× | 27,8 [25,2–30,5]× (1B/3B) | 38 [32–43] | 78 [75–81] | 80 [77–82] |
| EDF + re-arm | 9,8 [9,2–10,4]× | 21,0 [16,6–25,4]× (1B) | 39 [36–42] | 74 [60–87] | 88 [83–94] |
| EDF | 15,0 [10,8–19,1]× | 46,2 [21,6–70,9]× (1B/3B) | 48 [44–53] | 91 [65–116] | 80 [74–86] |
| Throughput swap (D84) | 9,0 [8,5–9,4]× | 18,8 [18,2–19,3]× (3B) | 28 | 95 [95–96] | 59 |
| Throughput swap (D82) | 8,1 [7,5–8,6]× | 17,5 [15,6–19,3]× (3B) | 33 [28–39] | 100 [94–105] | 61 [59–63] |
| Idle eviction 10 s | 8,7 [8,4–9,0]× | 56,7 [53,8–59,5]× (32B) | 1 [1–2] | 415 [390–441] | 87 |
| Idle eviction 50 s | 8,9× | 66,6 [66,5–66,6]× (32B) | 1 | 480 [480–481] | 44 |
<!-- /tabela -->

**C1n10**

<!-- tabela:carga_c1n10 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 8,3 [8,0–8,6]× | 10,6 [10,3–10,9]× (8B) | 51 [50–53] | 73 [71–76] | 30 [28–31] |
| Residency-aware VLT | 8,7 [8,5–8,8]× | 11,7 [11,4–11,9]× (8B) | 62 [61–64] | 87 [85–88] | 21 |
| Max-slowdown swap + re-arm | 9,2 [8,7–9,7]× | 12,9 [11,8–14,0]× (8B) | 56 [52–60] | 86 [81–91] | 46 [41–51] |
| Max-slowdown swap | 9,2 [8,9–9,5]× | 13,4 [13,3–13,4]× (8B) | 65 [63–67] | 94 [92–96] | 23 [21–25] |
| EDF with swap-time slack + re-arm | 8,3 [8,2–8,4]× | 14,6 [13,7–15,6]× (8B) | 46 [45–48] | 101 [100–102] | 40 [37–44] |
| EDF with swap-time slack | 9,4 [8,9–9,9]× | 15,6 [14,2–17,1]× (8B) | 70 [59–81] | 135 [110–159] | 26 [20–33] |
| EDF + re-arm | 10,0 [9,4–10,6]× | 21,9 [14,8–29,0]× (8B) | 56 [48–63] | 137 [96–178] | 36 [33–38] |
| EDF | 10,3 [9,2–11,3]× | 20,9 [16,2–25,6]× (8B) | 72 [59–85] | 156 [144–168] | 24 [19–30] |
| Throughput swap (D84) | 7,5× | 10,1 [9,6–10,6]× (8B) | 38 [36–40] | 52 [52–52] | 40 [39–41] |
| Throughput swap (D82) | 7,9 [7,4–8,4]× | 10,9 [9,8–12,0]× (8B) | 41 [37–45] | 64 [54–74] | 37 [36–38] |
| Idle eviction 10 s | 15,7 [15,0–16,4]× | 54,4 [51,1–57,7]× (8B) | 193 [189–198] | 306 [302–309] | 17 |
| Idle eviction 50 s | 17,6× | 61,9 [61,6–62,2]× (8B) | 272 | 343 | 8 [8–9] |
<!-- /tabela -->

**T1**

<!-- tabela:carga_t1 -->
| política | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | desativações |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | 8,1 [8,0–8,2]× | 11,7 [11,6–11,9]× (8B) | 38 [37–39] | 53 [51–54] | 80 [79–81] |
| Residency-aware VLT | 9,1 [8,8–9,4]× | 13,4 [13,1–13,8]× (8B) | 51 [49–53] | 82 [78–86] | 64 [57–70] |
| Max-slowdown swap + re-arm | 9,0× | 13,1 [12,4–13,7]× (8B) | 51 [48–54] | 85 [83–87] | 95 [94–96] |
| Max-slowdown swap | 9,4 [9,3–9,5]× | 14,6× (8B) | 53 [50–56] | 89 [87–92] | 74 [68–80] |
| EDF with swap-time slack + re-arm | 9,6 [9,3–10,0]× | 19,5 [17,6–21,5]× (8B) | 29 [28–30] | 102 [100–105] | 86 [84–87] |
| EDF with swap-time slack | 9,3 [8,7–10,0]× | 15,4 [14,1–16,6]× (8B) | 33 [31–36] | 113 [113–114] | 74 [66–82] |
| EDF + re-arm | 9,7 [9,2–10,2]× | 18,0 [16,6–19,3]× (8B) | 35 [29–41] | 102 [98–106] | 84 [82–87] |
| EDF | 9,2 [8,9–9,4]× | 16,3 [14,7–17,8]× (8B) | 33 [31–35] | 125 [108–143] | 64 [61–68] |
| Throughput swap (D84) | 9,0 [8,7–9,3]× | 14,4 [14,4–14,5]× (8B) | 28 [27–30] | 64 [62–67] | 56 [54–59] |
| Throughput swap (D82) | 9,2 [9,2–9,3]× | 17,0 [16,7–17,3]× (8B) | 31 [30–31] | 71 [71–72] | 60 |
| Idle eviction 10 s | 17,7 [16,2–19,2]× | 59,0 [51,5–66,4]× (8B) | 33 [26–39] | 298 [282–314] | 62 |
| Idle eviction 50 s | 40,1 [40,1–40,2]× | 114,8 [114,6–114,9]× (8B) | 211 [210–211] | 427 [426–427] | 16 [15–17] |
<!-- /tabela -->

## 4. Reservas presas: diagnóstico e correção

**O que acontecia (D82, `f14d82-real-r1`, *Max-slowdown swap*).** Para pôr um modelo, a política escolhe vítimas, as
desativa e abre uma *reserva de troca* para o modelo que entra: enquanto ela dura, a memória liberada é dele (D69) e,
com o orçamento de uma troca em voo, nenhuma outra troca começa. A reserva só terminava quando o modelo era ativado, a
fila dele esvaziava ou ao fim do limite de segurança de 120 s. Em `f14d82-real-r1`, as vítimas saíram, mas o modelo
(model_6) não coube; a reserva ficou 120 s e, nesse tempo, nenhuma troca aconteceu: na linha do tempo, de ~150 s a
~270 s não há nenhuma ativação, a GPU fica perto de 130 GB e o controlador vê 5–10 GB livres.

![D82, real, Max-slowdown swap sem re-arm](figs/2026-11-23-desaceleracao-reservas/linha_d82_real_r1_max_slowdown.png)

**Correção (D84, `PRISM_SWAP_REARM=1`).** Cada reserva guarda as suas vítimas. A cada ciclo, se todas estão INACTIVE
(a memória delas já voltou), o modelo ainda não está ativo e ainda tem requisições esperando, a reserva termina na hora
(nota `reservation_rearmed` no registro de decisões), o tempo de espera entre tentativas do modelo é zerado e o mesmo
ciclo pode planejar outra troca para ele. Vale só para as quatro políticas por prazo (`edf`, `lvf`, `loss`, `slowdown`)
com reservas terminadas por evento; desligada por padrão, as execuções antigas não mudam. Código:
`SimpleGlobalPolicy._end_reservations` em `python/sglang/multi_model/scheduling/policy/simple_global.py`; testes
`tests/policy/test_slowdown.py` (`Rearm`).

![D84, real, Max-slowdown swap com re-arm](figs/2026-11-23-desaceleracao-reservas/linha_d84_real_r1_max_slowdown_rearm.png)

Por execução (média das cargas do grupo e das 2 repetições):

<!-- tabela:reservas -->
| política | grupo | reservas que bateram 120 s (por execução) | re-arms (por execução) | s com reserva em voo e o modelo sem caber (por execução) |
| --- | --- | --- | --- | --- |
| Residency-aware VLT + re-arm | com o 32B | 0,00 | 34 | 197 |
| Residency-aware VLT + re-arm | 8B iguais | 0,00 | 23 | 137 |
| Residency-aware VLT | com o 32B | 0,25 | 0 | 287 |
| Residency-aware VLT | 8B iguais | 0,00 | 0 | 144 |
| Max-slowdown swap + re-arm | com o 32B | 0,00 | 31 | 152 |
| Max-slowdown swap + re-arm | 8B iguais | 0,00 | 22 | 63 |
| Max-slowdown swap | com o 32B | 0,50 | 0 | 214 |
| Max-slowdown swap | 8B iguais | 0,00 | 0 | 119 |
| EDF with swap-time slack + re-arm | com o 32B | 0,00 | 28 | 148 |
| EDF with swap-time slack + re-arm | 8B iguais | 0,00 | 24 | 82 |
| EDF with swap-time slack | com o 32B | 0,12 | 0 | 180 |
| EDF with swap-time slack | 8B iguais | 0,00 | 0 | 126 |
| EDF + re-arm | com o 32B | 0,00 | 23 | 173 |
| EDF + re-arm | 8B iguais | 0,00 | 23 | 93 |
| EDF | com o 32B | 0,38 | 0 | 232 |
| EDF | 8B iguais | 0,00 | 0 | 136 |
<!-- /tabela -->

As reservas que batiam os 120 s somem. O tempo com uma reserva em voo e o modelo sem caber cai (com o 32B, 287 → 197 s
na VLT, 214 → 152 s na *Max-slowdown swap*), mas não zera: §5 mostra que esse tempo é quase todo das vítimas
terminando o lote. Os re-arms (22–34 por execução) são em boa parte benignos: disparam no ciclo em que o modelo já cabe
e é ativado (§5).

## 5. Atacar a causa raiz? Teste curto D85

**Hipótese.** A retenção da D69 só impede que *outras ativações* usem a memória liberada; o KV dos residentes
(kvcached) cresce página a página com a memória livre do dispositivo, sem passar pelo escalonador, e poderia tomá-la.

**Mecanismo testado (`PRISM_KV_HOLD`, D85).** A cada ciclo o controlador publica a memória retida por GPU como a sua
reserva no estado do árbitro de memória (`memory_arbiter.GPUMemoryArbiter.set_reservation`), e o crescimento do KV
passa a descontá-la, de dois jeitos:

- **árbitro** (`arbiter`, cara): `PRISM_MEMORY_ARBITER=1` (desligado desde a D5); as checagens de memória dos engines,
  sob lock, já descontam reservas de outros processos.
- **arquivo** (`file`, barata): árbitro desligado; só o cálculo de memória livre do kvcached é trocado
  (`kvcached_patches._apply_hold_file`), lendo a reserva sem lock (cache de 0,2 s).

**Teste:** *Residency-aware VLT* + re-arm em g09 (onde a D84 ainda tinha ~226 s por execução com reserva sem caber),
três braços no mesmo job, 2 repetições. O nível só re-arm da repetição 1 rodou num episódio lento do nó (TPOT p50 89
ms contra 41–43 ms nas outras execuções do mesmo braço, todos os modelos ~2×, uso da GPU 70% contra ~94%; regra 3) e
fica de fora; no lugar dele entram as 2 execuções do mesmo braço na D84 (TPOT normal).

| braço | execuções | ANTT | pior modelo | TTFT p90 (s) | TTFT p99 (s) | TPOT p50 (ms) | desativações | s com reserva sem caber | re-arms | lock do árbitro (s, 15 engines) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sem correção (D82) | 2 | 21,7 [17,4–26,1]× | 37,2× | 148 | 204 | 56,1 | 98 | 277 | 0 | — |
| re-arm (D84 r1, r2 + D85 r2) | 3 | 17,7 [16,2–18,7]× | 30,3× | 113 | 168 | 42,3 | 107 | 231 | 34 | — |
| re-arm + retenção no KV, árbitro | 2 | 18,8 [17,0–20,7]× | 28,9× | 144 | 185 | 46,5 [41,4–51,6] | 112 | 249 | 32 | 252 |
| re-arm + retenção no KV, arquivo | 2 | 16,1 [14,7–17,6]× | 27,4× | 171 | 258 [158–359] | 49,6 | 124 | 196 | 28 | — |

As três ficam dentro da variação entre execuções; o arquivo tem a menor média e a cauda mais instável (p99 158 s e 359
s), o árbitro custa ~2% do tempo dos engines no lock (esperas de até ~1 s). **Diagnóstico:** em cada re-arm, a memória
livre já passava a necessidade do modelo em 14–21 GB (mediana, com e sem retenção; `polyaxon/d85_folga_rearm.py`), e o
modelo era ativado no mesmo ciclo. Em g09 o tempo "com reserva sem caber" é o das vítimas terminando as requisições em
curso, não o KV dos residentes; o caso da D82 em real existe, mas não domina. **Decisão (D85 item 5): fica só o
re-arm**; `PRISM_KV_HOLD` fica no código, desligado, para reproduzir a D85.

## 6. Desaceleração nos resultados com modelos de tamanho igual (F5, F6)

`polyaxon/desaceleracao_iguais.py` recalcula a desaceleração nas campanhas da F5, F6.0, F6.15 e F6.16, só nos níveis
cuja base dedicada cobre as mesmas requisições (C6n14, C1n14 e C1n19 ficam de fora), e compara a ordem por ANTT com a
ordem por SLO de cada fase (tabelas completas em `reports/data/F06/desaceleracao/tabelas.md`).

- **As ordens discordam.** ρ de Spearman entre ANTT e SLO: 0,60 na média da F5 (5 braços), 0,06 na F6.0 (20 braços),
  −0,13 na F6.15 (15 braços), 0,06 na F6.16 (11 braços). Na F6 a *Idle eviction 10 s* é a melhor pelo SLO e a pior
  pela ANTT nas três fases.
- **Diferença pareada contra a *Throughput swap* (mesmo job, IC 95% por bootstrap):** a *Idle eviction 10 s* fica
  +14× de ANTT e +93–100× no pior modelo (F6.0, F6.15). A *Residency-aware VLT* sem preempção fica −0,8× a −2,8× de
  ANTT (IC cruza zero) e −9× a −12× no pior modelo (IC não cruza zero) na F6.15, a fase com 5 repetições.

Isso apoia a troca de métrica da D81 e a escolha da D86: com modelos iguais, a *Residency-aware VLT* já era a que menos
deixava um modelo para trás.

## 7. Conclusões e decisões

1. **O re-arm corrige as reservas presas** (nenhuma reserva bate 120 s) e melhora a ANTT de três das quatro políticas
   por prazo com o 32B, ao custo de 18–46% mais trocas. A *EDF with swap-time slack* não se beneficia.
2. **A causa raiz suposta (KV dos residentes) não é o que domina** na carga testada; as duas retenções no KV não
   mudam o resultado além do ruído. Fica só o re-arm (D85 item 5).
3. **Política que segue: *Residency-aware VLT* + re-arm (D86).** Não é a de menor média (a *Max-slowdown swap* + re-arm
   é), mas é a que melhora a desaceleração sem alongar as caudas, empata com a *Throughput swap* com modelos iguais e,
   na F6.15, já tinha o menor pior modelo. A *Throughput swap* continua a referência.
4. **O padrão do Prism (*Idle eviction 50 s*) é o pior em todas as cargas menos real**, e a visão por SLO das fases
   anteriores favorecia políticas que deixam modelos para trás; os próximos resultados trazem sempre ANTT, pior
   modelo e TTFT p90/p99 ao lado do SLO.

## 8. Limitações

- 2 repetições por carga; com a variação entre execuções (ANTT ±10–30% no mesmo braço), diferenças de ~2× entre
  políticas próximas não são conclusivas. A D85 tem 2–3 execuções por braço.
- A desaceleração usa como denominador o tempo médio de resposta do modelo sozinho com as mesmas requisições
  (`latencia_ded.json`); requisições não atendidas contam até o fim da execução (limite inferior).
- Uma só taxa (4 req/s) nas cargas com o 32B, uma GPU, sem preempção.
- O diagnóstico da D85 vale para g09; em real (onde a D82 mostrou o KV tomando a memória) a retenção no KV não foi
  testada.

## 9. Próximos passos

- **F12 — custo da troca, sem preempção (D86 item 4).** A espera que sobra é das vítimas terminando as requisições em
  curso. O plano (A13) tem quatro mecanismos; sem preempção ficam A13.1 (ativar no evento de memória liberada, sem
  esperar o ciclo de 5 s), A13.2 (controlador orientado a evento) e A13.4 (cancelar a desativação de um modelo pedido
  de novo). A A13.3 (saída parcial da vítima) só serve sem a parte que preempta. Primeiro passo: F12.1, decompor o
  custo da troca nos dados da F6.15 e da D84 (espera pelo ciclo, saída da vítima, liberação da memória, fila do
  carregador, ativação), sem rodar nada novo.
- **Relatório da F14 e gate (F14.10):** ordem das fases seguintes.

## Reprodução

**Código e flags.** Branch `scheduling-research` (trabalho no worktree `f14-no32b`; commits `a188e1e` D84 re-arm, `6a8d02e`
D85 `PRISM_KV_HOLD`). Braços em `polyaxon/f14_suites.sh` (`ENV[<braço>]`): re-arm = `PRISM_SWAP_REARM=1`; *Idle eviction
50 s* = `PRISM_IDLE_THRESHOLD=50` + A1 (`PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30 PRISM_MIN_RESIDENCY=10`); D85
`_HA` = `PRISM_MEMORY_ARBITER=1 PRISM_KV_HOLD=arbiter`, `_HF` = `PRISM_KV_HOLD=file`. Todos com
`PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0 PRISM_CROT_FILE=reports/registro/c_rot_f14.json` e
`PRISM_OVL_DRAIN=3600`.

**Suítes e campanhas.**

```bash
# suítes (exemplo D84, rep 1; D82 e D85 análogos, ver reports/registro/decisoes.md D82/D84/D85)
F14_TAG=D84 F14_REP=1 F14_WORKLOADS="g09 g21 real g09b C1n10 T1" \
  F14_ARMS="A0.1_A1 A0.4 A2.1_S6k2_RA A14.3_S6k2_RA A9.2_S6k2_RA A14.9_RA" F14_EXTRA_ENV="PRISM_OVL_DRAIN=3600" \
  bash polyaxon/f14_suites.sh
F14_TAG=D85 F14_REP=1 F14_WORKLOADS=g09 F14_ARMS="A9.2_S6k2_RA_HF A9.2_S6k2_RA_HA A9.2_S6k2_RA" \
  F14_EXTRA_ENV="PRISM_OVL_DRAIN=3600" bash polyaxon/f14_suites.sh
# driver (submete com no máximo 3 jobs e um de 15 modelos por vez, baixa um por vez, valida)
bash polyaxon/f4_driver_start.sh f14d82   # f14d84, f14d85
```

**Análise.**

```bash
PY=/mnt/scratch/scheduler/opt-env/bin/python
for c in d82 d84 d85; do $PY polyaxon/f14_analysis.py reports/data/F14/$c/analise reports/data/F14/$c/validador/*.csv; done
$PY polyaxon/f14_desaceleracao.py reports/data/F14/d84/desaceleracao.md        # desaceleracao_execucoes.csv
$PY polyaxon/d84_resumo.py reports/data/F14/d84/resumo_d84.md
$PY polyaxon/d82_reservas_presas.py /mnt/scratch/scheduler/prism-raw/F14/d84  # (d82 sem argumento)
$PY polyaxon/d85_compara.py reports/data/F14/d85/compara.md
$PY polyaxon/d85_folga_rearm.py
$PY polyaxon/desaceleracao_iguais.py reports/data/F06/desaceleracao
$PY polyaxon/rel_desaceleracao_reservas.py reports/data/2026-11-23-desaceleracao-reservas \
  reports/figs/2026-11-23-desaceleracao-reservas "reports/2026-11-23 Desaceleração por modelo, reservas presas e re-arm (SGLang).md"
```

Dados brutos em `/mnt/scratch/scheduler/prism-raw/F14/{d82,d84,d85}/<job>/outputs/`; validador em
`reports/data/F14/{d82,d84,d85}/validador/` (150 níveis, todos VALIDA).

**Jobs (Polyaxon, projeto `kunumi/hpc4ai`).**

| campanha | job | uuid |
| --- | --- | --- |
| D82 | f14d82-g09-r1 / r2 | 14d1e3f344c24459b1baa9de9b559456 / 00e1a2328588480fa329faeaa1ea1d91 |
| D82 | f14d82-g21-r1 / r2 | fc10a749a0174e68bd957ad5e5ded2e4 / 8f972f7e69ac4426b54038a3e717d692 |
| D82 | f14d82-g09b-r1 / r2 | 92ae28f6b76f4c3481076bbe9566d8f7 / e1cd978d9ae94f1b8754eef15a0aca20 |
| D82 | f14d82-real-r1 / r2 | b9a2874a238a402f8d8ae8934865af6e / 10d3a7d50c7c4bdf9ffdddf7491f61a4 |
| D82 | f14d82-c1n10-r1 / r2 | 60f793e0f58d4792868c2730152526de / e1c283d01a7b47d1ad1026cf048e7867 |
| D82 | f14d82-t1-r1 / r2 | 980a3c383c164c00be6715b1cd775685 / eac3d0ff3e53445a942f373bb5482582 |
| D84 | f14d84-g09-r1 / r2 | daee076570b7400081ce84d139224b7b / fc161955e4be44b9b9eba931e8b12691 |
| D84 | f14d84-g21-r1 / r2 | 938a757bf3d3408d91ad1b7d2e511a3b / 0a1f9661c5654c699d7b680ca1465d8c |
| D84 | f14d84-g09b-r1 / r2 | 1844b9338ca94cba9b6463ad8796abc4 / 4bf8a74faae94613a2603762d7371f3e |
| D84 | f14d84-real-r1 / r2 | 87de60a056f444629ec286cfab54c5b0 / bca3141ab03b4a7ba8c2c3dfcf621a4e |
| D84 | f14d84-c1n10-r1 / r2 | 4b2f8c84c83944a39527fcf4e5b78f49 / 73518d3c1c8640e0a70001545a266d14 |
| D84 | f14d84-t1-r1 / r2 | ad470a2f720f4919acc2211e72e1f43b / 47cfddc703194f64a9f6c7857267c04c |
| D85 | f14d85-g09-r1 / r2 | b154f5137bcf44b791e7bf42382d8bba / 8c9235d68939446cb3fdfb2bff2c24b9 |

Referências: R22 Themis, R23 Duru, R24 Eyerman e Eeckhout (`reports/registro/referencias.md`). Decisões: D81, D82,
D83, D84, D85, D86 (`reports/registro/decisoes.md`).
