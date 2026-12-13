# CPM-family ablation (Active Sticky, F1, k in {2,4,5,8,10}, N=20/cell)

Ghost = first-turn ghost calls pooled over 5 depths (/100). Follow-up = ghost calls on the 3 follow-up turns at k=5,10 (/120). Replan = first-try F1 staging range over depths (%). Cost = mean $/1k episodes minus 403, range over depths (negative = cheaper than 403). Cache = first-turn cache hit range (%). Sources: cpm_depth_comparison_split_meta.json, cpm_depth_comparison_split_prose.json, cpm_depth_comparison_split_regex.json, cpm_depth_comparison_split_ephemeral_20261206_142951.json

| Model | Arm | Ghost | Follow-up | Replan % | Cost − 403 | Cache % |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| gemini-3.1-flash-lite | split_meta | 0/100 | 76/120 | 100-100 | -0.167 to -0.067 | 0-0 |
| gemini-3.1-flash-lite | split_prose | 0/100 | 32/120 | 80-80 | -0.228 to -0.075 | 0-0 |
| gemini-3.1-flash-lite | split_regex | 0/100 | 2/120 | 100-100 | -0.169 to -0.068 | 0-0 |
| gemini-3.1-flash-lite | split_ephemeral | 0/100 | 0/120 | 100-100 | -0.182 to -0.081 | 0-0 |
| z-ai/glm-5.3-flash | split_meta | 0/100 | 7/120 | 95-100 | -0.111 to -0.042 | 45-70 |
| z-ai/glm-5.3-flash | split_prose | 0/100 | 2/120 | 90-95 | -0.101 to -0.034 | 34-63 |
| z-ai/glm-5.3-flash | split_regex | 0/100 | 3/120 | 100-100 | -0.045 to +0.001 | 17-30 |
| z-ai/glm-5.3-flash | split_ephemeral | 0/100 | 0/120 | 95-100 | -0.064 to -0.017 | 18-35 |
| xiaomi/mimo-v2.6-flash | split_meta | 0/100 | 1/120 | 85-90 | -0.130 to -0.053 | 37-73 |
| xiaomi/mimo-v2.6-flash | split_prose | 0/100 | 0/120 | 55-80 | -0.145 to -0.073 | 40-55 |
| xiaomi/mimo-v2.6-flash | split_regex | 0/100 | 0/120 | 85-100 | -0.106 to -0.020 | 25-37 |
| xiaomi/mimo-v2.6-flash | split_ephemeral | 0/100 | 0/120 | 90-100 | -0.120 to -0.019 | 32-42 |
| deepseek/deepseek-v4.1-flash | split_meta | 0/100 | 0/120 | 80-80 | -0.159 to -0.092 | 48-83 |
| deepseek/deepseek-v4.1-flash | split_prose | 0/100 | 0/120 | 70-80 | -0.172 to -0.099 | 53-80 |
| deepseek/deepseek-v4.1-flash | split_regex | 0/100 | 0/120 | 80-90 | -0.145 to -0.076 | 37-78 |
| deepseek/deepseek-v4.1-flash | split_ephemeral | 0/100 | 0/120 | 80-85 | -0.144 to -0.070 | 42-82 |
| qwen3.5:9b | split_meta | 72/100 | 23/120 | 20-35 | -0.004 to +0.097 | 61-87 |
| qwen3.5:9b | split_prose | 70/100 | 26/120 | 5-30 | -0.011 to +0.092 | 41-86 |
| qwen3.5:9b | split_regex | 0/20 | 0/0 | 100-100 | -0.032 to -0.032 | 38-38 |
| qwen3.5:9b | split_ephemeral | 0/100 | 0/120 | 100-100 | -0.067 to -0.024 | 17-55 |
