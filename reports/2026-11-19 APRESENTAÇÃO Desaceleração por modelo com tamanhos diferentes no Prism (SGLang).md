# Desaceleração por modelo com tamanhos diferentes numa GPU no Prism, SGLang (2026-11-19)

---

## 1. O problema: tirar um modelo já não garante lugar para outro

- Com modelos do mesmo tamanho, cada modelo que sai da GPU abre exatamente o espaço de um modelo que entra.
- Com tamanhos diferentes isso deixa de valer. O 32B ocupa 61 GB; um 1B ocupa 2,3 GB.
  - Para o 32B entrar, é preciso liberar memória de **vários** modelos pequenos.
  - Enquanto essa memória vai sendo liberada aos poucos, cada pedaço livre é logo ocupado por um modelo pequeno que
    também está esperando e cabe.
  - Resultado possível: o modelo grande espera indefinidamente, mesmo com requisições na fila.
- O caso contrário também acontece: uma política que troca modelos pode tirar o 32B (que demora mais para voltar)
  para trazer um modelo de 1B.

---

## 2. Os modelos

A distribuição de tamanhos é a do próprio artigo do Prism (Tabela 3: 58 modelos), escalada para 15 instâncias.

| Classe de tamanho | No artigo do Prism | Nossos modelos | Pesos | Tempo para trazer à GPU (medido) |
| --- | --- | --- | --- | --- |
| 1–3B | 43 de 58 (74%) | 5 × Llama-3.2-1B + 6 × Llama-3.2-3B | 2,3 / 6,0 GB | 5,4 / 5,8 s |
| 4–8B | 8 de 58 (14%) | Qwen2.5-7B, Llama-3.1-8B | 14,2 / 15,0 GB | 6,6 s |
| 9–30B | 3 de 58 (5%) | Qwen2.5-14B | 27,5 GB | 8,7 s |
| 31–70B | 4 de 58 (7%) | Qwen2.5-32B | 61,0 GB | 11,2 s |

Duas configurações:

| | Com o 32B (15 modelos) | Sem o 32B (14 modelos) |
| --- | --- | --- |
| Pesos somados | 165 GB (1,18× a GPU de 140 GB) | 104 GB (0,74×) |
| Memória para ativar todos (pesos + cache de 4 requisições cada) | ~3,0× a memória livre | ~2,2× a memória livre |
| Modelos que cabem ao mesmo tempo | em média 4–8 (o 32B sozinho ocupa 44% da GPU) | 4–6 |

- "Tempo para trazer à GPU" é a mediana medida da troca completa sem interromper ninguém: a decisão, a saída das
  vítimas (que terminam o lote em execução) e a carga do modelo.
- Sem o 32B os pesos cabem numa GPU, mas cada modelo ativo precisa também de memória para o cache das requisições
  (KV): ainda é preciso trocar modelos o tempo todo, só que com peças de tamanho mais parecido.

---

## 3. Os dados

Tamanhos das requisições tirados do trace de conversas do Azure LLM (produção):

| | Média | Mediana | p90 | Máximo |
| --- | --- | --- | --- | --- |
| Tokens de entrada | 1.149 | 1.024 | 2.738 | 4.096 (teto) |
| Tokens de saída | 215 | 134 | 425 | 1.000 |

- 4 requisições/s no total, chegadas aleatórias (Poisson), 600 s de carga + 300 s de espera pelas respostas: ~2.400
  requisições por execução.
- Todas as políticas de um mesmo cenário rodam no mesmo job, intercaladas, para que a variação de velocidade do nó não
  se confunda com efeito da política.

---

## 4. A métrica: quanto cada modelo ficou mais lento por dividir a GPU

**Desaceleração de um modelo** = tempo médio de resposta das suas requisições **dividindo a GPU** ÷ tempo médio de
resposta **das mesmas requisições, com o modelo sozinho numa GPU**.

- "Tempo de resposta" = da chegada da requisição ao último token.
- "Sozinho" = as execuções de referência em que cada modelo roda sozinho numa GPU, com exatamente as requisições que
  recebe no cenário (já medidas para todos os cenários).
- 1× = tão rápido quanto sozinho. 10× = dez vezes mais lento. O tamanho do modelo sai da conta: cada modelo é comparado
  com ele mesmo, então 5× significa o mesmo para um 1B e para um 32B. O que sobra acima de 1× é o custo de dividir a
  GPU (esperar troca, esperar memória, lote cheio), que é exatamente o que a política decide.

Três números por execução, todos da literatura de escalonamento de recursos compartilhados:

| Medida | O que é | Leitura | Origem |
| --- | --- | --- | --- |
| **ANTT** | média das desacelerações dos modelos | menor é melhor; cada modelo pesa igual, popular ou não | Eyerman e Eeckhout, IEEE Micro 2008 |
| **Hmean** | média harmônica das acelerações (sozinho ÷ dividindo) = 1 / ANTT | maior é melhor; 1 = como sozinho | Luo, Gummaraju e Franklin, ISPASS 2001: "equilibrar vazão e justiça" |
| **Pior modelo** | a maior desaceleração da execução (e qual modelo) | o modelo mais prejudicado | Themis, NSDI 2020: minimizar o máximo |

Exemplo (*Idle eviction 10 s*, cenário uniforme): o 3B mais bem tratado ficou 4,3× mais lento que sozinho; o 32B,
68,7×. ANTT = 19,9×, Hmean = 0,05, pior modelo = 68,7× (o 32B).

- Uma requisição nunca respondida conta como esperando até o fim da execução (um limite inferior do tempo dela).
- Nas tabelas por cenário, cada valor é a média [mínimo–máximo] das repetições daquele cenário.
- Sem o 32B usamos as mesmas referências "sozinho" das cargas com 15 modelos (a taxa de cada modelo muda um pouco sem
  o 32B; limitação declarada).

---

## 5. A popularidade: quem é pedido muda tudo

A demanda se divide entre os modelos por uma lei de potência (a forma usada pelo MuxServe e pelo DeltaZip), ordenada
do maior para o menor modelo ("grandes populares") ou ao contrário ("pequenos populares"), ou pelas frações medidas em
1 milhão de conversas reais (LMSYS-Chat-1M).

% das requisições por classe de tamanho (1–3B / 4–8B / 9–30B / 32B):

| Cenário | Com o 32B | Sem o 32B | O que representa |
| --- | --- | --- | --- |
| **Uniforme** | 73 / 13 / 7 / 7 | 79 / 14 / 7 | referência neutra: só o tamanho difere |
| **Grandes populares, moderado** (expoente 0,9) | 41 / 18 / 14 / 27 | 48 / 25 / 27 | um modelo grande principal e pequenos de apoio |
| **Pequenos populares, moderado** (0,9) | 90 / 6 / 3 / 2 | 92 / 6 / 3 | muitos pequenos, grande raramente usado |
| **Popularidade real** (LMSYS) | 3 / 9 / 84 / 5 | — | o uso real: o 14B, único modelo médio, recebe 84% |
| Grandes populares, extremo (2,1) | 9 / 10 / 15 / 66 | — | o 32B recebe dois terços |
| Pequenos populares, extremo (2,1) | 99 / 1 / 0,3 / 0,2 | — | quase só pequenos |
| Grandes populares com rajadas | 41 / 18 / 14 / 27 | — | pequenos chegam em rajadas (10 s ligados, 20 s desligados) |
| Controle (8 modelos) | 2 × 3B, 3 × 8B, 2 × 14B, 1 × 32B | — | cenário menor das rodadas anteriores |

- **Sem o 32B** rodamos só os três cenários sobrecarregados do meio (com a popularidade real e sem o 32B a GPU não
  fica sobrecarregada).

---

## 6. As políticas

**Linhas de base** (sem adaptação ao tamanho):
- ***Idle eviction 10 s*** — a regra do Prism: um modelo 10 s sem requisições sai da GPU; quem tem fila entra assim
  que couber. Nunca tira um modelo ocupado; não olha o tamanho.
- ***Throughput swap*** — quando um modelo com fila não cabe, tira os que entregam menos tokens por GB se a demanda de
  quem espera for 20% maior; a memória liberada fica retida para ele até entrar.
- ***EDF*** — dá a vez ao modelo cuja requisição mais antiga vence primeiro.
- ***Residency-aware VLT*** — dá a vez ao modelo mais atrasado em relação ao seu prazo, descontando o custo de troca.

**Modificações** (o problema que cada uma ataca):

| Modificação | Sobre | Problema | O que faz |
| --- | --- | --- | --- |
| Reserva de memória (k = 0 / 2) | *Idle eviction 10 s* | o modelo grande pouco pedido nunca volta | quem não cabe e esperou k trocas ganha uma reserva; a memória liberada se acumula para ele (retirada: a regra do Prism fica intocada) |
| *Best-fit victims* | *Throughput swap*, *Residency-aware VLT* | a troca tirava o modelo errado | tira o conjunto de vítimas de menor perda que libera o suficiente |
| Prazo de 2× a troca | EDF, *Residency-aware VLT* | o prazo antigo (5× a carga) era menor que o tempo de troca dos pequenos | as políticas por prazo perseguem 2× o tempo de trazer cada modelo |
| *EDF with swap-time slack* | EDF | a folga ignorava o custo de trazer o modelo | desconta o tempo de troca na folga; só aceita vítima que continua dentro do prazo |
| *Size-aware residency-aware VLT* | *Residency-aware VLT* | cada vítima era comparada sozinha | troca só se o ganho supera a soma dos custos das vítimas |
| *Starvation-aware Throughput swap* | *Throughput swap* | quem entrega pouco por GB nunca era escolhido | o valor de quem espera cresce com a espera; após 5 trocas de espera, troca forçada com as vítimas de menor perda, a GPU segura para ele e proteção depois de entrar |

- Duas campanhas com o 32B: a **primeira** (8 cenários, 2 repetições; EDF e VLT 1 repetição, prazo antigo) e a
  **nova** (as políticas por prazo com o prazo de 2× a troca, as modificações novas e a *Throughput swap* com a
  retenção corrigida; 3 dos 8 cenários prontos, 1 repetição). Comparações entre campanhas ficam entre janelas de tempo
  diferentes (velocidade do nó conferida: estável).

---

## 7. Visão geral: ANTT por cenário

**Com o 32B, primeira campanha:**

<!-- tabela:r12_resumo -->
| Política | Tipo | Uniforme | Grandes populares, moderado | Grandes populares, extremo | Pequenos populares, moderado | Pequenos populares, extremo | Popularidade real | Grandes populares, com rajadas | Controle (8 modelos) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,8 [19,7–19,9]× | 62,3 [57,5–67,0]× | 32,9 [32,5–33,3]× | 12,0× | 3,5× | 9,0× | 37,8 [37,6–38,0]× | 12,4 [12,1–12,7]× |
| Throughput swap | base | 15,5 [15,1–15,8]× | 14,4 [13,7–15,1]× | 33,4 [32,5–34,2]× | 12,6 [11,7–13,5]× | 3,3 [3,3–3,4]× | 9,1 [9,1–9,2]× | 12,3 [12,0–12,6]× | 13,2 [13,0–13,4]× |
| EDF | base | 26,3× | 19,9× | 47,0× | 12,2× | 3,3× | 21,5× | 22,6× | 8,0× |
| Residency-aware VLT | base | 16,4× | 16,5× | 22,1× | 11,3× | 3,5× | 18,3× | 20,7× | 9,4× |
| Idle eviction 10 s + reserva k = 0 | modificada | 50,8 [43,8–57,8]× | 89,3 [88,7–89,8]× | 122,2 [97,8–146,5]× | 16,3 [16,2–16,3]× | 3,6× | 61,0 [59,3–62,8]× | 114,9 [105,3–124,5]× | 11,2 [10,1–12,3]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 43,9 [43,1–44,7]× | 79,4 [65,7–93,0]× | 158,1 [134,0–182,2]× | 21,5 [18,8–24,2]× | 3,6× | 53,3 [48,9–57,6]× | 123,9 [117,3–130,5]× | 11,1 [10,5–11,7]× |
| Throughput swap + Best-fit victims | modificada | 15,1× | 15,5× | 28,5× | 12,6× | 3,4× | 8,9× | 12,7× | 13,8× |
| Residency-aware VLT + Best-fit victims | modificada | 17,8 [16,7–18,9]× | 25,7 [25,0–26,5]× | 32,8 [31,2–34,4]× | 12,1 [11,9–12,2]× | 3,5× | 21,2 [21,1–21,3]× | 25,3 [25,1–25,5]× | 9,8 [9,8–9,9]× |
<!-- /tabela -->

**Com o 32B, campanha nova** (cenários prontos):

<!-- tabela:d76_resumo -->
| Política | Tipo | Uniforme | Grandes populares, moderado | Grandes populares, extremo | Popularidade real | Grandes populares, com rajadas |
| --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,6× | 66,3× | 31,0× | 8,5× | 38,1× |
| Throughput swap | base | 16,0× | 17,1× | 35,2× | 9,0× | 14,5× |
| EDF (prazo 2× troca) | base | — | 27,3× | 28,7× | 20,1× | 18,2× |
| Residency-aware VLT (prazo 2× troca) | base | 15,4× | 23,5× | 33,9× | 24,3× | 23,5× |
| EDF with swap-time slack | modificada | — | 14,0× | 23,3× | 20,4× | 22,3× |
| Size-aware residency-aware VLT | modificada | 15,5× | 25,5× | 28,5× | 17,9× | 30,7× |
| Starvation-aware Throughput swap | modificada | 15,2× | 18,1× | 60,1× | 21,8× | 26,7× |
<!-- /tabela -->

**Sem o 32B:**

<!-- tabela:n32_resumo -->
| Política | Tipo | Uniforme | Grandes populares, moderado | Pequenos populares, moderado |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,0× | 17,8× | 8,2× |
| Throughput swap | base | 9,6× | 9,7× | 8,9× |
| EDF (prazo 2× troca) | base | 13,8× | 11,2× | 8,5× |
| Residency-aware VLT (prazo 2× troca) | base | 11,3× | 10,5× | 9,0× |
| EDF with swap-time slack | modificada | 10,7× | 12,2× | 9,9× |
| Size-aware residency-aware VLT | modificada | 12,1× | 8,9× | 10,3× |
| Starvation-aware Throughput swap | modificada | 9,8× | 8,7× | 8,6× |
<!-- /tabela -->

- A *Idle eviction 10 s* só é a melhor (ou empatada) onde a demanda se concentra em modelos que ficam na GPU
  (popularidade real, pequenos populares). Em todos os outros cenários ela deixa um modelo entre 50× e 170× mais lento
  que sozinho, e é a pior linha de base em grandes populares moderado e com rajadas (38–66×) e, sem o 32B, em
  uniforme e grandes populares (17–18×).
- A *Throughput swap* é a linha de base mais estável: melhor ou quase melhor em uniforme, grandes populares moderado,
  com rajadas e popularidade real; perde em grandes populares extremo e no controle.
- A reserva de memória é a pior política em 7 dos 8 cenários (44× a 158× em cinco deles).

---

## 8. Uniforme (73% das requisições nos 1–3B; 7% no 32B)

<!-- tabela:r12_unif -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,8 [19,7–19,9]× | 0,05 | 68,6 [68,5–68,7]× (32B) | 178 [172–184] | 548 [548–549] | 16,6 [16,2–17,1]× | 19,1 [15,5–22,7]× | 7,7 [6,8–8,6]× | 68,6 [68,5–68,7]× |
| Throughput swap | base | 15,5 [15,1–15,8]× | 0,06 | 72,2 [72,1–72,3]× (32B) | 119 [114–123] | 568 [568–569] | 7,5 [7,3–7,6]× | 15,4 [12,4–18,5]× | 47,3 [46,9–47,6]× | 72,2 [72,1–72,3]× |
| EDF | base | 26,3× | 0,04 | 147,3× (3B) | 124 | 454 | 30,1× | 13,0× | 15,8× | 21,8× |
| Residency-aware VLT | base | 16,4× | 0,06 | 24,2× (32B) | 67 | 211 | 15,8× | 16,9× | 13,6× | 24,2× |
| Idle eviction 10 s + reserva k = 0 | modificada | 50,8 [43,8–57,8]× | 0,02 [0,02–0,02] | 108,0 [106,1–110,0]× (1B/3B) | 229 [224–235] | 363 [356–370] | 57,3 [47,8–66,8]× | 58,5 [58,3–58,7]× | 6,6 [6,2–7,0]× | 8,1 [7,7–8,6]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 43,9 [43,1–44,7]× | 0,02 | 101,2 [83,6–118,9]× (1B) | 207 [201–213] | 306 [284–328] | 51,4 [50,5–52,3]× | 29,2 [23,7–34,7]× | 20,1 [8,2–32,1]× | 14,6 [13,3–15,9]× |
| Throughput swap + Best-fit victims | modificada | 15,1× | 0,07 | 72,1× (32B) | 125 | 568 | 7,3× | 17,6× | 40,0× | 72,1× |
| Residency-aware VLT + Best-fit victims | modificada | 17,8 [16,7–18,9]× | 0,06 [0,05–0,06] | 28,5 [25,8–31,3]× (1B/7B) | 82 [80–83] | 148 [146–151] | 16,9 [16,0–17,8]× | 22,7 [21,1–24,4]× | 20,4 [19,0–21,8]× | 15,3 [13,9–16,6]× |
<!-- /tabela -->

- O custo da *Idle eviction 10 s* é quase todo do 32B (68,6×): ele sai e não volta. Os outros ficam em 8–19×.
- A *Throughput swap* tem a menor média entre as linhas de base (15,5×), mas também abandona o 32B (72×); a *Residency-aware VLT* tem média
  parecida (16,4×) e o pior modelo mais baixo de todas (24×): a mais equilibrada.
- A reserva tira o 32B do fundo (8×) e joga os pequenos para 51–57×.

**Campanha nova** (interrompida: EDF e *EDF with swap-time slack* não rodaram neste cenário):

<!-- tabela:d76_unif -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,6× | 0,05 | 67,6× (32B) | 184 | 543 | 17,2× | 15,0× | 7,0× | 67,6× |
| Throughput swap | base | 16,0× | 0,06 | 31,5× (32B) | 92 | 227 | 12,4× | 24,1× | 24,2× | 31,5× |
| Residency-aware VLT (prazo 2× troca) | base | 15,4× | 0,06 | 29,1× (1B) | 61 | 125 | 15,3× | 15,2× | 18,4× | 13,7× |
| Size-aware residency-aware VLT | modificada | 15,5× | 0,06 | 23,4× (1B) | 69 | 104 | 14,7× | 19,1× | 18,7× | 14,1× |
| Starvation-aware Throughput swap | modificada | 15,2× | 0,07 | 23,2× (7B) | 75 | 114 | 14,2× | 22,5× | 16,3× | 10,0× |
<!-- /tabela -->

- Todas as políticas que trocam ficam em 15–16×; a *Throughput swap* agora deixa o 32B a 31× (não 72×), e as
  modificações novas não mudam a média.

> **Nota do apresentador:** a média sozinha engana pouco aqui; o que separa as políticas é o pior modelo.

---

## 9. Grandes populares, moderado (40% nos 1–3B; 26% no 32B)

**Primeira campanha:**

<!-- tabela:r12_g09 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 62,3 [57,5–67,0]× | 0,02 | 167,9 [160,7–175,0]× (3B) | 408 [375–441] | 614 [609–618] | 68,5 [61,3–75,7]× | 35,3 [31,1–39,5]× | 106,6 [105,8–107,5]× | 3,6 [3,4–3,7]× |
| Throughput swap | base | 14,4 [13,7–15,1]× | 0,07 [0,07–0,07] | 57,3 [54,3–60,3]× (32B) | 434 [417–451] | 581 [540–622] | 7,6 [6,6–8,6]× | 21,7 [21,6–21,8]× | 32,3 [29,3–35,3]× | 57,3 [54,3–60,3]× |
| EDF | base | 19,9× | 0,05 | 44,1× (3B) | 244 | 299 | 19,7× | 16,8× | 15,3× | 33,3× |
| Residency-aware VLT | base | 16,5× | 0,06 | 30,2× (8B) | 142 | 206 | 13,8× | 27,2× | 18,9× | 22,2× |
| Idle eviction 10 s + reserva k = 0 | modificada | 89,3 [88,7–89,8]× | 0,01 | 166,5 [145,5–187,4]× (1B/3B) | 394 [392–395] | 583 [544–621] | 109,2 [102,7–115,7]× | 61,0 [27,6–94,5]× | 12,6 [9,2–16,0]× | 2,8 [2,5–3,1]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 79,4 [65,7–93,0]× | 0,01 | 163,8 [131,1–196,6]× (1B) | 341 [288–394] | 490 [426–554] | 89,2 [71,5–107,0]× | 97,1 [91,1–103,2]× | 10,3 [6,0–14,7]× | 4,4 [3,0–5,9]× |
| Throughput swap + Best-fit victims | modificada | 15,5× | 0,06 | 69,3× (14B) | 452 | 611 | 7,1× | 13,5× | 69,3× | 58,9× |
| Residency-aware VLT + Best-fit victims | modificada | 25,7 [25,0–26,5]× | 0,04 | 47,7 [43,3–52,1]× (1B) | 148 [145–151] | 227 [205–248] | 24,6 [23,9–25,3]× | 33,8 [29,8–37,7]× | 35,9 [33,9–37,8]× | 12,7 [10,3–15,0]× |
<!-- /tabela -->

**Campanha nova:**

<!-- tabela:d76_g09 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 66,3× | 0,02 | 172,0× (3B) | 443 | 624 | 74,5× | 31,3× | 109,3× | 3,5× |
| Throughput swap | base | 17,1× | 0,06 | 26,1× (7B) | 127 | 220 | 15,7× | 21,6× | 20,8× | 19,9× |
| EDF (prazo 2× troca) | base | 27,3× | 0,04 | 58,2× (1B) | 216 | 292 | 27,3× | 34,0× | 11,8× | 30,0× |
| Residency-aware VLT (prazo 2× troca) | base | 23,5× | 0,04 | 35,8× (3B) | 118 | 169 | 24,8× | 23,2× | 24,2× | 9,9× |
| EDF with swap-time slack | modificada | 14,0× | 0,07 | 38,7× (32B) | 305 | 450 | 11,8× | 15,3× | 11,8× | 38,7× |
| Size-aware residency-aware VLT | modificada | 25,5× | 0,04 | 56,6× (1B) | 135 | 197 | 24,4× | 36,2× | 30,4× | 11,4× |
| Starvation-aware Throughput swap | modificada | 18,1× | 0,06 | 28,7× (3B) | 108 | 141 | 16,9× | 24,0× | 23,3× | 15,0× |
<!-- /tabela -->

- O cenário mais difícil para a *Idle eviction 10 s* (62–66×): o 32B fica na GPU (3,5×), e o 14B (107×) e os 3B
  (até 172×) quase não voltam.
- A *Throughput swap* reduz a média a 14–17×, espalhando o custo: nenhum modelo passa de 26× na campanha nova.
- Na campanha nova, a *EDF with swap-time slack* tem a menor média (14,0×), à custa do 32B (39×); a *Starvation-aware
  Throughput swap* fica perto da *Throughput swap* (18,1× contra 17,1×).

---

## 10. Grandes populares, extremo (9% nos 1–3B; 67% no 32B)

**Primeira campanha:**

<!-- tabela:r12_g21 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 32,9 [32,5–33,3]× | 0,03 | 151,2 [150,6–151,7]× (7B) | 314 [314–315] | 599 [599–600] | 16,0× | 92,8 [89,5–96,1]× | 129,4 [129,2–129,5]× | 2,4 [2,3–2,5]× |
| Throughput swap | base | 33,4 [32,5–34,2]× | 0,03 | 203,9 [198,6–209,1]× (1B) | 232 [204–260] | 265 [229–300] | 36,5 [35,6–37,5]× | 28,0 [26,3–29,8]× | 26,1 [25,7–26,5]× | 16,4 [13,9–18,9]× |
| EDF | base | 47,0× | 0,02 | 82,8× (7B) | 210 | 308 | 52,0× | 44,2× | 30,9× | 14,1× |
| Residency-aware VLT | base | 22,1× | 0,05 | 54,6× (1B) | 167 | 181 | 22,7× | 19,7× | 27,1× | 15,3× |
| Idle eviction 10 s + reserva k = 0 | modificada | 122,2 [97,8–146,5]× | 0,01 | 266,2 [213,0–319,3]× (1B) | 198 [137–259] | 482 [373–592] | 143,0 [117,2–168,8]× | 119,4 [79,5–159,3]× | 18,1 [16,0–20,3]× | 2,3 [2,1–2,4]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 158,1 [134,0–182,2]× | 0,01 | 335,1 [249,9–420,4]× (1B) | 222 [196–248] | 570 [568–573] | 191,3 [160,1–222,4]× | 124,5 [113,9–135,2]× | 15,8 [13,9–17,7]× | 2,4 [2,3–2,5]× |
| Throughput swap + Best-fit victims | modificada | 28,5× | 0,04 | 180,2× (1B) | 306 | 341 | 29,9× | 24,9× | 29,1× | 20,2× |
| Residency-aware VLT + Best-fit victims | modificada | 32,8 [31,2–34,4]× | 0,03 | 100,6 [87,7–113,5]× (1B) | 181 [167–196] | 198 [189–206] | 36,4 [34,4–38,4]× | 24,3 [23,2–25,4]× | 29,0 [28,5–29,5]× | 13,6 [12,9–14,3]× |
<!-- /tabela -->

**Campanha nova:**

<!-- tabela:d76_g21 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 31,0× | 0,03 | 151,0× (7B) | 316 | 603 | 14,2× | 88,5× | 130,1× | 2,2× |
| Throughput swap | base | 35,2× | 0,03 | 189,9× (1B) | 152 | 184 | 38,4× | 31,8× | 31,2× | 10,6× |
| EDF (prazo 2× troca) | base | 28,7× | 0,03 | 65,8× (1B) | 331 | 366 | 33,6× | 6,9× | 27,6× | 20,4× |
| Residency-aware VLT (prazo 2× troca) | base | 33,9× | 0,03 | 114,8× (1B) | 169 | 184 | 39,4× | 17,4× | 26,9× | 13,3× |
| EDF with swap-time slack | modificada | 23,3× | 0,04 | 110,3× (14B) | 199 | 554 | 17,7× | 19,0× | 110,3× | 6,4× |
| Size-aware residency-aware VLT | modificada | 28,5× | 0,04 | 67,5× (1B) | 171 | 193 | 30,8× | 24,3× | 27,1× | 13,9× |
| Starvation-aware Throughput swap | modificada | 60,1× | 0,02 | 140,0× (1B) | 179 | 382 | 68,0× | 41,4× | 60,6× | 10,5× |
<!-- /tabela -->

- Com o 32B dominando, a *Idle eviction 10 s* o mantém a ~2× e deixa os médios para trás: 4–8B a ~90× (o 7B a
  151×) e o 14B a 130×.
- A *Throughput swap* não ajuda (33–35×): um 1B chega a 190–204×.
- As melhores são as políticas por prazo: *Residency-aware VLT* na primeira campanha (22,1×) e *EDF with swap-time
  slack* na nova (23,3×). A *Starvation-aware Throughput swap* é a pior da campanha nova (60,1×).

---

## 11. Grandes populares, com rajadas (43% nos 1–3B, em rajadas; 27% no 32B)

<!-- tabela:r12_g09b -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 37,8 [37,6–38,0]× | 0,03 | 120,6 [120,5–120,7]× (14B) | 307 [304–311] | 603 [603–604] | 33,6 [33,3–33,8]× | 36,9 [36,9–37,0]× | 120,6 [120,5–120,7]× | 3,5 [3,4–3,5]× |
| Throughput swap | base | 12,3 [12,0–12,6]× | 0,08 | 58,8 [55,3–62,2]× (32B) | 435 [408–461] | 583 [556–610] | 7,7 [7,5–7,9]× | 10,1 [8,8–11,3]× | 20,5 [16,5–24,5]× | 58,8 [55,3–62,2]× |
| EDF | base | 22,6× | 0,04 | 52,8× (1B) | 92 | 179 | 23,8× | 20,3× | 24,8× | 11,4× |
| Residency-aware VLT | base | 20,7× | 0,05 | 36,4× (1B) | 95 | 122 | 21,8× | 20,7× | 14,8× | 14,8× |
| Idle eviction 10 s + reserva k = 0 | modificada | 114,9 [105,3–124,5]× | 0,01 | 237,9 [181,3–294,5]× (1B) | 402 [370–434] | 566 [546–586] | 138,7 [122,4–154,9]× | 90,3 [72,6–108,1]× | 14,7 [13,7–15,8]× | 2,4 [2,3–2,5]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 123,9 [117,3–130,5]× | 0,01 | 233,7 [230,6–236,9]× (1B/3B) | 401 [391–412] | 619 [579–659] | 160,9 [152,7–169,2]× | 24,7 [19,2–30,1]× | 36,4 [33,5–39,3]× | 3,1 [2,8–3,4]× |
| Throughput swap + Best-fit victims | modificada | 12,7× | 0,08 | 59,2× (32B) | 434 | 587 | 8,8× | 10,3× | 13,5× | 59,2× |
| Residency-aware VLT + Best-fit victims | modificada | 25,3 [25,1–25,5]× | 0,04 | 46,3 [44,8–47,8]× (1B) | 107 [106–108] | 159 [153–164] | 27,6 [27,5–27,6]× | 22,0 [17,7–26,4]× | 21,3 [16,9–25,7]× | 10,9 [9,8–12,0]× |
<!-- /tabela -->

- Igual ao moderado: a *Idle eviction 10 s* deixa o 14B a 121×; a *Throughput swap* é a melhor (12,3×), com o custo
  concentrado no 32B (59×).

**Campanha nova:**

<!-- tabela:d76_g09b -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 38,1× | 0,03 | 120,6× (14B) | 304 | 604 | 33,9× | 37,2× | 120,6× | 3,5× |
| Throughput swap | base | 14,5× | 0,07 | 22,4× (8B) | 75 | 105 | 13,1× | 21,4× | 20,2× | 10,7× |
| EDF (prazo 2× troca) | base | 18,2× | 0,05 | 31,1× (1B) | 97 | 166 | 17,6× | 20,7× | 27,1× | 11,7× |
| Residency-aware VLT (prazo 2× troca) | base | 23,5× | 0,04 | 41,9× (1B) | 116 | 196 | 25,2× | 20,7× | 18,5× | 15,2× |
| EDF with swap-time slack | modificada | 22,3× | 0,04 | 59,6× (3B) | 87 | 163 | 25,4× | 11,1× | 21,5× | 11,6× |
| Size-aware residency-aware VLT | modificada | 30,7× | 0,03 | 71,2× (1B) | 105 | 175 | 34,0× | 31,2× | 16,1× | 8,4× |
| Starvation-aware Throughput swap | modificada | 26,7× | 0,04 | 63,3× (1B) | 114 | 172 | 28,8× | 20,8× | 32,1× | 9,7× |
<!-- /tabela -->

- A *Throughput swap* continua a melhor (14,5×). Aqui a *EDF with swap-time slack* **piora** a EDF (22,3× contra
  18,2×; pior modelo 60×, um 3B): o ganho dela não se repete com rajadas.

---

## 12. Pequenos populares, moderado (89% nos 1–3B; 2% no 32B)

<!-- tabela:r12_p09 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 12,0× | 0,08 | 70,4 [70,4–70,5]× (32B) | 1 | 387 [387–387] | 6,7× | 11,2 [11,1–11,2]× | 12,8 [12,7–12,9]× | 70,4 [70,4–70,5]× |
| Throughput swap | base | 12,6 [11,7–13,5]× | 0,08 [0,07–0,09] | 55,9 [35,3–76,4]× (32B) | 9 [7–12] | 306 [194–417] | 7,3 [7,0–7,6]× | 19,9 [19,6–20,3]× | 13,7 [10,5–16,8]× | 55,9 [35,3–76,4]× |
| EDF | base | 12,2× | 0,08 | 22,8× (7B) | 30 | 77 | 11,0× | 18,6× | 14,3× | 10,9× |
| Residency-aware VLT | base | 11,3× | 0,09 | 13,2× (3B) | 30 | 61 | 11,0× | 11,5× | 12,8× | 13,0× |
| Idle eviction 10 s + reserva k = 0 | modificada | 16,3 [16,2–16,3]× | 0,06 | 28,3× (1B/7B) | 55 [53–56] | 109 [106–113] | 15,3 [15,0–15,6]× | 23,9 [22,2–25,6]× | 20,5 [20,1–20,9]× | 7,7 [7,6–7,7]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 21,5 [18,8–24,2]× | 0,05 [0,04–0,05] | 50,1 [33,6–66,7]× (7B) | 68 [62–74] | 197 [150–244] | 19,3 [17,7–21,0]× | 41,4 [28,7–54,2]× | 17,2 [12,0–22,3]× | 9,2 [7,5–10,9]× |
| Throughput swap + Best-fit victims | modificada | 12,6× | 0,08 | 35,9× (32B) | 11 | 200 | 7,5× | 26,0× | 17,7× | 35,9× |
| Residency-aware VLT + Best-fit victims | modificada | 12,1 [11,9–12,2]× | 0,08 | 16,3 [15,5–17,0]× (7B/14B) | 34 [33–35] | 61 [58–65] | 11,6 [11,3–12,0]× | 15,2 [13,7–16,7]× | 13,2 [10,9–15,5]× | 9,0 [8,2–9,8]× |
<!-- /tabela -->

- As linhas de base ficam entre 11× e 13× na média (a reserva, 16–21×); a diferença está no pior modelo. A *Idle eviction 10 s* e a
  *Throughput swap* deixam o 32B a 56–70×; a *Residency-aware VLT* mantém todos os modelos entre 11× e 13×.

---

## 13. Pequenos populares, extremo (99% nos 1–3B; 9 requisições no 32B)

<!-- tabela:r12_p21 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 3,5× | 0,28 | 6,4 [6,4–6,5]× (14B) | 0 | 6 | 3,2× | 4,0 [3,9–4,0]× | 6,4 [6,4–6,5]× | 3,6 [3,5–3,6]× |
| Throughput swap | base | 3,3 [3,3–3,4]× | 0,30 [0,30–0,30] | 6,9 [6,8–7,0]× (7B/14B) | 0 | 7 [7–7] | 2,7 [2,7–2,7]× | 4,7 [4,3–5,1]× | 6,7 [6,6–6,8]× | 4,3 [4,0–4,6]× |
| EDF | base | 3,3× | 0,30 | 5,6× (14B) | 0 | 13 | 2,9× | 4,3× | 5,6× | 3,7× |
| Residency-aware VLT | base | 3,5× | 0,29 | 7,0× (7B) | 2 | 13 | 3,0× | 5,2× | 5,6× | 3,9× |
| Idle eviction 10 s + reserva k = 0 | modificada | 3,6× | 0,28 | 5,8 [5,7–5,8]× (3B) | 0 | 10 | 3,6× | 4,1 [4,0–4,3]× | 3,7 [3,6–3,7]× | 3,2 [3,0–3,3]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 3,6× | 0,28 | 5,7 [5,6–5,7]× (14B) | 0 | 7 [6–7] | 3,3× | 4,2× | 5,7 [5,6–5,7]× | 3,6 [3,5–3,6]× |
| Throughput swap + Best-fit victims | modificada | 3,4× | 0,30 | 7,3× (14B) | 0 | 9 | 2,8× | 4,4× | 7,3× | 4,0× |
| Residency-aware VLT + Best-fit victims | modificada | 3,5× | 0,29 | 5,5× (14B) | 0 | 14 | 3,2× | 4,3 [4,2–4,3]× | 5,5× | 3,1× |
<!-- /tabela -->

- Fácil para todas (3,3–3,6×, pior modelo ≤ 7,3×): quase toda a demanda cai em modelos pequenos que ficam na GPU.

---

## 14. Popularidade real (84% no 14B; 4% no 32B)

**Primeira campanha:**

<!-- tabela:r12_real -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 9,0× | 0,11 | 53,8 [53,7–53,8]× (32B) | 1 | 390 | 6,4× | 4,4× | 2,6× | 53,8 [53,7–53,8]× |
| Throughput swap | base | 9,1 [9,1–9,2]× | 0,11 | 22,6 [22,0–23,2]× (3B) | 29 [29–29] | 99 [98–100] | 9,4 [9,3–9,5]× | 8,1 [7,9–8,2]× | 4,2 [4,1–4,3]× | 13,0 [12,8–13,1]× |
| EDF | base | 21,5× | 0,05 | 115,8× (1B) | 46 | 141 | 23,8× | 19,6× | 7,2× | 14,7× |
| Residency-aware VLT | base | 18,3× | 0,05 | 33,1× (3B) | 45 | 85 | 20,9× | 14,6× | 9,1× | 5,8× |
| Idle eviction 10 s + reserva k = 0 | modificada | 61,0 [59,3–62,8]× | 0,02 | 134,4 [133,6–135,2]× (3B) | 16 [14–19] | 306 [302–310] | 69,8 [67,3–72,3]× | 70,7 [70,2–71,1]× | 2,6 [2,5–2,6]× | 3,4 [3,1–3,6]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 53,3 [48,9–57,6]× | 0,02 | 95,3 [86,0–104,5]× (1B/3B) | 23 [16–29] | 207 [172–241] | 63,7 [59,0–68,4]× | 41,3 [36,9–45,7]× | 2,6 [2,5–2,7]× | 13,3 [8,4–18,2]× |
| Throughput swap + Best-fit victims | modificada | 8,9× | 0,11 | 22,4× (32B) | 97 | 189 | 8,3× | 5,5× | 8,6× | 22,4× |
| Residency-aware VLT + Best-fit victims | modificada | 21,2 [21,1–21,3]× | 0,05 | 47,5 [47,4–47,6]× (3B) | 61 [58–64] | 103 | 24,6 [24,5–24,7]× | 15,2 [14,9–15,5]× | 10,6 [10,4–10,9]× | 6,4 [6,2–6,5]× |
<!-- /tabela -->

**Campanha nova:**

<!-- tabela:d76_real -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 8,5× | 0,12 | 59,5× (32B) | 1 | 441 | 5,4× | 3,0× | 2,5× | 59,5× |
| Throughput swap | base | 9,0× | 0,11 | 23,2× (3B) | 28 | 97 | 9,3× | 8,2× | 4,0× | 12,7× |
| EDF (prazo 2× troca) | base | 20,1× | 0,05 | 66,2× (3B) | 46 | 96 | 23,4× | 13,3× | 7,9× | 9,3× |
| Residency-aware VLT (prazo 2× troca) | base | 24,3× | 0,04 | 42,1× (3B) | 46 | 114 | 27,6× | 23,3× | 7,6× | 6,4× |
| EDF with swap-time slack | modificada | 20,4× | 0,05 | 52,4× (3B) | 39 | 104 | 23,9× | 14,0× | 6,9× | 8,1× |
| Size-aware residency-aware VLT | modificada | 17,9× | 0,06 | 63,6× (3B) | 89 | 103 | 20,5× | 10,3× | 14,6× | 6,9× |
| Starvation-aware Throughput swap | modificada | 21,8× | 0,05 | 47,7× (3B) | 60 | 117 | 25,5× | 14,9× | 9,4× | 7,2× |
<!-- /tabela -->

- O 14B, que recebe quase tudo, fica a 2,5–4× na *Idle eviction 10 s* e na *Throughput swap* (7–15× nas
  políticas por prazo).
- *Idle eviction 10 s* e *Throughput swap* empatam na média (8,5–9,1×), mas a primeira deixa o 32B a 54–60× e a
  segunda espalha o custo (pior modelo 23×).
- As políticas por prazo e as modificações novas ficam em 18–24× (a reserva, 53–61×): trocam demais quando um
  único modelo concentra a demanda.

---

## 15. Controle (8 modelos)

<!-- tabela:r12_c10 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 12,4 [12,1–12,7]× | 0,08 | 50,0× (32B) | 158 | 564 | 7,6 [7,2–8,1]× | 6,8 [6,4–7,3]× | 6,7× | 50,0× |
| Throughput swap | base | 13,2 [13,0–13,4]× | 0,08 | 54,9 [54,9–55,0]× (32B) | 192 | 599 | 6,1 [3,8–8,4]× | 5,5 [5,3–5,7]× | 11,0 [7,5–14,5]× | 54,9 [54,9–55,0]× |
| EDF | base | 8,0× | 0,13 | 10,6× (8B) | 44 | 76 | 6,8× | 9,8× | 7,2× | 6,4× |
| Residency-aware VLT | base | 9,4× | 0,11 | 12,2× (14B) | 48 | 87 | 8,3× | 10,0× | 10,7× | 7,2× |
| Idle eviction 10 s + reserva k = 0 | modificada | 11,2 [10,1–12,3]× | 0,09 [0,08–0,10] | 13,6 [13,1–14,1]× (8B) | 66 [61–72] | 104 [92–115] | 10,9 [9,5–12,2]× | 12,6 [11,3–13,9]× | 12,2 [11,1–13,3]× | 5,8 [5,4–6,1]× |
| Idle eviction 10 s + reserva k = 2 | modificada | 11,1 [10,5–11,7]× | 0,09 [0,09–0,10] | 16,6 [14,7–18,5]× (3B/8B) | 65 [62–69] | 107 [105–109] | 11,6 [11,5–11,7]× | 12,3 [10,8–13,7]× | 11,4 [11,3–11,5]× | 5,9 [5,2–6,7]× |
| Throughput swap + Best-fit victims | modificada | 13,8× | 0,07 | 55,3× (32B) | 195 | 601 | 4,4× | 5,9× | 14,2× | 55,3× |
| Residency-aware VLT + Best-fit victims | modificada | 9,8 [9,8–9,9]× | 0,10 | 15,3 [14,6–16,0]× (8B) | 50 [48–51] | 81 [80–82] | 8,2 [7,5–9,0]× | 12,7 [12,2–13,2]× | 9,3 [8,9–9,7]× | 5,5 [5,0–6,0]× |
<!-- /tabela -->

- Com menos modelos, as políticas por prazo são as melhores (EDF 8,0×, *Residency-aware VLT* 9,4×) e as mais
  equilibradas (pior modelo 10,6–12,2×). *Idle eviction 10 s* e *Throughput swap* deixam o 32B a 50–55×.

---

## 16. Sem o 32B: uniforme

<!-- tabela:n32_unif -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,0× | 0,06 | 92,1× (7B) | 73 | 385 | 10,5× | 51,9× | 19,5× |
| Throughput swap | base | 9,6× | 0,10 | 17,4× (8B) | 31 | 68 | 8,1× | 15,8× | 14,5× |
| EDF (prazo 2× troca) | base | 13,8× | 0,07 | 36,7× (1B) | 43 | 118 | 14,6× | 12,1× | 8,4× |
| Residency-aware VLT (prazo 2× troca) | base | 11,3× | 0,09 | 18,2× (1B) | 35 | 65 | 11,1× | 11,7× | 12,4× |
| EDF with swap-time slack | modificada | 10,7× | 0,09 | 15,5× (1B) | 30 | 85 | 10,6× | 11,0× | 10,6× |
| Size-aware residency-aware VLT | modificada | 12,1× | 0,08 | 25,0× (1B) | 36 | 54 | 13,7× | 6,5× | 5,8× |
| Starvation-aware Throughput swap | modificada | 9,8× | 0,10 | 14,2× (7B) | 33 | 67 | 8,7× | 14,1× | 13,7× |
<!-- /tabela -->

- A *Idle eviction 10 s* deixa o 7B a 92×; *Throughput swap* e *Starvation-aware Throughput swap* ficam em 9,6–9,8×,
  com o pior modelo abaixo de 18×.

---

## 17. Sem o 32B: grandes populares, moderado

<!-- tabela:n32_g09 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,8× | 0,06 | 91,6× (3B) | 39 | 312 | 20,9× | 6,3× | 6,8× |
| Throughput swap | base | 9,7× | 0,10 | 19,4× (7B) | 37 | 62 | 8,7× | 15,4× | 9,7× |
| EDF (prazo 2× troca) | base | 11,2× | 0,09 | 22,3× (1B) | 39 | 84 | 11,2× | 10,1× | 12,7× |
| Residency-aware VLT (prazo 2× troca) | base | 10,5× | 0,10 | 14,9× (14B) | 42 | 64 | 9,5× | 13,8× | 14,9× |
| EDF with swap-time slack | modificada | 12,2× | 0,08 | 25,4× (1B) | 44 | 80 | 11,3× | 16,8× | 13,2× |
| Size-aware residency-aware VLT | modificada | 8,9× | 0,11 | 13,3× (1B) | 25 | 50 | 9,1× | 8,8× | 7,1× |
| Starvation-aware Throughput swap | modificada | 8,7× | 0,12 | 16,5× (7B) | 37 | 66 | 7,7× | 13,0× | 11,1× |
<!-- /tabela -->

- A *Starvation-aware Throughput swap* (8,7×) e a *Size-aware residency-aware VLT* (8,9×) são as melhores; a
  *Idle eviction 10 s* deixa um 3B a 92×.

---

## 18. Sem o 32B: pequenos populares, moderado

<!-- tabela:n32_p09 -->
| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 8,2× | 0,12 | 15,0× (7B) | 0 | 43 | 6,9× | 13,4× | 12,2× |
| Throughput swap | base | 8,9× | 0,11 | 14,6× (8B) | 1 | 42 | 7,8× | 13,7× | 11,6× |
| EDF (prazo 2× troca) | base | 8,5× | 0,12 | 11,2× (3B) | 12 | 27 | 8,5× | 8,6× | 7,6× |
| Residency-aware VLT (prazo 2× troca) | base | 9,0× | 0,11 | 12,2× (3B) | 18 | 37 | 9,2× | 8,2× | 8,3× |
| EDF with swap-time slack | modificada | 9,9× | 0,10 | 19,1× (3B) | 15 | 91 | 10,4× | 8,4× | 7,7× |
| Size-aware residency-aware VLT | modificada | 10,3× | 0,10 | 16,0× (1B) | 27 | 59 | 11,3× | 6,4× | 6,0× |
| Starvation-aware Throughput swap | modificada | 8,6× | 0,12 | 14,1× (8B) | 0 | 40 | 7,4× | 13,5× | 11,7× |
<!-- /tabela -->

- Todas entre 8× e 10×; a *Idle eviction 10 s* é a melhor (8,2×). Com a demanda nos pequenos, há pouco a decidir.

---

## 19. Conclusões

1. **Medindo a desaceleração de cada modelo, a regra do Prism (*Idle eviction 10 s*) só funciona quando a demanda se
   concentra em modelos que ficam na GPU.** Nos cenários com um modelo grande popular sem ser dominante, ela deixa
   modelos 100–170× mais lentos que sozinhos e tem as piores médias (38–66×).
2. **A *Throughput swap* é a linha de base mais estável**, mas desiste do 32B quando ele é pouco pedido (55–72×) e
   não resolve o cenário em que o 32B domina (33–35×).
3. **As políticas por prazo são as mais equilibradas** (pior modelo mais baixo em uniforme, pequenos populares e
   controle) e as melhores quando o 32B domina, mas trocam demais quando um único modelo concentra a demanda
   (popularidade real: 18–24×).
4. **A reserva de memória é a pior política em 7 dos 8 cenários** (44–158× nos cinco mais carregados): tira o 32B
   do fundo e joga os pequenos para lá.
5. **Nenhuma modificação nova ganha em geral.** A *EDF with swap-time slack* melhora a EDF em grandes populares
   moderado e extremo (27→14×, 29→23×), empata na popularidade real e piora com rajadas (18→22×); a
   *Starvation-aware Throughput swap* ajuda sem o 32B (8,7–9,8×) e piora com ele (extremo 60×, real 22×).

> **Nota do apresentador:** a métrica de desaceleração confirma a leitura anterior (a fome muda de lado), mas mostra
> também quanto: o modelo abandonado não fica "a 0%", fica 50–200× mais lento que sozinho.

---

## 20. Próximos passos

- A campanha nova com o 32B foi interrompida (D81) com 5 cenários (o uniforme sem as duas EDF): não será completada.
- Adotar a desaceleração (ANTT, com o pior modelo ao lado) como métrica-alvo das próximas políticas.
- Registrar as referências (Eyerman e Eeckhout 2008; Luo et al. 2001; Themis 2020) depois de ler os textos originais.

---

## Apêndice: reprodução

| Nome nesta apresentação | Código interno | Variáveis de ambiente (além das comuns) |
| --- | --- | --- |
| Idle eviction 10 s | A0.2+A1 | `PRISM_IDLE_THRESHOLD=10 PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30 PRISM_MIN_RESIDENCY=10` |
| Throughput swap | A0.4 (retenção D69; vazamento P18 corrigido na D75) | `PRISM_EVICTION=throughput PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0` + A1 |
| EDF / Residency-aware VLT (prazo antigo) | A2.1 / A9.2 (S3 kA=5) | `PRISM_EVICTION=edf` / `PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1`, `PRISM_OVL_SLO_SPEC=S3:kA=5,kD=5` + A1 |
| EDF / Residency-aware VLT (prazo 2× troca) | A2.1 / A9.2 (S6 kR=2) | as mesmas com `PRISM_OVL_SLO_SPEC=S6:kR=2,kD=5` |
| EDF with swap-time slack | A14.3 | EDF + `PRISM_EDF_COST_AWARE=1`, S6 kR=2 |
| Size-aware residency-aware VLT | A14.2 | VLT + `PRISM_LVF_SIZE_AWARE=1`, S6 kR=2 |
| Reserva de memória k = 0 / 2 | A14.5 (retirada, D80) | Idle eviction 10 s + `PRISM_RESERVE=1 PRISM_RESERVE_KF=0` (ou `2`) |
| Best-fit victims | A14.6 | `PRISM_VICTIM_BESTFIT=1` |
| Starvation-aware Throughput swap | A14.8 versão final (v3, D79) | Throughput swap + `PRISM_SWAP_AGING=hrrn PRISM_SWAP_STARVE_S=5` |
| Sem o 32B | mistura `mix15p` sem o Qwen2.5-32B (D77) | `PRISM_H_WORKLOADS=polyaxon/configs/h_workloads_no32b.json` |

- Jobs (Polyaxon `kunumi/hpc4ai`): primeira campanha `f14p-{g09,g21,real}-r1b`, `f14p-{unif,p09,p21,g09b,c10}-r1`,
  `f14p-*-r2`; campanha nova `f14d76-{g09,g21,real,g09b}-r1` e
  `f14d76-unif-r1` (parado na 6.ª de 7 políticas; as 5 completas são válidas); sem o 32B `f14n32-{g09,unif,p09}-r1`,
  `f14n32v3-r1`.
- Referências "sozinho": `reports/registro/latencia_ded.json` (`servico_medio_s`, bases dedicadas `f14p-ded-*`,
  `polyaxon/iso_dedicated.py`).
- Análise: `polyaxon/f14_analysis.py` (extração dos níveis) e
  `/mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_desaceleracao.py reports/data/F14/apresentacao/desaceleracao.md "<esta apresentação>.md"`
  (preenche as tabelas entre os marcadores; dados por execução e por modelo em
  `reports/data/F14/apresentacao/desaceleracao_{execucoes,modelos}.csv`).
