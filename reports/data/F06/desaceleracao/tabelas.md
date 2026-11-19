# Desaceleração por modelo nas campanhas com modelos de tamanho igual (`polyaxon/desaceleracao_iguais.py`)

ANTT = média das desacelerações por modelo contra o modelo sozinho (menor é melhor); pior = maior desaceleração; SLO S1 = TTFT < 1 s e TPOT < 100 ms, % das requisições enviadas; S3k5 = prazo S3 kA=5 combinado (F6). Cada célula: média [mín–máx] das repetições. Ordem das linhas: ANTT média.

## Fora da análise (a base dedicada não cobre as mesmas requisições)

| campanha | carga | cenário | níveis | modelos na execução | modelos na base |
| --- | --- | --- | --- | --- | --- |
| F5 | C1n14 | ovl_mem | 15 | 14 | 10 |
| F5 | C1n19 | ovl_mem | 15 | 19 | 10 |
| F5 | C6n14 | ovl_zipf | 15 | 14 | 10 |
| F5 | C6n19 | ovl_zipf | 15 | 19 | 10 |
| F5 | C9C1 | ovl_classes | 15 | 10 | 0 |
| F5 | C9C6 | ovl_classes | 15 | 10 | 0 |
| F6.0 | C6n14 | ovl_zipf | 40 | 14 | 10 |
| F6.15 | C6n14 | ovl_zipf | 75 | 14 | 10 |
| F6.16 | C6n14 | ovl_zipf | 22 | 14 | 10 |

## F5

### C1n10 (ovl_mem, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 18,5 [14,5–23,4]× | 0,06 [0,04–0,07] | 33,3 [30,7–35,4]× | 14,4 [4,0–27,2] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 25,4 [23,7–28,1]× | 0,04 [0,04–0,04] | 77,1 [68,9–88,6]× | 19,4 [17,0–22,9] |
| Idle eviction 50 s | A0.1_A1 | 26,0 [20,7–31,6]× | 0,04 [0,03–0,05] | 73,5 [68,6–76,0]× | 32,8 [5,3–58,4] |
| Idle eviction 10 s | A0.2_A1 | 26,1 [22,8–31,9]× | 0,04 [0,03–0,04] | 74,1 [71,2–79,6]× | 24,0 [8,2–31,9] |
| Throughput swap + preemption | A0.4p | 47,7 [13,4–70,4]× | 0,04 [0,01–0,07] | 62,6 [16,8–91,3]× | 6,1 [1,2–13,9] |

### C6n10 (ovl_zipf, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 21,9 [12,9–36,5]× | 0,06 [0,03–0,08] | 29,8 [18,2–47,0]× | 32,9 [8,9–45,5] |
| Idle eviction 10 s | A0.2_A1 | 35,3 [32,4–38,9]× | 0,03 [0,03–0,03] | 118,2 [109,1–124,8]× | 62,0 [55,0–66,6] |
| Throughput swap + preemption | A0.4p | 53,7 [39,2–80,7]× | 0,02 [0,01–0,03] | 127,6 [70,3–171,2]× | 11,1 [7,3–14,6] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 96,5 [93,0–100,0]× | 0,01 | 144,8× | 1,4 [0,8–1,8] |
| Idle eviction 50 s | A0.1_A1 | 99,5 [82,3–126,3]× | 0,01 | 197,1 [147,7–243,1]× | 7,6 [1,3–11,0] |

### C2 (ovl_phases, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 7,8 [5,1–9,5]× | 0,14 [0,11–0,19] | 10,7 [6,9–13,4]× | 45,2 [26,2–71,7] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 8,1 [5,1–9,9]× | 0,13 [0,10–0,20] | 11,7 [7,3–15,5]× | 51,9 [36,4–67,4] |
| Idle eviction 10 s | A0.2_A1 | 9,3 [7,0–11,1]× | 0,11 [0,09–0,14] | 14,3 [9,5–17,8]× | 40,2 [27,0–52,2] |
| Idle eviction 50 s | A0.1_A1 | 9,9 [5,5–14,4]× | 0,12 [0,07–0,18] | 15,5 [7,2–25,2]× | 45,2 [23,0–67,5] |
| Throughput swap + preemption | A0.4p | 50,1 [9,6–85,9]× | 0,04 [0,01–0,10] | 83,8 [14,2–132,7]× | 25,7 [15,9–44,1] |

### C3 (ovl_mix, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 50 s | A0.1_A1 | 15,8 [13,7–17,3]× | 0,06 [0,06–0,07] | 59,5 [58,6–60,6]× | 54,5 [37,3–76,1] |
| Idle eviction 10 s | A0.2_A1 | 17,3 [13,1–21,3]× | 0,06 [0,05–0,08] | 61,0 [39,8–77,1]× | 42,7 [22,4–52,8] |
| Throughput swap | A0.4 | 18,4 [17,4–19,4]× | 0,05 [0,05–0,06] | 38,2 [28,5–48,0]× | 15,4 [7,1–20,2] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 37,9 [37,9–38,0]× | 0,03 | 53,6 [53,5–53,6]× | 1,7 [1,1–2,0] |
| Throughput swap + preemption | A0.4p | 39,1 [14,3–58,6]× | 0,04 [0,02–0,07] | 65,9 [23,4–88,6]× | 8,8 [3,3–18,9] |

### T1 (ovl_trace_big, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 20,6 [13,7–28,7]× | 0,05 [0,03–0,07] | 37,5 [24,5–52,6]× | 41,0 [27,8–66,0] |
| Idle eviction 10 s | A0.2_A1 | 30,4 [24,9–34,1]× | 0,03 [0,03–0,04] | 102,2 [93,0–109,2]× | 37,0 [23,7–59,2] |
| Throughput swap + preemption | A0.4p | 35,8 [18,1–47,7]× | 0,03 [0,02–0,06] | 54,1 [28,8–77,3]× | 25,1 [16,5–32,7] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 44,9 [41,6–50,1]× | 0,02 | 123,2 [116,7–134,9]× | 45,3 [33,3–52,2] |
| Idle eviction 50 s | A0.1_A1 | 45,5 [41,8–51,1]× | 0,02 | 124,3 [117,3–133,3]× | 37,4 [21,5–47,9] |

### C7 (ovl_bursty, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 16,8 [15,8–17,5]× | 0,06 [0,06–0,06] | 25,5 [23,0–27,7]× | 27,4 [26,5–28,7] |
| Idle eviction 10 s | A0.2_A1 | 31,7 [26,6–36,5]× | 0,03 [0,03–0,04] | 103,6 [60,2–137,3]× | 20,3 [15,9–23,0] |
| Throughput swap + preemption | A0.4p | 45,7 [10,3–93,9]× | 0,05 [0,01–0,10] | 81,6 [15,6–170,2]× | 18,7 [5,5–36,7] |
| Idle eviction 50 s | A0.1_A1 | 48,2 [47,9–48,5]× | 0,02 | 199,4 [184,5–218,0]× | 30,2 [27,3–31,9] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 78,0 [64,8–85,8]× | 0,01 | 137,0× | 6,6 [4,3–7,8] |

### C8 (ovl_diurnal, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 35,4 [26,0–51,0]× | 0,03 [0,02–0,04] | 50,9 [38,6–69,8]× | 15,3 [5,4–21,9] |
| Idle eviction 10 s | A0.2_A1 | 78,0 [62,7–95,3]× | 0,01 [0,01–0,02] | 264,5 [230,2–288,2]× | 49,7 [33,5–57,8] |
| Idle eviction 50 s | A0.1_A1 | 131,8 [104,3–153,1]× | 0,01 | 308,7 [274,7–327,3]× | 13,1 [7,3–19,0] |
| Throughput swap + preemption | A0.4p | 181,1 [160,8–203,2]× | 0,01 | 248,9 [225,5–269,8]× | 10,2 [7,1–12,2] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 215,2 [211,9–217,4]× | 0,00 | 301,1 [286,3–308,5]× | 4,1 [3,4–5,1] |

### T3 (ovl_tr_azfn, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 28,2 [17,7–41,8]× | 0,04 [0,02–0,06] | 74,1 [53,8–112,5]× | 19,5 [4,0–35,2] |
| Idle eviction 10 s | A0.2_A1 | 56,9 [47,8–64,6]× | 0,02 [0,02–0,02] | 283,3 [273,4–295,4]× | 40,4 [25,3–56,0] |
| Idle eviction 50 s | A0.1_A1 | 88,8 [83,6–99,2]× | 0,01 | 296,3 [293,7–300,5]× | 32,4 [12,9–50,7] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 103,1 [97,8–113,7]× | 0,01 | 236,3× | 3,7 [0,5–6,4] |
| Throughput swap + preemption | A0.4p | 121,2 [74,4–150,1]× | 0,01 [0,01–0,01] | 221,4 [144,3–269,0]× | 4,2 [0,9–8,9] |

### T2 (ovl_tr_lmsys, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 27,0 [14,6–35,8]× | 0,04 [0,03–0,07] | 55,0 [33,9–68,2]× | 49,3 [29,2–78,4] |
| Throughput swap + preemption | A0.4p | 37,5 [22,6–52,6]× | 0,03 [0,02–0,04] | 74,9 [45,7–97,6]× | 41,7 [26,2–63,8] |
| Idle eviction 10 s | A0.2_A1 | 69,6 [56,2–88,7]× | 0,01 [0,01–0,02] | 360,7 [240,8–433,4]× | 53,1 [32,1–65,9] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 112,2 [109,1–114,5]× | 0,01 | 449,2 [442,8–461,9]× | 57,9 [47,1–69,6] |
| Idle eviction 50 s | A0.1_A1 | 112,7 [106,9–116,4]× | 0,01 | 444,8 [432,7–457,6]× | 51,3 [38,5–73,6] |

### C10 (ovl_sizes, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | A0.2_A1 | 17,6 [14,9–19,9]× | 0,06 [0,05–0,07] | 54,0 [49,8–56,6]× | 42,4 [36,9–45,7] |
| Throughput swap | A0.4 | 19,3 [13,7–27,0]× | 0,06 [0,04–0,07] | 55,6 [23,2–77,2]× | 39,4 [31,6–54,4] |
| Idle eviction 50 s | A0.1_A1 | 25,5 [24,6–26,6]× | 0,04 | 111,6 [104,3–117,2]× | 65,5 [58,1–69,7] |
| Throughput swap + preemption | A0.4p | 39,4 [27,6–62,2]× | 0,03 [0,02–0,04] | 83,3 [50,5–121,9]× | 18,2 [8,4–25,4] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 105,7 [101,2–109,7]× | 0,01 | 157,1 [145,3–163,0]× | 1,7 [0,9–2,4] |

### C4 (ovl_kv, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap + preemption | A0.4p | 8,7 [7,3–9,7]× | 0,12 [0,10–0,14] | 9,8 [8,0–10,9]× | 18,0 [9,8–24,6] |
| Idle eviction 10 s | A0.2_A1 | 11,6 [9,2–13,1]× | 0,09 [0,08–0,11] | 13,3 [9,9–15,2]× | 9,1 [1,8–19,0] |
| Idle eviction 50 s | A0.1_A1 | 12,1 [7,2–14,8]× | 0,09 [0,07–0,14] | 13,3 [7,9–16,2]× | 10,4 [0,0–29,4] |
| Throughput swap | A0.4 | 13,3 [7,8–18,1]× | 0,09 [0,06–0,13] | 14,7 [8,4–20,2]× | 9,0 [0,0–27,0] |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 13,3 [10,2–15,8]× | 0,08 [0,06–0,10] | 15,2 [11,8–18,2]× | 8,7 [3,0–20,2] |

### C5 (ovl_compute, 3 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- | --- |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 6,8 [5,1–9,7]× | 0,16 [0,10–0,20] | 9,2 [6,9–13,2]× | 0,2 [0,0–0,5] |
| Idle eviction 10 s | A0.2_A1 | 7,9 [6,5–10,5]× | 0,13 [0,10–0,15] | 10,6 [8,8–14,2]× | 0,8 [0,0–2,5] |
| Idle eviction 50 s | A0.1_A1 | 9,4 [5,8–14,5]× | 0,12 [0,07–0,17] | 12,8 [7,8–19,8]× | 3,1 [0,0–9,4] |
| Throughput swap | A0.4 | 9,8 [6,6–12,5]× | 0,11 [0,08–0,15] | 13,3 [8,7–16,9]× | 1,0 [0,0–2,9] |
| Throughput swap + preemption | A0.4p | 11,9 [8,9–14,1]× | 0,09 [0,07–0,11] | 16,1 [11,9–19,4]× | 0,0 |

### Média das 12 cargas (C1n10, C6n10, C2, C3, T1, C7, C8, T3, T2, C10, C4, C5)

| política | código | ANTT | pior modelo | SLO S1 |
| --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 19,7× | 36,5× | 25.8 |
| Idle eviction 10 s | A0.2_A1 | 32,6× | 121,7× | 35.1 |
| Idle eviction 50 s | A0.1_A1 | 52,1× | 154,7× | 32.0 |
| Throughput swap + preemption | A0.4p | 56,0× | 94,2× | 15.7 |
| Idle eviction 50 s sem A1 (Prism original) | A0.1 | 70,6× | 143,0× | 16.9 |

## F6.0

### C1n10 (ovl_mem, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| EDF + preemption (1× troca) | edf_S6k1_p1 | 8,3 [7,7–9,0]× | 0,12 [0,11–0,13] | 12,2 [11,6–12,8]× | 39,8 [38,9–40,7] | 46,6 [45,6–47,6] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 8,8 [8,7–8,9]× | 0,11 | 12,4 [11,5–13,3]× | 48,5 [47,4–49,6] | 53,2 [53,1–53,3] |
| VLT (4× troca) | lvf_S6k4_p0 | 9,0 [8,9–9,1]× | 0,11 | 11,0 [10,9–11,1]× | 54,7 [54,3–55,1] | 57,2 [56,6–57,8] |
| Throughput swap | A0.4 | 9,0 [8,2–9,8]× | 0,11 [0,10–0,12] | 13,1 [11,6–14,7]× | 31,1 [30,9–31,2] | 43,4 [43,1–43,7] |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 9,5 [8,0–11,0]× | 0,11 [0,09–0,12] | 11,8 [9,8–13,8]× | 35,0 [30,2–39,7] | 43,7 [41,9–45,4] |
| EDF (4× troca) | edf_S6k4_p0 | 9,5 [7,5–11,6]× | 0,11 [0,09–0,13] | 12,7 [9,4–16,0]× | 43,9 [40,7–47,1] | 53,3 [50,8–55,8] |
| VLT + preemption (S3 kA=5) | lvf_S3k5_p1 | 9,8 [8,4–11,2]× | 0,10 [0,09–0,12] | 14,6 [14,1–15,1]× | 33,6 [28,0–39,2] | 41,2 [37,2–45,1] |
| VLT + preemption (1× troca) | lvf_S6k1_p1 | 10,2 [8,6–11,8]× | 0,10 [0,08–0,12] | 16,1 [15,9–16,3]× | 31,5 [24,5–38,4] | 39,9 [34,9–44,9] |
| VLT (1× troca) | lvf_S6k1_p0 | 10,4 [8,6–12,3]× | 0,10 [0,08–0,12] | 15,2 [11,8–18,5]× | 47,4 [42,7–52,1] | 54,3 [50,8–57,9] |
| VLT + preemption (4× troca) | lvf_S6k4_p1 | 10,5 [10,2–10,9]× | 0,10 [0,09–0,10] | 14,9 [14,6–15,2]× | 28,4 [27,0–29,7] | 37,5 [36,7–38,2] |
| EDF (1× troca) | edf_S6k1_p0 | 11,1 [8,6–13,6]× | 0,09 [0,07–0,12] | 24,5 [15,0–33,9]× | 42,2 [38,7–45,7] | 51,3 [49,9–52,8] |
| EDF + preemption (S3 kA=5) | edf_S3k5_p1 | 11,4 [9,5–13,2]× | 0,09 [0,08–0,11] | 17,4 [15,6–19,1]× | 27,9 [21,4–34,4] | 36,7 [31,7–41,7] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 11,8 [10,4–13,2]× | 0,09 [0,08–0,10] | 19,6 [19,2–20,0]× | 38,1 [28,7–47,4] | 45,7 [39,2–52,3] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 11,8 [11,1–12,6]× | 0,08 [0,08–0,09] | 19,8 [19,5–20,2]× | 45,9 [41,6–50,3] | 55,0 [53,9–56,1] |
| VLT (S3 kA=5) | lvf_S3k5_p0 | 12,0 [10,0–14,0]× | 0,09 [0,07–0,10] | 15,9 [13,6–18,1]× | 38,9 [32,6–45,2] | 46,2 [39,9–52,6] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 12,6 [11,2–13,9]× | 0,08 [0,07–0,09] | 18,1 [16,7–19,5]× | 33,8 [32,2–35,4] | 45,6 [45,4–45,7] |
| Residency-aware VLT + preemption (S3 kA=5) | lvfr_S3k5_p1 | 15,6 [14,3–16,8]× | 0,06 [0,06–0,07] | 31,9 [26,3–37,4]× | 43,0 [39,6–46,4] | 46,5 [43,9–49,1] |
| Residency-aware VLT + preemption (1× troca) | lvfr_S6k1_p1 | 17,1 [16,9–17,4]× | 0,06 | 38,7 [36,8–40,6]× | 42,2 [41,2–43,2] | 46,0 [45,2–46,7] |
| Idle eviction 10 s | A0.2_A1 | 17,7 [16,8–18,7]× | 0,06 [0,05–0,06] | 55,3 [53,3–57,4]× | 42,6 [24,2–60,9] | 49,1 [32,4–65,8] |
| Residency-aware VLT + preemption (4× troca) | lvfr_S6k4_p1 | 18,6 [18,2–18,9]× | 0,05 | 35,5 [33,6–37,4]× | 34,7 | 42,0 [41,9–42,1] |

### T1 (ovl_trace_big, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 9,7 [8,1–11,2]× | 0,11 [0,09–0,12] | 13,3 [10,7–15,9]× | 46,3 [41,4–51,2] | 54,3 [50,5–58,1] |
| VLT (1× troca) | lvf_S6k1_p0 | 10,3 [8,7–12,0]× | 0,10 [0,08–0,12] | 15,8 [14,4–17,1]× | 45,6 [41,1–50,0] | 54,0 [50,9–57,0] |
| EDF (4× troca) | edf_S6k4_p0 | 10,5 [9,9–11,1]× | 0,10 [0,09–0,10] | 16,7 [15,4–18,1]× | 47,0 [45,8–48,2] | 54,9 [54,4–55,3] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 10,5 [10,2–10,9]× | 0,10 [0,09–0,10] | 14,9 [13,8–16,0]× | 41,1 [38,0–44,2] | 49,1 [45,8–52,4] |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 10,6 [10,1–11,1]× | 0,09 [0,09–0,10] | 14,5 [13,9–15,2]× | 43,2 [36,5–49,9] | 52,3 [47,0–57,6] |
| EDF + preemption (S3 kA=5) | edf_S3k5_p1 | 11,3 [11,1–11,4]× | 0,09 | 19,4 [16,8–21,9]× | 53,7 [51,1–56,4] | 62,6 [59,8–65,4] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 11,3 [11,2–11,4]× | 0,09 | 15,8 [15,8–15,9]× | 40,4 [38,4–42,3] | 48,9 [47,5–50,4] |
| VLT (S3 kA=5) | lvf_S3k5_p0 | 11,7 [10,8–12,5]× | 0,09 [0,08–0,09] | 18,1 [16,8–19,4]× | 39,1 [37,6–40,7] | 48,0 [47,0–49,1] |
| EDF + preemption (1× troca) | edf_S6k1_p1 | 12,2 [10,7–13,6]× | 0,08 [0,07–0,09] | 20,0 [19,0–21,1]× | 43,3 [40,0–46,6] | 51,5 [47,3–55,8] |
| VLT + preemption (1× troca) | lvf_S6k1_p1 | 12,6 [11,9–13,2]× | 0,08 [0,08–0,08] | 20,6 [15,4–25,8]× | 38,2 [35,9–40,5] | 46,4 [44,5–48,2] |
| Residency-aware VLT + preemption (1× troca) | lvfr_S6k1_p1 | 12,9 [11,7–14,1]× | 0,08 [0,07–0,09] | 21,7 [20,7–22,8]× | 40,2 [32,4–48,0] | 48,1 [41,1–55,1] |
| EDF (1× troca) | edf_S6k1_p0 | 13,0 [12,1–13,9]× | 0,08 [0,07–0,08] | 28,2 [25,7–30,7]× | 52,4 [47,1–57,6] | 60,9 [56,3–65,5] |
| VLT + preemption (S3 kA=5) | lvf_S3k5_p1 | 13,2 [11,5–14,9]× | 0,08 [0,07–0,09] | 24,5 [21,5–27,5]× | 38,7 [35,6–41,8] | 47,1 [44,9–49,3] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 13,5 [11,4–15,6]× | 0,08 [0,06–0,09] | 32,0 [16,6–47,5]× | 52,4 [51,5–53,4] | 62,9 [62,8–63,1] |
| VLT + preemption (4× troca) | lvf_S6k4_p1 | 13,6 [12,3–15,0]× | 0,07 [0,07–0,08] | 29,4 [21,4–37,3]× | 38,8 [35,5–42,2] | 46,9 [43,7–50,0] |
| Residency-aware VLT + preemption (S3 kA=5) | lvfr_S3k5_p1 | 13,7 [12,4–15,0]× | 0,07 [0,07–0,08] | 22,8 [21,2–24,5]× | 38,4 [33,8–42,9] | 45,8 [43,3–48,2] |
| VLT (4× troca) | lvf_S6k4_p0 | 14,0 [10,8–17,1]× | 0,08 [0,06–0,09] | 27,4 [15,3–39,6]× | 51,0 [44,9–57,1] | 57,9 [53,8–62,0] |
| Throughput swap | A0.4 | 14,2 [13,4–15,1]× | 0,07 [0,07–0,07] | 31,1 [30,3–31,9]× | 56,2 [53,7–58,6] | 63,3 [61,4–65,1] |
| Residency-aware VLT + preemption (4× troca) | lvfr_S6k4_p1 | 16,1 [15,7–16,5]× | 0,06 | 28,1 [22,3–33,9]× | 41,8 [40,9–42,6] | 49,8 [48,6–50,9] |
| Idle eviction 10 s | A0.2_A1 | 20,3 [17,8–22,8]× | 0,05 [0,04–0,06] | 61,6 [56,3–66,8]× | 65,8 [59,4–72,2] | 74,1 [68,5–79,6] |

### T3 (ovl_tr_azfn, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + preemption (S3 kA=5) | lvfr_S3k5_p1 | 10,1 [9,4–10,8]× | 0,10 [0,09–0,11] | 20,1 [16,0–24,2]× | 50,0 [44,4–55,6] | 57,7 [54,2–61,3] |
| Residency-aware VLT + preemption (1× troca) | lvfr_S6k1_p1 | 11,4 [9,4–13,5]× | 0,09 [0,07–0,11] | 25,3 [18,3–32,4]× | 47,3 [41,4–53,2] | 55,2 [50,1–60,4] |
| Throughput swap | A0.4 | 11,5 [10,2–12,7]× | 0,09 [0,08–0,10] | 27,9 [25,6–30,1]× | 46,2 [40,1–52,2] | 59,5 [56,4–62,6] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 11,5 [10,6–12,5]× | 0,09 [0,08–0,09] | 23,8 [21,3–26,2]× | 44,2 [42,2–46,2] | 51,9 [49,8–54,1] |
| EDF + preemption (1× troca) | edf_S6k1_p1 | 11,6 [11,3–12,0]× | 0,09 [0,08–0,09] | 34,0 [21,8–46,2]× | 46,2 [42,1–50,3] | 55,0 [52,1–57,9] |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 11,8× | 0,08 | 23,1× | 42,3 [41,5–43,1] | 50,1 [49,3–50,9] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 12,1 [11,6–12,6]× | 0,08 [0,08–0,09] | 35,8 [32,5–39,2]× | 53,3 [49,2–57,3] | 63,5 [60,4–66,6] |
| EDF (4× troca) | edf_S6k4_p0 | 12,2 [11,5–12,8]× | 0,08 [0,08–0,09] | 21,2 [19,6–22,7]× | 44,1 [43,2–45,0] | 54,3 [53,1–55,6] |
| EDF + preemption (S3 kA=5) | edf_S3k5_p1 | 12,7 [12,0–13,4]× | 0,08 [0,07–0,08] | 37,0 [30,3–43,7]× | 48,7 [44,9–52,5] | 58,3 [54,1–62,5] |
| VLT (S3 kA=5) | lvf_S3k5_p0 | 13,0 [12,2–13,8]× | 0,08 [0,07–0,08] | 22,7 [17,6–27,9]× | 39,8 [39,2–40,4] | 49,0 [48,8–49,2] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 13,1 [10,7–15,6]× | 0,08 [0,06–0,09] | 26,9 [26,7–27,1]× | 39,2 [34,5–43,9] | 48,9 [45,7–52,1] |
| VLT (4× troca) | lvf_S6k4_p0 | 13,2 [12,7–13,7]× | 0,08 [0,07–0,08] | 30,4 [29,3–31,6]× | 39,4 [38,0–40,8] | 49,5 [48,9–50,2] |
| EDF (1× troca) | edf_S6k1_p0 | 13,5 [11,9–15,0]× | 0,08 [0,07–0,08] | 48,8 [43,8–53,8]× | 53,8 [50,8–56,8] | 60,9 [58,4–63,4] |
| VLT + preemption (S3 kA=5) | lvf_S3k5_p1 | 13,5 [12,9–14,1]× | 0,07 [0,07–0,08] | 29,1 [28,7–29,5]× | 34,9 [33,3–36,4] | 44,8 [44,5–45,1] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 13,7 [11,0–16,3]× | 0,08 [0,06–0,09] | 28,9 [23,2–34,6]× | 40,4 [34,0–46,8] | 49,6 [45,2–54,0] |
| Residency-aware VLT + preemption (4× troca) | lvfr_S6k4_p1 | 14,1 [9,5–18,8]× | 0,08 [0,05–0,11] | 31,0 [18,2–43,8]× | 40,9 [27,0–54,8] | 50,4 [36,3–64,4] |
| VLT (1× troca) | lvf_S6k1_p0 | 15,0 [14,2–15,8]× | 0,07 [0,06–0,07] | 30,4 [29,1–31,6]× | 33,7 [29,8–37,6] | 42,2 [37,2–47,2] |
| VLT + preemption (4× troca) | lvf_S6k4_p1 | 15,0 [13,6–16,5]× | 0,07 [0,06–0,07] | 33,1 [28,4–37,8]× | 36,3 [35,7–37,0] | 46,0 [45,6–46,5] |
| VLT + preemption (1× troca) | lvf_S6k1_p1 | 15,2 [14,9–15,6]× | 0,07 | 28,7 [22,7–34,6]× | 30,5 [28,2–32,7] | 38,4 [37,7–39,2] |
| Idle eviction 10 s | A0.2_A1 | 40,0 [34,3–45,7]× | 0,03 [0,02–0,03] | 256,1 [255,4–256,9]× | 40,7 [33,4–48,0] | 51,3 [42,7–59,9] |

### Média das 3 cargas (C1n10, T1, T3)

| política | código | ANTT | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 10,7× | 16,5× | 40.2 | 48.7 |
| EDF + preemption (1× troca) | edf_S6k1_p1 | 10,7× | 22,1× | 43.1 | 51.0 |
| EDF (4× troca) | edf_S6k4_p0 | 10,7× | 16,9× | 45.0 | 54.2 |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 11,0× | 18,9× | 45.5 | 53.7 |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 11,1× | 18,4× | 42.7 | 50.3 |
| Throughput swap | A0.4 | 11,6× | 24,0× | 44.5 | 55.4 |
| EDF + preemption (S3 kA=5) | edf_S3k5_p1 | 11,8× | 24,6× | 43.4 | 52.5 |
| VLT (1× troca) | lvf_S6k1_p0 | 11,9× | 20,4× | 42.2 | 50.2 |
| VLT (4× troca) | lvf_S6k4_p0 | 12,1× | 23,0× | 48.4 | 54.9 |
| VLT + preemption (S3 kA=5) | lvf_S3k5_p1 | 12,2× | 22,7× | 35.7 | 44.3 |
| VLT (S3 kA=5) | lvf_S3k5_p0 | 12,2× | 18,9× | 39.3 | 47.7 |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 12,3× | 20,6× | 38.4 | 48.1 |
| EDF (S3 kA=5) | edf_S3k5_p0 | 12,5× | 29,2× | 47.9 | 57.4 |
| EDF (1× troca) | edf_S6k1_p0 | 12,5× | 33,8× | 49.5 | 57.7 |
| VLT + preemption (1× troca) | lvf_S6k1_p1 | 12,7× | 21,8× | 33.4 | 41.6 |
| VLT + preemption (4× troca) | lvf_S6k4_p1 | 13,1× | 25,8× | 34.5 | 43.5 |
| Residency-aware VLT + preemption (S3 kA=5) | lvfr_S3k5_p1 | 13,1× | 24,9× | 43.8 | 50.0 |
| Residency-aware VLT + preemption (1× troca) | lvfr_S6k1_p1 | 13,8× | 28,6× | 43.2 | 49.8 |
| Residency-aware VLT + preemption (4× troca) | lvfr_S6k4_p1 | 16,3× | 31,6× | 39.1 | 47.4 |
| Idle eviction 10 s | A0.2_A1 | 26,0× | 124,4× | 49.7 | 58.2 |

## F6.15

### C1n10 (ovl_mem, 5 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 13,1 [8,8–18,8]× | 0,08 [0,05–0,11] | 18,1 [11,4–27,8]× | 26,2 [17,9–39,2] | 35,1 [27,7–45,6] |
| EDF (4× troca) | edf_S6k4_p0 | 14,2 [11,8–15,9]× | 0,07 [0,06–0,08] | 25,7 [20,1–33,0]× | 38,3 [28,7–46,2] | 47,9 [40,4–54,6] |
| Residency-aware VLT + per-swap preemption (A9.4) (2× troca) | lvfp_S6k2_ps | 14,4 [11,5–17,3]× | 0,07 [0,06–0,09] | 21,4 [14,6–30,4]× | 33,6 [28,2–42,9] | 45,4 [39,4–51,3] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 14,4 [10,8–18,7]× | 0,07 [0,05–0,09] | 23,2 [14,2–39,4]× | 31,9 [20,7–46,1] | 41,1 [28,4–52,3] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 15,2 [10,4–20,4]× | 0,07 [0,05–0,10] | 25,5 [12,7–33,6]× | 36,9 [15,9–47,4] | 47,4 [36,6–54,8] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 15,4 [12,1–21,7]× | 0,07 [0,05–0,08] | 24,5 [18,3–32,7]× | 29,5 [15,4–38,2] | 40,2 [26,7–50,4] |
| EDF (2× troca) | edf_S6k2_p0 | 15,5 [12,2–20,9]× | 0,07 [0,05–0,08] | 25,5 [16,3–35,9]× | 33,7 [22,5–42,9] | 43,7 [31,4–51,8] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 15,8 [11,0–31,0]× | 0,07 [0,03–0,09] | 26,5 [18,6–52,3]× | 34,9 [11,0–44,7] | 44,5 [26,4–50,6] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 16,1 [10,4–21,0]× | 0,07 [0,05–0,10] | 24,7 [15,3–32,5]× | 28,1 [13,5–48,1] | 40,9 [29,7–53,1] |
| EDF (1× troca) | edf_S6k1_p0 | 16,5 [11,2–21,8]× | 0,06 [0,05–0,09] | 38,1 [17,8–63,4]× | 30,6 [21,5–42,6] | 41,9 [32,6–50,4] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 16,8 [13,5–19,0]× | 0,06 [0,05–0,07] | 34,3 [28,7–42,1]× | 29,4 [20,2–35,4] | 40,2 [34,1–45,2] |
| Throughput swap | A0.4 | 17,0 [13,8–22,0]× | 0,06 [0,05–0,07] | 27,1 [16,6–35,6]× | 16,6 [12,4–23,0] | 25,8 [21,5–31,4] |
| Residency-aware VLT + per-swap preemption (A9.4) (4× troca) | lvfp_S6k4_ps | 17,0 [14,2–18,9]× | 0,06 [0,05–0,07] | 29,6 [24,6–35,7]× | 23,3 [13,9–30,2] | 35,5 [24,7–42,2] |
| Residency-aware VLT (2× troca) | lvfr_S6k2_p0 | 17,8 [13,5–22,0]× | 0,06 [0,05–0,07] | 29,1 [20,4–34,8]× | 29,2 [19,7–39,6] | 43,9 [38,7–51,6] |
| Idle eviction 10 s | A0.2_A1 | 20,9 [18,8–24,3]× | 0,05 [0,04–0,05] | 61,1 [55,0–68,8]× | 31,1 [24,5–43,6] | 45,8 [42,2–51,4] |

### T1 (ovl_trace_big, 5 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 14,9 [12,0–19,6]× | 0,07 [0,05–0,08] | 24,5 [19,0–29,9]× | 34,9 [21,6–43,1] | 42,8 [31,1–49,3] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 15,9 [12,5–25,0]× | 0,07 [0,04–0,08] | 24,7 [17,5–39,7]× | 31,7 [14,3–41,9] | 41,6 [25,3–51,3] |
| EDF (4× troca) | edf_S6k4_p0 | 17,5 [12,5–22,9]× | 0,06 [0,04–0,08] | 29,5 [18,3–43,2]× | 34,6 [21,3–57,5] | 43,3 [31,3–64,7] |
| Residency-aware VLT + per-swap preemption (A9.4) (4× troca) | lvfp_S6k4_ps | 17,6 [12,6–25,3]× | 0,06 [0,04–0,08] | 27,9 [20,8–37,8]× | 31,5 [20,3–37,8] | 39,8 [28,1–47,1] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 17,6 [14,0–22,3]× | 0,06 [0,04–0,07] | 24,5 [19,5–32,3]× | 25,9 [21,9–32,1] | 35,0 [29,3–42,0] |
| Residency-aware VLT (2× troca) | lvfr_S6k2_p0 | 18,0 [13,7–21,4]× | 0,06 [0,05–0,07] | 27,0 [19,7–36,9]× | 27,8 [18,4–39,2] | 38,1 [31,0–46,0] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 18,2 [14,2–24,6]× | 0,06 [0,04–0,07] | 28,4 [19,5–37,9]× | 30,4 [21,9–45,2] | 39,9 [31,6–54,4] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 18,7 [13,1–25,4]× | 0,06 [0,04–0,08] | 29,4 [18,6–39,1]× | 28,2 [13,7–39,6] | 37,6 [22,4–49,0] |
| Throughput swap | A0.4 | 18,9 [12,7–26,1]× | 0,06 [0,04–0,08] | 36,2 [21,6–52,5]× | 38,0 [17,1–57,0] | 49,9 [32,5–67,0] |
| Residency-aware VLT + per-swap preemption (A9.4) (2× troca) | lvfp_S6k2_ps | 19,0 [17,3–22,0]× | 0,05 [0,05–0,06] | 28,8 [25,4–33,9]× | 23,2 [19,9–29,7] | 33,5 [29,6–38,7] |
| EDF (2× troca) | edf_S6k2_p0 | 19,4 [12,8–27,1]× | 0,06 [0,04–0,08] | 46,3 [22,1–82,6]× | 30,9 [21,4–47,1] | 40,5 [32,2–55,2] |
| EDF (1× troca) | edf_S6k1_p0 | 20,0 [13,6–28,9]× | 0,05 [0,03–0,07] | 45,6 [27,3–62,9]× | 34,5 [22,6–51,5] | 45,0 [32,0–60,2] |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 21,5 [15,8–31,8]× | 0,05 [0,03–0,06] | 32,5 [23,2–45,7]× | 23,9 [15,2–28,5] | 32,7 [23,1–37,0] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 21,9 [18,8–25,2]× | 0,05 [0,04–0,05] | 48,1 [33,0–58,7]× | 31,0 [27,1–42,0] | 42,9 [37,6–54,2] |
| Idle eviction 10 s | A0.2_A1 | 30,0 [25,2–34,4]× | 0,03 [0,03–0,04] | 81,8 [67,1–95,0]× | 49,8 [37,5–60,7] | 63,6 [54,0–72,0] |

### T3 (ovl_tr_azfn, 5 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 19,6 [13,2–25,0]× | 0,05 [0,04–0,08] | 35,6 [25,3–44,7]× | 23,3 [15,8–35,8] | 33,3 [24,7–45,8] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 19,9 [17,1–27,7]× | 0,05 [0,04–0,06] | 33,8 [29,6–41,7]× | 23,3 [7,7–28,6] | 34,1 [13,8–41,0] |
| Residency-aware VLT (2× troca) | lvfr_S6k2_p0 | 20,2 [12,4–30,0]× | 0,05 [0,03–0,08] | 36,3 [28,3–59,6]× | 25,4 [11,0–41,6] | 36,7 [25,2–51,7] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 20,3 [16,5–22,9]× | 0,05 [0,04–0,06] | 33,1 [27,5–38,2]× | 21,5 [16,2–34,2] | 34,6 [28,4–45,6] |
| Residency-aware VLT + per-swap preemption (A9.4) (4× troca) | lvfp_S6k4_ps | 20,4 [16,1–28,3]× | 0,05 [0,04–0,06] | 33,6 [23,6–44,0]× | 25,7 [17,7–29,8] | 36,2 [26,2–42,0] |
| Residency-aware VLT + per-swap preemption (A9.4) (2× troca) | lvfp_S6k2_ps | 20,5 [13,7–28,3]× | 0,05 [0,04–0,07] | 41,2 [28,6–55,3]× | 24,2 [12,5–35,2] | 37,3 [25,5–51,5] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 21,0 [16,4–24,6]× | 0,05 [0,04–0,06] | 37,4 [31,5–55,8]× | 24,7 [18,8–31,9] | 35,8 [28,2–42,9] |
| EDF (4× troca) | edf_S6k4_p0 | 21,2 [17,9–26,1]× | 0,05 [0,04–0,06] | 43,3 [30,8–57,5]× | 25,2 [16,9–32,5] | 34,8 [26,8–39,1] |
| EDF (2× troca) | edf_S6k2_p0 | 21,4 [15,3–34,6]× | 0,05 [0,03–0,07] | 51,4 [32,0–79,4]× | 28,3 [17,2–37,9] | 40,6 [29,7–51,1] |
| Throughput swap | A0.4 | 22,5 [13,9–40,0]× | 0,05 [0,02–0,07] | 57,3 [42,5–81,7]× | 28,8 [6,9–47,2] | 38,7 [15,0–55,9] |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 22,8 [12,9–33,2]× | 0,05 [0,03–0,08] | 47,9 [22,8–88,6]× | 23,0 [10,6–35,9] | 34,2 [18,0–51,5] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 23,7 [15,9–34,3]× | 0,05 [0,03–0,06] | 37,6 [22,4–64,0]× | 20,5 [10,8–29,9] | 31,7 [17,4–43,8] |
| EDF (1× troca) | edf_S6k1_p0 | 24,0 [16,1–35,5]× | 0,04 [0,03–0,06] | 49,7 [30,2–61,2]× | 27,3 [14,2–35,8] | 37,5 [24,2–47,8] |
| EDF (S3 kA=5) | edf_S3k5_p0 | 27,5 [20,3–38,6]× | 0,04 [0,03–0,05] | 75,5 [45,5–111,2]× | 28,1 [18,4–37,7] | 40,9 [30,1–48,4] |
| Idle eviction 10 s | A0.2_A1 | 50,0 [36,0–61,2]× | 0,02 [0,02–0,03] | 256,7 [163,6–291,5]× | 39,6 [28,8–56,2] | 57,6 [51,8–66,6] |

### Média das 3 cargas (C1n10, T1, T3)

| política | código | ANTT | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 16,7× | 27,9× | 31.7 | 41.5 |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 17,2× | 27,4× | 27.6 | 38.8 |
| EDF (4× troca) | edf_S6k4_p0 | 17,6× | 32,8× | 32.7 | 42.0 |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 18,0× | 29,6× | 27.2 | 38.0 |
| Residency-aware VLT + per-swap preemption (A9.4) (2× troca) | lvfp_S6k2_ps | 18,0× | 30,5× | 27.0 | 38.7 |
| Residency-aware VLT + per-swap preemption (A9.4) (4× troca) | lvfp_S6k4_ps | 18,3× | 30,4× | 26.8 | 37.2 |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 18,5× | 31,1× | 29.3 | 39.3 |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 18,6× | 28,4× | 26.1 | 35.9 |
| Residency-aware VLT (2× troca) | lvfr_S6k2_p0 | 18,6× | 30,8× | 27.5 | 39.6 |
| EDF (2× troca) | edf_S6k2_p0 | 18,8× | 41,0× | 31.0 | 41.6 |
| EDF + preemption (4× troca) | edf_S6k4_p1 | 19,1× | 32,9× | 24.4 | 34.0 |
| Throughput swap | A0.4 | 19,5× | 40,2× | 27.8 | 38.1 |
| EDF (1× troca) | edf_S6k1_p0 | 20,2× | 44,5× | 30.8 | 41.4 |
| EDF (S3 kA=5) | edf_S3k5_p0 | 22,1× | 52,6× | 29.5 | 41.3 |
| Idle eviction 10 s | A0.2_A1 | 33,6× | 133,2× | 40.2 | 55.7 |

## F6.16

### C1n10 (ovl_mem, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Value swap (A10.1) (4× troca) | value_S6k4_p0 | 8,7 [7,6–9,9]× | 0,12 [0,10–0,13] | 12,2 [10,8–13,6]× | 29,3 [23,5–35,1] | 40,4 [36,6–44,2] |
| Throughput swap | A0.4 | 9,1× | 0,11 | 16,7 [13,3–20,1]× | 33,1 [32,7–33,6] | 41,7 [41,4–42,1] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 9,7 [8,6–10,7]× | 0,10 [0,09–0,12] | 13,7 [12,3–15,2]× | 50,3 [46,9–53,8] | 56,4 [54,4–58,4] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 10,3 [8,7–12,0]× | 0,10 [0,08–0,12] | 13,8 [12,3–15,3]× | 45,9 [38,1–53,8] | 54,1 [50,1–58,1] |
| Residency-aware VLT + predictive residency (A2.3) (1× troca) | pred_S6k1_p0 | 10,6 [9,8–11,3]× | 0,10 [0,09–0,10] | 17,3 [16,4–18,3]× | 41,7 [34,6–48,7] | 49,0 [43,7–54,3] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 10,9 [8,5–13,2]× | 0,10 [0,08–0,12] | 17,1 [13,8–20,4]× | 41,4 [33,9–48,9] | 50,8 [44,7–56,9] |
| Expected-loss eviction (A3.1) (4× troca) | loss_S6k4_p0 | 11,0 [10,4–11,6]× | 0,09 [0,09–0,10] | 17,0 [16,2–17,9]× | 44,3 [38,6–50,1] | 51,8 [49,4–54,1] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 11,2 [10,1–12,2]× | 0,09 [0,08–0,10] | 16,1 [14,5–17,7]× | 39,2 [36,2–42,2] | 50,4 [47,2–53,6] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 11,5 [9,1–14,0]× | 0,09 [0,07–0,11] | 16,0 [13,8–18,2]× | 39,8 [27,4–52,3] | 49,6 [42,1–57,1] |
| Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | pred_S3k5_p0 | 14,4 [10,2–18,6]× | 0,08 [0,05–0,10] | 27,8 [15,8–39,7]× | 34,2 [23,0–45,4] | 45,8 [39,2–52,4] |
| Idle eviction 10 s | A0.2_A1 | 17,6 [17,4–17,9]× | 0,06 | 58,4 [56,4–60,4]× | 43,8 [34,7–52,9] | 51,0 [43,1–58,9] |

### T1 (ovl_trace_big, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | pred_S3k5_p0 | 10,7× | 0,09 | 18,4 [16,4–20,4]× | 45,4 [45,3–45,4] | 53,1 [52,8–53,4] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 10,8 [9,7–11,8]× | 0,09 [0,08–0,10] | 15,9 [14,3–17,4]× | 43,8 [42,9–44,8] | 51,7 [50,7–52,7] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 11,0 [10,2–11,8]× | 0,09 [0,08–0,10] | 16,6 [16,2–17,1]× | 42,0 [39,9–44,0] | 50,7 [48,2–53,3] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 11,2 [10,9–11,5]× | 0,09 | 17,5 [16,8–18,1]× | 44,9 [41,9–47,8] | 53,7 [50,9–56,5] |
| Expected-loss eviction (A3.1) (4× troca) | loss_S6k4_p0 | 11,3 [10,2–12,4]× | 0,09 [0,08–0,10] | 27,3 [18,1–36,4]× | 53,8 [53,0–54,7] | 62,9 [62,5–63,4] |
| Value swap (A10.1) (4× troca) | value_S6k4_p0 | 11,5 [11,1–11,9]× | 0,09 [0,08–0,09] | 18,6 [18,3–19,0]× | 59,4 [58,8–59,9] | 67,1 [67,0–67,1] |
| Throughput swap | A0.4 | 11,9 [10,5–13,3]× | 0,09 [0,08–0,10] | 20,9 [17,7–24,1]× | 62,4 [56,9–67,9] | 69,3 [65,1–73,4] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 12,0 [10,8–13,2]× | 0,08 [0,08–0,09] | 17,7 [14,8–20,6]× | 40,4 [38,1–42,7] | 48,5 [46,7–50,3] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 12,1 [10,8–13,5]× | 0,08 [0,07–0,09] | 17,5 [16,6–18,4]× | 37,8 [36,2–39,4] | 47,4 [47,1–47,7] |
| Residency-aware VLT + predictive residency (A2.3) (1× troca) | pred_S6k1_p0 | 12,3 [11,2–13,3]× | 0,08 [0,08–0,09] | 19,7 [17,0–22,4]× | 40,9 [37,2–44,7] | 48,8 [46,0–51,5] |
| Idle eviction 10 s | A0.2_A1 | 22,0 [21,9–22,1]× | 0,05 | 69,0 [66,6–71,4]× | 71,5 [70,1–72,9] | 79,8 [78,1–81,5] |

### T3 (ovl_tr_azfn, 2 rep.)

| política | código | ANTT | Hmean | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 11,4 [10,6–12,3]× | 0,09 [0,08–0,09] | 26,8 [25,1–28,5]× | 45,7 [41,4–50,0] | 56,9 [52,1–61,8] |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 11,8 [11,2–12,3]× | 0,09 [0,08–0,09] | 22,0 [21,4–22,7]× | 41,2 [38,8–43,7] | 51,0 [50,2–51,8] |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 11,8 [11,7–12,0]× | 0,08 | 19,0 [18,3–19,6]× | 42,2 [38,2–46,2] | 50,4 [47,3–53,5] |
| Residency-aware VLT + predictive residency (A2.3) (1× troca) | pred_S6k1_p0 | 11,9 [10,6–13,1]× | 0,09 [0,08–0,09] | 25,4 [22,3–28,4]× | 39,8 [34,0–45,6] | 49,5 [47,2–51,8] |
| Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | pred_S3k5_p0 | 12,1 [9,9–14,2]× | 0,09 [0,07–0,10] | 26,1 [19,3–33,0]× | 39,1 [36,9–41,3] | 48,5 [47,3–49,6] |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 12,4 [11,5–13,4]× | 0,08 [0,07–0,09] | 26,0 [22,7–29,3]× | 39,6 [39,3–39,9] | 47,8 |
| Value swap (A10.1) (4× troca) | value_S6k4_p0 | 12,7 [12,5–13,0]× | 0,08 | 31,3 [29,2–33,5]× | 41,9 [38,9–44,8] | 55,7 [53,9–57,5] |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 13,2 [13,0–13,4]× | 0,08 | 19,9 [19,2–20,7]× | 34,3 [31,9–36,7] | 44,3 [42,2–46,5] |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 15,0 [11,6–18,4]× | 0,07 [0,05–0,09] | 26,1 [25,0–27,2]× | 30,7 [22,2–39,2] | 40,8 [34,2–47,4] |
| Expected-loss eviction (A3.1) (4× troca) | loss_S6k4_p0 | 15,2 [15,1–15,4]× | 0,07 | 50,8 [40,0–61,7]× | 45,8 [39,6–52,0] | 57,8 [53,8–61,8] |
| Idle eviction 10 s | A0.2_A1 | 26,8 [21,5–32,2]× | 0,04 [0,03–0,05] | 171,9 [90,2–253,6]× | 60,5 [60,2–60,8] | 71,0 [69,8–72,2] |

### Média das 3 cargas (C1n10, T1, T3)

| política | código | ANTT | pior modelo | SLO S1 | SLO S3k5 |
| --- | --- | --- | --- | --- | --- |
| Throughput swap | A0.4 | 10,8× | 21,5× | 47.1 | 56.0 |
| Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 10,8× | 16,4× | 44.8 | 52.5 |
| Value swap (A10.1) (4× troca) | value_S6k4_p0 | 11,0× | 20,7× | 43.5 | 54.4 |
| Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 11,3× | 19,1× | 43.5 | 51.9 |
| Residency-aware VLT + predictive residency (A2.3) (1× troca) | pred_S6k1_p0 | 11,6× | 20,8× | 40.8 | 49.1 |
| Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 11,6× | 18,6× | 40.3 | 50.0 |
| Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 12,1× | 18,2× | 37.8 | 47.5 |
| Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | pred_S3k5_p0 | 12,4× | 24,1× | 39.6 | 49.1 |
| Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 12,4× | 19,3× | 38.1 | 47.4 |
| Expected-loss eviction (A3.1) (4× troca) | loss_S6k4_p0 | 12,5× | 31,7× | 48.0 | 57.5 |
| Idle eviction 10 s | A0.2_A1 | 22,2× | 99,8× | 58.6 | 67.3 |

## Concordância entre a ordem por ANTT e a ordem por SLO

ρ de Spearman entre as duas ordens (1 = mesma ordem; o SLO entra com sinal trocado, maior é melhor).

| campanha | carga | SLO | braços | ρ | melhor por ANTT | melhor por SLO | pior por ANTT | pior por SLO |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F5 | C1n10 | S1 | 5 | 0,10 | Throughput swap | Idle eviction 50 s | Throughput swap + preemption | Throughput swap + preemption |
| F5 | C6n10 | S1 | 5 | 0,80 | Throughput swap | Idle eviction 10 s | Idle eviction 50 s | Idle eviction 50 s sem A1 (Prism original) |
| F5 | C2 | S1 | 5 | 0,80 | Throughput swap | Idle eviction 50 s sem A1 (Prism original) | Throughput swap + preemption | Throughput swap + preemption |
| F5 | C3 | S1 | 5 | 0,90 | Idle eviction 50 s | Idle eviction 50 s | Throughput swap + preemption | Idle eviction 50 s sem A1 (Prism original) |
| F5 | T1 | S1 | 5 | -0,10 | Throughput swap | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s | Throughput swap + preemption |
| F5 | C7 | S1 | 5 | 0,40 | Throughput swap | Idle eviction 50 s | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s sem A1 (Prism original) |
| F5 | C8 | S1 | 5 | 0,90 | Throughput swap | Idle eviction 10 s | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s sem A1 (Prism original) |
| F5 | T3 | S1 | 5 | 0,60 | Throughput swap | Idle eviction 10 s | Throughput swap + preemption | Idle eviction 50 s sem A1 (Prism original) |
| F5 | T2 | S1 | 5 | -0,60 | Throughput swap | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s | Throughput swap + preemption |
| F5 | C10 | S1 | 5 | 0,70 | Idle eviction 10 s | Idle eviction 50 s | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s sem A1 (Prism original) |
| F5 | C4 | S1 | 5 | 0,90 | Throughput swap + preemption | Throughput swap + preemption | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s sem A1 (Prism original) |
| F5 | C5 | S1 | 5 | 0,10 | Idle eviction 50 s sem A1 (Prism original) | Idle eviction 50 s | Throughput swap + preemption | Throughput swap + preemption |
| F5 | média | S1 | 5 | 0,60 | Throughput swap | Idle eviction 10 s | Idle eviction 50 s sem A1 (Prism original) | Throughput swap + preemption |
| F6.0 | C1n10 | S1 | 20 | 0,09 | EDF + preemption (1× troca) | VLT (4× troca) | Residency-aware VLT + preemption (4× troca) | EDF + preemption (S3 kA=5) |
| F6.0 | C1n10 | S3k5 | 20 | 0,15 | EDF + preemption (1× troca) | VLT (4× troca) | Residency-aware VLT + preemption (4× troca) | EDF + preemption (S3 kA=5) |
| F6.0 | T1 | S1 | 20 | -0,09 | Residency-aware VLT (S3 kA=5) | Idle eviction 10 s | Idle eviction 10 s | VLT + preemption (1× troca) |
| F6.0 | T1 | S3k5 | 20 | -0,08 | Residency-aware VLT (S3 kA=5) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + preemption (S3 kA=5) |
| F6.0 | T3 | S1 | 20 | 0,68 | Residency-aware VLT + preemption (S3 kA=5) | EDF (1× troca) | Idle eviction 10 s | VLT + preemption (1× troca) |
| F6.0 | T3 | S3k5 | 20 | 0,64 | Residency-aware VLT + preemption (S3 kA=5) | EDF (S3 kA=5) | Idle eviction 10 s | VLT + preemption (1× troca) |
| F6.0 | média | S1 | 20 | 0,06 | EDF + preemption (4× troca) | Idle eviction 10 s | Idle eviction 10 s | VLT + preemption (1× troca) |
| F6.0 | média | S3k5 | 20 | 0,19 | EDF + preemption (4× troca) | Idle eviction 10 s | Idle eviction 10 s | VLT + preemption (1× troca) |
| F6.15 | C1n10 | S1 | 15 | 0,46 | EDF + preemption (4× troca) | EDF (4× troca) | Idle eviction 10 s | Throughput swap |
| F6.15 | C1n10 | S3k5 | 15 | 0,17 | EDF + preemption (4× troca) | EDF (4× troca) | Idle eviction 10 s | Throughput swap |
| F6.15 | T1 | S1 | 15 | 0,09 | Residency-aware VLT (1× troca) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (2× troca) |
| F6.15 | T1 | S3k5 | 15 | -0,13 | Residency-aware VLT (1× troca) | Idle eviction 10 s | Idle eviction 10 s | EDF + preemption (4× troca) |
| F6.15 | T3 | S1 | 15 | -0,45 | Residency-aware VLT (4× troca) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) |
| F6.15 | T3 | S3k5 | 15 | -0,53 | Residency-aware VLT (4× troca) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) |
| F6.15 | média | S1 | 15 | -0,12 | Residency-aware VLT (1× troca) | Idle eviction 10 s | Idle eviction 10 s | EDF + preemption (4× troca) |
| F6.15 | média | S3k5 | 15 | -0,12 | Residency-aware VLT (1× troca) | Idle eviction 10 s | Idle eviction 10 s | EDF + preemption (4× troca) |
| F6.16 | C1n10 | S1 | 11 | -0,10 | Value swap (A10.1) (4× troca) | Residency-aware VLT (S3 kA=5) | Idle eviction 10 s | Value swap (A10.1) (4× troca) |
| F6.16 | C1n10 | S3k5 | 11 | -0,16 | Value swap (A10.1) (4× troca) | Residency-aware VLT (S3 kA=5) | Idle eviction 10 s | Value swap (A10.1) (4× troca) |
| F6.16 | T1 | S1 | 11 | 0,03 | Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) |
| F6.16 | T1 | S3k5 | 11 | 0,00 | Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) |
| F6.16 | T3 | S1 | 11 | -0,03 | Throughput swap | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT (1× troca) |
| F6.16 | T3 | S3k5 | 11 | -0,05 | Throughput swap | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT (1× troca) |
| F6.16 | média | S1 | 11 | 0,06 | Throughput swap | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) |
| F6.16 | média | S3k5 | 11 | 0,04 | Throughput swap | Idle eviction 10 s | Idle eviction 10 s | Residency-aware VLT (1× troca) |

Só as políticas que trocam (sem as *Idle eviction*), média das cargas:

| campanha | SLO | braços | ρ |
| --- | --- | --- | --- |
| F5 | S1 | 2 | nan |
| F6.0 | S1 | 19 | 0,23 |
| F6.0 | S3k5 | 19 | 0,38 |
| F6.15 | S1 | 14 | 0,08 |
| F6.15 | S3k5 | 14 | 0,08 |
| F6.16 | S1 | 10 | 0,42 |
| F6.16 | S3k5 | 10 | 0,38 |

## Diferença pareada de ANTT contra a *Throughput swap* (mesmo job), IC 95% por bootstrap estratificado por carga

Negativo = menos desaceleração que a *Throughput swap*; \* = IC não cruza zero. Com 2 rep. por carga (F6.0, F6.16) o IC é frágil.

| campanha | política | código | jobs | Δ ANTT (×) | IC 95% | Δ pior modelo (×) | IC 95% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F5 | Idle eviction 10 s | A0.2_A1 | 36 | 12,9* | [10,0; 15,7] | 85,1* | [74,1; 94,8] |
| F5 | Idle eviction 50 s | A0.1_A1 | 36 | 32,4* | [29,4; 35,3] | 118,2* | [112,5; 124,1] |
| F5 | Throughput swap + preemption | A0.4p | 36 | 36,2* | [28,7; 43,8] | 57,6* | [43,8; 71,1] |
| F5 | Idle eviction 50 s sem A1 (Prism original) | A0.1 | 36 | 50,9* | [48,1; 53,6] | 106,4* | [102,2; 110,5] |
| F6.0 | EDF + preemption (4× troca) | edf_S6k4_p1 | 6 | -0,9 | [-2,2; 0,3] | -7,5* | [-9,5; -5,6] |
| F6.0 | EDF + preemption (1× troca) | edf_S6k1_p1 | 6 | -0,9* | [-1,6; -0,1] | -2,0 | [-7,5; 3,6] |
| F6.0 | EDF (4× troca) | edf_S6k4_p0 | 6 | -0,8 | [-2,0; 0,3] | -7,2* | [-9,2; -5,2] |
| F6.0 | Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 6 | -0,6 | [-1,3; 0,2] | -5,1* | [-6,1; -4,1] |
| F6.0 | Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 6 | -0,5 | [-1,1; 0,2] | -5,6* | [-6,7; -4,5] |
| F6.0 | EDF + preemption (S3 kA=5) | edf_S3k5_p1 | 6 | 0,2 | [-0,8; 1,2] | 0,5 | [-3,6; 4,6] |
| F6.0 | VLT (1× troca) | lvf_S6k1_p0 | 6 | 0,3 | [-1,2; 1,9] | -3,6* | [-5,6; -1,7] |
| F6.0 | VLT (4× troca) | lvf_S6k4_p0 | 6 | 0,5 | [-0,9; 1,8] | -1,1 | [-5,4; 3,2] |
| F6.0 | VLT + preemption (S3 kA=5) | lvf_S3k5_p1 | 6 | 0,6 | [-0,4; 1,6] | -1,3 | [-2,7; 0,1] |
| F6.0 | VLT (S3 kA=5) | lvf_S3k5_p0 | 6 | 0,7* | [0,1; 1,2] | -5,1* | [-6,3; -4,0] |
| F6.0 | Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 6 | 0,7* | [0,0; 1,3] | -3,4* | [-4,6; -2,1] |
| F6.0 | EDF (S3 kA=5) | edf_S3k5_p0 | 6 | 0,9 | [-0,3; 2,1] | 5,1 | [-1,6; 11,9] |
| F6.0 | EDF (1× troca) | edf_S6k1_p0 | 6 | 0,9 | [-0,3; 2,1] | 9,8* | [5,2; 14,4] |
| F6.0 | VLT + preemption (1× troca) | lvf_S6k1_p1 | 6 | 1,1* | [0,3; 1,9] | -2,2 | [-6,4; 2,0] |
| F6.0 | VLT + preemption (4× troca) | lvf_S6k4_p1 | 6 | 1,5* | [0,2; 2,8] | 1,8 | [-2,9; 6,4] |
| F6.0 | Residency-aware VLT + preemption (S3 kA=5) | lvfr_S3k5_p1 | 6 | 1,5* | [0,7; 2,4] | 0,9 | [-2,1; 3,9] |
| F6.0 | Residency-aware VLT + preemption (1× troca) | lvfr_S6k1_p1 | 6 | 2,2* | [1,3; 3,2] | 4,6* | [2,3; 6,8] |
| F6.0 | Residency-aware VLT + preemption (4× troca) | lvfr_S6k4_p1 | 6 | 4,7* | [3,4; 6,0] | 7,5* | [2,3; 12,7] |
| F6.0 | Idle eviction 10 s | A0.2_A1 | 6 | 14,4* | [11,6; 17,3] | 100,3* | [97,8; 102,8] |
| F6.15 | Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 15 | -2,8 | [-6,6; 0,7] | -12,3* | [-18,4; -6,8] |
| F6.15 | Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 15 | -2,3 | [-5,6; 0,5] | -12,8* | [-18,5; -7,9] |
| F6.15 | EDF (4× troca) | edf_S6k4_p0 | 15 | -1,8 | [-5,3; 1,5] | -7,4* | [-13,8; -0,8] |
| F6.15 | Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 15 | -1,5 | [-3,8; 0,5] | -10,6* | [-14,8; -6,3] |
| F6.15 | Residency-aware VLT + per-swap preemption (A9.4) (2× troca) | lvfp_S6k2_ps | 15 | -1,5 | [-4,4; 1,3] | -9,7* | [-14,1; -5,3] |
| F6.15 | Residency-aware VLT + per-swap preemption (A9.4) (4× troca) | lvfp_S6k4_ps | 15 | -1,1 | [-4,7; 2,1] | -9,8* | [-15,1; -4,6] |
| F6.15 | Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 15 | -1,0 | [-3,9; 1,8] | -9,1* | [-13,3; -4,8] |
| F6.15 | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 15 | -0,9 | [-4,1; 2,8] | -11,8* | [-19,4; -2,9] |
| F6.15 | Residency-aware VLT (2× troca) | lvfr_S6k2_p0 | 15 | -0,8 | [-4,1; 2,8] | -9,4* | [-16,6; -1,4] |
| F6.15 | EDF (2× troca) | edf_S6k2_p0 | 15 | -0,7 | [-2,6; 1,2] | 0,8 | [-6,5; 8,8] |
| F6.15 | EDF + preemption (4× troca) | edf_S6k4_p1 | 15 | -0,3 | [-3,4; 2,6] | -7,3 | [-14,4; 1,2] |
| F6.15 | EDF (1× troca) | edf_S6k1_p0 | 15 | 0,7 | [-3,9; 5,2] | 4,3 | [-4,7; 12,8] |
| F6.15 | EDF (S3 kA=5) | edf_S3k5_p0 | 15 | 2,6* | [1,0; 4,2] | 12,4* | [6,9; 17,6] |
| F6.15 | Idle eviction 10 s | A0.2_A1 | 15 | 14,2* | [10,7; 17,7] | 93,0* | [77,8; 104,6] |
| F6.16 | Residency-aware VLT (S3 kA=5) | lvfr_S3k5_p0 | 6 | 0,0 | [-0,6; 0,7] | -5,0* | [-6,9; -3,1] |
| F6.16 | Value swap (A10.1) (4× troca) | value_S6k4_p0 | 6 | 0,2 | [-0,5; 0,9] | -0,7 | [-2,4; 0,9] |
| F6.16 | Residency-aware VLT + per-swap preemption (A9.4) (S3 kA=5) | lvfp_S3k5_ps | 6 | 0,5 | [-0,4; 1,5] | -2,4* | [-3,9; -0,9] |
| F6.16 | Residency-aware VLT + predictive residency (A2.3) (1× troca) | pred_S6k1_p0 | 6 | 0,8* | [0,4; 1,2] | -0,7 | [-2,6; 1,2] |
| F6.16 | Residency-aware VLT (4× troca) | lvfr_S6k4_p0 | 6 | 0,9* | [0,0; 1,7] | -2,8* | [-3,8; -1,9] |
| F6.16 | Residency-aware VLT + per-swap preemption (A9.4) (1× troca) | lvfp_S6k1_ps | 6 | 1,3* | [0,1; 2,4] | -3,3* | [-6,3; -0,3] |
| F6.16 | Residency-aware VLT + predictive residency (A2.3) (S3 kA=5) | pred_S3k5_p0 | 6 | 1,6 | [-0,3; 3,5] | 2,6 | [-4,2; 9,5] |
| F6.16 | Residency-aware VLT (1× troca) | lvfr_S6k1_p0 | 6 | 1,6 | [-0,6; 3,8] | -2,1 | [-4,9; 0,7] |
| F6.16 | Expected-loss eviction (A3.1) (4× troca) | loss_S6k4_p0 | 6 | 1,7* | [1,3; 2,1] | 10,3* | [5,2; 15,3] |
| F6.16 | Idle eviction 10 s | A0.2_A1 | 6 | 11,4* | [8,8; 13,9] | 78,3* | [50,0; 106,6] |
