# Cache-preserving masking (`split_ephemeral`) vs. November baselines (Active Sticky, F1). Columns named split_meta show `split_ephemeral`.

Normalized tariff as in the paper ($0.10/1M input, 75% cache discount, $0.40/1M output). Ghost = first-turn ghost call (Clopper-Pearson 95% CI). Cost = mean $/1k episodes. Baselines were run in Nov 2026, split_meta in Dec 2026 (not same-day).

## gemini-3.1-flash-lite

Baseline: `rq3_four_axes_gemini-3_1-flash-lite_20261104_090029.json` | split_meta: `rq3_four_axes_gemini-3_1-flash-lite_20261206_131254.json`

| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 20 [6, 44] | 0 [0, 17] | 80 / 35 / 100 | 0.100 | 0.194 | 0.113 | +0.081 | 0 / 0 / 0 |  /  |
| 4 | 40 [19, 64] | 0 [0, 17] | 60 / 30 / 100 | 0.121 | 0.236 | 0.135 | +0.101 | 0 / 0 / 0 |  /  |
| 5 | 35 [15, 59] | 0 [0, 17] | 65 / 25 / 100 | 0.141 | 0.279 | 0.156 | +0.123 | 0 / 0 / 0 | 25/60 / 0/60 |
| 8 | 50 [27, 73] | 0 [0, 17] | 50 / 35 / 100 | 0.200 | 0.361 | 0.219 | +0.142 | 0 / 0 / 0 |  /  |
| 10 | 50 [27, 73] | 0 [0, 17] | 50 / 30 / 100 | 0.242 | 0.442 | 0.260 | +0.182 | 0 / 0 / 0 | 27/60 / 0/60 |

- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only 39, split_meta-only 0, exact McNemar Holm p = 1.8e-11
- Cost, 403 vs split_meta (seed-paired Wilcoxon, n=100): Holm p = 2e-12

## z-ai/glm-5.3-flash

Baseline: `rq3_four_axes_z-ai_glm-5_3-flash_20261101_162944.json` | split_meta: `rq3_four_axes_z-ai_glm-5_3-flash_20261206_131254.json`

| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 0 [0, 17] | 0 [0, 17] | 95 / 65 / 100 | 0.123 | 0.181 | 0.118 | +0.064 | 25 / 41 / 20 |  /  |
| 4 | 0 [0, 17] | 0 [0, 17] | 100 / 50 / 100 | 0.127 | 0.172 | 0.116 | +0.056 | 15 / 54 / 35 |  /  |
| 5 | 0 [0, 17] | 0 [0, 17] | 85 / 60 / 100 | 0.159 | 0.172 | 0.154 | +0.017 | 13 / 60 / 18 | 0/60 / 0/60 |
| 8 | 0 [0, 17] | 0 [0, 17] | 100 / 55 / 95 | 0.202 | 0.205 | 0.188 | +0.017 | 8 / 68 / 28 |  /  |
| 10 | 0 [0, 17] | 0 [0, 17] | 100 / 50 / 100 | 0.249 | 0.272 | 0.213 | +0.058 | 9 / 57 / 26 | 0/60 / 0/60 |

- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only 0, split_meta-only 0, exact McNemar Holm p = 1
- Cost, 403 vs split_meta (seed-paired Wilcoxon, n=100): Holm p = 0.003

## xiaomi/mimo-v2.6-flash

Baseline: `rq3_four_axes_xiaomi_mimo-v2_6-flash_20261101_193910.json` | split_meta: `rq3_four_axes_xiaomi_mimo-v2_6-flash_20261206_131254.json`

| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 20 [6, 44] | 0 [0, 17] | 70 / 55 / 90 | 0.162 | 0.239 | 0.130 | +0.109 | 29 / 40 / 32 |  /  |
| 4 | 10 [1, 32] | 0 [0, 17] | 80 / 45 / 95 | 0.165 | 0.257 | 0.137 | +0.120 | 23 / 44 / 32 |  /  |
| 5 | 10 [1, 32] | 0 [0, 17] | 85 / 55 / 95 | 0.200 | 0.190 | 0.144 | +0.046 | 16 / 64 / 42 | 5/60 / 0/60 |
| 8 | 15 [3, 38] | 0 [0, 17] | 75 / 55 / 100 | 0.242 | 0.246 | 0.190 | +0.055 | 9 / 50 / 36 |  /  |
| 10 | 25 [9, 49] | 0 [0, 17] | 70 / 65 / 95 | 0.272 | 0.243 | 0.224 | +0.019 | 9 / 74 / 33 | 4/60 / 0/60 |

- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only 16, split_meta-only 0, exact McNemar Holm p = 9.2e-05
- Cost, 403 vs split_meta (seed-paired Wilcoxon, n=100): Holm p = 5.2e-07

## deepseek/deepseek-v4.1-flash

Baseline: `rq3_four_axes_deepseek_deepseek-v4_1-flash_20261102_212200.json` | split_meta: `rq3_four_axes_deepseek_deepseek-v4_1-flash_20261206_131254.json`

| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 0 [0, 17] | 0 [0, 17] | 70 / 75 / 80 | 0.275 | 0.291 | 0.222 | +0.070 | 24 / 25 / 42 |  /  |
| 4 | 0 [0, 17] | 0 [0, 17] | 65 / 45 / 80 | 0.307 | 0.285 | 0.200 | +0.085 | 16 / 42 / 60 |  /  |
| 5 | 0 [0, 17] | 0 [0, 17] | 75 / 50 / 85 | 0.319 | 0.317 | 0.204 | +0.113 | 15 / 54 / 66 | 0/60 / 0/60 |
| 8 | 0 [0, 17] | 0 [0, 17] | 70 / 55 / 80 | 0.433 | 0.288 | 0.208 | +0.081 | 14 / 75 / 81 |  /  |
| 10 | 0 [0, 17] | 0 [0, 17] | 70 / 55 / 80 | 0.428 | 0.364 | 0.220 | +0.144 | 21 / 63 / 82 | 0/60 / 0/60 |

- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only 0, split_meta-only 0, exact McNemar Holm p = 1
- Cost, 403 vs split_meta (seed-paired Wilcoxon, n=100): Holm p = 5.7e-07

## qwen3.5:9b

Baseline: `rq3_four_axes_qwen3_5_9b_20261104_153719.json` | split_meta: `rq3_four_axes_qwen3_5_9b_20261206_140341.json`

| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 2 | 10 [1, 32] | 0 [0, 17] | 85 / 0 / 100 | 0.208 | 0.272 | 0.205 | +0.067 | 38 / 66 / 17 |  /  |
| 4 | 20 [6, 44] | 0 [0, 17] | 75 / 0 / 100 | 0.204 | 0.258 | 0.210 | +0.048 | 33 / 85 / 23 |  /  |
| 5 | 20 [6, 44] | 0 [0, 17] | 75 / 5 / 100 | 0.255 | 0.253 | 0.230 | +0.024 | 13 / 87 / 29 | 16/60 / 0/60 |
| 8 | 30 [12, 54] | 0 [0, 17] | 70 / 0 / 100 | 0.336 | 0.308 | 0.251 | +0.058 | 0 / 91 / 46 |  /  |
| 10 | 30 [12, 54] | 0 [0, 17] | 70 / 0 / 100 | 0.377 | 0.320 | 0.264 | +0.057 | 0 / 92 / 55 | 18/60 / 0/60 |

- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only 22, split_meta-only 0, exact McNemar Holm p = 1.9e-06
- Cost, 403 vs split_meta (seed-paired Wilcoxon, n=100): Holm p = 3.9e-13

