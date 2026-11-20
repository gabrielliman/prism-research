# Desaceleração por modelo (`polyaxon/f14_desaceleracao.py`)

## r12_unif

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

## r12_g09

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

## r12_g21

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

## r12_p09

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

## r12_p21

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

## r12_real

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

## r12_g09b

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

## r12_c10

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

## r12_resumo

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

## d76_unif

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,6× | 0,05 | 67,6× (32B) | 184 | 543 | 17,2× | 15,0× | 7,0× | 67,6× |
| Throughput swap | base | 16,0× | 0,06 | 31,5× (32B) | 92 | 227 | 12,4× | 24,1× | 24,2× | 31,5× |
| Residency-aware VLT (prazo 2× troca) | base | 15,4× | 0,06 | 29,1× (1B) | 61 | 125 | 15,3× | 15,2× | 18,4× | 13,7× |
| Size-aware residency-aware VLT | modificada | 15,5× | 0,06 | 23,4× (1B) | 69 | 104 | 14,7× | 19,1× | 18,7× | 14,1× |
| Starvation-aware Throughput swap | modificada | 15,2× | 0,07 | 23,2× (7B) | 75 | 114 | 14,2× | 22,5× | 16,3× | 10,0× |

## d76_g09

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 66,3× | 0,02 | 172,0× (3B) | 443 | 624 | 74,5× | 31,3× | 109,3× | 3,5× |
| Throughput swap | base | 17,1× | 0,06 | 26,1× (7B) | 127 | 220 | 15,7× | 21,6× | 20,8× | 19,9× |
| EDF (prazo 2× troca) | base | 27,3× | 0,04 | 58,2× (1B) | 216 | 292 | 27,3× | 34,0× | 11,8× | 30,0× |
| Residency-aware VLT (prazo 2× troca) | base | 23,5× | 0,04 | 35,8× (3B) | 118 | 169 | 24,8× | 23,2× | 24,2× | 9,9× |
| EDF with swap-time slack | modificada | 14,0× | 0,07 | 38,7× (32B) | 305 | 450 | 11,8× | 15,3× | 11,8× | 38,7× |
| Size-aware residency-aware VLT | modificada | 25,5× | 0,04 | 56,6× (1B) | 135 | 197 | 24,4× | 36,2× | 30,4× | 11,4× |
| Starvation-aware Throughput swap | modificada | 18,1× | 0,06 | 28,7× (3B) | 108 | 141 | 16,9× | 24,0× | 23,3× | 15,0× |

## d76_g21

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 31,0× | 0,03 | 151,0× (7B) | 316 | 603 | 14,2× | 88,5× | 130,1× | 2,2× |
| Throughput swap | base | 35,2× | 0,03 | 189,9× (1B) | 152 | 184 | 38,4× | 31,8× | 31,2× | 10,6× |
| EDF (prazo 2× troca) | base | 28,7× | 0,03 | 65,8× (1B) | 331 | 366 | 33,6× | 6,9× | 27,6× | 20,4× |
| Residency-aware VLT (prazo 2× troca) | base | 33,9× | 0,03 | 114,8× (1B) | 169 | 184 | 39,4× | 17,4× | 26,9× | 13,3× |
| EDF with swap-time slack | modificada | 23,3× | 0,04 | 110,3× (14B) | 199 | 554 | 17,7× | 19,0× | 110,3× | 6,4× |
| Size-aware residency-aware VLT | modificada | 28,5× | 0,04 | 67,5× (1B) | 171 | 193 | 30,8× | 24,3× | 27,1× | 13,9× |
| Starvation-aware Throughput swap | modificada | 60,1× | 0,02 | 140,0× (1B) | 179 | 382 | 68,0× | 41,4× | 60,6× | 10,5× |

## d76_real

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 8,5× | 0,12 | 59,5× (32B) | 1 | 441 | 5,4× | 3,0× | 2,5× | 59,5× |
| Throughput swap | base | 9,0× | 0,11 | 23,2× (3B) | 28 | 97 | 9,3× | 8,2× | 4,0× | 12,7× |
| EDF (prazo 2× troca) | base | 20,1× | 0,05 | 66,2× (3B) | 46 | 96 | 23,4× | 13,3× | 7,9× | 9,3× |
| Residency-aware VLT (prazo 2× troca) | base | 24,3× | 0,04 | 42,1× (3B) | 46 | 114 | 27,6× | 23,3× | 7,6× | 6,4× |
| EDF with swap-time slack | modificada | 20,4× | 0,05 | 52,4× (3B) | 39 | 104 | 23,9× | 14,0× | 6,9× | 8,1× |
| Size-aware residency-aware VLT | modificada | 17,9× | 0,06 | 63,6× (3B) | 89 | 103 | 20,5× | 10,3× | 14,6× | 6,9× |
| Starvation-aware Throughput swap | modificada | 21,8× | 0,05 | 47,7× (3B) | 60 | 117 | 25,5× | 14,9× | 9,4× | 7,2× |

## d76_g09b

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 38,1× | 0,03 | 120,6× (14B) | 304 | 604 | 33,9× | 37,2× | 120,6× | 3,5× |
| Throughput swap | base | 14,5× | 0,07 | 22,4× (8B) | 75 | 105 | 13,1× | 21,4× | 20,2× | 10,7× |
| EDF (prazo 2× troca) | base | 18,2× | 0,05 | 31,1× (1B) | 97 | 166 | 17,6× | 20,7× | 27,1× | 11,7× |
| Residency-aware VLT (prazo 2× troca) | base | 23,5× | 0,04 | 41,9× (1B) | 116 | 196 | 25,2× | 20,7× | 18,5× | 15,2× |
| EDF with swap-time slack | modificada | 22,3× | 0,04 | 59,6× (3B) | 87 | 163 | 25,4× | 11,1× | 21,5× | 11,6× |
| Size-aware residency-aware VLT | modificada | 30,7× | 0,03 | 71,2× (1B) | 105 | 175 | 34,0× | 31,2× | 16,1× | 8,4× |
| Starvation-aware Throughput swap | modificada | 26,7× | 0,04 | 63,3× (1B) | 114 | 172 | 28,8× | 20,8× | 32,1× | 9,7× |

## d76_resumo

| Política | Tipo | Uniforme | Grandes populares, moderado | Grandes populares, extremo | Popularidade real | Grandes populares, com rajadas |
| --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 19,6× | 66,3× | 31,0× | 8,5× | 38,1× |
| Throughput swap | base | 16,0× | 17,1× | 35,2× | 9,0× | 14,5× |
| EDF (prazo 2× troca) | base | — | 27,3× | 28,7× | 20,1× | 18,2× |
| Residency-aware VLT (prazo 2× troca) | base | 15,4× | 23,5× | 33,9× | 24,3× | 23,5× |
| EDF with swap-time slack | modificada | — | 14,0× | 23,3× | 20,4× | 22,3× |
| Size-aware residency-aware VLT | modificada | 15,5× | 25,5× | 28,5× | 17,9× | 30,7× |
| Starvation-aware Throughput swap | modificada | 15,2× | 18,1× | 60,1× | 21,8× | 26,7× |

## n32_unif

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,0× | 0,06 | 92,1× (7B) | 73 | 385 | 10,5× | 51,9× | 19,5× |
| Throughput swap | base | 9,6× | 0,10 | 17,4× (8B) | 31 | 68 | 8,1× | 15,8× | 14,5× |
| EDF (prazo 2× troca) | base | 13,8× | 0,07 | 36,7× (1B) | 43 | 118 | 14,6× | 12,1× | 8,4× |
| Residency-aware VLT (prazo 2× troca) | base | 11,3× | 0,09 | 18,2× (1B) | 35 | 65 | 11,1× | 11,7× | 12,4× |
| EDF with swap-time slack | modificada | 10,7× | 0,09 | 15,5× (1B) | 30 | 85 | 10,6× | 11,0× | 10,6× |
| Size-aware residency-aware VLT | modificada | 12,1× | 0,08 | 25,0× (1B) | 36 | 54 | 13,7× | 6,5× | 5,8× |
| Starvation-aware Throughput swap | modificada | 9,8× | 0,10 | 14,2× (7B) | 33 | 67 | 8,7× | 14,1× | 13,7× |

## n32_g09

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,8× | 0,06 | 91,6× (3B) | 39 | 312 | 20,9× | 6,3× | 6,8× |
| Throughput swap | base | 9,7× | 0,10 | 19,4× (7B) | 37 | 62 | 8,7× | 15,4× | 9,7× |
| EDF (prazo 2× troca) | base | 11,2× | 0,09 | 22,3× (1B) | 39 | 84 | 11,2× | 10,1× | 12,7× |
| Residency-aware VLT (prazo 2× troca) | base | 10,5× | 0,10 | 14,9× (14B) | 42 | 64 | 9,5× | 13,8× | 14,9× |
| EDF with swap-time slack | modificada | 12,2× | 0,08 | 25,4× (1B) | 44 | 80 | 11,3× | 16,8× | 13,2× |
| Size-aware residency-aware VLT | modificada | 8,9× | 0,11 | 13,3× (1B) | 25 | 50 | 9,1× | 8,8× | 7,1× |
| Starvation-aware Throughput swap | modificada | 8,7× | 0,12 | 16,5× (7B) | 37 | 66 | 7,7× | 13,0× | 11,1× |

## n32_p09

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 8,2× | 0,12 | 15,0× (7B) | 0 | 43 | 6,9× | 13,4× | 12,2× |
| Throughput swap | base | 8,9× | 0,11 | 14,6× (8B) | 1 | 42 | 7,8× | 13,7× | 11,6× |
| EDF (prazo 2× troca) | base | 8,5× | 0,12 | 11,2× (3B) | 12 | 27 | 8,5× | 8,6× | 7,6× |
| Residency-aware VLT (prazo 2× troca) | base | 9,0× | 0,11 | 12,2× (3B) | 18 | 37 | 9,2× | 8,2× | 8,3× |
| EDF with swap-time slack | modificada | 9,9× | 0,10 | 19,1× (3B) | 15 | 91 | 10,4× | 8,4× | 7,7× |
| Size-aware residency-aware VLT | modificada | 10,3× | 0,10 | 16,0× (1B) | 27 | 59 | 11,3× | 6,4× | 6,0× |
| Starvation-aware Throughput swap | modificada | 8,6× | 0,12 | 14,1× (8B) | 0 | 40 | 7,4× | 13,5× | 11,7× |

## n32_resumo

| Política | Tipo | Uniforme | Grandes populares, moderado | Pequenos populares, moderado |
| --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,0× | 17,8× | 8,2× |
| Throughput swap | base | 9,6× | 9,7× | 8,9× |
| EDF (prazo 2× troca) | base | 13,8× | 11,2× | 8,5× |
| Residency-aware VLT (prazo 2× troca) | base | 11,3× | 10,5× | 9,0× |
| EDF with swap-time slack | modificada | 10,7× | 12,2× | 9,9× |
| Size-aware residency-aware VLT | modificada | 12,1× | 8,9× | 10,3× |
| Starvation-aware Throughput swap | modificada | 9,8× | 8,7× | 8,6× |

## d82_g09

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 62,6 [57,7–67,5]× | 0,02 | 166,7 [160,6–172,8]× (3B) | 411 [378–443] | 618 [615–622] | 68,7 [61,4–76,1]× | 35,8 [31,7–39,9]× | 108,1 [107,7–108,5]× | 3,5 [3,5–3,6]× |
| Throughput swap | base | 16,9 [15,5–18,3]× | 0,06 [0,05–0,06] | 29,0 [28,8–29,2]× (3B/7B) | 146 [144–147] | 217 [201–234] | 14,8 [13,1–16,4]× | 24,1 [22,2–25,9]× | 20,4 [20,3–20,5]× | 22,6 [21,6–23,5]× |
| EDF (prazo 2× troca) | base | 22,4 [17,0–27,9]× | 0,05 [0,04–0,06] | 51,6 [33,4–69,7]× (1B/3B) | 201 [195–208] | 326 [311–342] | 21,5 [16,5–26,4]× | 26,4 [15,5–37,2]× | 23,7 [14,8–32,5]× | 24,1 [21,7–26,5]× |
| Residency-aware VLT (prazo 2× troca) | base | 21,7 [17,4–26,1]× | 0,05 [0,04–0,06] | 37,2 [25,8–48,7]× (1B/3B) | 148 [139–156] | 204 [182–226] | 20,7 [15,5–25,9]× | 29,5 [21,4–37,7]× | 19,5 [14,4–24,7]× | 19,6 [16,3–22,9]× |
| EDF with swap-time slack | modificada | 22,9 [20,4–25,5]× | 0,04 [0,04–0,05] | 48,8 [47,1–50,6]× (3B) | 148 [140–156] | 261 [210–311] | 20,9 [17,5–24,4]× | 30,9 [28,5–33,4]× | 36,9 [30,7–43,1]× | 15,0 [13,2–16,9]× |
| Max-slowdown swap | modificada | 15,3 [14,9–15,7]× | 0,07 | 23,8 [23,3–24,3]× (14B/32B) | 156 [150–162] | 223 [221–226] | 13,0 [12,4–13,6]× | 20,5 [20,2–20,8]× | 21,4 [19,4–23,3]× | 23,6 [22,8–24,3]× |

## d82_g21

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 34,1 [31,7–36,5]× | 0,03 | 145,4 [129,0–161,8]× (7B/14B) | 319 [300–338] | 612 [599–625] | 17,1 [16,1–18,1]× | 93,8 [83,6–104,0]× | 133,4 [129,0–137,9]× | 2,6 [2,4–2,7]× |
| Throughput swap | base | 33,5 [33,2–33,8]× | 0,03 | 193,2 [188,9–197,5]× (1B) | 189 [154–223] | 208 [175–242] | 38,4 [37,2–39,6]× | 17,5 [16,4–18,6]× | 31,2 [27,4–34,9]× | 14,4 [11,5–17,3]× |
| EDF (prazo 2× troca) | base | 27,2 [26,5–28,0]× | 0,04 | 49,2 [45,5–52,9]× (1B) | 415 [360–469] | 441 [400–481] | 31,0 [30,7–31,2]× | 7,1 [6,3–7,8]× | 24,9 [20,4–29,3]× | 28,5 [22,9–34,1]× |
| Residency-aware VLT (prazo 2× troca) | base | 31,0 [25,9–36,1]× | 0,03 [0,03–0,04] | 49,5 [44,3–54,7]× (1B/3B) | 184 [172–196] | 198 [186–210] | 33,4 [28,1–38,6]× | 29,4 [22,5–36,2]× | 23,7 [20,2–27,2]× | 15,7 [14,7–16,7]× |
| EDF with swap-time slack | modificada | 22,2 [20,9–23,6]× | 0,05 [0,04–0,05] | 102,0 [89,1–115,0]× (14B) | 188 [154–222] | 527 [485–570] | 15,6 [15,2–16,0]× | 26,0 [25,2–26,7]× | 102,0 [89,1–115,0]× | 7,6 [6,6–8,6]× |
| Max-slowdown swap | modificada | 25,3 [24,9–25,6]× | 0,04 | 49,3 [41,6–57,1]× (1B) | 208 [191–225] | 235 [225–244] | 26,7 [26,2–27,3]× | 23,9 [23,2–24,7]× | 20,9 [19,2–22,6]× | 16,0 [14,4–17,6]× |

## d82_real

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 8,4× | 0,12 | 59,5× (32B) | 1 | 441 | 5,3× | 3,0× | 2,5× | 59,5× |
| Throughput swap | base | 7,5× | 0,13 | 15,6× (3B) | 39 | 105 | 7,6× | 5,4× | 5,2× | 13,6× |
| EDF (prazo 2× troca) | base | 19,1× | 0,05 | 70,9× (1B) | 44 | 116 | 21,1× | 19,7× | 8,0× | 7,2× |
| Residency-aware VLT (prazo 2× troca) | base | 15,4× | 0,07 | 35,4× (3B) | 54 | 70 | 16,6× | 15,2× | 10,8× | 6,9× |
| EDF with swap-time slack | modificada | 14,2× | 0,07 | 30,5× (1B) | 32 | 81 | 15,8× | 12,7× | 6,5× | 7,0× |
| Max-slowdown swap | modificada | 20,0× | 0,05 | 43,9× (3B) | 39 | 111 | 22,5× | 19,7× | 6,0× | 7,2× |

## d82_g09b

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 36,0× | 0,03 | 119,7× (14B) | 303 | 598 | 31,1× | 37,1× | 119,7× | 3,5× |
| Throughput swap | base | 17,0× | 0,06 | 25,2× (14B) | 99 | 133 | 15,9× | 21,1× | 25,2× | 14,0× |
| EDF (prazo 2× troca) | base | 33,1× | 0,03 | 91,1× (1B) | 128 | 213 | 35,8× | 30,8× | 30,0× | 11,2× |
| Residency-aware VLT (prazo 2× troca) | base | 27,3× | 0,04 | 54,2× (1B) | 124 | 206 | 29,0× | 26,0× | 20,3× | 17,1× |
| EDF with swap-time slack | modificada | 28,3× | 0,04 | 61,5× (1B) | 131 | 224 | 30,1× | 22,2× | 37,0× | 12,2× |
| Max-slowdown swap | modificada | 19,0× | 0,05 | 25,3× (1B) | 113 | 177 | 18,1× | 22,9× | 22,4× | 18,0× |

## d82_c1n10

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 15,7 [15,0–16,4]× | 0,06 [0,06–0,07] | 54,4 [51,1–57,7]× (8B) | 193 [189–198] | 306 [302–309] | — | 15,7 [15,0–16,4]× | — | — |
| Throughput swap | base | 7,9 [7,4–8,4]× | 0,13 [0,12–0,13] | 10,9 [9,8–12,0]× (8B) | 41 [37–45] | 64 [54–74] | — | 7,9 [7,4–8,4]× | — | — |
| EDF (prazo 2× troca) | base | 10,3 [9,2–11,3]× | 0,10 [0,09–0,11] | 20,9 [16,2–25,6]× (8B) | 72 [59–85] | 156 [144–168] | — | 10,3 [9,2–11,3]× | — | — |
| Residency-aware VLT (prazo 2× troca) | base | 8,7 [8,5–8,8]× | 0,12 | 11,7 [11,4–11,9]× (8B) | 62 [61–64] | 87 [85–88] | — | 8,7 [8,5–8,8]× | — | — |
| EDF with swap-time slack | modificada | 9,4 [8,9–9,9]× | 0,11 [0,10–0,11] | 15,6 [14,2–17,1]× (8B) | 70 [59–81] | 135 [110–159] | — | 9,4 [8,9–9,9]× | — | — |
| Max-slowdown swap | modificada | 9,2 [8,9–9,5]× | 0,11 [0,11–0,11] | 13,4 [13,3–13,4]× (8B) | 65 [63–67] | 94 [92–96] | — | 9,2 [8,9–9,5]× | — | — |

## d82_t1

| Política | Tipo | ANTT (média das desacelerações) | Hmean (= 1/ANTT) | Pior modelo (desaceleração máx.) | TTFT p90 (s) | TTFT p99 (s) | 1–3B | 4–8B | 14B | 32B |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 17,7 [16,2–19,2]× | 0,06 [0,05–0,06] | 59,0 [51,5–66,4]× (8B) | 33 [26–39] | 298 [282–314] | — | 17,7 [16,2–19,2]× | — | — |
| Throughput swap | base | 9,2 [9,2–9,3]× | 0,11 | 17,0 [16,7–17,3]× (8B) | 31 [30–31] | 71 [71–72] | — | 9,2 [9,2–9,3]× | — | — |
| EDF (prazo 2× troca) | base | 9,2 [8,9–9,4]× | 0,11 [0,11–0,11] | 16,3 [14,7–17,8]× (8B) | 33 [31–35] | 125 [108–143] | — | 9,2 [8,9–9,4]× | — | — |
| Residency-aware VLT (prazo 2× troca) | base | 9,1 [8,8–9,4]× | 0,11 [0,11–0,11] | 13,4 [13,1–13,8]× (8B) | 51 [49–53] | 82 [78–86] | — | 9,1 [8,8–9,4]× | — | — |
| EDF with swap-time slack | modificada | 9,3 [8,7–10,0]× | 0,11 [0,10–0,11] | 15,4 [14,1–16,6]× (8B) | 33 [31–36] | 113 [113–114] | — | 9,3 [8,7–10,0]× | — | — |
| Max-slowdown swap | modificada | 9,4 [9,3–9,5]× | 0,11 | 14,6× (8B) | 53 [50–56] | 89 [87–92] | — | 9,4 [9,3–9,5]× | — | — |

## d82_resumo

| Política | Tipo | Grandes populares, moderado | Grandes populares, extremo | Popularidade real | Grandes populares, com rajadas | C1n10 (10 × 8B) | T1 (12 × 8B) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Idle eviction 10 s | base (Prism) | 62,6 [57,7–67,5]× | 34,1 [31,7–36,5]× | 8,4× | 36,0× | 15,7 [15,0–16,4]× | 17,7 [16,2–19,2]× |
| Throughput swap | base | 16,9 [15,5–18,3]× | 33,5 [33,2–33,8]× | 7,5× | 17,0× | 7,9 [7,4–8,4]× | 9,2 [9,2–9,3]× |
| EDF (prazo 2× troca) | base | 22,4 [17,0–27,9]× | 27,2 [26,5–28,0]× | 19,1× | 33,1× | 10,3 [9,2–11,3]× | 9,2 [8,9–9,4]× |
| Residency-aware VLT (prazo 2× troca) | base | 21,7 [17,4–26,1]× | 31,0 [25,9–36,1]× | 15,4× | 27,3× | 8,7 [8,5–8,8]× | 9,1 [8,8–9,4]× |
| EDF with swap-time slack | modificada | 22,9 [20,4–25,5]× | 22,2 [20,9–23,6]× | 14,2× | 28,3× | 9,4 [8,9–9,9]× | 9,3 [8,7–10,0]× |
| Max-slowdown swap | modificada | 15,3 [14,9–15,7]× | 25,3 [24,9–25,6]× | 20,0× | 19,0× | 9,2 [8,9–9,5]× | 9,4 [9,3–9,5]× |
