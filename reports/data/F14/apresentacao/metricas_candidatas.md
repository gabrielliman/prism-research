# Métricas candidatas: tempo de resposta + justiça entre modelos

Gerado por `polyaxon/f14_metric_candidates.py`. Apdex por modelo com limiar T = k × o tempo de trazer o modelo (satisfeito ≤ T, tolerando ≤ 4T, frustrado acima ou não atendido); agregado entre os modelos. Média [mín–máx] sobre as execuções.

## Com o 32B, primeira campanha (7 cenários, 2 repetições; EDF e VLT 1) — T = 1× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,77 [0,53–0,99] | 0,70 [0,41–0,92] | 0,09 [0,00–0,62] | 0,23 [0,00–0,92] | 58,2 [3,8–103,0] |
| Throughput swap | 0,69 [0,26–0,99] | 0,73 [0,46–0,91] | 0,18 [0,00–0,62] | 0,51 [0,00–0,91] | 33,3 [3,4–54,0] |
| EDF (5× carga) | 0,55 [0,15–0,98] | 0,56 [0,33–0,92] | 0,23 [0,00–0,72] | 0,48 [0,00–0,91] | 34,7 [2,8–81,5] |
| Residency-aware VLT (5× carga) | 0,49 [0,13–0,98] | 0,54 [0,35–0,92] | 0,24 [0,02–0,75] | 0,51 [0,27–0,92] | 15,0 [2,9–20,4] |
| Idle eviction 10 s + reserva k = 0 | 0,65 [0,33–0,99] | 0,38 [0,11–0,94] | 0,17 [0,00–0,85] | 0,26 [0,00–0,93] | 62,4 [1,9–106,3] |
| Residency-aware VLT + Best-fit victims | 0,50 [0,16–0,97] | 0,53 [0,33–0,91] | 0,31 [0,06–0,75] | 0,50 [0,27–0,91] | 19,2 [3,1–30,9] |

## Com o 32B, primeira campanha (7 cenários, 2 repetições; EDF e VLT 1) — T = 2× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,80 [0,55–1,00] | 0,75 [0,46–0,98] | 0,14 [0,00–0,88] | 0,44 [0,00–0,98] | — |
| Throughput swap | 0,74 [0,32–1,00] | 0,81 [0,58–0,97] | 0,26 [0,00–0,88] | 0,63 [0,00–0,97] | — |
| EDF (5× carga) | 0,66 [0,29–0,99] | 0,68 [0,46–0,97] | 0,36 [0,05–0,88] | 0,64 [0,43–0,97] | — |
| Residency-aware VLT (5× carga) | 0,61 [0,23–0,99] | 0,68 [0,53–0,97] | 0,40 [0,09–0,88] | 0,66 [0,49–0,97] | — |
| Idle eviction 10 s + reserva k = 0 | 0,69 [0,38–1,00] | 0,43 [0,13–0,98] | 0,21 [0,00–0,88] | 0,30 [0,00–0,97] | — |
| Residency-aware VLT + Best-fit victims | 0,62 [0,23–0,99] | 0,64 [0,45–0,96] | 0,46 [0,08–0,88] | 0,63 [0,38–0,96] | — |

## Sem o 32B (3 cenários) — T = 1× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,86 [0,78–0,97] | 0,81 [0,73–0,93] | 0,35 [0,12–0,68] | 0,76 [0,64–0,92] | 43,7 [7,8–63,1] |
| Throughput swap | 0,82 [0,72–0,95] | 0,80 [0,72–0,89] | 0,48 [0,44–0,55] | 0,79 [0,71–0,88] | 8,7 [7,3–9,6] |
| EDF | 0,77 [0,66–0,90] | 0,76 [0,67–0,87] | 0,63 [0,54–0,76] | 0,76 [0,66–0,86] | 12,9 [4,1–19,1] |
| Residency-aware VLT | 0,73 [0,61–0,85] | 0,75 [0,66–0,85] | 0,59 [0,47–0,75] | 0,74 [0,66–0,85] | 6,1 [4,5–7,1] |
| EDF with swap-time slack | 0,75 [0,61–0,88] | 0,75 [0,65–0,85] | 0,61 [0,52–0,65] | 0,75 [0,65–0,85] | 12,1 [10,6–14,9] |
| Size-aware residency-aware VLT | 0,76 [0,70–0,82] | 0,74 [0,70–0,80] | 0,57 [0,52–0,64] | 0,73 [0,69–0,79] | 7,8 [7,1–8,3] |
| Starvation-aware Throughput swap | 0,82 [0,74–0,96] | 0,81 [0,75–0,90] | 0,52 [0,48–0,55] | 0,80 [0,74–0,89] | 7,1 [6,3–7,9] |

## Sem o 32B (3 cenários) — T = 2× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,89 [0,82–0,99] | 0,86 [0,79–0,96] | 0,41 [0,16–0,82] | 0,81 [0,70–0,96] | — |
| Throughput swap | 0,89 [0,83–0,97] | 0,88 [0,82–0,94] | 0,65 [0,60–0,72] | 0,87 [0,82–0,94] | — |
| EDF | 0,85 [0,79–0,95] | 0,85 [0,78–0,93] | 0,73 [0,62–0,89] | 0,84 [0,78–0,93] | — |
| Residency-aware VLT | 0,84 [0,77–0,92] | 0,85 [0,80–0,91] | 0,76 [0,71–0,83] | 0,85 [0,80–0,91] | — |
| EDF with swap-time slack | 0,84 [0,75–0,92] | 0,85 [0,78–0,91] | 0,70 [0,67–0,74] | 0,84 [0,78–0,91] | — |
| Size-aware residency-aware VLT | 0,85 [0,82–0,89] | 0,85 [0,82–0,88] | 0,73 [0,69–0,77] | 0,84 [0,82–0,87] | — |
| Starvation-aware Throughput swap | 0,90 [0,85–0,98] | 0,89 [0,86–0,95] | 0,73 [0,71–0,75] | 0,89 [0,85–0,94] | — |

## Com o 32B, campanha nova (cenários prontos) — T = 1× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,74 [0,54–0,96] | 0,64 [0,43–0,90] | 0,00 | 0,00 | 76,1 [46,5–102,9] |
| Throughput swap | 0,48 [0,22–0,87] | 0,54 [0,39–0,75] | 0,18 [0,06–0,32] | 0,49 [0,35–0,71] | 19,4 [10,5–25,9] |
| EDF | 0,36 [0,20–0,53] | 0,47 [0,44–0,50] | 0,02 [0,00–0,04] | 0,26 [0,00–0,40] | 33,8 [22,3–40,4] |
| Residency-aware VLT | 0,35 [0,14–0,54] | 0,39 [0,31–0,46] | 0,12 [0,06–0,24] | 0,36 [0,28–0,42] | 26,6 [21,9–31,2] |
| EDF with swap-time slack | 0,46 [0,29–0,62] | 0,53 [0,45–0,60] | 0,10 [0,07–0,17] | 0,48 [0,39–0,55] | 40,5 [22,8–60,7] |
| Size-aware residency-aware VLT | 0,27 [0,15–0,38] | 0,42 [0,31–0,51] | 0,09 [0,00–0,22] | 0,22 [0,00–0,41] | 24,4 [20,8–27,2] |
| Starvation-aware Throughput swap | 0,30 [0,13–0,46] | 0,40 [0,29–0,51] | 0,06 [0,00–0,13] | 0,20 [0,00–0,38] | 33,1 [20,1–51,2] |

## Com o 32B, campanha nova (cenários prontos) — T = 2× troca

| Política | Apdex por requisição | Apdex médio dos modelos | Apdex do pior modelo | Média geométrica (justiça proporcional) | p90 do esticamento, pior modelo |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | 0,76 [0,56–0,96] | 0,69 [0,46–0,93] | 0,01 [0,00–0,02] | 0,26 [0,00–0,78] | — |
| Throughput swap | 0,57 [0,35–0,91] | 0,65 [0,51–0,84] | 0,32 [0,17–0,49] | 0,62 [0,48–0,82] | — |
| EDF | 0,50 [0,35–0,71] | 0,59 [0,52–0,63] | 0,08 [0,00–0,19] | 0,35 [0,00–0,58] | — |
| Residency-aware VLT | 0,49 [0,26–0,69] | 0,52 [0,43–0,60] | 0,27 [0,16–0,36] | 0,50 [0,41–0,58] | — |
| EDF with swap-time slack | 0,62 [0,50–0,78] | 0,68 [0,62–0,72] | 0,13 [0,09–0,17] | 0,63 [0,56–0,67] | — |
| Size-aware residency-aware VLT | 0,40 [0,24–0,48] | 0,54 [0,46–0,65] | 0,15 [0,00–0,33] | 0,30 [0,00–0,50] | — |
| Starvation-aware Throughput swap | 0,49 [0,30–0,69] | 0,51 [0,37–0,62] | 0,22 [0,12–0,38] | 0,48 [0,33–0,58] | — |

