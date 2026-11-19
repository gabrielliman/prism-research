# Modelos de tamanhos diferentes numa GPU no Prism, SGLang (2026-11-19)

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

## 3. Os dados e o que conta como "atendido a tempo"

**Requisições.** Tamanhos tirados do trace de conversas do Azure LLM (produção):

| | Média | Mediana | p90 | Máximo |
| --- | --- | --- | --- | --- |
| Tokens de entrada | 1.149 | 1.024 | 2.738 | 4.096 (teto) |
| Tokens de saída | 215 | 134 | 425 | 1.000 |

- 4 requisições/s no total, chegadas aleatórias (Poisson), 600 s de carga + 300 s de espera pelas respostas: ~2.400
  requisições por execução. O que não é respondido até o fim conta como perdido.

**Prazos.** Todas as porcentagens são sobre as requisições **enviadas**.

| Medida | Definição | 1B | 3B | 7B/8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- |
| **Prazo principal (2× troca)** | primeiro token em até 2× o tempo de trazer o modelo | 10,8 s | 11,7 s | 13,3 s | 17,5 s | 22,5 s |

**Como ler as tabelas.** Cada valor médio vem com o intervalo **[mínimo–máximo] das execuções que entram na média**:
nas tabelas gerais, uma execução por cenário e repetição; nas tabelas por cenário, as repetições daquele cenário. Um
valor sem intervalo vem de uma única execução (ou de execuções iguais). "Pior modelo" é o modelo mais mal atendido de
cada execução; "Execuções com modelo a 0%" conta em quantas execuções algum modelo com requisições terminou sem
nenhuma no prazo.

**Justiça.** Duas medidas, ambas sobre o prazo principal:
- **Índice de Jain** entre os modelos de uma execução: (Σx)² ÷ (n·Σx²), onde x é a fração de cada modelo atendida no
  prazo. Vale 1 quando todos os modelos são atendidos na mesma proporção e cai até 1/n quando poucos levam tudo.
- **Memória × tempo ÷ fração das requisições**, por classe de tamanho (a visão de partilha justa por recurso do DRF):
  quanto da memória da GPU, ao longo do tempo, cada classe ocupou, dividido pela sua fração da demanda. 1 = memória em
  proporção à demanda. Modelos grandes ficam naturalmente acima de 1 (cada requisição deles precisa de mais memória);
  o que interessa é como cada política desloca a memória entre as classes.


---

## 4. A popularidade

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

- **Sem o 32B** rodamos só os três cenários sobrecarregados do meio. Com a popularidade real e sem o 32B a GPU não
  fica sobrecarregada (nenhum modelo precisa esperar memória), e os extremos e as rajadas ficaram para depois.


---

## 5. As políticas de base (sem nenhuma adaptação ao tamanho)

**Idle eviction 10 s** — a regra do Prism, com o limiar de ociosidade mais curto que testamos.
- Um modelo que fica 10 s sem requisições sai da GPU. Um modelo com fila entra assim que houver memória livre para
  ele (pesos + cache de 4 requisições + a folga mínima do kvcached).
- Nunca tira um modelo ocupado. Não olha o tamanho: quem couber primeiro, entra.
- Proteções das rodadas anteriores: saída de impasse (se ninguém progride por 30 s, tira alguém) e residência mínima
  de 10 s.

**Throughput swap** — nossa política de troca, a melhor com modelos iguais.
- Quando um modelo com fila não cabe, compara a demanda dele (tokens na fila, envelhecida pela espera) com o que os
  modelos ativos entregam por GB de memória; tira os que entregam menos tokens por GB se a demanda do que espera for
  20% maior.
- A memória liberada fica **retida** para o modelo da troca até ele entrar (padrão desde esta rodada; ver problema 2).

**EDF (Earliest Deadline First entre modelos)** — política por prazo.
- Dá a vez ao modelo cuja requisição mais antiga vence primeiro; tira quem tem o prazo mais folgado.

**Residency-aware VLT** — política por prazo, a melhor da rodada com modelos iguais.
- Dá a vez ao modelo mais atrasado em relação ao seu prazo, mas desconta o tempo de troca: só troca se o ganho
  compensa o custo de tirar e depois trazer de volta a vítima.


---

## 6. Comportamento das linhas de base com o 32B

7 cenários (sem o controle de 8 modelos), média de 2 repetições (EDF e VLT: 1 repetição):

<!-- tabela:base32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 77,9 [52,7–99,7] | 65,2 [35,0–94,3] | 72,5 [49,4–98,2] | 65,1 [35,0–94,3] | 10,7 [0,0–75,0] | 0,83 [0,56–0,99] | 1,2 [0,0–4,0] | 12 de 14 | 2,0 s [0,0–5,7] | 173 s [0–441] | 78 [32–125] |
| Throughput swap | 69,0 [28,6–99,5] | 59,0 [9,6–97,7] | 62,1 [11,4–98,7] | 58,6 [9,6–97,7] | 19,2 [0,0–75,0] | 0,91 [0,85–0,99] | 0,2 [0,0–1,0] | 3 de 14 | 26,2 s [0,0–196,0] | 180 s [0–461] | 67 [44–91] |
| EDF | 52,6 [14,5–98,6] | 38,6 [10,5–93,8] | 43,4 [12,3–96,5] | 38,6 [10,5–93,8] | 23,8 [0,0–75,0] | 0,89 [0,73–1,00] | 0,1 [0,0–1,0] | 1 de 7 | 25,4 s [0,0–95,6] | 107 s [0–244] | 90 [63–132] |
| Residency-aware VLT | 44,7 [12,6–98,6] | 33,0 [6,7–88,9] | 37,4 [8,4–94,8] | 32,9 [6,7–88,9] | 22,9 [0,0–75,0] | 0,89 [0,70–0,99] | 0,1 [0,0–1,0] | 1 de 7 | 38,0 s [0,0–144,0] | 78 s [2–167] | 105 [77–155] |
<!-- /tabela -->

Por classe de tamanho (no prazo):

<!-- tabela:base32_classe -->
| Política | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,6 [29,6–99,8] | 70,4 [15,4–100,0] | 45,7 [0,0–100,0] | 55,5 [0,0–100,0] |
| Throughput swap | 83,6 [59,3–99,7] | 66,0 [37,1–92,9] | 47,1 [7,8–88,7] | 21,8 [0,0–100,0] |
| EDF | 62,6 [43,6–98,7] | 60,0 [45,7–100,0] | 44,6 [23,6–75,0] | 27,1 [1,5–88,9] |
| Residency-aware VLT | 55,8 [35,9–98,7] | 50,9 [31,1–92,9] | 40,3 [18,3–75,0] | 30,0 [1,5–88,9] |
<!-- /tabela -->

Memória × tempo ÷ fração das requisições, por classe (1 = memória proporcional à demanda):

<!-- tabela:base32_gbs -->
| Política | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1,11 [0,24–3,65] | 4,47 [0,65–18,08] | 4,71 [0,16–21,90] | 12,89 [0,87–79,71] |
| Throughput swap | 1,65 [0,55–6,16] | 5,55 [0,95–26,73] | 7,52 [0,41–37,11] | 10,14 [0,80–61,03] |
| EDF | 1,07 [0,41–3,83] | 5,13 [0,82–25,91] | 6,98 [0,35–36,14] | 15,55 [0,94–77,41] |
| Residency-aware VLT | 1,04 [0,39–3,43] | 4,68 [0,79–23,63] | 5,59 [0,37–25,80] | 15,83 [0,99–80,02] |
<!-- /tabela -->

- A *Idle eviction 10 s* atende mais no total, mas deixa algum modelo a 0% em **12 das 14 execuções** (as outras
  políticas: 1–3 execuções). O pior modelo médio de 10,7% esconde isso: é 0% em 12 execuções e 75% em 2 (pequenos
  populares, extremo, onde o pior modelo é um 14B com 4 requisições).
- As médias juntam cenários muito diferentes: o total da *Idle eviction 10 s* vai de 53% a 100% conforme o cenário, e o
  32B vai de 0% a 100% em todas as políticas de base. Por isso os slides 9 e 10 separam por cenário.
- **Justiça:** a *Idle eviction 10 s* é a menos justa (Jain 0,83, até 0,56 num cenário); a *Throughput swap* é a mais
  justa com o 32B (0,91), mesmo abandonando o 32B: ela atende de forma parecida os muitos modelos pequenos e médios.
  Em memória, o 32B ocupa 10–16 vezes a sua fração da demanda em todas as políticas.
- A *Throughput swap* favorece os pequenos e quase abandona o 32B (21,8%).
- As políticas por prazo protegem melhor o pior modelo e cortam a cauda (p90 de 78–107 s contra 170–180 s), mas
  perdem 25–33 pontos no total.



---

## 7. Comportamento das linhas de base sem o 32B

3 cenários (uniforme, grandes populares 0,9, pequenos populares 0,9), 1 repetição; as políticas por prazo já com o
prazo de 2× a troca:

<!-- tabela:base_n32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 85,8 [76,2–97,6] | 77,3 [66,9–92,8] | 82,2 [72,0–95,2] | 77,2 [66,8–92,8] | 33,5 [11,0–66,2] | 0,92 [0,86–0,98] | 0,0 | 0 de 3 | 0,2 s [0,1–0,3] | 38 s [0–73] | 63 [40–79] |
| Throughput swap | 80,7 [69,6–94,6] | 70,9 [53,3–90,6] | 75,1 [61,1–92,2] | 70,8 [53,2–90,5] | 44,0 [38,9–52,9] | 0,96 [0,94–0,98] | 0,0 | 0 de 3 | 0,3 s [0,1–0,6] | 23 s [1–37] | 53 [28–82] |
| EDF (prazo 2× troca) | 74,8 [61,9–89,2] | 58,3 [38,0–75,6] | 64,4 [46,7–80,6] | 58,2 [38,0–75,6] | 59,5 [45,2–77,0] | 0,98 [0,97–1,00] | 0,0 | 0 de 3 | 2,4 s [0,1–6,9] | 31 s [12–43] | 101 [76–125] |
| Residency-aware VLT (prazo 2× troca) | 70,3 [56,4–83,2] | 54,4 [35,7–70,0] | 60,3 [43,0–75,1] | 54,4 [35,7–70,0] | 54,0 [42,9–69,0] | 0,99 [0,98–1,00] | 0,0 | 0 de 3 | 3,2 s [0,2–9,3] | 31 s [18–42] | 103 [86–129] |
<!-- /tabela -->

Por classe de tamanho:

<!-- tabela:base_n32_classe -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| Idle eviction 10 s | 83,2 [65,9–100,0] | 74,8 [50,4–99,2] | 70,4 [45,0–100,0] |
| Throughput swap | 85,1 [71,2–97,4] | 55,9 [48,1–62,2] | 62,5 [40,4–77,9] |
| EDF (prazo 2× troca) | 76,8 [67,1–89,8] | 73,3 [69,6–80,7] | 70,7 [45,2–89,2] |
| Residency-aware VLT (prazo 2× troca) | 73,9 [64,6–83,2] | 69,2 [55,2–85,2] | 57,7 [42,9–80,0] |
<!-- /tabela -->

Memória × tempo ÷ fração das requisições, por classe (1 = memória proporcional à demanda):

<!-- tabela:base_n32_gbs -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| Idle eviction 10 s | 0,64 [0,61–0,66] | 2,28 [1,41–3,85] | 4,32 [1,25–8,20] |
| Throughput swap | 0,72 [0,61–0,87] | 2,14 [0,96–3,71] | 4,23 [1,26–8,38] |
| EDF (prazo 2× troca) | 0,63 [0,51–0,81] | 2,61 [1,30–4,67] | 4,99 [1,06–9,77] |
| Residency-aware VLT (prazo 2× troca) | 0,62 [0,51–0,80] | 2,56 [1,10–4,66] | 5,03 [1,26–9,80] |
<!-- /tabela -->

Total por cenário:

<!-- tabela:base_n32_cenario -->
| Cenário | Idle eviction 10 s | Throughput swap | EDF (prazo 2× troca) | Residency-aware VLT (prazo 2× troca) |
| --- | --- | --- | --- | --- |
| Uniforme | 76,2 | 77,9 | 73,4 | 71,2 |
| Grandes populares, moderado | 83,4 | 69,6 | 61,9 | 56,4 |
| Pequenos populares, moderado | 97,6 | 94,6 | 89,2 | 83,2 |
<!-- /tabela -->

- **Sem o 32B, nenhuma política deixa modelo com 0%.** A fome por tamanho é, em grande parte, um efeito do 32B: um
  modelo que precisa de quase metade da GPU livre de uma vez.
- O 14B ainda sofre na *Idle eviction 10 s* quando é pouco pedido (45% no uniforme, 66% em pequenos populares).
- A *Throughput swap* continua desfavorecendo os médios (4–8B: 55,9%).
- As políticas por prazo ficam a 11–15 pontos da *Idle eviction 10 s* no total, mas com o pior modelo bem mais alto
  e a maior justiça (Jain 0,98–0,99, contra 0,92 da *Idle eviction 10 s*).



---

## 8. Os problemas que encontramos

| # | Problema | Onde aparece | O que tentamos |
| --- | --- | --- | --- |
| 1 | O modelo grande e pouco pedido nunca volta à GPU | *Idle eviction 10 s*: 32B e 14B com 0% | Reserva de memória (e reserva planejada) |
| 2 | A memória liberada para o modelo grande é ocupada por outros | *Throughput swap*: as trocas para o 32B se perdem | Retenção da memória da troca, depois correção de um vazamento |
| 3 | A troca tira o modelo errado (o 32B para trazer um 1B) | *Throughput swap*, *Residency-aware VLT* | Escolha do conjunto de vítimas por melhor encaixe |
| 4 | O modelo que entrega poucos tokens por GB nunca é escolhido | *Throughput swap*: 32B a 21,8% | *Starvation-aware Throughput swap* (3 versões) |
| 5 | O prazo é menor que o tempo de troca, e a política troca sem parar | EDF, *Residency-aware VLT* | Prazo pelo tempo de troca + duas adaptações ao tamanho |

> **Nota do apresentador:** os próximos slides seguem sempre o mesmo formato: o problema com o dado que o mostra, o
> que fizemos, e o resultado. Nem toda tentativa funcionou; as que não funcionaram ficam, porque explicam o que falta.

---

## 9. Problema 1: na *Idle eviction 10 s*, o modelo grande pouco pedido nunca volta

O 32B no prazo, por cenário (média das 2 repetições):

<!-- tabela:p1_32b -->
| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Uniforme (6,5%) | 0,0 | 0,0 | 11,6 | 12,9 |
| Pequenos populares, moderado (2,4%) | 0,0 | 5,4 [0,0–10,7] | 41,1 | 42,9 |
| Popularidade real (4,3%) | 0,0 | 24,3 | 24,3 | 48,5 |
| Grandes populares, moderado (26,3%) | 100,0 | 3,4 | 1,8 | 1,8 |
| Grandes populares, com rajadas (26,9%) | 100,0 | 6,6 [6,3–6,8] | 20,4 | 13,3 |
| Grandes populares, extremo (66,6%) | 99,8 [99,7–100,0] | 23,9 [21,5–26,4] | 1,5 | 1,5 |
<!-- /tabela -->

E o 14B, quando o 32B é popular:

<!-- tabela:p1_14b -->
| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Grandes populares, moderado (13,4%) | 0,0 | 12,7 [7,8–17,6] | 36,7 | 28,5 |
| Grandes populares, com rajadas (13,6%) | 0,0 | 43,9 [36,8–50,9] | 26,1 | 40,8 |
| Grandes populares, extremo (14,7%) | 0,0 | 30,9 [27,0–34,8] | 23,6 | 27,6 |
<!-- /tabela -->

- Quando o 32B é popular, nunca fica 10 s ocioso, nunca sai, e é atendido 100%. Quando é pouco pedido, sai e não volta:
  a memória que se libera é sempre ocupada antes por modelos pequenos que também têm fila.
- Quem fica com fome não é "o maior", é **o maior entre os que não ficam ocupados o tempo todo**: com o 32B popular,
  é o 14B (os 27,5 GB dele nunca aparecem livres de uma vez).

> **Nota do apresentador:** o zero não é "atendido devagar": as requisições simplesmente não são atendidas durante os
> 10 minutos. E acontece no caso mais comum na prática, o modelo grande pouco usado.

---

## 10. Tentativa 1: reserva de memória — acaba com a fome do grande, mas cria a dos pequenos

**O que fizemos.** *Memory reservation with backfilling* (inspirada no escalonamento de jobs paralelos com
*backfilling*): um modelo com fila que não cabe e já esperou mais que k × o tempo de uma troca dele ganha uma reserva;
a memória liberada se acumula para ele e os outros só entram no que sobra além da reserva; modelos ociosos saem na
hora. Testada com k = 0 e k = 2, sobre a *Idle eviction 10 s*.

**Resultado** (7 cenários, 2 repetições):

<!-- tabela:reserva -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 77,9 [52,7–99,7] | 65,2 [35,0–94,3] | 72,5 [49,4–98,2] | 65,1 [35,0–94,3] | 10,7 [0,0–75,0] | 0,83 [0,56–0,99] | 1,2 [0,0–4,0] | 12 de 14 | 2,0 s [0,0–5,7] | 173 s [0–441] | 78 [32–125] |
| Idle eviction 10 s + reserva k = 0 | 65,2 [32,6–99,3] | 53,1 [24,2–93,7] | 59,1 [29,8–97,5] | 53,0 [24,1–93,7] | 15,6 [0,0–75,0] | 0,55 [0,13–1,00] | 3,2 [0,0–10,0] | 8 de 14 | 27,9 s [0,0–75,3] | 185 s [0–434] | 50 [21–124] |
| Idle eviction 10 s + reserva k = 2 | 65,4 [34,5–99,7] | 52,8 [26,6–94,3] | 58,6 [29,9–98,0] | 52,7 [26,6–94,3] | 18,3 [0,0–75,0] | 0,62 [0,17–0,99] | 2,3 [0,0–9,0] | 6 de 14 | 25,4 s [0,0–92,7] | 180 s [0–412] | 51 [19–124] |
<!-- /tabela -->

Por classe de tamanho:

<!-- tabela:reserva_classe -->
| Política | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,6 [29,6–99,8] | 70,4 [15,4–100,0] | 45,7 [0,0–100,0] | 55,5 [0,0–100,0] |
| Idle eviction 10 s + reserva k = 0 | 33,9 [1,5–99,3] | 36,5 [2,1–100,0] | 62,8 [30,2–100,0] | 86,3 [56,1–100,0] |
| Idle eviction 10 s + reserva k = 2 | 36,7 [1,5–99,7] | 44,1 [10,8–100,0] | 59,4 [24,8–100,0] | 74,4 [39,3–100,0] |
<!-- /tabela -->

Memória × tempo ÷ fração das requisições, por classe (1 = memória proporcional à demanda):

<!-- tabela:reserva_gbs -->
| Política | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 1,11 [0,24–3,65] | 4,47 [0,65–18,08] | 4,71 [0,16–21,90] | 12,89 [0,87–79,71] |
| Idle eviction 10 s + reserva k = 0 | 0,45 [0,08–1,40] | 3,28 [0,27–17,72] | 5,41 [0,43–24,37] | 17,06 [1,02–77,69] |
| Idle eviction 10 s + reserva k = 2 | 0,47 [0,07–1,74] | 3,55 [0,35–17,93] | 5,40 [0,36–24,28] | 17,09 [1,02–79,54] |
<!-- /tabela -->

O 32B por cenário:

<!-- tabela:reserva_32b -->
| Cenário (% das requisições para ele) | Idle eviction 10 s | Idle eviction 10 s + reserva k = 0 | Idle eviction 10 s + reserva k = 2 |
| --- | --- | --- | --- |
| Uniforme (6,5%) | 0,0 | 61,9 [56,1–67,7] | 51,0 [43,9–58,1] |
| Pequenos populares, moderado (2,4%) | 0,0 | 60,7 [57,1–64,3] | 51,8 [39,3–64,3] |
| Popularidade real (4,3%) | 0,0 | 85,0 [82,5–87,4] | 52,9 [45,6–60,2] |
| Grandes populares, moderado (26,3%) | 100,0 | 97,2 [94,4–100,0] | 84,7 [69,4–100,0] |
| Grandes populares, com rajadas (26,9%) | 100,0 | 100,0 | 94,3 [88,7–100,0] |
| Grandes populares, extremo (66,6%) | 99,8 [99,7–100,0] | 99,1 [98,8–99,5] | 97,4 [94,8–100,0] |
| Pequenos populares, extremo (0,4%) | 88,9 | 100,0 | 88,9 |
<!-- /tabela -->

- O 32B sai do zero em todos os cenários onde passava fome (uniforme 0 → 62%, pequenos populares 0 → 61%, real
  0 → 85%, com k = 0).
- **Mas os modelos a 0% aumentam (1,2 → 3,2 por execução):** quase todos são modelos de 1–3B (44 de 45 casos), nos
  cenários em que o 32B ou o 14B são populares. A fome mudou de lado. A reserva deixa algum modelo a 0% em menos
  execuções (8 de 14 com k = 0, contra 12 de 14), mas quando deixa atinge muitos de uma vez (até 10 modelos numa
  execução). A justiça cai (Jain 0,83 → 0,55) e a memória dos pequenos cai para menos da metade da sua fração da
  demanda (1,11 → 0,45).
- **Por quê:** a reserva fica **~80% do tempo parada**: segura a memória, mas nenhum modelo sai para ela, porque ela
  só tira modelos ociosos e, com tráfego contínuo, os residentes nunca ficam 10 s ociosos. Enquanto isso, bloqueia
  pequenos que caberiam na memória livre.

**Segunda tentativa: reserva planejada.** Antes de reservar, escolher o conjunto de modelos a tirar (ocupados
inclusive) e tirá-los de uma vez; sem conjunto possível, não reservar. Num teste curto (2 cenários), o tempo parado
caiu de ~80% para 0–4% nas reservas do 14B/32B, e o tempo de pequenos bloqueados caiu à metade.

**Decisão:** as duas reservas foram construídas **sobre a *Idle eviction 10 s***, que precisa ficar intocada como a
regra do Prism. Saem das próximas campanhas. A ideia (escolher as vítimas antes, tirar de uma vez, segurar a memória)
foi para a *Throughput swap* (problema 4).

> **Nota do apresentador:** a versão anterior desta apresentação dizia que a reserva "acaba com a fome". Olhando só o
> 32B e o 14B, sim; contando modelo por modelo, ela deixa mais modelos sem atendimento do que a política original,
> só que agora pequenos. Vale mostrar isso de frente: é o mesmo padrão que volta nos slides seguintes.

---

## 11. Problema 2: na *Throughput swap*, a memória liberada para o 32B ia para outros

**O problema.** A troca tira vítimas para o 32B, mas, sem interromper as vítimas, a memória volta aos pedaços. A cada
ciclo, os modelos menores que esperavam cabem nesses pedaços e entram antes. Nos testes preliminares, **27 de 27
trocas feitas para o 32B se perderam assim.**

**O que fizemos (duas etapas).**
1. **Retenção da memória da troca** (*Swap hold*): o modelo para o qual se tiraram vítimas segura a sua necessidade
   de memória; os outros só usam o que sobra, até ele entrar. Virou o padrão de todas as políticas de troca.
2. **Correção de um vazamento na retenção:** um modelo bloqueado só pela retenção de outro ganhava uma "troca" sem
   vítimas e, no ciclo seguinte, passava à frente e tomava a memória retida. Na primeira campanha, o 32B foi alvo de
   28 das 49 trocas num cenário e ainda assim passou fome por isso. Corrigido: só reserva quem tira vítimas, e a
   reserva mais antiga vem primeiro.

**Resultado** — os mesmos 3 cenários com o 32B (grandes populares 0,9 e 2,1, popularidade real), antes e depois da
correção, em campanhas diferentes (o tempo entre tokens da *Idle eviction 10 s* variou de −6% a +2% entre elas: nó
estável, a comparação vale):

<!-- tabela:p2 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap, antes (primeira campanha) | 53,3 [28,6–84,8] | 39,1 [9,6–72,1] | 43,6 [11,4–78,9] | 39,0 [9,6–71,7] | 17,2 [3,4–26,4] | 0,89 [0,85–0,92] | 0,0 | 0 de 6 | 58,1 s [0,2–196,0] | 231 s [29–451] | 70 [58–91] |
| Throughput swap, corrigida (campanha nova) | 46,3 [22,8–84,3] | 33,6 [9,3–68,7] | 39,0 [13,8–77,5] | 33,6 [9,3–68,6] | 15,3 [7,4–25,2] | 0,84 [0,77–0,92] | 0,0 | 0 de 3 | 42,9 s [0,3–84,2] | 103 s [28–152] | 74 [57–94] |
| Idle eviction 10 s, primeira campanha (referência) | 74,3 [52,7–95,0] | 55,1 [35,0–88,2] | 65,8 [49,4–94,1] | 55,0 [35,0–88,0] | 0,0 | 0,76 [0,56–0,93] | 1,8 [1,0–4,0] | 6 de 6 | 3,2 s [0,2–5,7] | 241 s [1–441] | 78 [61–86] |
| Idle eviction 10 s, campanha nova (referência) | 74,8 [54,1–95,7] | 59,8 [43,3–90,0] | 69,5 [51,2–94,6] | 59,8 [43,3–89,8] | 0,0 | 0,75 [0,58–0,93] | 2,0 [1,0–4,0] | 3 de 3 | 1,6 s [0,2–3,2] | 253 s [1–443] | 78 [62–88] |
<!-- /tabela -->

O 32B e o 14B por cenário:

<!-- tabela:p2_32b -->
| Cenário (% das requisições para ele) | Throughput swap, antes | Throughput swap, corrigida |
| --- | --- | --- |
| Grandes populares, moderado (26,3%) | 3,4 | 7,4 |
| Grandes populares, extremo (66,6%) | 23,9 [21,5–26,4] | 21,5 |
| Popularidade real (4,3%) | 24,3 | 25,2 |
<!-- /tabela -->

<!-- tabela:p2_14b -->
| Cenário (% das requisições para ele) | Throughput swap, antes | Throughput swap, corrigida |
| --- | --- | --- |
| Grandes populares, moderado (13,4%) | 12,7 [7,8–17,6] | 16,3 |
| Grandes populares, extremo (14,7%) | 30,9 [27,0–34,8] | 16,7 |
| Popularidade real (84,2%) | 88,2 [87,7–88,7] | 88,0 |
<!-- /tabela -->

- A correção funciona (as trocas não se perdem mais), mas **não melhora o resultado**: o 32B continua em 7–25%. O que
  segura o 32B não era mais a memória vazando; é a própria regra de valor (problema 4).

> **Nota do apresentador:** a correção era necessária para o resto: sem ela, qualquer tentativa de trazer o 32B pela
> *Throughput swap* perdia a memória no caminho. Mas ela sozinha não move o 32B. O p90 caiu bastante (231 → 103 s):
> menos requisições presas para sempre atrás de trocas perdidas.

---

## 12. Problema 3: a troca tirava o modelo errado

**O problema.** As políticas tiravam vítimas na ordem do seu próprio critério, uma a uma, até caber. Na *Throughput
swap* o 32B é quem entrega menos tokens por GB, então era tirado primeiro, mesmo quando dois modelos de 3B bastavam
para trazer um 1B.

**O que fizemos.** *Best-fit victims*: procura, por enumeração exata (são no máximo 15 modelos), o conjunto de vítimas
que libera memória suficiente com a **menor perda** pelo critério da própria política; empate: menos memória liberada
a mais, depois menos vítimas.

**Resultado** (7 cenários com o 32B, repetição 1):

<!-- tabela:bestfit -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | 68,9 [30,5–99,5] | 58,1 [9,6–97,5] | 61,0 [11,4–98,5] | 57,7 [9,6–97,5] | 19,3 [0,0–75,0] | 0,91 [0,85–0,99] | 0,3 [0,0–1,0] | 2 de 7 | 21,2 s [0,0–111,8] | 176 s [0–461] | 68 [47–91] |
| Throughput swap + Best-fit victims | 67,5 [28,3–99,6] | 60,0 [14,7–97,4] | 62,5 [18,6–98,4] | 59,5 [14,7–97,4] | 19,2 [0,0–75,0] | 0,91 [0,87–0,99] | 0,1 [0,0–1,0] | 1 de 7 | 28,3 s [0,0–181,6] | 204 s [0–452] | 64 [51–81] |
| Residency-aware VLT | 44,7 [12,6–98,6] | 33,0 [6,7–88,9] | 37,4 [8,4–94,8] | 32,9 [6,7–88,9] | 22,9 [0,0–75,0] | 0,89 [0,70–0,99] | 0,1 [0,0–1,0] | 1 de 7 | 38,0 s [0,0–144,0] | 78 s [2–167] | 105 [77–155] |
| Residency-aware VLT + Best-fit victims | 47,0 [14,6–98,4] | 36,3 [8,1–91,4] | 39,8 [9,8–94,4] | 36,3 [8,1–91,4] | 26,2 [0,0–75,0] | 0,89 [0,64–0,99] | 0,3 [0,0–2,0] | 1 de 7 | 32,3 s [0,0–99,1] | 85 s [0–167] | 77 [55–125] |
<!-- /tabela -->

- Na *Throughput swap* muda pouco. Na *Residency-aware VLT* ajuda um pouco no total e no pior modelo, com menos trocas.
- O melhor encaixe virou peça das adaptações seguintes (a troca forçada da *Starvation-aware Throughput swap* e a
  *Size-aware residency-aware VLT* usam o mesmo conjunto de menor perda).

> **Nota do apresentador:** não é a solução da fome, mas evita o pior erro de escolha. Ele importa mais nas políticas
> que trocam muito.

---

## 13. Problema 4: a *Throughput swap* nunca escolhe quem entrega pouco por GB

**O problema.** A *Throughput swap* troca quando a demanda de quem espera supera em 20% os tokens/s das vítimas. Um
32B entrega poucos tokens por GB e precisa de muitas vítimas: a conta quase nunca fecha para ele (32B a 21,8% com o
32B na mistura; sem o 32B, a classe 4–8B fica em 55,9%).

**O que fizemos: *Starvation-aware Throughput swap*** — a mesma política, com duas peças:
- **Envelhecimento pela própria troca:** o valor de quem espera cresce com a espera medida em "trocas dele"
  (espera ÷ tempo de trazê-lo), como no escalonamento por razão de resposta (HRRN), que evita a fome de trabalhos longos.
- **Limite de fome:** passou de 5 trocas de espera, o modelo está com fome e a troca para ele **não depende mais da
  conta de tokens/s**: as vítimas são o conjunto de menor perda (ocupados inclusive, nunca outro modelo com fome), saem
  de uma vez e a memória fica retida para ele. Uma troca forçada por GPU de cada vez, quem passou fome primeiro antes.

Três versões, cada uma corrigindo o que o teste curto da anterior mostrou:

| Versão | O que mudou | O que o teste mostrou |
| --- | --- | --- |
| v1 | o desenho acima | a troca forçada do 32B só saiu com 16,5 trocas de espera (devia ser 5): só aceitava vítimas com 20 s na GPU, e as trocas comuns renovavam os residentes antes disso |
| v2 | o modelo com fome **segura a GPU** (nenhuma troca comum nova começa nela) até a troca forçada ser possível; vítimas com 10 s de GPU | troca forçada 11–25 s depois de entrar em fome; mas as trocas forçadas passaram a tirar umas às outras (o 32B saiu 20 s depois de carregar) |
| v3 | quem entra por troca forçada fica **protegido** até atender as requisições que esperavam (no máximo 5 trocas de tempo) | proteção funciona; troca forçada do 32B ~5 s depois de entrar em fome |

**Resultado sem o 32B** (3 cenários; a v1 no mesmo job das linhas de base, a v2 e a v3 em jobs à parte):

<!-- tabela:p4_n32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 85,8 [76,2–97,6] | 77,3 [66,9–92,8] | 82,2 [72,0–95,2] | 77,2 [66,8–92,8] | 33,5 [11,0–66,2] | 0,92 [0,86–0,98] | 0,0 | 0 de 3 | 0,2 s [0,1–0,3] | 38 s [0–73] | 63 [40–79] |
| Throughput swap | 80,7 [69,6–94,6] | 70,9 [53,3–90,6] | 75,1 [61,1–92,2] | 70,8 [53,2–90,5] | 44,0 [38,9–52,9] | 0,96 [0,94–0,98] | 0,0 | 0 de 3 | 0,3 s [0,1–0,6] | 23 s [1–37] | 53 [28–82] |
| Starvation-aware Throughput swap v1 | 77,6 [57,7–95,1] | 65,0 [39,6–89,8] | 69,4 [46,3–91,9] | 65,0 [39,5–89,8] | 46,4 [35,3–57,1] | 0,96 [0,96–0,97] | 0,0 | 0 de 3 | 2,5 s [0,1–7,3] | 25 s [1–45] | 85 [41–124] |
| Starvation-aware Throughput swap v2 | 78,6 [64,2–95,2] | 67,3 [48,5–90,3] | 71,8 [55,1–92,5] | 67,2 [48,5–90,2] | 52,6 [49,6–58,6] | 0,97 [0,96–0,98] | 0,0 | 0 de 3 | 0,6 s [0,1–1,5] | 25 s [1–42] | 75 [43–104] |
| Starvation-aware Throughput swap v3 | 81,3 [71,2–95,7] | 69,9 [55,3–91,8] | 74,2 [61,5–93,4] | 69,9 [55,2–91,8] | 49,9 [47,3–51,4] | 0,97 [0,96–0,98] | 0,0 | 0 de 3 | 0,3 s [0,1–0,5] | 23 s [0–37] | 77 [40–108] |
<!-- /tabela -->

Por classe e por cenário:

<!-- tabela:p4_n32_classe -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| Idle eviction 10 s | 83,2 [65,9–100,0] | 74,8 [50,4–99,2] | 70,4 [45,0–100,0] |
| Throughput swap | 85,1 [71,2–97,4] | 55,9 [48,1–62,2] | 62,5 [40,4–77,9] |
| Starvation-aware Throughput swap v1 | 85,8 [71,8–98,4] | 56,1 [54,8–58,5] | 48,5 [35,3–60,0] |
| Starvation-aware Throughput swap v2 | 85,1 [74,0–98,1] | 58,6 [52,8–62,2] | 56,1 [49,6–66,2] |
| Starvation-aware Throughput swap v3 | 86,0 [75,3–98,8] | 58,7 [53,1–64,5] | 62,2 [48,5–70,3] |
<!-- /tabela -->

Memória × tempo ÷ fração das requisições, por classe (1 = memória proporcional à demanda):

<!-- tabela:p4_n32_gbs -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| Idle eviction 10 s | 0,64 [0,61–0,66] | 2,28 [1,41–3,85] | 4,32 [1,25–8,20] |
| Throughput swap | 0,72 [0,61–0,87] | 2,14 [0,96–3,71] | 4,23 [1,26–8,38] |
| Starvation-aware Throughput swap v1 | 0,70 [0,56–0,89] | 2,32 [1,13–4,00] | 4,62 [1,08–9,63] |
| Starvation-aware Throughput swap v2 | 0,70 [0,58–0,87] | 2,31 [1,11–4,09] | 4,31 [1,13–8,48] |
| Starvation-aware Throughput swap v3 | 0,68 [0,59–0,84] | 2,25 [1,06–3,73] | 4,53 [1,22–9,15] |
<!-- /tabela -->

<!-- tabela:p4_n32_cenario -->
| Cenário | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v1 | Starvation-aware Throughput swap v2 | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- | --- | --- |
| Uniforme | 76,2 | 77,9 | 79,8 | 76,6 | 76,9 |
| Grandes populares, moderado | 83,4 | 69,6 | 57,7 | 64,2 | 71,2 |
| Pequenos populares, moderado | 97,6 | 94,6 | 95,1 | 95,2 | 95,7 |
<!-- /tabela -->

**Resultado com o 32B** (3 cenários prontos da campanha nova, mesmo job):

<!-- tabela:p4_32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,8 [54,1–95,7] | 59,8 [43,3–90,0] | 69,5 [51,2–94,6] | 59,8 [43,3–89,8] | 0,0 | 0,75 [0,58–0,93] | 2,0 [1,0–4,0] | 3 de 3 | 1,6 s [0,2–3,2] | 253 s [1–443] | 78 [62–88] |
| Throughput swap | 46,3 [22,8–84,3] | 33,6 [9,3–68,7] | 39,0 [13,8–77,5] | 33,6 [9,3–68,6] | 15,3 [7,4–25,2] | 0,84 [0,77–0,92] | 0,0 | 0 de 3 | 42,9 s [0,3–84,2] | 103 s [28–152] | 74 [57–94] |
| Starvation-aware Throughput swap v3 | 28,3 [11,8–43,8] | 17,9 [7,4–26,2] | 20,5 [8,6–30,6] | 17,9 [7,4–26,2] | 3,3 [0,0–9,9] | 0,72 [0,54–0,89] | 2,0 [0,0–3,0] | 2 de 3 | 52,4 s [26,1–87,6] | 116 s [60–179] | 68 [56–86] |
<!-- /tabela -->

O 32B e o 14B por cenário:

<!-- tabela:p4_32_32b -->
| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- |
| Grandes populares, moderado (26,3%) | 100,0 | 7,4 | 9,9 |
| Grandes populares, extremo (66,6%) | 100,0 | 21,5 | 4,9 |
| Popularidade real (4,3%) | 0,0 | 25,2 | 49,5 |
<!-- /tabela -->

<!-- tabela:p4_32_14b -->
| Cenário (% das requisições para ele) | Idle eviction 10 s | Throughput swap | Starvation-aware Throughput swap v3 |
| --- | --- | --- | --- |
| Grandes populares, moderado (13,4%) | 0,0 | 16,3 | 21,6 |
| Grandes populares, extremo (14,7%) | 0,0 | 16,7 | 10,9 |
| Popularidade real (84,2%) | 100,0 | 88,0 | 41,2 |
<!-- /tabela -->

- Sem o 32B, cada versão melhorou a anterior; a v3 empata com a *Throughput swap* no total (81,3 contra 80,7) e
  melhora um pouco os médios, sem deixar ninguém a 0%.
- **Com o 32B, a v3 piora:** −18 pontos no total, justiça menor (Jain 0,72 contra 0,84) e 2 modelos pequenos a 0% por execução (no extremo e na popularidade
  real). Cada troca forçada do 32B tira muitos modelos de uma vez (11 numa das trocas de um teste curto); eles voltam a esperar, entram
  em fome por sua vez, e a GPU passa a girar em trocas forçadas.

> **Nota do apresentador:** a ideia da reserva planejada funciona na *Throughput swap* quando os tamanhos são
> próximos. Com o 32B, cada troca forçada custa caro demais para os outros e cria mais fome do que resolve. Os outros
> 5 cenários com o 32B ainda estão rodando; o pior caso (32B popular) é o que já está pronto.

---

## 14. Problema 5: as políticas por prazo perseguiam um prazo impossível e trocavam sem parar

**O problema.**
- Na primeira campanha, EDF e *Residency-aware VLT* perseguiam o prazo de 5× o tempo de carga: 3 s no 1B e 4,2 s no
  3B, menos que o tempo de trazê-los (5,4 e 5,8 s). Para 11 dos 15 modelos, toda requisição que precisava de troca já
  nascia atrasada, e a política dava a vez a quem já tinha perdido.
- Resultado: rotação contínua, com 13–17 GB da GPU em carga ou descarga o tempo todo (contra 0,4 GB na *Idle eviction
  10 s*); cada troca de 5–11 s atrasa outros modelos, que viram os próximos a entrar.

**O que fizemos.**
- **Prazo pelo tempo de troca:** as duas políticas passam a perseguir 2× o tempo de trazer cada modelo.
- ***EDF with swap-time slack*:** a folga de um modelo que precisa de troca desconta o tempo de troca dele (e não só o
  de carga); uma vítima só é aceita se, mesmo esperando o próprio tempo de voltar, o prazo dela continua depois do de
  quem entra.
- ***Size-aware residency-aware VLT*:** troca só se o ganho supera a **soma** dos custos de todas as vítimas (antes,
  cada vítima era comparada sozinha), com o conjunto de menor custo total.

**Resultado com o 32B** (os mesmos 3 cenários; antes = primeira campanha, prazo de 5× a carga):

<!-- tabela:p5_32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF, antes (prazo 5× a carga) | 32,1 [14,5–48,8] | 16,6 [10,5–20,1] | 20,4 [12,3–24,7] | 16,5 [10,5–20,1] | 8,7 [0,0–24,3] | 0,84 [0,73–0,92] | 0,3 [0,0–1,0] | 1 de 3 | 49,0 s [17,9–95,6] | 167 s [46–244] | 83 [63–114] |
| EDF (prazo 2× troca) | 32,4 [19,7–43,6] | 18,4 [14,7–23,1] | 21,5 [16,7–26,5] | 18,4 [14,7–23,1] | 1,9 [0,0–4,2] | 0,86 [0,83–0,90] | 0,3 [0,0–1,0] | 1 de 3 | 51,2 s [20,4–85,4] | 197 s [46–331] | 80 [68–101] |
| EDF with swap-time slack | 40,6 [16,9–58,1] | 21,2 [6,4–31,3] | 25,5 [7,7–36,0] | 21,2 [6,4–31,3] | 1,5 [0,0–4,5] | 0,86 [0,76–0,93] | 0,7 [0,0–1,0] | 2 de 3 | 24,5 s [13,4–44,2] | 181 s [39–305] | 94 [71–124] |
| Residency-aware VLT, antes (prazo 5× a carga) | 21,8 [12,6–29,5] | 12,6 [6,7–18,5] | 15,2 [8,4–22,1] | 12,6 [6,7–18,5] | 5,3 [0,0–14,3] | 0,81 [0,70–0,87] | 0,3 [0,0–1,0] | 1 de 3 | 71,6 s [28,7–144,0] | 118 s [45–167] | 94 [83–111] |
| Residency-aware VLT (prazo 2× troca) | 29,8 [12,7–42,1] | 14,8 [5,8–22,2] | 18,7 [7,7–26,5] | 14,8 [5,8–22,2] | 11,9 [0,0–21,3] | 0,85 [0,75–0,91] | 0,3 [0,0–1,0] | 1 de 3 | 54,2 s [20,9–108,9] | 111 s [46–169] | 77 [69–82] |
| Size-aware residency-aware VLT | 24,4 [14,4–36,2] | 15,6 [7,2–27,0] | 18,6 [10,2–30,4] | 15,6 [7,2–27,0] | 6,6 [0,0–19,7] | 0,79 [0,64–0,90] | 1,3 [0,0–3,0] | 2 de 3 | 72,3 s [42,1–126,5] | 132 s [89–171] | 62 [50–72] |
<!-- /tabela -->

**Resultado sem o 32B** (3 cenários):

<!-- tabela:p5_n32 -->
| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF (prazo 2× troca) | 74,8 [61,9–89,2] | 58,3 [38,0–75,6] | 64,4 [46,7–80,6] | 58,2 [38,0–75,6] | 59,5 [45,2–77,0] | 0,98 [0,97–1,00] | 0,0 | 0 de 3 | 2,4 s [0,1–6,9] | 31 s [12–43] | 101 [76–125] |
| EDF with swap-time slack | 72,9 [56,7–88,0] | 55,4 [33,9–75,5] | 61,1 [40,2–80,7] | 55,4 [33,8–75,5] | 56,0 [45,3–61,7] | 0,98 [0,97–0,99] | 0,0 | 0 de 3 | 3,5 s [0,1–10,0] | 30 s [15–44] | 97 [81–109] |
| Residency-aware VLT (prazo 2× troca) | 70,3 [56,4–83,2] | 54,4 [35,7–70,0] | 60,3 [43,0–75,1] | 54,4 [35,7–70,0] | 54,0 [42,9–69,0] | 0,99 [0,98–1,00] | 0,0 | 0 de 3 | 3,2 s [0,2–9,3] | 31 s [18–42] | 103 [86–129] |
| Size-aware residency-aware VLT | 74,1 [68,3–79,9] | 59,8 [54,3–66,5] | 66,6 [60,8–73,9] | 59,7 [54,2–66,4] | 51,7 [47,0–59,5] | 0,96 [0,95–0,98] | 0,0 | 0 de 3 | 0,3 s [0,2–0,4] | 29 s [25–36] | 90 [85–95] |
<!-- /tabela -->

Por classe de tamanho:

<!-- tabela:p5_n32_classe -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| EDF (prazo 2× troca) | 76,8 [67,1–89,8] | 73,3 [69,6–80,7] | 70,7 [45,2–89,2] |
| EDF with swap-time slack | 77,1 [67,5–88,1] | 66,4 [46,2–83,7] | 68,8 [47,1–93,8] |
| Residency-aware VLT (prazo 2× troca) | 73,9 [64,6–83,2] | 69,2 [55,2–85,2] | 57,7 [42,9–80,0] |
| Size-aware residency-aware VLT | 65,2 [60,5–72,0] | 93,9 [90,5–96,4] | 99,4 [98,2–100,0] |
<!-- /tabela -->

Memória × tempo ÷ fração das requisições, por classe (1 = memória proporcional à demanda):

<!-- tabela:p5_n32_gbs -->
| Política | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- |
| EDF (prazo 2× troca) | 0,63 [0,51–0,81] | 2,61 [1,30–4,67] | 4,99 [1,06–9,77] |
| EDF with swap-time slack | 0,65 [0,49–0,87] | 2,56 [1,12–4,83] | 5,07 [1,12–9,96] |
| Residency-aware VLT (prazo 2× troca) | 0,62 [0,51–0,80] | 2,56 [1,10–4,66] | 5,03 [1,26–9,80] |
| Size-aware residency-aware VLT | 0,53 [0,42–0,71] | 3,03 [1,27–5,47] | 5,62 [1,26–11,23] |
<!-- /tabela -->

- Com o 32B: o desconto do tempo de troca é a melhor das adaptações por prazo (EDF 32 → 41%, TTFT p50 51 → 25 s);
  o prazo novo sozinho ajuda a *Residency-aware VLT* (22 → 30%). Todas continuam muito abaixo da *Idle eviction 10 s*.
- Sem o 32B: a *Size-aware residency-aware VLT* leva os médios a 94–99% e o TTFT p50 a 0,3 s, mas os pequenos caem
  para 65%: troca menos e segura os modelos grandes, de novo a fome mudando de lado.
- Nenhum modelo a 0% sem o 32B; com o 32B, as adaptações deixam 0,7–1,3 modelos pequenos a 0% por execução.

> **Nota do apresentador:** o prazo novo corrigiu um defeito de medida, não da política: com ele, as políticas por
> prazo deixam de perseguir requisições já perdidas. Mas elas continuam trocando demais quando o 32B está na
> mistura: cada troca dele custa 11 s e várias vítimas.

---

## 15. Tabela final: linhas de base contra as estratégias modificadas

**Sem o 32B** (3 cenários, 1 repetição; mesmas execuções dos slides 7, 13 e 14):

<!-- tabela:final_n32 -->
| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 85,8 [76,2–97,6] | 77,3 [66,9–92,8] | 82,2 [72,0–95,2] | 77,2 [66,8–92,8] | 33,5 [11,0–66,2] | 0,92 [0,86–0,98] | 0,0 | 0 de 3 | 0,2 s [0,1–0,3] | 38 s [0–73] | 63 [40–79] |
| Throughput swap | base | 80,7 [69,6–94,6] | 70,9 [53,3–90,6] | 75,1 [61,1–92,2] | 70,8 [53,2–90,5] | 44,0 [38,9–52,9] | 0,96 [0,94–0,98] | 0,0 | 0 de 3 | 0,3 s [0,1–0,6] | 23 s [1–37] | 53 [28–82] |
| EDF (prazo 2× troca) | base | 74,8 [61,9–89,2] | 58,3 [38,0–75,6] | 64,4 [46,7–80,6] | 58,2 [38,0–75,6] | 59,5 [45,2–77,0] | 0,98 [0,97–1,00] | 0,0 | 0 de 3 | 2,4 s [0,1–6,9] | 31 s [12–43] | 101 [76–125] |
| Residency-aware VLT (prazo 2× troca) | base | 70,3 [56,4–83,2] | 54,4 [35,7–70,0] | 60,3 [43,0–75,1] | 54,4 [35,7–70,0] | 54,0 [42,9–69,0] | 0,99 [0,98–1,00] | 0,0 | 0 de 3 | 3,2 s [0,2–9,3] | 31 s [18–42] | 103 [86–129] |
| EDF with swap-time slack | modificada | 72,9 [56,7–88,0] | 55,4 [33,9–75,5] | 61,1 [40,2–80,7] | 55,4 [33,8–75,5] | 56,0 [45,3–61,7] | 0,98 [0,97–0,99] | 0,0 | 0 de 3 | 3,5 s [0,1–10,0] | 30 s [15–44] | 97 [81–109] |
| Size-aware residency-aware VLT | modificada | 74,1 [68,3–79,9] | 59,8 [54,3–66,5] | 66,6 [60,8–73,9] | 59,7 [54,2–66,4] | 51,7 [47,0–59,5] | 0,96 [0,95–0,98] | 0,0 | 0 de 3 | 0,3 s [0,2–0,4] | 29 s [25–36] | 90 [85–95] |
| Starvation-aware Throughput swap v1 | modificada | 77,6 [57,7–95,1] | 65,0 [39,6–89,8] | 69,4 [46,3–91,9] | 65,0 [39,5–89,8] | 46,4 [35,3–57,1] | 0,96 [0,96–0,97] | 0,0 | 0 de 3 | 2,5 s [0,1–7,3] | 25 s [1–45] | 85 [41–124] |
| Starvation-aware Throughput swap v2 ¹ | modificada | 78,6 [64,2–95,2] | 67,3 [48,5–90,3] | 71,8 [55,1–92,5] | 67,2 [48,5–90,2] | 52,6 [49,6–58,6] | 0,97 [0,96–0,98] | 0,0 | 0 de 3 | 0,6 s [0,1–1,5] | 25 s [1–42] | 75 [43–104] |
| Starvation-aware Throughput swap v3 ¹ | modificada | 81,3 [71,2–95,7] | 69,9 [55,3–91,8] | 74,2 [61,5–93,4] | 69,9 [55,2–91,8] | 49,9 [47,3–51,4] | 0,97 [0,96–0,98] | 0,0 | 0 de 3 | 0,3 s [0,1–0,5] | 23 s [0–37] | 77 [40–108] |
<!-- /tabela -->

**Com o 32B, campanha nova** (3 dos 8 cenários: grandes populares 0,9 e 2,1, popularidade real; 1 repetição, todas no
mesmo job):

<!-- tabela:final_d76 -->
| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 74,8 [54,1–95,7] | 59,8 [43,3–90,0] | 69,5 [51,2–94,6] | 59,8 [43,3–89,8] | 0,0 | 0,75 [0,58–0,93] | 2,0 [1,0–4,0] | 3 de 3 | 1,6 s [0,2–3,2] | 253 s [1–443] | 78 [62–88] |
| Throughput swap | base ² | 46,3 [22,8–84,3] | 33,6 [9,3–68,7] | 39,0 [13,8–77,5] | 33,6 [9,3–68,6] | 15,3 [7,4–25,2] | 0,84 [0,77–0,92] | 0,0 | 0 de 3 | 42,9 s [0,3–84,2] | 103 s [28–152] | 74 [57–94] |
| EDF (prazo 2× troca) | base | 32,4 [19,7–43,6] | 18,4 [14,7–23,1] | 21,5 [16,7–26,5] | 18,4 [14,7–23,1] | 1,9 [0,0–4,2] | 0,86 [0,83–0,90] | 0,3 [0,0–1,0] | 1 de 3 | 51,2 s [20,4–85,4] | 197 s [46–331] | 80 [68–101] |
| Residency-aware VLT (prazo 2× troca) | base | 29,8 [12,7–42,1] | 14,8 [5,8–22,2] | 18,7 [7,7–26,5] | 14,8 [5,8–22,2] | 11,9 [0,0–21,3] | 0,85 [0,75–0,91] | 0,3 [0,0–1,0] | 1 de 3 | 54,2 s [20,9–108,9] | 111 s [46–169] | 77 [69–82] |
| EDF with swap-time slack | modificada | 40,6 [16,9–58,1] | 21,2 [6,4–31,3] | 25,5 [7,7–36,0] | 21,2 [6,4–31,3] | 1,5 [0,0–4,5] | 0,86 [0,76–0,93] | 0,7 [0,0–1,0] | 2 de 3 | 24,5 s [13,4–44,2] | 181 s [39–305] | 94 [71–124] |
| Size-aware residency-aware VLT | modificada | 24,4 [14,4–36,2] | 15,6 [7,2–27,0] | 18,6 [10,2–30,4] | 15,6 [7,2–27,0] | 6,6 [0,0–19,7] | 0,79 [0,64–0,90] | 1,3 [0,0–3,0] | 2 de 3 | 72,3 s [42,1–126,5] | 132 s [89–171] | 62 [50–72] |
| Starvation-aware Throughput swap v3 | modificada | 28,3 [11,8–43,8] | 17,9 [7,4–26,2] | 20,5 [8,6–30,6] | 17,9 [7,4–26,2] | 3,3 [0,0–9,9] | 0,72 [0,54–0,89] | 2,0 [0,0–3,0] | 2 de 3 | 52,4 s [26,1–87,6] | 116 s [60–179] | 68 [56–86] |
<!-- /tabela -->

**Com o 32B, primeira campanha, os mesmos 3 cenários** (2 repetições; EDF e VLT 1 repetição, prazo de 5× a carga):

<!-- tabela:final_r12 -->
| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 74,3 [52,7–95,0] | 55,1 [35,0–88,2] | 65,8 [49,4–94,1] | 55,0 [35,0–88,0] | 0,0 | 0,76 [0,56–0,93] | 1,8 [1,0–4,0] | 6 de 6 | 3,2 s [0,2–5,7] | 241 s [1–441] | 78 [61–86] |
| Throughput swap (com o vazamento) | base | 53,3 [28,6–84,8] | 39,1 [9,6–72,1] | 43,6 [11,4–78,9] | 39,0 [9,6–71,7] | 17,2 [3,4–26,4] | 0,89 [0,85–0,92] | 0,0 | 0 de 6 | 58,1 s [0,2–196,0] | 231 s [29–451] | 70 [58–91] |
| EDF | base | 32,1 [14,5–48,8] | 16,6 [10,5–20,1] | 20,4 [12,3–24,7] | 16,5 [10,5–20,1] | 8,7 [0,0–24,3] | 0,84 [0,73–0,92] | 0,3 [0,0–1,0] | 1 de 3 | 49,0 s [17,9–95,6] | 167 s [46–244] | 83 [63–114] |
| Residency-aware VLT | base | 21,8 [12,6–29,5] | 12,6 [6,7–18,5] | 15,2 [8,4–22,1] | 12,6 [6,7–18,5] | 5,3 [0,0–14,3] | 0,81 [0,70–0,87] | 0,3 [0,0–1,0] | 1 de 3 | 71,6 s [28,7–144,0] | 118 s [45–167] | 94 [83–111] |
| Idle eviction 10 s + reserva k = 0 | modificada (retirada) | 68,2 [40,5–90,1] | 49,2 [27,7–85,8] | 58,7 [34,1–87,9] | 49,2 [27,7–85,7] | 0,0 | 0,31 [0,13–0,47] | 5,7 [4,0–10,0] | 6 de 6 | 22,9 s [0,2–75,3] | 203 s [14–395] | 32 [21–45] |
| Idle eviction 10 s + reserva k = 2 | modificada (retirada) | 66,9 [34,5–90,1] | 45,0 [26,6–80,4] | 54,3 [29,9–88,9] | 44,7 [26,6–79,5] | 0,6 [0,0–1,8] | 0,41 [0,17–0,61] | 3,3 [0,0–9,0] | 4 de 6 | 21,4 s [0,2–69,6] | 195 s [16–394] | 34 [19–49] |
| Throughput swap + Best-fit victims | modificada | 48,9 [28,3–66,7] | 40,7 [14,7–61,6] | 43,7 [18,6–65,1] | 40,6 [14,7–61,2] | 14,0 [4,5–19,0] | 0,89 [0,87–0,93] | 0,0 | 0 de 3 | 63,8 s [0,3–181,6] | 285 s [97–452] | 64 [60–70] |
| Residency-aware VLT + Best-fit victims | modificada | 26,5 [14,6–35,5] | 16,9 [8,1–26,7] | 19,5 [9,8–29,7] | 16,9 [8,1–26,7] | 11,4 [0,0–25,0] | 0,81 [0,64–0,90] | 0,7 [0,0–2,0] | 2 de 6 | 62,7 s [33,6–114,7] | 130 s [58–196] | 68 [55–75] |
<!-- /tabela -->

**Com o 32B, primeira campanha, os 7 cenários** (2 repetições; EDF, VLT e Best-fit victims da Throughput swap: 1 repetição):

<!-- tabela:final_r12_h7 -->
| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e tpot | Pior modelo | Justiça (Jain) | Modelos a 0% por execução | Execuções com modelo a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 77,9 [52,7–99,7] | 65,2 [35,0–94,3] | 72,5 [49,4–98,2] | 65,1 [35,0–94,3] | 10,7 [0,0–75,0] | 0,83 [0,56–0,99] | 1,2 [0,0–4,0] | 12 de 14 | 2,0 s [0,0–5,7] | 173 s [0–441] | 78 [32–125] |
| Throughput swap (com o vazamento) | base | 69,0 [28,6–99,5] | 59,0 [9,6–97,7] | 62,1 [11,4–98,7] | 58,6 [9,6–97,7] | 19,2 [0,0–75,0] | 0,91 [0,85–0,99] | 0,2 [0,0–1,0] | 3 de 14 | 26,2 s [0,0–196,0] | 180 s [0–461] | 67 [44–91] |
| EDF | base | 52,6 [14,5–98,6] | 38,6 [10,5–93,8] | 43,4 [12,3–96,5] | 38,6 [10,5–93,8] | 23,8 [0,0–75,0] | 0,89 [0,73–1,00] | 0,1 [0,0–1,0] | 1 de 7 | 25,4 s [0,0–95,6] | 107 s [0–244] | 90 [63–132] |
| Residency-aware VLT | base | 44,7 [12,6–98,6] | 33,0 [6,7–88,9] | 37,4 [8,4–94,8] | 32,9 [6,7–88,9] | 22,9 [0,0–75,0] | 0,89 [0,70–0,99] | 0,1 [0,0–1,0] | 1 de 7 | 38,0 s [0,0–144,0] | 78 s [2–167] | 105 [77–155] |
| Idle eviction 10 s + reserva k = 0 | modificada (retirada) | 65,2 [32,6–99,3] | 53,1 [24,2–93,7] | 59,1 [29,8–97,5] | 53,0 [24,1–93,7] | 15,6 [0,0–75,0] | 0,55 [0,13–1,00] | 3,2 [0,0–10,0] | 8 de 14 | 27,9 s [0,0–75,3] | 185 s [0–434] | 50 [21–124] |
| Idle eviction 10 s + reserva k = 2 | modificada (retirada) | 65,4 [34,5–99,7] | 52,8 [26,6–94,3] | 58,6 [29,9–98,0] | 52,7 [26,6–94,3] | 18,3 [0,0–75,0] | 0,62 [0,17–0,99] | 2,3 [0,0–9,0] | 6 de 14 | 25,4 s [0,0–92,7] | 180 s [0–412] | 51 [19–124] |
| Throughput swap + Best-fit victims | modificada | 67,5 [28,3–99,6] | 60,0 [14,7–97,4] | 62,5 [18,6–98,4] | 59,5 [14,7–97,4] | 19,2 [0,0–75,0] | 0,91 [0,87–0,99] | 0,1 [0,0–1,0] | 1 de 7 | 28,3 s [0,0–181,6] | 204 s [0–452] | 64 [51–81] |
| Residency-aware VLT + Best-fit victims | modificada | 47,6 [14,6–98,4] | 37,5 [8,1–91,4] | 40,9 [9,8–94,4] | 37,4 [8,1–91,4] | 28,2 [0,0–75,0] | 0,89 [0,64–0,99] | 0,3 [0,0–2,0] | 2 de 14 | 33,1 s [0,0–114,7] | 88 s [0–196] | 78 [55–125] |
<!-- /tabela -->

¹ Em jobs à parte (sem par no mesmo job com as linhas de base). ² Com a retenção da memória da troca e o vazamento
corrigido.

> **Nota do apresentador:** a tabela de cima é a resposta "sem o 32B": as linhas de base já não deixam ninguém sem
> atendimento, e as modificações mudam pouco o total. As duas de baixo são o caso difícil: com o 32B, só a
> *Throughput swap* não deixa nenhum modelo a 0%, e nenhuma modificação até agora melhora isso sem perder total.

---

## 16. Conclusões

1. **A fome por tamanho é sobretudo um problema do modelo muito grande.** Sem o 32B (pesos 0,74× a GPU), nenhuma
   política deixa modelo sem atendimento; com o 32B (1,18×), a regra do Prism (*Idle eviction 10 s*) deixa 1,2 a 2
   modelos a 0% por execução: o 32B quando é pouco pedido, o 14B quando o 32B é popular.
2. **Cada correção testada até agora move a fome de lugar em vez de acabar com ela.** A reserva de memória tira o 32B
   do zero e põe modelos pequenos no zero; a *Starvation-aware Throughput swap* e a *Size-aware residency-aware VLT*
   protegem os grandes e derrubam os pequenos.
3. **A *Throughput swap* (com a retenção corrigida) é a única sem modelos a 0% com o 32B** nos cenários prontos, com o
   melhor pior modelo (15%) e a menor cauda (p90 de 103 s), ao custo de 28 pontos no total em relação à *Idle eviction
   10 s*.
4. **Sem o 32B, a escolha volta a ser a de sempre, total contra justiça:** *Idle eviction 10 s* com o maior total
   (85,8%) e o pior modelo mais baixo (33,5%); EDF com o melhor pior modelo (59,5%) e 11 pontos a menos no total;
   *Starvation-aware Throughput swap v3* no meio (81,3% e 49,9%).
5. **Justiça:** sem o 32B, todas ficam com Jain ≥ 0,92 e as políticas por prazo chegam a 0,98–0,99; com o 32B, a
   mais justa fica em 0,84–0,86 (*Throughput swap*, EDF e *Residency-aware VLT*) e as modificações que protegem os
   grandes baixam a justiça (reserva 0,55, *Starvation-aware Throughput swap v3* 0,72).
6. **Políticas por prazo:** medir o prazo pelo tempo de troca corrigiu o alvo; descontar o tempo de troca na folga
   (*EDF with swap-time slack*) é a adaptação que mais ajuda com o 32B, mas elas continuam trocando demais.

> **Nota do apresentador:** fechar com o que mudou desde a primeira versão: o teste sem o 32B mostrou que o problema
> está concentrado num modelo que sozinho ocupa quase metade da GPU, e a contagem por modelo mostrou que as soluções
> de reserva só trocavam quem passa fome.

---

## 17. Próximos passos

- **Terminar a campanha com o 32B** (5 cenários restantes: uniforme, pequenos populares 0,9 e 2,1, rajadas, controle)
  e atualizar os slides 11, 13, 14 e 15.
- **Reter só o que falta:** na *Starvation-aware Throughput swap*, o modelo da troca segura só a memória que ainda vai
  faltar quando as vítimas saírem, e os pequenos usam o resto enquanto elas terminam (implementado e testado em
  unidade; falta rodar).
- **Outros critérios de fome** para decidir quem ganha a troca forçada (hoje: 5 trocas de espera).
- **Decidir o tratamento do 32B:** aceitar que um modelo de quase meia GPU numa GPU sobrecarregada tem um custo que
  nenhuma política divide bem, ou limitar quantas trocas forçadas ele pode causar por intervalo.

> **Nota do apresentador:** apresentar como opções para decidir, não como plano fechado.

---

## Apêndice: reprodução

| Nome nesta apresentação | Código interno | Variáveis de ambiente (além das comuns) |
| --- | --- | --- |
| Idle eviction 10 s | A0.2+A1 | `PRISM_IDLE_THRESHOLD=10 PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30 PRISM_MIN_RESIDENCY=10` |
| Throughput swap | A0.4 (retenção D69; vazamento P18 corrigido na D75) | `PRISM_EVICTION=throughput PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0` + A1 |
| EDF / Residency-aware VLT (prazo de 5× a carga) | A2.1 / A9.2 (S3 kA=5) | `PRISM_EVICTION=edf` / `PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1`, `PRISM_OVL_SLO_SPEC=S3:kA=5,kD=5` + A1 |
| EDF / Residency-aware VLT (prazo 2× troca) | A2.1 / A9.2 (S6 kR=2) | as mesmas com `PRISM_OVL_SLO_SPEC=S6:kR=2,kD=5` |
| EDF with swap-time slack | A14.3 | EDF + `PRISM_EDF_COST_AWARE=1`, S6 kR=2 |
| Size-aware residency-aware VLT | A14.2 | VLT + `PRISM_LVF_SIZE_AWARE=1`, S6 kR=2 |
| Reserva de memória k = 0 / 2 | A14.5 (retirada, D80) | Idle eviction 10 s + `PRISM_RESERVE=1 PRISM_RESERVE_KF=0` (ou `2`) |
| Reserva planejada | A14.7 (descartada, D80; código no commit `60c187e`) | smoke `c95598d0`, `reports/data/F14/a147/` |
| Best-fit victims | A14.6 | `PRISM_VICTIM_BESTFIT=1` |
| Starvation-aware Throughput swap v1 / v2 / v3 | A14.8 (D76 / D78 / D79) | Throughput swap + `PRISM_SWAP_AGING=hrrn PRISM_SWAP_STARVE_S=5` (a versão é a do código do job) |
| Prazo principal (2× troca) | S6 kR=2 | Ĉ_rot de `reports/registro/c_rot_f14.json` (`slo_metrics.py`) |
| Sem o 32B | mistura `mix15p` sem o Qwen2.5-32B (D77) | `PRISM_H_WORKLOADS=polyaxon/configs/h_workloads_no32b.json` |

- Comuns: `PRISM_CROT_FILE=reports/registro/c_rot_f14.json`, sem preempção (D68), sem folga fixa (D69). Suítes por
  `polyaxon/f14_suites.sh` (`F14_ARMS`, `F14_REP`, `F14_TAG`, `F14_WORKLOADS`, `F14_EXTRA_ENV`).
- Jobs (Polyaxon `kunumi/hpc4ai`):
  - primeira campanha com o 32B: `f14p-{g09,g21,real}-r1b`, `f14p-{unif,p09,p21,g09b,c10}-r1`, `f14p-*-r2`
    (`reports/data/F14/campanha2/jobs.tsv`, validação em `reports/data/F14/validador2/`);
  - sem o 32B: `f14n32-{g09,unif,p09}-r1` (v1 e linhas de base), `f14n32v2-r1`, `f14n32v3-r1`
    (`reports/data/F14/n32/jobs*.tsv`, validação em `reports/data/F14/n32/validador/`); `f14n32-real-r1` fora (sem
    sobrecarga, verificação V12);
  - campanha nova com o 32B (em andamento): `f14d76-{g09,g21,real}-r1` (validação copiada em
    `reports/data/F14/apresentacao/d76_validador/`).
- Análise: `/mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_analysis.py <destino> <validador>.csv ...` para
  cada campanha (destinos `reports/data/F14/apresentacao/r12`, `reports/data/F14/n32/analise`,
  `reports/data/F14/apresentacao/d76_parcial`); tabelas desta apresentação:
  `polyaxon/f14_apresentacao_tabelas.py reports/data/F14/apresentacao/tabelas.md "<esta apresentação>.md"` (preenche
  as tabelas entre os marcadores `<!-- tabela:... -->`; média [mín–máx] sobre as execuções, justiça de Jain e memória ×
  tempo por classe).
- Diagnóstico da reserva parada: `polyaxon/f14_diag_stall.py`; ocupação da GPU por política:
  `polyaxon/f14_diag_ocupacao.py`.
- Decisões D62–D80 em `reports/registro/decisoes.md`; referências R1 (Prism), R5 (MuxServe), R11 (DeltaZip),
  R14 (LMSYS-Chat-1M), R15 (backfilling), R19/R20 (preempção no Kubernetes e no Borg), R21 (HRRN) em
  `reports/registro/referencias.md`.
