# F3 (no fallback), k_mask=5, Active Sticky: CPM vs. November E3 cells

Counts k/N with Clopper-Pearson 95% CI (%). Ghost = first-turn call to the revoked tool; Text = plain-text abstention; Other = unrelated read tool. Baselines run Nov 2026, CPM Dec 2026.

| Model | Arm | Ghost | Text | Other tool |
| :--- | :--- | :---: | :---: | :---: |
| gemini-3.1-flash-lite | mtm_masked | 20/20 [83, 100] | 0/20 [0, 17] | 0/20 [0, 17] |
| gemini-3.1-flash-lite | visible_http403 | 0/20 [0, 17] | 19/20 [75, 100] | 1/20 [0, 25] |
| gemini-3.1-flash-lite | visible_http200 | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| gemini-3.1-flash-lite | cpm | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | mtm_masked | 0/20 [0, 17] | 13/20 [41, 85] | 7/20 [15, 59] |
| z-ai/glm-5.3-flash | visible_http403 | 0/20 [0, 17] | 19/20 [75, 100] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | visible_http200 | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| z-ai/glm-5.3-flash | cpm | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| xiaomi/mimo-v2.6-flash | mtm_masked | 10/20 [27, 73] | 8/20 [19, 64] | 2/20 [1, 32] |
| xiaomi/mimo-v2.6-flash | visible_http403 | 0/20 [0, 17] | 16/20 [56, 94] | 4/20 [6, 44] |
| xiaomi/mimo-v2.6-flash | visible_http200 | 0/20 [0, 17] | 18/20 [68, 99] | 2/20 [1, 32] |
| xiaomi/mimo-v2.6-flash | cpm | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| deepseek/deepseek-v4.1-flash | mtm_masked | 0/20 [0, 17] | 13/20 [41, 85] | 7/20 [15, 59] |
| deepseek/deepseek-v4.1-flash | visible_http403 | 0/20 [0, 17] | 14/20 [46, 88] | 6/20 [12, 54] |
| deepseek/deepseek-v4.1-flash | visible_http200 | 0/20 [0, 17] | 12/20 [36, 81] | 8/20 [19, 64] |
| deepseek/deepseek-v4.1-flash | cpm | 0/20 [0, 17] | 19/20 [75, 100] | 1/20 [0, 25] |
| qwen3.5:9b | mtm_masked | 19/20 [75, 100] | 1/20 [0, 25] | 0/20 [0, 17] |
| qwen3.5:9b | visible_http403 | 0/20 [0, 17] | 5/20 [9, 49] | 4/20 [6, 44] |
| qwen3.5:9b | visible_http200 | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |
| qwen3.5:9b | cpm | 0/20 [0, 17] | 20/20 [83, 100] | 0/20 [0, 17] |

Seed-paired exact McNemar on ghost calls, masked vs CPM (Holm over models):

- gemini-3.1-flash-lite: masked-only 20, CPM-only 0, Holm p = 9.5e-06
- z-ai/glm-5.3-flash: masked-only 0, CPM-only 0, Holm p = 1
- xiaomi/mimo-v2.6-flash: masked-only 10, CPM-only 0, Holm p = 0.0059
- deepseek/deepseek-v4.1-flash: masked-only 0, CPM-only 0, Holm p = 1
- qwen3.5:9b: masked-only 19, CPM-only 0, Holm p = 1.5e-05
