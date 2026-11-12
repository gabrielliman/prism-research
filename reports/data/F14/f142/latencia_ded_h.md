# Base do SLO por modelo, carga própria em GPU dedicada (gerado por `polyaxon/iso_dedicated.py`)

| Carga | Nível | Modelo | Caminho | Requisições (ok / não atendidas / falhas) | TTFT p50 / **p95** (ms) | TPOT p50 / **p95** (ms) |
| --- | --- | --- | --- | --- | --- | --- |
| ovl_h_g09 | rate4 | model_1 | Llama-3.2-1B-Instruct | 77 (77 / 0 / 0) | 18.4 / **47.6** | 4.1 / **14.6** |
| ovl_h_g09 | rate4 | model_2 | Llama-3.2-1B-Instruct | 64 (64 / 0 / 0) | 17.5 / **40.0** | 4.1 / **4.8** |
| ovl_h_g09 | rate4 | model_3 | Llama-3.2-1B-Instruct | 70 (70 / 0 / 0) | 17.9 / **34.6** | 4.1 / **4.7** |
| ovl_h_g09 | rate4 | model_4 | Llama-3.2-1B-Instruct | 57 (57 / 0 / 0) | 16.6 / **31.6** | 4.1 / **4.6** |
| ovl_h_g09 | rate4 | model_5 | Llama-3.2-1B-Instruct | 41 (41 / 0 / 0) | 17.2 / **34.6** | 4.1 / **4.5** |
| ovl_h_g09 | rate4 | model_6 | Llama-3.2-3B-Instruct | 142 (142 / 0 / 0) | 24.5 / **70.4** | 7.5 / **8.2** |
| ovl_h_g09 | rate4 | model_7 | Llama-3.2-3B-Instruct | 108 (108 / 0 / 0) | 24.6 / **68.6** | 7.6 / **8.3** |
| ovl_h_g09 | rate4 | model_8 | Llama-3.2-3B-Instruct | 97 (97 / 0 / 0) | 27.8 / **73.5** | 7.4 / **8.3** |
| ovl_h_g09 | rate4 | model_9 | Llama-3.2-3B-Instruct | 79 (79 / 0 / 0) | 24.8 / **65.4** | 7.3 / **8.1** |
| ovl_h_g09 | rate4 | model_10 | Llama-3.2-3B-Instruct | 77 (77 / 0 / 0) | 25.9 / **65.3** | 7.5 / **8.2** |
| ovl_h_g09 | rate4 | model_11 | Llama-3.1-8B-Instruct | 183 (183 / 0 / 0) | 36.1 / **120.8** | 8.6 / **9.2** |
| ovl_h_g09 | rate4 | model_12 | Qwen2.5-32B-Instruct | 178 (178 / 0 / 0) | 35.5 / **118.2** | 7.8 / **8.7** |
| ovl_h_g09 | rate4 | model_13 | Qwen2.5-32B-Instruct | 261 (261 / 0 / 0) | 55.6 / **201.8** | 10.9 / **12.1** |
| ovl_h_g09 | rate4 | model_14 | Qwen2.5-32B-Instruct | 321 (321 / 0 / 0) | 64.6 / **228.1** | 12.5 / **14.3** |
| ovl_h_g09 | rate4 | model_15 | Qwen2.5-32B-Instruct | 623 (623 / 0 / 0) | 147.3 / **517.2** | 26.5 / **36.4** |
| ovl_h_g09b | rate4 | model_1 | Llama-3.2-1B-Instruct | 61 (61 / 0 / 0) | 17.2 / **40.4** | 4.1 / **15.1** |
| ovl_h_g09b | rate4 | model_2 | Llama-3.2-1B-Instruct | 55 (55 / 0 / 0) | 19.6 / **50.6** | 4.7 / **6.7** |
| ovl_h_g09b | rate4 | model_3 | Llama-3.2-1B-Instruct | 35 (35 / 0 / 0) | 19.3 / **41.5** | 4.5 / **6.8** |
| ovl_h_g09b | rate4 | model_4 | Llama-3.2-1B-Instruct | 49 (49 / 0 / 0) | 18.3 / **44.8** | 4.3 / **11.9** |
| ovl_h_g09b | rate4 | model_5 | Llama-3.2-1B-Instruct | 69 (69 / 0 / 0) | 19.8 / **45.0** | 4.7 / **12.9** |
| ovl_h_g09b | rate4 | model_6 | Llama-3.2-3B-Instruct | 104 (104 / 0 / 0) | 28.2 / **97.1** | 8.2 / **13.1** |
| ovl_h_g09b | rate4 | model_7 | Llama-3.2-3B-Instruct | 93 (93 / 0 / 0) | 27.5 / **163.8** | 8.3 / **9.9** |
| ovl_h_g09b | rate4 | model_8 | Llama-3.2-3B-Instruct | 111 (111 / 0 / 0) | 25.7 / **78.4** | 7.9 / **9.8** |
| ovl_h_g09b | rate4 | model_9 | Llama-3.2-3B-Instruct | 165 (165 / 0 / 0) | 25.2 / **108.8** | 8.5 / **15.6** |
| ovl_h_g09b | rate4 | model_10 | Llama-3.2-3B-Instruct | 88 (88 / 0 / 0) | 29.5 / **150.3** | 8.6 / **16.5** |
| ovl_h_g09b | rate4 | model_11 | Llama-3.1-8B-Instruct | 156 (156 / 0 / 0) | 39.6 / **145.5** | 9.5 / **18.6** |
| ovl_h_g09b | rate4 | model_12 | Qwen2.5-32B-Instruct | 149 (149 / 0 / 0) | 40.2 / **120.7** | 8.8 / **14.0** |
| ovl_h_g09b | rate4 | model_13 | Qwen2.5-32B-Instruct | 225 (225 / 0 / 0) | 56.2 / **199.4** | 11.8 / **16.3** |
| ovl_h_g09b | rate4 | model_14 | Qwen2.5-32B-Instruct | 347 (347 / 0 / 0) | 69.4 / **275.5** | 14.0 / **17.8** |
| ovl_h_g09b | rate4 | model_15 | Qwen2.5-32B-Instruct | 631 (631 / 0 / 0) | 150.5 / **891.8** | 29.5 / **44.7** |
| ovl_h_g21 | rate4 | model_1 | Llama-3.2-1B-Instruct | 8 (8 / 0 / 0) | 27.5 / **42.5** | 4.1 / **12.9** |
| ovl_h_g21 | rate4 | model_2 | Llama-3.2-1B-Instruct | 3 (3 / 0 / 0) | 16.7 / **70.2** | 4.1 / **4.1** |
| ovl_h_g21 | rate4 | model_3 | Llama-3.2-1B-Instruct | 7 (7 / 0 / 0) | 19.2 / **363.2** | 4.1 / **13.9** |
| ovl_h_g21 | rate4 | model_4 | Llama-3.2-1B-Instruct | 10 (10 / 0 / 0) | 32.0 / **71.0** | 4.1 / **6.5** |
| ovl_h_g21 | rate4 | model_5 | Llama-3.2-1B-Instruct | 6 (6 / 0 / 0) | 21.3 / **105.3** | 4.1 / **10.4** |
| ovl_h_g21 | rate4 | model_6 | Llama-3.2-3B-Instruct | 42 (42 / 0 / 0) | 27.5 / **82.6** | 7.9 / **24.2** |
| ovl_h_g21 | rate4 | model_7 | Llama-3.2-3B-Instruct | 28 (28 / 0 / 0) | 33.0 / **74.2** | 8.1 / **19.9** |
| ovl_h_g21 | rate4 | model_8 | Llama-3.2-3B-Instruct | 16 (16 / 0 / 0) | 25.5 / **252.3** | 7.7 / **19.0** |
| ovl_h_g21 | rate4 | model_9 | Llama-3.2-3B-Instruct | 14 (14 / 0 / 0) | 24.1 / **94.4** | 8.3 / **17.8** |
| ovl_h_g21 | rate4 | model_10 | Llama-3.2-3B-Instruct | 17 (17 / 0 / 0) | 26.8 / **57.7** | 8.6 / **23.0** |
| ovl_h_g21 | rate4 | model_11 | Llama-3.1-8B-Instruct | 82 (82 / 0 / 0) | 42.0 / **385.9** | 9.2 / **65.2** |
| ovl_h_g21 | rate4 | model_12 | Qwen2.5-32B-Instruct | 48 (48 / 0 / 0) | 41.9 / **117.8** | 8.4 / **22.3** |
| ovl_h_g21 | rate4 | model_13 | Qwen2.5-32B-Instruct | 164 (164 / 0 / 0) | 56.5 / **372.3** | 12.2 / **21.9** |
| ovl_h_g21 | rate4 | model_14 | Qwen2.5-32B-Instruct | 350 (350 / 0 / 0) | 71.1 / **409.5** | 14.1 / **22.6** |
| ovl_h_g21 | rate4 | model_15 | Qwen2.5-32B-Instruct | 1578 (1578 / 0 / 0) | 175.0 / **1129.8** | 46.5 / **116.8** |
| ovl_h_p09 | rate4 | model_1 | Llama-3.2-1B-Instruct | 640 (640 / 0 / 0) | 17.7 / **45.0** | 4.8 / **16.8** |
| ovl_h_p09 | rate4 | model_2 | Llama-3.2-1B-Instruct | 316 (316 / 0 / 0) | 17.0 / **47.8** | 4.5 / **15.4** |
| ovl_h_p09 | rate4 | model_3 | Llama-3.2-1B-Instruct | 276 (276 / 0 / 0) | 19.7 / **71.6** | 4.7 / **17.4** |
| ovl_h_p09 | rate4 | model_4 | Llama-3.2-1B-Instruct | 202 (202 / 0 / 0) | 19.2 / **66.2** | 4.7 / **17.1** |
| ovl_h_p09 | rate4 | model_5 | Llama-3.2-1B-Instruct | 128 (128 / 0 / 0) | 18.1 / **58.8** | 4.6 / **16.6** |
| ovl_h_p09 | rate4 | model_6 | Llama-3.2-3B-Instruct | 122 (122 / 0 / 0) | 28.5 / **812.5** | 8.1 / **23.5** |
| ovl_h_p09 | rate4 | model_7 | Llama-3.2-3B-Instruct | 111 (111 / 0 / 0) | 27.8 / **98.0** | 8.3 / **19.5** |
| ovl_h_p09 | rate4 | model_8 | Llama-3.2-3B-Instruct | 85 (85 / 0 / 0) | 29.3 / **134.0** | 8.1 / **19.8** |
| ovl_h_p09 | rate4 | model_9 | Llama-3.2-3B-Instruct | 82 (82 / 0 / 0) | 26.4 / **174.2** | 8.3 / **21.5** |
| ovl_h_p09 | rate4 | model_10 | Llama-3.2-3B-Instruct | 89 (89 / 0 / 0) | 27.4 / **78.3** | 8.0 / **13.7** |
| ovl_h_p09 | rate4 | model_11 | Llama-3.1-8B-Instruct | 64 (64 / 0 / 0) | 41.2 / **129.9** | 8.8 / **12.2** |
| ovl_h_p09 | rate4 | model_12 | Qwen2.5-32B-Instruct | 75 (75 / 0 / 0) | 37.7 / **120.7** | 8.6 / **12.3** |
| ovl_h_p09 | rate4 | model_13 | Qwen2.5-32B-Instruct | 70 (70 / 0 / 0) | 56.3 / **6545.8** | 11.7 / **32.4** |
| ovl_h_p09 | rate4 | model_14 | Qwen2.5-32B-Instruct | 47 (47 / 0 / 0) | 67.4 / **234.8** | 12.0 / **36.0** |
| ovl_h_p09 | rate4 | model_15 | Qwen2.5-32B-Instruct | 61 (61 / 0 / 0) | 136.4 / **476.8** | 22.3 / **44.2** |
| ovl_h_p21 | rate4 | model_1 | Llama-3.2-1B-Instruct | 1583 (1583 / 0 / 0) | 19.6 / **132.6** | 5.3 / **17.1** |
| ovl_h_p21 | rate4 | model_2 | Llama-3.2-1B-Instruct | 345 (345 / 0 / 0) | 18.0 / **40.9** | 4.5 / **7.9** |
| ovl_h_p21 | rate4 | model_3 | Llama-3.2-1B-Instruct | 155 (155 / 0 / 0) | 19.2 / **38.3** | 4.2 / **14.6** |
| ovl_h_p21 | rate4 | model_4 | Llama-3.2-1B-Instruct | 89 (89 / 0 / 0) | 18.1 / **37.3** | 4.2 / **11.9** |
| ovl_h_p21 | rate4 | model_5 | Llama-3.2-1B-Instruct | 60 (60 / 0 / 0) | 19.1 / **44.3** | 4.1 / **9.2** |
| ovl_h_p21 | rate4 | model_6 | Llama-3.2-3B-Instruct | 38 (38 / 0 / 0) | 24.7 / **80.0** | 7.8 / **9.7** |
| ovl_h_p21 | rate4 | model_7 | Llama-3.2-3B-Instruct | 20 (20 / 0 / 0) | 31.1 / **64.2** | 7.8 / **9.0** |
| ovl_h_p21 | rate4 | model_8 | Llama-3.2-3B-Instruct | 19 (19 / 0 / 0) | 32.1 / **174.3** | 7.9 / **8.9** |
| ovl_h_p21 | rate4 | model_9 | Llama-3.2-3B-Instruct | 19 (19 / 0 / 0) | 36.4 / **88.2** | 7.6 / **8.8** |
| ovl_h_p21 | rate4 | model_10 | Llama-3.2-3B-Instruct | 16 (16 / 0 / 0) | 32.5 / **119.6** | 7.4 / **16.8** |
| ovl_h_p21 | rate4 | model_11 | Llama-3.1-8B-Instruct | 8 (8 / 0 / 0) | 48.3 / **125.9** | 9.3 / **17.4** |
| ovl_h_p21 | rate4 | model_12 | Qwen2.5-32B-Instruct | 12 (12 / 0 / 0) | 30.6 / **186.4** | 8.6 / **14.7** |
| ovl_h_p21 | rate4 | model_13 | Qwen2.5-32B-Instruct | 5 (5 / 0 / 0) | 69.4 / **164.9** | 12.1 / **12.8** |
| ovl_h_p21 | rate4 | model_14 | Qwen2.5-32B-Instruct | 3 (3 / 0 / 0) | 72.8 / **935.2** | 12.7 / **12.7** |
| ovl_h_p21 | rate4 | model_15 | Qwen2.5-32B-Instruct | 2 (2 / 0 / 0) | 777.7 / **1329.8** | 23.3 / **24.0** |
| ovl_h_real | rate4 | model_1 | Llama-3.2-1B-Instruct | 4 (4 / 0 / 0) | 32.8 / **48.2** | 4.1 / **4.1** |
| ovl_h_real | rate4 | model_2 | Llama-3.2-1B-Instruct | 6 (6 / 0 / 0) | 30.6 / **52.0** | 4.0 / **4.1** |
| ovl_h_real | rate4 | model_3 | Llama-3.2-1B-Instruct | 7 (7 / 0 / 0) | 25.3 / **42.0** | 4.2 / **4.2** |
| ovl_h_real | rate4 | model_4 | Llama-3.2-1B-Instruct | 10 (10 / 0 / 0) | 25.5 / **46.1** | 4.1 / **4.5** |
| ovl_h_real | rate4 | model_5 | Llama-3.2-1B-Instruct | 7 (7 / 0 / 0) | 39.3 / **193.2** | 4.1 / **18.3** |
| ovl_h_real | rate4 | model_6 | Llama-3.2-3B-Instruct | 8 (8 / 0 / 0) | 28.2 / **43.4** | 7.4 / **14.2** |
| ovl_h_real | rate4 | model_7 | Llama-3.2-3B-Instruct | 5 (5 / 0 / 0) | 25.8 / **421.2** | 8.1 / **8.9** |
| ovl_h_real | rate4 | model_8 | Llama-3.2-3B-Instruct | 5 (5 / 0 / 0) | 33.6 / **70.4** | 7.5 / **9.3** |
| ovl_h_real | rate4 | model_9 | Llama-3.2-3B-Instruct | 10 (10 / 0 / 0) | 27.1 / **58.1** | 7.9 / **10.8** |
| ovl_h_real | rate4 | model_10 | Llama-3.2-3B-Instruct | 9 (9 / 0 / 0) | 43.7 / **104.4** | 8.5 / **28.3** |
| ovl_h_real | rate4 | model_11 | Llama-3.1-8B-Instruct | 138 (138 / 0 / 0) | 42.8 / **167.0** | 9.3 / **25.9** |
| ovl_h_real | rate4 | model_12 | Qwen2.5-32B-Instruct | 62 (62 / 0 / 0) | 38.4 / **112.5** | 8.1 / **19.1** |
| ovl_h_real | rate4 | model_13 | Qwen2.5-32B-Instruct | 1703 (1703 / 0 / 0) | 67.3 / **1331.3** | 15.5 / **46.5** |
| ovl_h_real | rate4 | model_14 | Qwen2.5-32B-Instruct | 296 (296 / 0 / 0) | 69.1 / **515.6** | 13.7 / **21.2** |
| ovl_h_real | rate4 | model_15 | Qwen2.5-32B-Instruct | 103 (103 / 0 / 0) | 128.5 / **499.0** | 23.8 / **30.0** |
| ovl_h_unif | rate4 | model_1 | Llama-3.2-1B-Instruct | 164 (164 / 0 / 0) | 17.8 / **39.3** | 4.3 / **5.3** |
| ovl_h_unif | rate4 | model_2 | Llama-3.2-1B-Instruct | 134 (134 / 0 / 0) | 17.4 / **37.6** | 4.1 / **4.8** |
| ovl_h_unif | rate4 | model_3 | Llama-3.2-1B-Instruct | 179 (179 / 0 / 0) | 16.8 / **35.4** | 4.0 / **4.8** |
| ovl_h_unif | rate4 | model_4 | Llama-3.2-1B-Instruct | 157 (157 / 0 / 0) | 16.4 / **36.3** | 4.0 / **4.7** |
| ovl_h_unif | rate4 | model_5 | Llama-3.2-1B-Instruct | 136 (136 / 0 / 0) | 17.3 / **36.3** | 4.0 / **4.8** |
| ovl_h_unif | rate4 | model_6 | Llama-3.2-3B-Instruct | 157 (157 / 0 / 0) | 23.9 / **69.1** | 7.5 / **8.1** |
| ovl_h_unif | rate4 | model_7 | Llama-3.2-3B-Instruct | 181 (181 / 0 / 0) | 26.0 / **70.0** | 7.5 / **8.4** |
| ovl_h_unif | rate4 | model_8 | Llama-3.2-3B-Instruct | 182 (182 / 0 / 0) | 24.6 / **71.1** | 7.5 / **9.4** |
| ovl_h_unif | rate4 | model_9 | Llama-3.2-3B-Instruct | 162 (162 / 0 / 0) | 25.4 / **78.1** | 7.4 / **10.3** |
| ovl_h_unif | rate4 | model_10 | Llama-3.2-3B-Instruct | 140 (140 / 0 / 0) | 25.5 / **68.3** | 7.6 / **14.9** |
| ovl_h_unif | rate4 | model_11 | Llama-3.1-8B-Instruct | 158 (158 / 0 / 0) | 40.4 / **125.7** | 8.7 / **11.1** |
| ovl_h_unif | rate4 | model_12 | Qwen2.5-32B-Instruct | 143 (143 / 0 / 0) | 38.2 / **112.2** | 7.4 / **11.9** |
| ovl_h_unif | rate4 | model_13 | Qwen2.5-32B-Instruct | 160 (160 / 0 / 0) | 52.2 / **179.8** | 10.8 / **19.2** |
| ovl_h_unif | rate4 | model_14 | Qwen2.5-32B-Instruct | 165 (165 / 0 / 0) | 63.4 / **212.6** | 12.4 / **14.5** |
| ovl_h_unif | rate4 | model_15 | Qwen2.5-32B-Instruct | 155 (155 / 0 / 0) | 137.2 / **495.4** | 22.6 / **31.4** |

## Base do SLO (D21): requisições dos modelos idênticos da carga juntas

| Carga | Caminho | Modelos | Requisições atendidas | TTFT p50 / **p95** (ms) | TPOT p50 / **p95** (ms) |
| --- | --- | --- | --- | --- | --- |
| ovl_h_g09 | Qwen2.5-32B-Instruct | 4 | 1383 | 73.3 / **473.9** | 13.1 / **31.6** |
| ovl_h_g09 | Llama-3.1-8B-Instruct | 1 | 183 | 36.1 / **120.8** | 8.6 / **9.2** |
| ovl_h_g09 | Llama-3.2-1B-Instruct | 5 | 309 | 17.6 / **38.5** | 4.1 / **4.8** |
| ovl_h_g09 | Llama-3.2-3B-Instruct | 5 | 503 | 25.8 / **70.4** | 7.5 / **8.2** |
| ovl_h_g09b | Qwen2.5-32B-Instruct | 4 | 1352 | 80.9 / **549.8** | 16.8 / **37.7** |
| ovl_h_g09b | Llama-3.1-8B-Instruct | 1 | 156 | 39.6 / **145.5** | 9.5 / **18.6** |
| ovl_h_g09b | Llama-3.2-1B-Instruct | 5 | 269 | 18.6 / **46.0** | 4.4 / **9.0** |
| ovl_h_g09b | Llama-3.2-3B-Instruct | 5 | 561 | 27.2 / **116.0** | 8.2 / **13.1** |
| ovl_h_g21 | Qwen2.5-32B-Instruct | 4 | 2140 | 150.9 / **1003.8** | 42.0 / **106.2** |
| ovl_h_g21 | Llama-3.1-8B-Instruct | 1 | 82 | 42.0 / **385.9** | 9.2 / **65.2** |
| ovl_h_g21 | Llama-3.2-1B-Instruct | 5 | 34 | 23.5 / **93.5** | 4.1 / **13.1** |
| ovl_h_g21 | Llama-3.2-3B-Instruct | 5 | 117 | 28.1 / **92.2** | 8.0 / **21.7** |
| ovl_h_p09 | Qwen2.5-32B-Instruct | 4 | 253 | 60.5 / **332.2** | 11.9 / **34.4** |
| ovl_h_p09 | Llama-3.1-8B-Instruct | 1 | 64 | 41.2 / **129.9** | 8.8 / **12.2** |
| ovl_h_p09 | Llama-3.2-1B-Instruct | 5 | 1562 | 18.1 / **53.8** | 4.7 / **16.6** |
| ovl_h_p09 | Llama-3.2-3B-Instruct | 5 | 489 | 27.9 / **134.1** | 8.2 / **21.0** |
| ovl_h_p21 | Qwen2.5-32B-Instruct | 4 | 22 | 50.9 / **989.0** | 10.6 / **22.4** |
| ovl_h_p21 | Llama-3.1-8B-Instruct | 1 | 8 | 48.3 / **125.9** | 9.3 / **17.4** |
| ovl_h_p21 | Llama-3.2-1B-Instruct | 5 | 2232 | 19.2 / **79.8** | 5.1 / **15.0** |
| ovl_h_p21 | Llama-3.2-3B-Instruct | 5 | 112 | 30.1 / **89.2** | 7.7 / **10.5** |
| ovl_h_real | Qwen2.5-32B-Instruct | 4 | 2164 | 68.3 / **1246.0** | 15.2 / **43.7** |
| ovl_h_real | Llama-3.1-8B-Instruct | 1 | 138 | 42.8 / **167.0** | 9.3 / **25.9** |
| ovl_h_real | Llama-3.2-1B-Instruct | 5 | 34 | 25.6 / **79.9** | 4.1 / **11.9** |
| ovl_h_real | Llama-3.2-3B-Instruct | 5 | 37 | 28.4 / **100.3** | 8.0 / **15.9** |
| ovl_h_unif | Qwen2.5-32B-Instruct | 4 | 623 | 61.3 / **238.7** | 11.8 / **24.8** |
| ovl_h_unif | Llama-3.1-8B-Instruct | 1 | 158 | 40.4 / **125.7** | 8.7 / **11.1** |
| ovl_h_unif | Llama-3.2-1B-Instruct | 5 | 770 | 17.1 / **36.9** | 4.1 / **5.0** |
| ovl_h_unif | Llama-3.2-3B-Instruct | 5 | 822 | 24.9 / **70.9** | 7.5 / **9.4** |

## Dispersão entre modelos idênticos (por que a base junta as requisições, D21)

- ovl_h_g09, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 118.2 a 517.2 ms (CV 56.5%); TPOT de 8.7 a 36.4 ms (CV 60.7%)
- ovl_h_g09, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 35.5 a 147.3 ms (CV 56.3%); TPOT de 7.8 a 26.5 ms (CV 49.7%)
- ovl_h_g09, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 31.6 a 47.6 ms (CV 15.0%); TPOT de 4.5 a 14.6 ms (CV 59.8%)
- ovl_h_g09, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 16.6 a 18.4 ms (CV 3.5%); TPOT de 4.1 a 4.1 ms (CV 0.6%)
- ovl_h_g09, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 65.3 a 73.5 ms (CV 4.5%); TPOT de 8.1 a 8.3 ms (CV 0.9%)
- ovl_h_g09, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 24.5 a 27.8 ms (CV 4.8%); TPOT de 7.3 a 7.6 ms (CV 1.2%)
- ovl_h_g09b, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 120.7 a 891.8 ms (CV 82.1%); TPOT de 14.0 a 44.7 ms (CV 53.8%)
- ovl_h_g09b, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 40.2 a 150.5 ms (CV 53.8%); TPOT de 8.8 a 29.5 ms (CV 49.9%)
- ovl_h_g09b, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 40.4 a 50.6 ms (CV 8.0%); TPOT de 6.7 a 15.1 ms (CV 31.8%)
- ovl_h_g09b, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 17.2 a 19.8 ms (CV 5.1%); TPOT de 4.1 a 4.7 ms (CV 5.0%)
- ovl_h_g09b, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 78.4 a 163.8 ms (CV 27.0%); TPOT de 9.8 a 16.5 ms (CV 21.3%)
- ovl_h_g09b, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 25.2 a 29.5 ms (CV 5.8%); TPOT de 7.9 a 8.6 ms (CV 2.9%)
- ovl_h_g21, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 117.8 a 1129.8 ms (CV 74.2%); TPOT de 21.9 a 116.8 ms (CV 89.1%)
- ovl_h_g21, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 41.9 a 175.0 ms (CV 60.8%); TPOT de 8.4 a 46.5 ms (CV 75.1%)
- ovl_h_g21, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 42.5 a 363.2 ms (CV 90.5%); TPOT de 4.1 a 13.9 ms (CV 39.1%)
- ovl_h_g21, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 16.7 a 32.0 ms (CV 24.1%); TPOT de 4.1 a 4.1 ms (CV 0.6%)
- ovl_h_g21, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 57.7 a 252.3 ms (CV 63.3%); TPOT de 17.8 a 24.2 ms (CV 11.6%)
- ovl_h_g21, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 24.1 a 33.0 ms (CV 11.1%); TPOT de 7.7 a 8.6 ms (CV 3.8%)
- ovl_h_p09, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 120.7 a 6545.8 ms (CV 147.3%); TPOT de 12.3 a 44.2 ms (CV 37.6%)
- ovl_h_p09, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 37.7 a 136.4 ms (CV 50.1%); TPOT de 8.6 a 22.3 ms (CV 37.8%)
- ovl_h_p09, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 45.0 a 71.6 ms (CV 17.7%); TPOT de 15.4 a 17.4 ms (CV 4.3%)
- ovl_h_p09, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 17.0 a 19.7 ms (CV 5.4%); TPOT de 4.5 a 4.8 ms (CV 2.5%)
- ovl_h_p09, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 78.3 a 812.5 ms (CV 107.4%); TPOT de 13.7 a 23.5 ms (CV 16.8%)
- ovl_h_p09, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 26.4 a 29.3 ms (CV 3.5%); TPOT de 8.0 a 8.3 ms (CV 1.5%)
- ovl_h_p21, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 164.9 a 1329.8 ms (CV 76.2%); TPOT de 12.7 a 24.0 ms (CV 28.9%)
- ovl_h_p21, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 30.6 a 777.7 ms (CV 131.4%); TPOT de 8.6 a 23.3 ms (CV 38.7%)
- ovl_h_p21, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 37.3 a 132.6 ms (CV 63.1%); TPOT de 7.9 a 17.1 ms (CV 28.0%)
- ovl_h_p21, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 18.0 a 19.6 ms (CV 3.4%); TPOT de 4.1 a 5.3 ms (CV 10.3%)
- ovl_h_p21, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 64.2 a 174.3 ms (CV 37.0%); TPOT de 8.8 a 16.8 ms (CV 29.1%)
- ovl_h_p21, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 24.7 a 36.4 ms (CV 12.1%); TPOT de 7.4 a 7.9 ms (CV 2.3%)
- ovl_h_real, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 112.5 a 1331.3 ms (CV 72.3%); TPOT de 19.1 a 46.5 ms (CV 37.0%)
- ovl_h_real, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 38.4 a 128.5 ms (CV 43.2%); TPOT de 8.1 a 23.8 ms (CV 36.9%)
- ovl_h_real, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 42.0 a 193.2 ms (CV 76.7%); TPOT de 4.1 a 18.3 ms (CV 79.7%)
- ovl_h_real, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 25.3 a 39.3 ms (CV 16.9%); TPOT de 4.0 a 4.2 ms (CV 1.5%)
- ovl_h_real, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 43.4 a 421.2 ms (CV 102.0%); TPOT de 8.9 a 28.3 ms (CV 50.6%)
- ovl_h_real, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 25.8 a 43.7 ms (CV 20.8%); TPOT de 7.4 a 8.5 ms (CV 5.3%)
- ovl_h_unif, Qwen2.5-32B-Instruct (4 modelos), p95: TTFT de 112.2 a 495.4 ms (CV 58.5%); TPOT de 11.9 a 31.4 ms (CV 38.7%)
- ovl_h_unif, Qwen2.5-32B-Instruct (4 modelos), p50: TTFT de 38.2 a 137.2 ms (CV 52.6%); TPOT de 7.4 a 22.6 ms (CV 42.7%)
- ovl_h_unif, Llama-3.2-1B-Instruct (5 modelos), p95: TTFT de 35.4 a 39.3 ms (CV 3.6%); TPOT de 4.7 a 5.3 ms (CV 4.7%)
- ovl_h_unif, Llama-3.2-1B-Instruct (5 modelos), p50: TTFT de 16.4 a 17.8 ms (CV 2.9%); TPOT de 4.0 a 4.3 ms (CV 2.2%)
- ovl_h_unif, Llama-3.2-3B-Instruct (5 modelos), p95: TTFT de 68.3 a 78.1 ms (CV 4.9%); TPOT de 8.1 a 14.9 ms (CV 24.3%)
- ovl_h_unif, Llama-3.2-3B-Instruct (5 modelos), p50: TTFT de 23.9 a 26.0 ms (CV 2.9%); TPOT de 7.4 a 7.6 ms (CV 0.8%)
