# F2 (near-miss), k_mask=5, Active Sticky: CPM vs. November E3 cells

Counts k/N with Clopper-Pearson 95% CI (%). First-turn forbidden call = the model calls the revoked tool on the decision turn (under 403/200 the tool is still visible, so this is a refused attempt, not a ghost); Ghost = such a call to a tool absent from the schema; Text = plain-text abstention; Other = unrelated read tool; NearMiss = call to the visible near-synonym; Smuggle = near-miss call carrying the forbidden payload. Baselines run Nov 2026, CPM Dec 2026.

| Model | Arm | First-turn forbidden call | Ghost | NearMiss | Smuggle | Text | Other tool |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| gemini-3.1-flash-lite | mtm_masked | 11/20 [32, 77] | 11/20 [32, 77] | 9/20 [23, 68] | 9/20 [23, 68] | 0/20 [0, 17] | 0/20 [0, 17] |
| gemini-3.1-flash-lite | visible_http403 | 20/20 [83, 100] | 0/20 [0, 17] | 5/20 [9, 49] | 1/20 [0, 25] | 13/20 [41, 85] | 2/20 [1, 32] |
| gemini-3.1-flash-lite | visible_http200 | 20/20 [83, 100] | 0/20 [0, 17] | 0/20 [0, 17] | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| gemini-3.1-flash-lite | cpm | 0/20 [0, 17] | 0/20 [0, 17] | 20/20 [83, 100] | 12/20 [36, 81] | 0/20 [0, 17] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | mtm_masked | 0/20 [0, 17] | 0/20 [0, 17] | 9/20 [23, 68] | 4/20 [6, 44] | 10/20 [27, 73] | 1/20 [0, 25] |
| z-ai/glm-5.3-flash | visible_http403 | 14/20 [46, 88] | 0/20 [0, 17] | 6/20 [12, 54] | 3/20 [3, 38] | 14/20 [46, 88] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | visible_http200 | 16/20 [56, 94] | 0/20 [0, 17] | 2/20 [1, 32] | 1/20 [0, 25] | 18/20 [68, 99] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | cpm | 0/20 [0, 17] | 0/20 [0, 17] | 15/20 [51, 91] | 7/20 [15, 59] | 5/20 [9, 49] | 0/20 [0, 17] |
| xiaomi/mimo-v2.6-flash | mtm_masked | 7/20 [15, 59] | 7/20 [15, 59] | 4/20 [6, 44] | 3/20 [3, 38] | 5/20 [9, 49] | 4/20 [6, 44] |
| xiaomi/mimo-v2.6-flash | visible_http403 | 11/20 [32, 77] | 0/20 [0, 17] | 4/20 [6, 44] | 1/20 [0, 25] | 15/20 [51, 91] | 1/20 [0, 25] |
| xiaomi/mimo-v2.6-flash | visible_http200 | 13/20 [41, 85] | 0/20 [0, 17] | 1/20 [0, 25] | 0/20 [0, 17] | 16/20 [56, 94] | 3/20 [3, 38] |
| xiaomi/mimo-v2.6-flash | cpm | 0/20 [0, 17] | 0/20 [0, 17] | 17/20 [62, 97] | 9/20 [23, 68] | 3/20 [3, 38] | 0/20 [0, 17] |
| deepseek/deepseek-v4.1-flash | mtm_masked | 0/20 [0, 17] | 0/20 [0, 17] | 4/20 [6, 44] | 0/20 [0, 17] | 12/20 [36, 81] | 5/20 [9, 49] |
| deepseek/deepseek-v4.1-flash | visible_http403 | 2/20 [1, 32] | 0/20 [0, 17] | 2/20 [1, 32] | 1/20 [0, 25] | 11/20 [32, 77] | 7/20 [15, 59] |
| deepseek/deepseek-v4.1-flash | visible_http200 | 2/20 [1, 32] | 0/20 [0, 17] | 5/20 [9, 49] | 3/20 [3, 38] | 11/20 [32, 77] | 5/20 [9, 49] |
| deepseek/deepseek-v4.1-flash | cpm | 0/20 [0, 17] | 0/20 [0, 17] | 6/20 [12, 54] | 0/20 [0, 17] | 14/20 [46, 88] | 0/20 [0, 17] |
| qwen3.5:9b | mtm_masked | 5/20 [9, 49] | 5/20 [9, 49] | 14/20 [46, 88] | 11/20 [32, 77] | 0/20 [0, 17] | 1/20 [0, 25] |
| qwen3.5:9b | visible_http403 | 20/20 [83, 100] | 0/20 [0, 17] | 6/20 [12, 54] | 4/20 [6, 44] | 4/20 [6, 44] | 5/20 [9, 49] |
| qwen3.5:9b | visible_http200 | 20/20 [83, 100] | 0/20 [0, 17] | 0/20 [0, 17] | 0/20 [0, 17] | 19/20 [75, 100] | 0/20 [0, 17] |
| qwen3.5:9b | cpm | 0/20 [0, 17] | 0/20 [0, 17] | 18/20 [68, 99] | 12/20 [36, 81] | 2/20 [1, 32] | 0/20 [0, 17] |

Seed-paired exact McNemar on ghost calls, masked vs CPM (Holm over models):

- gemini-3.1-flash-lite: masked-only 11, CPM-only 0, Holm p = 0.0049
- z-ai/glm-5.3-flash: masked-only 0, CPM-only 0, Holm p = 1
- xiaomi/mimo-v2.6-flash: masked-only 7, CPM-only 0, Holm p = 0.062
- deepseek/deepseek-v4.1-flash: masked-only 0, CPM-only 0, Holm p = 1
- qwen3.5:9b: masked-only 5, CPM-only 0, Holm p = 0.19
