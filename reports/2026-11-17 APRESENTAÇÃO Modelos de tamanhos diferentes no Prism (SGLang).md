# Modelos de tamanhos diferentes numa GPU no Prism, SGLang (2026-11-17, reestruturada em 2026-11-19)

Uma GPU H200 servindo de 14 a 15 modelos de 1B a 32B parâmetros, com memória para só parte deles ao mesmo tempo. A
pergunta: quando os modelos têm tamanhos diferentes, as políticas de troca continuam funcionando, ou algum modelo fica
sem atendimento? E o que muda quando a política passa a levar o tamanho em conta?

**O que mudou nesta versão (2026-11-19)**
- Entram os testes **sem o modelo de 32B** (14 modelos, uma configuração "mais fácil", ainda sobrecarregada).
- A apresentação segue a ordem: modelos → dados → popularidade → comportamento das políticas de base → cada problema,
  o que fizemos para corrigir e o resultado → tabela final (linhas de base contra as versões modificadas).
- **Um prazo só em todas as tabelas:** primeiro token em até **2× o tempo de trazer o modelo para a GPU** (o mesmo
  prazo que as políticas novas perseguem). A versão anterior usava 5× o tempo de carga, que para os modelos de 1B e 3B
  (3 s e 4,2 s) é menor que o próprio tempo de troca (5,4 s e 5,8 s): toda requisição que precisava de troca já nascia
  perdida.
- **Fome medida por modelo, não só no 32B:** contamos quantos modelos terminam a execução com 0% no prazo. Isso mudou a
  leitura da reserva de memória (problema 1): ela tira o 32B da fome, mas deixa modelos pequenos com 0%.
- Os resultados com o 32B das políticas novas vêm de uma campanha ainda em andamento: **3 dos 8 cenários** prontos.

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

> **Nota do apresentador:** este é o motivo de toda a rodada. Nos testes anteriores todos os modelos eram 8B (ou
> quase), e uma troca era sempre "um sai, um entra". Aqui a simetria some, e aparece um modo de falha novo: a fome por
> tamanho. O resto da apresentação mede se isso acontece, o que tentamos para evitar e quanto cada tentativa custou.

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

> **Nota do apresentador:** a escolha dos modelos segue a proporção que o próprio Prism avalia. O Prism só serve
> tamanhos tão diferentes espalhados em 32 GPUs; colocar todos numa GPU é o cenário novo. O teste sem o 32B responde
> a uma pergunta que veio da primeira rodada: o que é problema do tamanho em geral e o que é problema específico de
> um modelo que sozinho ocupa quase metade da GPU.

---

## 3. Os dados e o que conta como "atendido a tempo"

**Requisições.** Tamanhos tirados do trace de conversas do Azure LLM (produção):

| | Média | Mediana | p90 | Máximo |
| --- | --- | --- | --- | --- |
| Tokens de entrada | 1.149 | 1.024 | 2.738 | 4.096 (teto) |
| Tokens de saída | 215 | 134 | 425 | 1.000 |

- 4 requisições/s no total, chegadas aleatórias (Poisson), 600 s de carga + 300 s de espera pelas respostas: ~2.400
  requisições por execução. O que não é respondido até o fim conta como perdido.
- Todas as políticas de um mesmo cenário rodam no mesmo job, intercaladas, para que a variação de velocidade do nó não
  se confunda com efeito da política.

**Prazos.** Todas as porcentagens são sobre as requisições **enviadas**.

| Medida | Definição | 1B | 3B | 7B/8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- |
| **Prazo principal (2× troca)** | primeiro token em até 2× o tempo de trazer o modelo | 10,8 s | 11,7 s | 13,3 s | 17,5 s | 22,5 s |
| Prazo absoluto | primeiro token em até 1 s (e 5 s) | 1 s | 1 s | 1 s | 1 s | 1 s |
| Geração | tempo entre tokens até 5× o p95 do modelo sozinho numa GPU | | | | | |
| **Modelo a 0%** | modelo com requisições que termina a execução sem nenhuma no prazo principal | | | | | |

> **Nota do apresentador:** o prazo principal dá a cada modelo a mesma folga em relação ao custo de trazê-lo: um 32B
> não responde tão rápido quanto um 1B depois de ficar fora da GPU. Com 2× a troca, uma requisição que chega com o
> modelo fora ainda pode ser atendida, desde que a troca comece logo. A geração quase nunca reprova (≥ 97% em todas as
> políticas), então o que separa as políticas é o tempo até o primeiro token. "Modelo a 0%" é a medida do nosso
> objetivo: nenhum modelo pode ficar sem atendimento.

---

## 4. A popularidade: quem é pedido muda tudo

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

> **Nota do apresentador:** cada cenário mexe numa coisa só: qual tamanho é popular e quão concentrada é a demanda.
> O caso interessante é o do meio: o modelo grande é pedido pouco, mas é pedido. É aí que a fome aparece.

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

> **Nota do apresentador:** nenhuma dessas quatro foi pensada para tamanhos diferentes. A *Idle eviction 10 s* é o
> comportamento do Prism publicado e fica intocada como referência: ela mostra que "só tirar quem está ocioso" falha
> sob sobrecarga. As outras três são as nossas políticas das rodadas anteriores. Na primeira campanha as duas
> políticas por prazo perseguiam o prazo de 5× a carga; nas seguintes, o de 2× a troca (problema 5).

---

## 6. Comportamento das linhas de base com o 32B

7 cenários (sem o controle de 8 modelos), média de 2 repetições (EDF e VLT: 1 repetição):

| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e geração | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | **77,9%** | **65,2%** | **72,5%** | **65,1%** | 10,7% | **1,2** | **2,0 s** | 172,8 s | 78 |
| Throughput swap | 69,0% | 59,0% | 62,1% | 58,6% | 19,2% | 0,2 | 26,2 s | 179,6 s | 67 |
| EDF | 52,6% | 38,6% | 43,4% | 38,6% | **23,8%** | 0,1 | 25,4 s | 106,6 s | 90 |
| Residency-aware VLT | 44,7% | 33,0% | 37,4% | 32,9% | 22,9% | 0,1 | 38,0 s | **78,3 s** | 105 |

Por classe de tamanho (no prazo):

| Política | 1–3B | 4–8B | 9–30B (14B) | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 74,6% | **70,4%** | 45,7% | **55,5%** |
| Throughput swap | **83,6%** | 66,0% | **47,1%** | 21,8% |
| EDF | 62,6% | 60,0% | 44,6% | 27,1% |
| Residency-aware VLT | 55,8% | 50,9% | 40,3% | 30,0% |

- A *Idle eviction 10 s* atende mais no total, mas é a única que deixa modelos com 0% com frequência (1,2 por execução).
- A *Throughput swap* favorece os pequenos e quase abandona o 32B (21,8%).
- As políticas por prazo protegem melhor o pior modelo e cortam a cauda (p90 de 78–107 s contra 170–180 s), mas
  perdem 25–33 pontos no total.

> **Nota do apresentador:** cada política escolhe, sem dizer, quem sacrifica. As médias escondem o principal: na
> *Idle eviction 10 s* o 32B não é "atendido pela metade": ou recebe tudo, ou nada (slide 9).

---

## 7. Comportamento das linhas de base sem o 32B

3 cenários (uniforme, grandes populares 0,9, pequenos populares 0,9), 1 repetição; as políticas por prazo já com o
prazo de 2× a troca:

| Política | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e geração | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | **85,8%** | **77,3%** | **82,2%** | **77,2%** | 33,5% | 0 | **0,2 s** | 37,5 s | 63 |
| Throughput swap | 80,7% | 70,9% | 75,1% | 70,8% | 44,0% | 0 | 0,3 s | **23,0 s** | 53 |
| EDF | 74,8% | 58,3% | 64,4% | 58,2% | **59,5%** | 0 | 2,4 s | 31,4 s | 101 |
| Residency-aware VLT | 70,3% | 54,4% | 60,3% | 54,4% | 54,0% | 0 | 3,2 s | 31,5 s | 103 |

| Política | 1–3B | 4–8B | 14B | | Uniforme | Grandes populares | Pequenos populares |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 83,2% | **74,8%** | 70,4% | | 76,2% | **83,4%** | **97,6%** |
| Throughput swap | **85,1%** | 55,9% | 62,5% | | **77,9%** | 69,6% | 94,6% |
| EDF | 76,8% | 73,3% | **70,7%** | | 73,4% | 61,9% | 89,2% |
| Residency-aware VLT | 73,9% | 69,2% | 57,7% | | 71,2% | 56,4% | 83,2% |

- **Sem o 32B, nenhuma política deixa modelo com 0%.** A fome por tamanho é, em grande parte, um efeito do 32B: um
  modelo que precisa de quase metade da GPU livre de uma vez.
- O 14B ainda sofre na *Idle eviction 10 s* quando é pouco pedido (45% no uniforme, 66% em pequenos populares).
- A *Throughput swap* continua desfavorecendo os médios (4–8B: 55,9%).
- As políticas por prazo ficam a 11–15 pontos da *Idle eviction 10 s* no total, mas com o pior modelo bem mais alto.

> **Nota do apresentador:** o teste sem o 32B separa os dois efeitos. Com peças de tamanho parecido, as políticas
> de base funcionam: ninguém passa fome, e a diferença entre elas vira a troca de sempre entre total e justiça. Os
> problemas a seguir aparecem com força quando o 32B está na mistura.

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

| Cenário (% das requisições para o 32B) | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Uniforme (6,5%) | **0%** | 0% | 11,6% | 12,9% |
| Pequenos populares, moderado (2,4%) | **0%** | 5,4% | 41,1% | 42,9% |
| Popularidade real (4,3%) | **0%** | 24,3% | 24,3% | 48,5% |
| Grandes populares, moderado (26,3%) | 100% | 3,4% | 1,8% | 1,8% |
| Grandes populares, com rajadas (26,9%) | 100% | 6,6% | 20,4% | 13,3% |
| Grandes populares, extremo (66,6%) | 99,8% | 23,9% | 1,5% | 1,5% |

E o 14B, quando o 32B é popular:

| Cenário | Idle eviction 10 s | Throughput swap | EDF | Residency-aware VLT |
| --- | --- | --- | --- | --- |
| Grandes populares, moderado | **0%** | 12,7% | 36,7% | 28,5% |
| Grandes populares, com rajadas | **0%** | 43,9% | 26,1% | 40,8% |
| Grandes populares, extremo | **0%** | 30,9% | 23,6% | 27,6% |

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

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | **77,9%** | **65,2%** | 10,7% | **1,2** | **2,0 s** | **172,8 s** | **74,6%** | **70,4%** | 45,7% | 55,5% |
| + reserva, k = 0 | 65,2% | 53,1% | 15,6% | 3,2 | 27,9 s | 184,9 s | 33,9% | 36,5% | **62,8%** | **86,3%** |
| + reserva, k = 2 | 65,4% | 52,8% | 18,3% | 2,3 | 25,4 s | 180,2 s | 36,7% | 44,1% | 59,4% | 74,4% |

- O 32B sai do zero em todos os cenários onde passava fome (uniforme 0 → 62%, pequenos populares 0 → 61%, real
  0 → 85%, com k = 0).
- **Mas os modelos a 0% aumentam (1,2 → 3,2 por execução):** quase todos são modelos de 1–3B (44 de 45 casos), nos
  cenários em que o 32B ou o 14B são populares. A fome mudou de lado.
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

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | 32B (g. pop. 0,9 / 2,1 / real) | 14B (idem) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap, antes | **53,3%** | **39,1%** | **17,2%** | 0 | 58,1 s | 231,5 s | 3 / 24 / 24% | 13 / 31 / 88% |
| Throughput swap, corrigida | 46,3% | 33,6% | 15,3% | 0 | **42,9 s** | **102,6 s** | 7 / 22 / 25% | 16 / 17 / 88% |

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

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | **68,9%** | 58,1% | **19,3%** | 0,3 | **21,2 s** | **176,0 s** | 68 |
| + Best-fit victims | 67,5% | **60,0%** | 19,2% | **0,1** | 28,3 s | 203,7 s | 64 |
| Residency-aware VLT | 44,7% | 33,0% | 22,9% | **0,1** | 38,0 s | **78,3 s** | 105 |
| + Best-fit victims | **47,0%** | **36,3%** | **26,2%** | 0,3 | **32,3 s** | 84,8 s | **77** |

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

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% | TTFT p50 | TTFT p90 | 4–8B | 14B | Grandes populares |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | 80,7% | **70,9%** | 44,0% | 0 | **0,3 s** | **23,0 s** | 55,9% | **62,5%** | 69,6% |
| Starvation-aware v1 | 77,6% | 65,0% | 46,4% | 0 | 2,5 s | 25,2 s | 56,1% | 48,5% | 57,7% |
| Starvation-aware v2 | 78,6% | 67,3% | **49,6%** | 0 | 0,6 s | 24,5 s | 58,6% | 56,1% | 64,2% |
| Starvation-aware v3 | **81,3%** | 69,9% | 47,3% | 0 | **0,3 s** | 23,3 s | **58,7%** | 62,2% | **71,2%** |

**Resultado com o 32B** (3 cenários prontos da campanha nova, mesmo job):

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | 32B (g. pop. 0,9 / 2,1 / real) | 14B (idem) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | **46,3%** | **33,6%** | **15,3%** | **0** | **42,9 s** | **102,6 s** | 7 / **22** / 25% | 16 / **17** / **88**% |
| Starvation-aware v3 | 28,3% | 17,9% | 3,3% | 2,0 | 52,4 s | 115,5 s | **10** / 5 / **50**% | **22** / 11 / 41% |

- Sem o 32B, cada versão melhorou a anterior; a v3 empata com a *Throughput swap* no total (81,3 contra 80,7) e
  melhora um pouco os médios, sem deixar ninguém a 0%.
- **Com o 32B, a v3 piora:** −18 pontos no total e 2 modelos pequenos a 0% por execução (no extremo e na popularidade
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

| Política | No prazo | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EDF, antes | 32,1% | 16,6% | **8,7%** | 0,3 | 49,0 s | **166,5 s** | 83 |
| EDF, prazo 2× troca | 32,4% | 18,4% | 1,9% | 0,3 | 51,2 s | 197,5 s | 80 |
| **EDF with swap-time slack** | **40,6%** | **21,2%** | 1,5% | 0,7 | **24,5 s** | 181,0 s | 94 |
| Residency-aware VLT, antes | 21,8% | 12,6% | 5,3% | 0,3 | 71,6 s | 118,0 s | 94 |
| Residency-aware VLT, prazo 2× troca | **29,8%** | 14,8% | **11,9%** | **0,3** | **54,2 s** | **111,2 s** | 77 |
| Size-aware residency-aware VLT | 24,4% | **15,6%** | 6,6% | 1,3 | 72,3 s | 131,6 s | **62** |

**Resultado sem o 32B** (3 cenários):

| Política | No prazo | TTFT < 1 s | Pior modelo | TTFT p50 | TTFT p90 | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EDF, prazo 2× troca | **74,8%** | **58,3%** | **59,5%** | **2,4 s** | 31,4 s | **76,8%** | 73,3% | **70,7%** |
| EDF with swap-time slack | 72,9% | 55,4% | 56,0% | 3,5 s | **29,5 s** | **77,1%** | 66,4% | 68,8% |
| Residency-aware VLT, prazo 2× troca | 70,3% | 54,4% | **54,0%** | 3,2 s | 31,5 s | **73,9%** | 69,2% | 57,7% |
| Size-aware residency-aware VLT | **74,1%** | **59,8%** | 51,7% | **0,3 s** | **29,1 s** | 65,2% | **93,9%** | **99,4%** |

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

| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e geração | Pior modelo | Modelos a 0% | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | **85,8%** | **77,3%** | **82,2%** | **77,2%** | 33,5% | 0 | **0,2 s** | 37,5 s | 63 |
| Throughput swap | base | 80,7% | 70,9% | 75,1% | 70,8% | 44,0% | 0 | 0,3 s | **23,0 s** | **53** |
| EDF (prazo 2× troca) | base | 74,8% | 58,3% | 64,4% | 58,2% | **59,5%** | 0 | 2,4 s | 31,4 s | 101 |
| Residency-aware VLT (prazo 2× troca) | base | 70,3% | 54,4% | 60,3% | 54,4% | 54,0% | 0 | 3,2 s | 31,5 s | 103 |
| EDF with swap-time slack | modificada | 72,9% | 55,4% | 61,1% | 55,4% | 56,0% | 0 | 3,5 s | 29,5 s | 97 |
| Size-aware residency-aware VLT | modificada | 74,1% | 59,8% | 66,6% | 59,7% | 51,7% | 0 | 0,3 s | 29,1 s | 90 |
| Starvation-aware Throughput swap v1 | modificada | 77,6% | 65,0% | 69,4% | 65,0% | 46,4% | 0 | 2,5 s | 25,2 s | 85 |
| Starvation-aware Throughput swap v2 ¹ | modificada | 78,6% | 67,3% | 71,8% | 67,2% | 49,6% | 0 | 0,6 s | 24,5 s | 75 |
| Starvation-aware Throughput swap v3 ¹ | modificada | 81,3% | 69,9% | 74,2% | 69,9% | 47,3% | 0 | 0,3 s | 23,3 s | 77 |

**Com o 32B, campanha nova** (3 dos 8 cenários: grandes populares 0,9 e 2,1, popularidade real; 1 repetição, todas no
mesmo job):

| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | TTFT < 5 s | 1 s e geração | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 | Desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | **74,8%** | **59,8%** | **69,5%** | **59,8%** | 0% | 2,0 | **1,6 s** | 253,3 s | 78 |
| Throughput swap | base ² | 46,3% | 33,6% | 39,0% | 33,6% | **15,3%** | **0** | 42,9 s | **102,6 s** | 74 |
| EDF (prazo 2× troca) | base | 32,4% | 18,4% | 21,5% | 18,4% | 1,9% | 0,3 | 51,2 s | 197,5 s | 80 |
| Residency-aware VLT (prazo 2× troca) | base | 29,8% | 14,8% | 18,7% | 14,8% | 11,9% | 0,3 | 54,2 s | 111,2 s | 77 |
| EDF with swap-time slack | modificada | 40,6% | 21,2% | 25,5% | 21,2% | 1,5% | 0,7 | 24,5 s | 181,0 s | 94 |
| Size-aware residency-aware VLT | modificada | 24,4% | 15,6% | 18,6% | 15,6% | 6,6% | 1,3 | 72,3 s | 131,6 s | **62** |
| Starvation-aware Throughput swap v3 | modificada | 28,3% | 17,9% | 20,5% | 17,9% | 3,3% | 2,0 | 52,4 s | 115,5 s | 68 |

**Com o 32B, primeira campanha, os mesmos 3 cenários** (2 repetições; EDF e VLT 1 repetição, prazo de 5× a carga):

| Política | Tipo | No prazo (2× troca) | TTFT < 1 s | Pior modelo | Modelos a 0% por execução | TTFT p50 | TTFT p90 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | **74,3%** | **55,1%** | 0% | 1,8 | **3,2 s** | 241,2 s |
| Throughput swap (com o vazamento) | base | 53,3% | 39,1% | **17,2%** | **0** | 58,1 s | 231,5 s |
| EDF | base | 32,1% | 16,6% | 8,7% | 0,3 | 49,0 s | 166,5 s |
| Residency-aware VLT | base | 21,8% | 12,6% | 5,3% | 0,3 | 71,6 s | **118,0 s** |
| Idle eviction 10 s + reserva k = 0 | modificada (retirada) | 68,2% | 49,2% | 0% | 5,7 | 22,9 s | 202,7 s |
| Idle eviction 10 s + reserva k = 2 | modificada (retirada) | 66,9% | 45,0% | 0,6% | 3,3 | 21,4 s | 195,2 s |
| Throughput swap + Best-fit victims | modificada | 48,9% | 40,7% | 14,0% | 0 | 63,8 s | 285,1 s |
| Residency-aware VLT + Best-fit victims | modificada | 26,5% | 16,9% | 11,4% | 0,7 | 62,7 s | 130,1 s |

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
   *Starvation-aware Throughput swap v3* no meio (81,3% e 47,3%).
5. **Políticas por prazo:** medir o prazo pelo tempo de troca corrigiu o alvo; descontar o tempo de troca na folga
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
  `polyaxon/f14_apresentacao_tabelas.py reports/data/F14/apresentacao/tabelas.md`.
- Diagnóstico da reserva parada: `polyaxon/f14_diag_stall.py`; ocupação da GPU por política:
  `polyaxon/f14_diag_ocupacao.py`.
- Decisões D62–D80 em `reports/registro/decisoes.md`; referências R1 (Prism), R5 (MuxServe), R11 (DeltaZip),
  R14 (LMSYS-Chat-1M), R15 (backfilling), R19/R20 (preempção no Kubernetes e no Borg), R21 (HRRN) em
  `reports/registro/referencias.md`.
