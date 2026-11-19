# Modelos de tamanhos diferentes numa GPU no Prism, SGLang (2026-11-17)

Uma GPU H200 servindo 15 modelos de 1B a 32B parâmetros, com memória para só parte deles ao mesmo tempo. A pergunta:
quando os modelos têm tamanhos diferentes, as políticas de troca continuam funcionando, ou algum modelo fica sem
atendimento? E o que muda se a política passar a levar o tamanho em conta?

> **Errata (2026-11-18):** os resultados da *Throughput swap* para o 32B medem um defeito da Swap hold (P18, já
> corrigido), não a escolha do 32B; as políticas *deadline-based* rodaram com prazo menor que o tempo de troca dos
> modelos pequenos e sem as adaptações A14.2/A14.3. Ver D75 e a errata do relatório da F14.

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
> quase), e uma troca era sempre "um sai, um entra". Aqui quero mostrar que essa simetria some e que isso cria um modo
> de falha novo: a fome do modelo grande. O resto da apresentação mede se isso acontece de fato e quanto custa evitar.

---

## 2. Os modelos: a distribuição de tamanhos do próprio artigo do Prism

| Classe de tamanho | Modelos no artigo do Prism (Tabela 3) | Nossos modelos (15 instâncias) | Pesos |
| --- | --- | --- | --- |
| 1–3B | 43 de 58 (74%) | 5 × Llama-3.2-1B + 6 × Llama-3.2-3B | 2,3 GB / 6,0 GB cada |
| 4–8B | 8 de 58 (14%) | Qwen2.5-7B, Llama-3.1-8B | 14,2 / 15,0 GB |
| 9–30B | 3 de 58 (5%) | Qwen2.5-14B | 27,5 GB |
| 31–70B | 4 de 58 (7%) | Qwen2.5-32B | 61,0 GB |

- As contagens são as frações da Tabela 3 do Prism multiplicadas por 15 e arredondadas (11 / 2 / 1 / 1).
- Os modelos concretos vêm da mesma família dos que o Prism mostra no trace de produção (Fig. 1): Llama-3.2-1B,
  Llama-3.1-8B, Qwen2.5-7B e Qwen 14B/32B. O 70B fica de fora: o Prism o roda em 4 ou 8 GPUs.
- Pesos somados: 165 GB numa GPU de 140 GB (1,18×). Nunca cabem todos; trocar modelos é obrigatório.
- **Diferença em relação ao artigo:** o Prism serve os 58 modelos juntos só no teste de grande escala, espalhados em
  32 GPUs; os testes de uma ou poucas GPUs usam apenas modelos pequenos. A disputa de **uma** GPU entre 1B e 32B é um
  cenário novo, que o artigo não testa.

> **Nota do apresentador:** a escolha dos modelos não é arbitrária: segue a proporção de tamanhos que o próprio Prism
> avalia. Vale deixar claro o último ponto, porque é a contribuição: o Prism mostra tamanhos variados num cluster,
> nós colocamos todos numa GPU só, que é onde a fome aparece.

---

## 3. Como os testes foram feitos

| Item | O que foi usado |
| --- | --- |
| Onde | Polyaxon, 1 NVIDIA H200 (140 GB) por job, imagem `gabrielliman/prism:sglang0.3.4-cu121` |
| Servidor | Prism com kvcached, GPU scheduler e controlador global; um worker por modelo (15) |
| Carga | 4 requisições/s no total, chegadas aleatórias, 600 s de carga + 300 s de espera pelas respostas (~2.400 requisições por execução). O que não é respondido até o fim conta como perdido |
| Tamanhos das requisições | do trace de conversas do Azure LLM (entrada até 4.096 tokens, saída até 1.024) |
| Repetições | 2 por política e cenário, todas as políticas do mesmo cenário rodando no mesmo job (mesma janela de tempo do nó) |
| Validade | 104 execuções, todas válidas (servidor vivo, nenhuma falha de driver, contas de requisições fechando) |
| Deriva do nó | o TPOT mediano da política de referência variou de −4% a +2% entre as repetições: nó estável |

> **Nota do apresentador:** os números de cada política vêm de execuções intercaladas no mesmo job, para que a
> variação de velocidade do nó (que já vimos chegar a 30% em algumas horas) não seja confundida com efeito da política.
> As duas repetições concordam bem (diferença máxima de 1,8 ponto no total), então as conclusões não dependem de uma
> execução isolada.

---

## 4. O que conta como "atendido a tempo"

- **Prazo relativo ao tamanho (o principal desta apresentação):** o primeiro token tem que sair em até **5× o tempo
  de carregar o modelo** na GPU.
  - Carregar: 0,6 s (1B), 0,8 s (3B), 1,4 s (8B), 2,2 s (14B), 4,3 s (32B).
  - Prazo: 3 s (1B), 4,2 s (3B), 7 s (8B), 10,9 s (14B), 21,5 s (32B).
  - Por quê: um modelo grande não consegue responder tão rápido quanto um pequeno depois de ficar fora da GPU; o prazo
    dá a cada um a mesma folga relativa.
- **Prazo absoluto, igual para todos:** primeiro token em até 1 s (e 2 s, 5 s nas tabelas completas).
- **Velocidade de geração, como no artigo do Prism:** tempo entre tokens até 2× ou 5× o p95 que o modelo tem sozinho
  numa GPU dedicada.
- Todas as porcentagens são sobre as requisições **enviadas**: as perdidas contam como fora do prazo.

> **Nota do apresentador:** o prazo relativo é o que deixa comparar um 1B com um 32B de forma justa. Se o prazo fosse
> 1 s para todos, o 32B estaria quase sempre fora só por ser grande, e a "fome" se confundiria com o custo natural do
> tamanho. A velocidade de geração quase nunca é o que reprova (≥ 97% em todas as políticas), então o que decide é o
> tempo até o primeiro token.

---

## 5. Os cenários: quem é popular muda tudo

| Cenário | Como a demanda se divide entre os 15 modelos | % das requisições: 1–3B / 4–8B / 9–30B / 32B | O que representa |
| --- | --- | --- | --- |
| **Uniforme** | todos recebem a mesma taxa | 73 / 13 / 7 / 7 | referência neutra: só o tamanho difere |
| **Grandes populares, moderado** | taxa cai com a posição, do maior para o menor (lei de potência, expoente 0,9) | 41 / 18 / 14 / 27 | serviço com um modelo grande principal e pequenos de apoio |
| **Grandes populares, extremo** | o mesmo com expoente 2,1 | 9 / 10 / 15 / 66 | o 32B recebe dois terços do tráfego |
| **Pequenos populares, moderado** | a lei de potência ao contrário: o menor é o mais pedido (0,9) | 90 / 6 / 3 / 2 | muitos modelos pequenos baratos, grande raramente usado |
| **Pequenos populares, extremo** | o mesmo com expoente 2,1 | 99 / 1 / 0,3 / 0,2 | quase só os pequenos |
| **Popularidade real** | frações por classe medidas em 1 milhão de conversas reais (LMSYS-Chat-1M) | 3 / 9 / 84 / 5 | o uso real: modelos médios dominam |
| **Grandes populares, com rajadas** | igual ao moderado, mas os pequenos chegam em rajadas (10 s ligados, 20 s desligados, em média) | 41 / 18 / 14 / 27 | tráfego irregular dos pequenos ao lado de um grande contínuo, como o Prism descreve na sua seção 3 |
| **Controle de tamanhos (8 modelos)** | 2 × 3B, 3 × 8B, 2 × 14B, 1 × 32B, 0,2 req/s cada | — | cenário menor, de rodadas anteriores, para checar se o efeito se repete fora destas cargas |

- A lei de potência é a forma usada pelo MuxServe e pelo DeltaZip para gerar popularidade desigual entre modelos.
- Em "Popularidade real", o 14B é o único modelo médio e por isso recebe sozinho 84% das requisições.

> **Nota do apresentador:** cada cenário mexe numa coisa só: qual tamanho é popular e quão concentrada é a demanda.
> Os dois extremos ("grandes populares" e "pequenos populares") servem de limites: num deles o 32B quase nunca sai da
> GPU, no outro quase nunca é pedido. O interessante está no meio: o 32B é pedido pouco, mas é pedido, e é aí que a
> fome aparece.

---

## 6. As políticas comparadas (1/2): as que já existiam

**Idle eviction 10 s** (o Prism com o limiar de ociosidade mais curto que testamos, mais as proteções que
adicionamos antes: reserva de memória de KV para 4 requisições ao ativar, saída de impasse e residência mínima).
- Um modelo que fica 10 s sem requisições sai da GPU. Um modelo com fila entra assim que houver memória livre para ele.
- Não olha o tamanho: quem couber primeiro, entra.

**Throughput swap** (nossa política de troca da rodada anterior).
- Quando um modelo com fila não cabe, tira os modelos que entregam menos tokens por GB de memória e o coloca no lugar.
- Novo nesta rodada: a memória liberada fica **retida** para o modelo que motivou a troca até ele entrar; os outros só
  usam o que sobra.

> **Nota do apresentador:** a *Throughput swap* foi a melhor política nos testes com modelos iguais. O *Swap hold* foi
> acrescentada aqui porque, sem ela, nos testes preliminares toda troca feita para o 32B acabava sendo aproveitada
> por modelos pequenos (27 de 27 trocas perdidas). Ela vale para todas as políticas de troca desta rodada.

---

## 7. As políticas comparadas (2/2): as adaptações ao tamanho

**Memory reservation with backfilling** (inspirada no escalonamento de jobs paralelos com *backfilling*, EASY e
Lifka 1995).
- Se um modelo com fila não cabe e já esperou mais que **k × o tempo de uma troca dele**, ele ganha uma reserva.
- Enquanto a reserva existe, a memória que vai sendo liberada se acumula para ele; os outros modelos só entram no que
  sobrar além da reserva. Os modelos ociosos são retirados na hora, sem esperar os 10 s.
- A reserva acaba quando o modelo entra, quando a fila dele esvazia, ou num limite de segurança.
- Testamos k = 0 (reserva imediata) e k = 2 (espera duas trocas antes de reservar).
- Aplicada sobre a *Idle eviction 10 s*.

**Best-fit victims** (escolha de vítimas por melhor encaixe)
- Na hora de liberar memória, procura (por enumeração exata) o conjunto de modelos que libera o suficiente com a
  **menor perda**: o critério da própria política, mais o custo de trazê-los de volta.
- Evita, por exemplo, tirar o 32B quando dois 3B bastariam.
- Aplicada sobre a *Residency-aware VLT* (a melhor da rodada anterior, com modelos iguais): ela dá a vez ao
  modelo mais atrasado em relação ao seu prazo, descontando o tempo de troca.

> **Nota do apresentador:** a reserva ataca diretamente o problema do slide 1: impede que a memória liberada para o
> grande seja comida pelos pequenos. O preço esperado é que, enquanto se junta memória para o 32B, os pequenos esperam.
> k controla quanto o grande precisa ter esperado antes de ganhar a reserva. O *Best-fit victims* ataca o problema
> contrário: tirar o modelo errado.

---

## 8. Resultado geral: média dos 7 cenários, 2 repetições

| Política | Primeiro token no prazo relativo (5× carga) | TTFT < 1 s | TTFT < 5 s | Prazo e geração (1 s e 5× p95) | Pior modelo (≥ 20 req.) | TTFT p50 | TTFT p90 | Desativações por execução |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | **75,0%** | **65,2%** | **72,5%** | **65,1%** | 7,9% | **2,0 s** | 172,8 s | 78 |
| Idle eviction 10 s + Reservation k=0 | 63,2% | 53,1% | 59,1% | 53,0% | 12,5% | 27,9 s | 184,9 s | 50 |
| Idle eviction 10 s + Reservation k=2 | 63,4% | 52,8% | 58,6% | 52,7% | 15,2% | 25,4 s | 180,2 s | 51 |
| Throughput swap (with Swap hold) | 64,3% | 59,0% | 62,1% | 58,6% | 19,1% | 26,2 s | 179,6 s | 67 |
| Residency-aware VLT + Best-fit victims | 42,8% | 37,5% | 40,9% | 37,4% | **27,0%** | 33,1 s | **87,6 s** | 78 |

- A *Idle eviction 10 s* é o que mais atende no total, mas tem o **pior** modelo mais mal atendido (7,9%).
- A *Residency-aware VLT* atende menos no total, mas é a que protege melhor o pior modelo e corta a cauda (p90 de 88 s
  contra 170–185 s).
- A velocidade de geração ficou ≥ 97% em todas: o que separa as políticas é o tempo até o primeiro token.

> **Nota do apresentador:** a tabela agregada esconde a história principal: a média junta cenários em que o 32B é o
> mais pedido e cenários em que ele quase não é pedido. Os próximos slides separam por tamanho, que é onde está o
> efeito. Notar também que a *Residency-aware VLT*, a melhor com modelos iguais, cai muito aqui.

---

## 9. Por tamanho: quem paga a conta de cada política

Porcentagem no prazo relativo, média dos 7 cenários e 2 repetições:

| Política | 1–3B | 4–8B | 9–30B (14B) | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 60,7% | **66,8%** | 44,8% | 55,5% |
| Idle eviction 10 s + Reservation k=0 | 31,7% | 32,8% | **59,1%** | **85,9%** |
| Idle eviction 10 s + Reservation k=2 | 33,2% | 39,8% | 56,9% | 74,1% |
| Throughput swap (with Swap hold) | **70,9%** | 60,0% | 44,0% | 20,7% |
| Residency-aware VLT + Best-fit victims | 47,1% | 46,2% | 31,8% | 41,9% |

- Cada política escolhe, sem dizer, quem sacrifica:
  - a **Throughput swap** favorece os pequenos (70,9%) e abandona o 32B (20,7%): ele entrega poucos tokens por GB;
  - a **reserva** faz o contrário: protege os grandes (32B 85,9%, 14B 59,1%) e derruba os pequenos para ~32%;
  - o **Idle eviction 10 s** fica no meio na média, mas a média engana (próximo slide).

> **Nota do apresentador:** esta é a tabela que resume a apresentação. Nenhuma política atende bem os dois extremos de
> tamanho ao mesmo tempo. A pergunta deixa de ser "qual política é melhor" e passa a ser "quem a gente aceita
> sacrificar".

---

## 10. A fome é tudo ou nada: o 32B por cenário

Porcentagem das requisições do 32B no prazo relativo (média das 2 repetições):

| Cenário (% das requisições que vão para o 32B) | Idle eviction 10 s | + Reservation k=0 | + Reservation k=2 | Throughput swap | Residency-aware VLT + Best-fit victims |
| --- | --- | --- | --- | --- | --- |
| Uniforme (7%) | **0%** | 62% | 51% | 0% | 29% |
| Pequenos populares, moderado (2%) | **0%** | 60% | 51% | 5% | 45% |
| Popularidade real (5%) | **0%** | 84% | 53% | 24% | 51% |
| Controle de tamanhos (12%) | **0%** | 59% | 59% | 0% | 57% |
| Grandes populares, moderado (27%) | 100% | 97% | 85% | 3% | 26% |
| Grandes populares, com rajadas (27%) | 100% | 100% | 94% | 7% | 37% |
| Grandes populares, extremo (66%) | 100% | 99% | 96% | 22% | 6% |
| Pequenos populares, extremo (0,2%) | 89% | 100% | 89% | 83% | 100% |

- Na *Idle eviction 10 s*, o 32B ou recebe tudo, ou nada:
  - quando é popular, nunca fica 10 s ocioso, nunca sai, e é atendido 100%;
  - quando é pouco pedido, sai, e não volta mais: a memória que se libera é sempre ocupada antes por modelos pequenos
    que também têm fila. **0% em 4 dos 8 cenários.**
- A reserva acaba com a fome em todos os cenários (51–100%). Com k = 0 é mais forte e mais estável.
- A *Throughput swap* deixa o 32B com fome mesmo com o *Swap hold*, porque raramente o escolhe para entrar: ele dá poucos
  tokens por GB.

> **Nota do apresentador:** este é o resultado mais claro da rodada. O zero não é "atendido devagar": as requisições
> do 32B simplesmente não são atendidas durante os 10 minutos. E acontece exatamente no caso mais comum na prática, o
> modelo grande pouco usado. A reserva resolve isso em todos os cenários.

---

## 11. O mesmo vale para o modelo médio

Porcentagem das requisições do 14B no prazo relativo:

| Cenário | Idle eviction 10 s | + Reservation k=0 | + Reservation k=2 | Throughput swap | Residency-aware VLT + Best-fit victims |
| --- | --- | --- | --- | --- | --- |
| Grandes populares, moderado | **0%** | 53% | 61% | 9% | 10% |
| Grandes populares, com rajadas | **0%** | 50% | 23% | 40% | 28% |
| Grandes populares, extremo | **0%** | 34% | 34% | 27% | 19% |
| Uniforme | 88% | 74% | 62% | 25% | 30% |
| Popularidade real (84% das req.) | 100% | 100% | 100% | 85% | 21% |

- Quando o 32B é popular e fica na GPU, quem fica sem lugar é o 14B: os 27,5 GB dele nunca aparecem livres de uma vez.
- A *Idle eviction 10 s* não deixa com fome "o maior": deixa com fome **o maior entre os que não ficam ocupados o
  tempo todo**.
- A reserva também resolve esse caso (34–53% com k = 0; 23–61% com k = 2).

> **Nota do apresentador:** reforça que o problema é estrutural, não do 32B em particular: qualquer modelo grande
> demais para caber nas sobras sofre. Também mostra por que a reserva tem efeito positivo no 14B mesmo quando o 32B
> já estava bem.

---

## 12. O custo da reserva, medido par a par

Diferença em relação à *Idle eviction 10 s*, no mesmo job (14 pares: 7 cenários × 2 repetições), em pontos
percentuais do prazo relativo:

| Política | Total | 32B | 1–3B |
| --- | --- | --- | --- |
| + Reservation k=0 | −11,8 (melhora em 1 de 14) | **+30,4** (melhora nos 6 pares onde havia fome e nos 2 do cenário extremo de pequenos) | −29,0 (piora nos 14) |
| + Reservation k=2 | −11,5 (1 de 14) | +18,7 | −27,5 (piora nos 14) |
| Throughput swap | −10,7 (4 de 14) | −34,7 | +10,2 |
| Residency-aware VLT + Best-fit victims | −32,2 (0 de 14) | −13,6 | −13,6 |

- O ganho do 32B com a reserva aparece em todos os pares em que ele estava com fome. Nos outros ele já estava em ~100%,
  sem espaço para ganhar.
- O custo nos modelos pequenos é sistemático (piora nos 14 pares): enquanto a memória se junta para o grande, eles
  esperam. É também por isso que o TTFT mediano sobe de 2 s para ~28 s.
- **GB·s contra requisições:** o 32B usa de 10 a 17 vezes mais memória × tempo do que a sua fração das requisições;
  os pequenos usam ~1×. Com a reserva, os pequenos caem para ~0,45×: a memória passa a ir, de fato, para os grandes.

> **Nota do apresentador:** o par a par confirma que o efeito não é ruído: o ganho do grande e a perda dos pequenos
> aparecem em praticamente todos os pares, nas duas repetições. A métrica de GB·s mostra a mesma troca do ponto de
> vista do recurso: a reserva redistribui memória dos pequenos para os grandes.

---

## 13. Conclusões

1. **Com tamanhos diferentes, aparece fome por tamanho.** A *Idle eviction 10 s* (o mecanismo do Prism) deixa o
   modelo grande e pouco pedido com **0%** de atendimento em metade dos cenários. A memória que se libera é sempre
   ocupada antes pelos modelos pequenos.
2. **O *Swap hold* (reter a memória da troca) não basta.** A *Throughput swap* continua deixando o 32B com fome, porque raramente decide
   trazê-lo.
3. **A reserva de memória acaba com a fome** em todos os cenários (com k = 0, o 32B vai de 0% para 59–84% onde havia
   fome; o 14B, de 0% para 34–53%), ao custo de cerca de metade do atendimento dos modelos pequenos e de ~12 pontos no total.
4. **A *Residency-aware VLT*, a melhor com modelos iguais, cai muito com tamanhos diferentes** (43% contra 75% no total),
   mesmo com a escolha de vítimas por *Best-fit victims*. Ela protege melhor o pior modelo, mas troca demais.
5. **Não há política que sirva bem grandes e pequenos ao mesmo tempo.** A escolha depende do objetivo:
   - maximizar o total: *Idle eviction 10 s* (aceitando a fome do grande pouco pedido);
   - nenhum modelo sem atendimento: reserva com k = 0.

> **Nota do apresentador:** fechar com o compromisso, não com um vencedor. O ponto 5 é a decisão que precisa ser
> tomada para seguir.

---

## 14. Próximos passos possíveis

- **Reserva com limite de duração, ou com k maior:** tentar ficar entre os dois extremos, devolvendo a memória aos
  pequenos depois de um tempo máximo de espera.
- **Mesma comparação a 2 requisições/s:** ver se, com menos carga, a reserva custa menos aos pequenos.
- **Objetivo de justiça explícito:** escolher entre "mesma fração atendida no prazo para todos os modelos" e "memória
  proporcional à demanda" (GB·s contra requisições), e ajustar a reserva para esse alvo.

> **Nota do apresentador:** apresentar como opções para decidir, não como plano fechado.

---

## Apêndice: reprodução

| Nome nesta apresentação | Código interno | Variáveis de ambiente |
| --- | --- | --- |
| Idle eviction 10 s | A0.2+A1 | `PRISM_IDLE_THRESHOLD=10 PRISM_KV_RESERVE_REQS=4 PRISM_DEADLOCK_S=30 PRISM_MIN_RESIDENCY=10` |
| + Reservation k=0 / k = 2 | A0.2+A1+A14.5 | as de cima + `PRISM_RESERVE=1 PRISM_RESERVE_KF=0` (ou `2`) |
| Throughput swap (with Swap hold) | A0.4 (retenção D69) | `PRISM_EVICTION=throughput PRISM_SWAP_PREEMPT=0 PRISM_ACTIVATION_HEADROOM_GB=0` + A1; `PRISM_HOLD_SWAP=1` é o padrão |
| Residency-aware VLT + Best-fit victims | A9.2+A14.6 | `PRISM_EVICTION=lvf PRISM_LVF_COST_AWARE=1 PRISM_OVL_SLO_SPEC=S3:kA=5,kD=5 PRISM_VICTIM_BESTFIT=1` + A1 |
| Prazo relativo (5× carga) | S3 kA=5 | `slo_metrics.py`, Ĉ_at de `reports/data/F02/cat/cat_model.json` |
| Uniforme / grandes populares 0,9 / 2,1 / pequenos populares 0,9 / 2,1 / real / rajadas | `ovl_h_unif`, `ovl_h_g09`, `ovl_h_g21`, `ovl_h_p09`, `ovl_h_p21`, `ovl_h_real`, `ovl_h_g09b` | `polyaxon/configs/h_workloads.json`, gerado por `polyaxon/f14_popularity.py` (mistura `mix15p`, D71) |
| Controle de tamanhos | C10 (`ovl_sizes`) | 0,2 req/s por modelo |

- Todas as execuções: `PRISM_CROT_FILE=reports/registro/c_rot_f14.json`, sem preempção (D68), sem folga fixa (D69).
- Suítes: `polyaxon/f14_suites.sh` (`F14_REP=1` com os 8 braços; `F14_REP=2 F14_ARMS="A0.2_A1 A0.4 A0.2_A1_R0 A0.2_A1_R2 A9.2_BF"`).
- Jobs (Polyaxon, `kunumi/hpc4ai`): repetição 1 `f14p-{g09,g21,real}-r1b`, `f14p-{unif,p09,p21,g09b,c10}-r1`; repetição 2
  `f14p-{g09,g21,real,g09b,unif,p09,p21,c10}-r2`. Estado e uuids em `reports/data/F14/campanha2/jobs.tsv`;
  validação em `reports/data/F14/validador2/`.
- Bases dedicadas (prazos de geração): jobs `f14p-ded-*`, `reports/registro/latencia_ded.json` via
  `polyaxon/iso_dedicated.py`; método em `reports/registro/latencia_ref.md`.
- Análise: `/mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_analysis.py <destino> reports/data/F14/validador2/f14p-*-r[12]*.csv`;
  resultados em `reports/data/F14/f144_r12/` (`niveis.csv`, `classes.csv`, `modelos.csv`, `resumo.md`).
- Decisões: D62–D73 em `reports/registro/decisoes.md`; referências R1 (Prism), R5 (MuxServe), R11 (DeltaZip),
  R14 (LMSYS-Chat-1M), R15 (backfilling) em `reports/registro/referencias.md`.
