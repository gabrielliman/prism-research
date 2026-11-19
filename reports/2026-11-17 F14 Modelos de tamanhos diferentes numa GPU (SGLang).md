# F14 — Modelos de tamanhos diferentes numa GPU: fome por tamanho e adaptações ao tamanho, SGLang (2026-11-17)

## Errata (2026-11-18, D75)

- **Throughput swap e o 32B (seção 6, conclusão 2):** a frase "raramente escolhe trazer o 32B" está errada. Nos logs
  (`f14p-unif-r2`, braço A0.4) o 32B foi alvo de 28 das 49 trocas; ele passa fome porque a Swap hold vazava (P18 em
  `reports/erros.md`): modelos bloqueados só pela retenção ganhavam uma reserva sem vítimas e tomavam a memória retida
  para o 32B. Os números da Throughput swap nesta fase medem esse defeito, corrigido em 2026-11-18.
- **Políticas *deadline-based* (seções 6 e 7.2):** rodaram com o prazo S3 `k_A`=5, menor que o tempo de troca medido de
  1B e 3B (3 e 4,2 s contra 5,4 e 5,8 s), e sem as adaptações A14.2/A14.3 previstas. A queda delas não é conclusiva; a
  nova rodada usa o prazo S6 com a tabela da F14 e as adaptações (D75).

## Errata (2026-11-19, D80)

- **A reserva (A14.5) foi construída sobre a linha de base.** A *Idle eviction 10 s* é a linha de base deste estudo: ela
  existe para mostrar que a regra do Prism (despejar só quem está ocioso) falha sob sobrecarga, e não recebe adaptações.
  Os braços "+ Reservation k=0 / k=2" são, portanto, uma adaptação sobre a linha de base, não uma política candidata: os
  números ficam como evidência de que reter memória para o modelo com fome acaba com a fome (e do custo de uma reserva
  parada), mas a A14.5 sai das próximas campanhas e das conclusões sobre qual política adotar.
- **Seção 9 (reserva planejada):** implementada sobre a *Idle eviction 10 s* como A14.7 e testada num smoke (job
  `c95598d0`, 6/6 VALIDA: parada sem nenhum modelo saindo 0–4% no 14B/32B contra 78–84% da A14.5; `reports/data/F14/a147/`),
  depois descartada pelo mesmo motivo. A reserva planejada segue na *Throughput swap*: A14.8 (D76) com a P18 corrigida, e
  a ideia "reter só o que falta enquanto as vítimas saem" da A14.7 entra nela como `PRISM_SWAP_HOLD_SHORTFALL` (D80).

## Errata (2026-11-19, D82)

- **Base de TPOT dos modelos 7B, 14B e 32B (colunas "TPOT≤2×P95", "≤5×P95" e "1s e 5×P95").** Em
  `reports/registro/latencia_ded.json`, nos cenários `ovl_h_*`, o 7B (model_13) e o 14B (model_14) estavam rotulados como
  Qwen2.5-32B (rótulo vazio no `ovl_h_g09b`). As medidas de cada modelo estavam certas, mas o P95 agrupado de "modelos
  idênticos" (D21), que é a base destas colunas, juntava 7B + 14B + 32B: no g09, 47,7 ms para os três, contra 19,5 ms do
  7B, 31,9 ms do 14B e 53,1 ms do 32B. O prazo de TPOT ficou folgado demais para o 7B e o 14B e um pouco apertado para o
  32B. Corrigido com `polyaxon/fix_ded_labels_f14.py` (cada um desses modelos é único na mistura, então a base agrupada
  passa a ser a dele); análises refeitas em `reports/data/F14/f144_r12/` e `f144_R2/`. **As tabelas das seções 6 e 10
  já trazem os valores corrigidos.** Antes → depois, média das 7 cargas H:

  | política (4 req/s) | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 |
  | --- | --- | --- | --- |
  | Idle eviction 10 s | 60,6 → 57,8 | 99,3 → 99,0 | 65,1 → 65,1 |
  | Idle eviction 10 s + Reservation k=0 | 73,7 → 72,0 | 97,0 → 96,5 | 53,0 → 53,0 |
  | Idle eviction 10 s + Reservation k=2 | 69,6 → 67,7 | 97,1 → 96,6 | 52,7 → 52,7 |
  | Throughput swap (with Swap hold) | 59,0 → 56,9 | 98,5 → 97,4 | 58,6 → 58,6 |
  | Throughput swap + Best-fit victims | 59,6 → 57,4 | 98,3 → 96,8 | 59,5 → 59,5 |
  | Residency-aware VLT + Best-fit victims | 66,5 → 63,4 | 96,6 → 95,5 | 37,4 → 37,4 |
  | Residency-aware VLT | 64,7 → 61,3 | 96,6 → 96,2 | 32,9 → 32,9 |
  | EDF | 65,1 → 61,8 | 96,8 → 95,9 | 38,6 → 38,6 |

  A 2 req/s (seção 10), "TPOT≤5×P95": *Idle eviction 10 s* 99,5 → 99,0; k=0 99,9 → 99,8; k=2 99,1 → 98,9; *Throughput
  swap* 99,5 (igual); *Residency-aware VLT + Best-fit victims* 99,1 → 99,0. A ordem das políticas não muda em nenhuma
  coluna, e as colunas de TTFT, S3/S6, pior modelo, TTFT p50/p90 e desativações não mudam; nenhuma conclusão depende
  destas colunas. A desaceleração por modelo (apresentação de 2026-11-19) usa o tempo de resposta de cada modelo e não
  foi afetada.

## Resumo

- Numa H200 com 15 modelos de 1B a 32B (pesos 1,18× a memória), o **Idle eviction 10 s** (A0.2+A1) tem o
  maior atendimento total (75,0% no prazo relativo S3 kA=5, média de 7 cargas × 2 repetições), mas deixa o **32B com
  0%** em 4 de 8 cenários (os que pedem pouco o 32B) e o **14B com 0%** nos 3 em que o 32B é popular: a memória que se
  libera é sempre ocupada antes por modelos menores que também têm fila.
- A **Memory reservation with backfilling** (A14.5), montada sobre a linha de base (ver errata D80), é o único mecanismo
  testado que acaba com essa fome (32B 85,9%, 14B 59,1% com `k_F` = 0), ao custo de ~metade do atendimento dos modelos
  de 1–3B (60,7% → 31,7%) e de 11,8 pontos no total.
- O **Swap hold** (reter a memória para o modelo da troca, D69) não resolve a fome do 32B na *Throughput swap* (A0.4: 20,7%); o
  **Best-fit victims** (A14.6) muda pouco na A0.4 e ajuda a *Residency-aware VLT* (A9.2) no pior modelo.
- As políticas **deadline-based** (A9.2, A2.1), as melhores com modelos iguais (F6), caem para 38–45% no total: mantêm
  12,6–16,8 GB da GPU em transição o tempo todo.
- **Diagnóstico da reserva:** ~80% do tempo em que uma reserva segura memória ela está parada — falta memória, nada
  está carregando e nenhum modelo é despejado para ela, porque ela só despeja ociosos e os residentes estão ocupados.
- **Alvo escolhido (D74): nenhum modelo com fome.** Próximo passo proposto: reserva **planejada** (escolher e despejar o
  conjunto de vítimas antes de reservar).
- Nó estável: TPOT p50 da linha de base entre −4% e +2% entre as repetições (regra 3); 104 níveis, todos VALIDA.

## 1. Pergunta e motivação

Com modelos do mesmo tamanho, cada modelo que sai abre o lugar exato de um que entra. Com tamanhos diferentes, para o
32B (61 GB) entrar é preciso liberar a memória de vários modelos pequenos; cada pedaço liberado pode ser ocupado antes
por um pequeno que também espera. A F14 mede se as políticas existentes deixam modelos grandes sem atendimento e testa
adaptações que levam o tamanho em conta (D58, D65).

## 2. Modelos (D71)

Contagem por classe = frações da Tabela 3 do Prism (58 modelos: 43 de 1–3B, 8 de 4–8B, 3 de 9–30B, 4 de 31–70B; R1)
escaladas para 15 instâncias pelo maior resto: 11 / 2 / 1 / 1.

| Classe | Modelos | Pesos (GB) |
| --- | --- | --- |
| 1–3B | 5 × Llama-3.2-1B-Instruct, 6 × Llama-3.2-3B-Instruct | 2,3 / 6,0 |
| 4–8B | Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct | 14,2 / 15,0 |
| 9–30B | Qwen2.5-14B-Instruct | 27,5 |
| 31–70B | Qwen2.5-32B-Instruct | 61,0 |

Total 165 GB numa H200 de 140 GB (`ρ_mem` = 1,18). O Prism serve os 58 modelos juntos só em 32 GPUs (§7.4); a
disputa de uma GPU entre 1B e 32B não aparece no artigo.

## 3. Cargas (D64, D71)

Taxa total 4 req/s (C10: 0,2 req/s por modelo), 600 s de carga + 300 s de espera, tamanhos do trace de conversas do
Azure LLM (entrada ≤ 4.096, saída ≤ 1.024 tokens). Popularidade por lei de potência `rank^−α` (MuxServe R5, DeltaZip
R11), ordenada do maior para o menor (G) ou ao contrário (P); H-real com as frações por classe do LMSYS-Chat-1M (R14).

| Cenário | Passo | % das requisições 1–3B / 4–8B / 9–30B / 32B | O que representa |
| --- | --- | --- | --- |
| Uniforme | `ovl_h_unif` | 73 / 13 / 7 / 7 | só o tamanho difere |
| Grandes populares 0,9 | `ovl_h_g09` | 41 / 18 / 14 / 27 | grande principal + pequenos de apoio |
| Grandes populares 2,1 | `ovl_h_g21` | 9 / 10 / 15 / 66 | o 32B domina |
| Pequenos populares 0,9 | `ovl_h_p09` | 90 / 6 / 3 / 2 | muitos pequenos, grande raro |
| Pequenos populares 2,1 | `ovl_h_p21` | 99 / 1 / 0,3 / 0,2 | quase só pequenos |
| Popularidade real | `ovl_h_real` | 3 / 9 / 84 / 5 | uso real (o 14B recebe sozinho os 84% da classe) |
| Grandes populares 0,9 com rajadas | `ovl_h_g09b` | 41 / 18 / 14 / 27 | pequenos em rajadas on/off (10 s / 20 s), como o §3.1 do Prism |
| Controle de tamanhos | `ovl_sizes` (C10) | 8 modelos: 2 × 3B, 3 × 8B, 2 × 14B, 1 × 32B | cenário das fases anteriores |

Uma checagem prévia (A0.4, 300 s por carga, job `f14p-swapcheck`) confirmou que toda carga força trocas (20–49
desativações por nível).

## 4. Políticas

| Política | Código | O que faz |
| --- | --- | --- |
| Idle eviction 10 s | A0.2+A1 | despeja um modelo ocioso há 10 s; ativa quem tem fila e cabe; A1 = reserva de KV para 4 requisições + piso de 5% do kvcached, saída de impasse 30 s, residência mínima 10 s |
| + Reservation k=0 / k=2 | A0.2+A1+A14.5 | um modelo com fila que não cabe e esperou ≥ k × Ĉ_rot ganha uma reserva por GPU (estado explícito nenhuma → segurando → admitindo); os demais só usam a memória além dela; ociosos despejados na hora pelo *Best-fit victims* |
| Throughput swap (with Swap hold) | A0.4 | despeja os de menor vazão por GB para trazer quem tem fila; a memória liberada fica retida para o modelo da troca (D69) |
| + Best-fit victims | A0.4+A14.6 | vítimas = conjunto de menor perda que libera o necessário (enumeração exata) |
| Residency-aware VLT | A9.2 | prioriza o modelo mais atrasado em relação ao prazo, descontando o custo de troca (vencedora da F6) |
| + Best-fit victims | A9.2+A14.6 | idem com vítimas pelo *Best-fit victims* |
| EDF | A2.1 | prazo mais cedo primeiro |

Todas sem preempção (D68), sem folga fixa (D69), com a tabela Ĉ_rot da F14 (`reports/registro/c_rot_f14.json`).

## 5. Método

- Cada job = uma carga × todas as políticas intercaladas, ordem rotacionada (regra 3). Um job H de 15 modelos por vez:
  dois juntos (31 workers) deram K1 (D72).
- Repetição 1: 8 jobs × 8 políticas (64 níveis); repetição 2: 8 jobs × 5 políticas (40 níveis; D73). Todos VALIDA.
- Prazos (`reports/registro/latencia_ref.md`): **S3 kA=5** — primeiro token em até 5 × Ĉ_at(m) (3 s no 1B, 21,5 s no
  32B; Ĉ_at de `reports/data/F02/cat/cat_model.json`); **S6 kR=1** — até Ĉ_rot(m); TPOT relativo ao p95 do modelo
  numa GPU dedicada (bases `f14p-ded-*`, D71). Porcentagens sobre todas as requisições enviadas.
- Deriva (regra 3): TPOT p50 da A0.2+A1 entre as repetições de −4% a +2% em todas as cargas; variações maiores só em
  braços isolados (até ±38% na reserva k=0 do g09), sem movimento do nó inteiro. As comparações valem.

## 6. Resultados a 4 req/s

Tabelas completas por carga: `reports/data/F14/f144_r12/tabela_padrao.md`. Média das 7 cargas H (repetições
indicadas):

| política | reps | TTFT<1s | <2s | <5s | TPOT≤2×P95 | ≤5×P95 | 1s e 5×P95 | TPOT<100ms | S3 kA=5 | S6 kR=1 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) | desativações |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 2 | 65.2 | 68.1 | 72.5 | 57.8 | 99.0 | 65.1 | 88.8 | 75.0 | 75.0 | 7.9 | 2.0 | 172.8 | 78.3 |
| Idle eviction 10 s + Reservation k=0 | 2 | 53.1 | 55.3 | 59.1 | 72.0 | 96.5 | 53.0 | 91.1 | 63.2 | 61.9 | 12.5 | 27.9 | 184.9 | 50.4 |
| Idle eviction 10 s + Reservation k=2 | 2 | 52.8 | 55.2 | 58.6 | 67.7 | 96.6 | 52.7 | 89.6 | 63.4 | 62.0 | 15.2 | 25.4 | 180.2 | 50.6 |
| Throughput swap (with Swap hold) | 2 | 59.0 | 60.0 | 62.1 | 56.9 | 97.4 | 58.6 | 89.5 | 64.3 | 63.4 | 19.1 | 26.2 | 179.6 | 67.1 |
| Throughput swap + Best-fit victims | 1 | 60.0 | 60.9 | 62.5 | 57.4 | 96.8 | 59.5 | 91.0 | 63.7 | 63.6 | 18.4 | 28.3 | 203.7 | 63.9 |
| Residency-aware VLT + Best-fit victims | 2 | 37.5 | 38.6 | 40.9 | 63.4 | 95.5 | 37.4 | 84.3 | 42.8 | 42.8 | 27.0 | 33.1 | 87.6 | 77.8 |
| Residency-aware VLT | 1 | 33.0 | 34.2 | 37.4 | 61.3 | 96.2 | 32.9 | 83.9 | 37.9 | 38.9 | 21.1 | 38.0 | 78.3 | 105.1 |
| EDF | 1 | 38.6 | 39.9 | 43.4 | 61.8 | 95.9 | 38.6 | 85.9 | 45.2 | 45.5 | 22.3 | 25.4 | 106.6 | 89.9 |

### 6.1 Por classe de tamanho (S3 kA=5) e memória × tempo contra requisições

| política | 1–3B | 4–8B | 9–30B | 32B | GB·s/req 1–3B | 4–8B | 9–30B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 60.7 | 66.8 | 44.8 | 55.5 | 1.11 | 4.47 | 4.71 | 12.89 |
| + Reservation k=0 | 31.7 | 32.8 | 59.1 | 85.9 | 0.45 | 3.28 | 5.41 | 17.06 |
| + Reservation k=2 | 33.2 | 39.8 | 56.9 | 74.1 | 0.47 | 3.55 | 5.40 | 17.09 |
| Throughput swap (with Swap hold) | 70.9 | 60.0 | 44.0 | 20.7 | 1.65 | 5.55 | 7.52 | 10.14 |
| Throughput swap + Best-fit victims | 72.3 | 64.8 | 41.8 | 22.8 | 1.78 | 5.51 | 7.07 | 10.68 |
| Residency-aware VLT + Best-fit victims | 47.1 | 46.2 | 31.8 | 41.9 | 1.22 | 4.98 | 7.00 | 16.80 |
| Residency-aware VLT | 44.2 | 42.7 | 34.7 | 29.8 | 1.04 | 4.68 | 5.59 | 15.83 |
| EDF | 50.8 | 49.6 | 34.6 | 26.6 | 1.07 | 5.13 | 6.98 | 15.55 |

GB·s/req = fração de pesos × tempo residente da classe ÷ fração das requisições da classe (visão DRF, R17): o 32B usa
10–17 vezes mais memória·tempo do que a sua parte da demanda; a reserva tira memória dos pequenos (1,11 → 0,45).

### 6.2 A fome é tudo ou nada

32B no prazo relativo, média das 2 repetições (% das requisições que vão para o 32B entre parênteses):

| Cenário | Idle eviction 10 s | + Reservation k=0 | + Reservation k=2 | Throughput swap | Residency-aware VLT + Best-fit victims |
| --- | --- | --- | --- | --- | --- |
| Uniforme (7%) | 0 | 62 | 51 | 0 | 29 |
| Pequenos populares 0,9 (2%) | 0 | 60 | 51 | 5 | 45 |
| Popularidade real (5%) | 0 | 84 | 53 | 24 | 51 |
| Controle C10 (12%) | 0 | 59 | 59 | 0 | 57 |
| Grandes populares 0,9 (27%) | 100 | 97 | 85 | 3 | 26 |
| Grandes populares 0,9 com rajadas (27%) | 100 | 100 | 94 | 7 | 37 |
| Grandes populares 2,1 (66%) | 100 | 99 | 96 | 22 | 6 |
| Pequenos populares 2,1 (0,2%) | 89 | 100 | 89 | 83 | 100 |

Quando o 32B é popular, quem fica com 0% na *Idle eviction 10 s* é o 14B (grandes populares 0,9, com rajadas e 2,1); a
reserva o leva a 34–53% (k=0).

### 6.3 Pareado contra a *Idle eviction 10 s* (mesmo job; 14 pares H)

| política | total S3 | 32B S3 | 1–3B S3 |
| --- | --- | --- | --- |
| + Reservation k=0 | −11,8 [−36, +0] (1/14 acima) | +30,4 [−6, +86] (8/14) | −29,0 [−50, −1] (0/14) |
| + Reservation k=2 | −11,5 [−28, +1] (1/14) | +18,7 [−31, +62] (7/14) | −27,5 [−49, −0] (0/14) |
| Throughput swap | −10,7 [−46, +7] (4/14) | −34,7 [−97, +24] (3/14) | +10,2 [−7, +47] (8/14) |
| Residency-aware VLT + Best-fit victims | −32,2 [−68, −3] (0/14) | −13,6 [−94, +52] (8/14) | −13,6 [−42, +14] (2/14) |

Média dos pares, [mínimo, máximo] e quantos pares acima de zero. Nos 6 pares sem ganho do 32B ele já estava em ~100%.

## 7. Diagnóstico

### 7.1 Por que a reserva custa tanto aos pequenos

`polyaxon/f14_diag_stall.py` (`reports/data/F14/diag/reservas_paradas.md`), 530 reservas das repetições 1 e 2:

| braço | reservado | reservas | duração (s) | parada (s) | % parada | vítimas por reserva | modelo·s bloqueados (cabiam) | término |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reserva k=0 | 14B/32B | 88 | 33,4 | 26,1 | 78% | 0,55 | 166 | 72 admitidas, 16 expiradas |
| reserva k=0 | 1B–8B | 189 | 30,6 | 25,0 | 82% | 0,32 | 83 | 156 admitidas, 33 expiradas |
| reserva k=2 | 14B/32B | 72 | 39,0 | 32,9 | 84% | 0,39 | 194 | 54 admitidas, 18 expiradas |
| reserva k=2 | 1B–8B | 181 | 31,0 | 25,7 | 83% | 0,26 | 70 | 143 admitidas, 38 expiradas |

"Parada" = memória disponível abaixo da necessidade do modelo, nenhuma ativação pendente e nenhum despejo para ele. A
reserva só despeja modelos ociosos; com tráfego contínuo os residentes quase nunca ficam 10 s ociosos, então a reserva
segura a memória livre e espera. Nesse tempo bloqueia modelos com fila que caberiam (exemplo, carga uniforme, rep. 2:
reserva do 32B com 24,7 GB livres, quatro 3B com fila precisando de 13,9 GB cada ficam de fora por 25 s sem nenhum
despejo). Dois terços das reservas são de modelos pequenos, que param do mesmo jeito. Por isso `k_F` = 2 quase não
alivia os pequenos: o custo vem da reserva parada, não do momento em que ela começa.

### 7.2 Por que as políticas *deadline-based* caem

`polyaxon/f14_diag_ocupacao.py` (`reports/data/F14/diag/ocupacao.md`), média no tempo:

| política | pesos residentes (GB) | modelos residentes | GB em transição | residentes sem requisição | fora da GPU com fila |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 71,9 | 6,6 | 0,4 | 1,7 | 4,0 |
| + Reservation k=0 | 76,2 | 4,5 | 0,4 | 1,0 | 8,0 |
| Throughput swap | 66,4 | 8,0 | 6,2 | 2,9 | 2,7 |
| Residency-aware VLT + Best-fit victims | 63,1 | 5,9 | 12,6 | 2,3 | 5,7 |
| Residency-aware VLT | 56,8 | 5,4 | 16,8 | 1,9 | 5,5 |
| EDF | 59,9 | 5,7 | 14,7 | 2,0 | 5,3 |

As políticas *deadline-based* mantêm 13–17 GB em carga/descarga o tempo todo: dão a vez ao modelo mais atrasado, cada troca
leva 5–11 s (contra ~1,5 s com o 8B na F6), e a própria troca atrasa os outros, que viram os próximos.

## 8. Conclusões

1. Com tamanhos diferentes surge fome por tamanho: a *Idle eviction 10 s* deixa sem atendimento o maior modelo que
   não fica ocupado o tempo todo (32B pouco pedido, ou 14B quando o 32B ocupa a GPU).
2. O *Swap hold* (reter a memória da troca) não basta; a *Throughput swap* raramente escolhe trazer o 32B.
3. A reserva acaba com a fome em todos os cenários, mas hoje fica ~80% do tempo parada, bloqueando modelos que caberiam.
4. As políticas *deadline-based*, vencedoras com modelos iguais, não servem para tamanhos diferentes no estado atual.
5. **Alvo (D74): nenhum modelo com fome.** O candidato é a reserva; o defeito a corrigir é a espera passiva por vítimas.
   (D80: o mecanismo da reserva segue na *Throughput swap*, A14.8; a A14.5 sobre a linha de base sai.)

## 9. Próximo passo proposto: reserva planejada

_(D80: esta proposta foi implementada sobre a Idle eviction 10 s como A14.7 e descartada; segue na Throughput swap como
A14.8 — ver errata.)_

Antes de reservar, escolher o conjunto de vítimas pelo *Best-fit victims* (A14.6) **entre todos os residentes**, ocupados
inclusive (perda de uma vítima = requisições na fila + taxa de chegada × Ĉ_rot dela), que libera a necessidade do
modelo; despejar o conjunto de uma vez (sem preempção: o lote em execução termina, a fila volta) e reservar só essa
memória. Sem conjunto possível, não reservar. Reservar só para quem espera além de k × Ĉ_rot (fome), não para todo
modelo que não cabe. Efeito esperado: duração da reserva ≈ saída das vítimas + carga do modelo (~Ĉ_rot, 5–11 s) em vez
de ~30 s, e quase nenhum tempo bloqueando pequenos. Desenho a aprovar.

## 10. Resultados a 2 req/s

Os 5 braços da D73 × 8 cargas a 2 req/s (C10 a 0,1 req/s por modelo), 1 repetição, jobs `f14r2-*-r1` (2026-11-17
17:32 a 2026-11-18 03:21 UTC), 40/40 níveis VALIDA. Tabelas completas: `reports/data/F14/f144_R2/tabela_padrao.md`.
Uma repetição: triagem, sem IC.

Média das 7 cargas H:

| política | TTFT<1s | TTFT<5s | TPOT≤5×P95 | TPOT<100ms | S3 kA=5 | pior modelo S3 | TTFT p50 (s) | TTFT p90 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 68,4 | 76,3 | 99,0 | 97,8 | 75,0 | 31,3 | 0,9 | 93,7 |
| + Reservation k=0 | 60,0 | 65,0 | 99,8 | 99,2 | 66,7 | 21,4 | 7,1 | 75,8 |
| + Reservation k=2 | 61,2 | 66,4 | 98,9 | 97,8 | 67,7 | 27,2 | 7,0 | 62,4 |
| Throughput swap (with Swap hold) | 67,3 | 71,2 | 99,5 | 94,7 | 73,7 | 34,2 | 2,4 | 98,4 |
| Residency-aware VLT + Best-fit victims | 48,1 | 54,5 | 99,0 | 94,9 | 59,8 | 43,0 | 7,4 | 38,1 |

Por classe (S3 kA=5):

| política | 1–3B | 4–8B | 9–30B | 32B |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | 60,8 | 56,0 | 57,0 | 75,7 |
| + Reservation k=0 | 35,7 | 40,5 | 71,7 | 94,0 |
| + Reservation k=2 | 40,9 | 47,4 | 69,6 | 81,0 |
| Throughput swap (with Swap hold) | 71,2 | 63,7 | 69,2 | 40,5 |
| Residency-aware VLT + Best-fit victims | 54,0 | 56,7 | 39,9 | 58,5 |

- O padrão de 4 req/s se repete com menos carga, mais fraco. A *Idle eviction 10 s* ainda deixa modelos grandes com fome:
  32B com 1,7% no C10 e 28% no uniforme, 14B com 0% em grandes populares 0,9 com rajadas.
- A reserva k=0 mantém o 32B em ≥ 82,6% e o 14B em ≥ 52,7% em todas as cargas, e o custo nos pequenos cai pouco
  (1–3B 60,8 → 35,7). Total −8,3 pontos (contra −11,8 a 4 req/s).
- A *Throughput swap* quase empata no total com a *Idle eviction 10 s* (73,7 contra 75,0) e segue abandonando o 32B (40,5%).
- A *Residency-aware VLT* melhora com menos carga (59,8%) e tem o melhor pior modelo (43,0%), mas continua bem abaixo no
  total.
- A conclusão da seção 8 vale nas duas taxas; o custo da reserva aos pequenos não é efeito só da carga alta, o que
  reforça o diagnóstico 7.1 (reserva parada).

## Reprodução

- Suítes: `polyaxon/f14_suites.sh` (repetição 1: `F14_REP=1`, 8 braços; repetição 2: `F14_REP=2 F14_ARMS="A0.2_A1 A0.4 A0.2_A1_R0 A0.2_A1_R2 A9.2_BF"`;
  2 req/s: `F14_RATE=2 F14_REP=1 F14_ARMS=...`). Cargas: `polyaxon/configs/h_workloads.json`, gerado por
  `polyaxon/f14_popularity.py` (mistura `mix15p`).
- Variáveis por braço: tabela da seção 4 e `docs/agent/policies.md`; comuns `PRISM_CROT_FILE=reports/registro/c_rot_f14.json`,
  `PRISM_SWAP_PREEMPT=0`, `PRISM_ACTIVATION_HEADROOM_GB=0`, `PRISM_HOLD_SWAP=1` (padrão).
- Execução: `polyaxon/f4_driver.py` com `F4_MAX_WORKERS=20`; jobs e uuids em `reports/data/F14/campanha2/jobs.tsv`
  (repetição 1: `f14p-{g09,g21,real}-r1b`, `f14p-{unif,p09,p21,g09b,c10}-r1`; repetição 2: `f14p-*-r2`; bases
  `f14p-ded-*`), validação em `reports/data/F14/validador2/`.
- Análise: `/mnt/scratch/scheduler/opt-env/bin/python polyaxon/f14_analysis.py <dest> reports/data/F14/validador2/f14p-*-r[12]*.csv` (2 req/s: `reports/data/F14/validador3/f14r2-*.csv` → `reports/data/F14/f144_R2/`; jobs e uuids em `reports/data/F14/campanha3/jobs.tsv`)
  → `reports/data/F14/f144_r12/` (`niveis.csv`, `classes.csv`, `modelos.csv`); tabelas:
  `polyaxon/f14_report_tables.py reports/data/F14/f144_r12 reports/data/F14/f144_r12/tabela_padrao.md`.
- Diagnóstico: `polyaxon/f14_diag_stall.py /mnt/scratch/scheduler/prism-raw/F14/campanha2 <out.md>`,
  `polyaxon/f14_diag_ocupacao.py` (mesmos argumentos), `polyaxon/f14_diag_reserva.py`.
- Bases e prazos: `reports/registro/latencia_ded.json` (`polyaxon/iso_dedicated.py`), `reports/registro/latencia_ref.md`.
- Decisões D62–D74 (`reports/registro/decisoes.md`); referências R1, R5, R11, R14, R15, R16, R17 (`reports/registro/referencias.md`).
- Apresentação: `reports/2026-11-17 APRESENTAÇÃO Modelos de tamanhos diferentes no Prism (SGLang).md`.
