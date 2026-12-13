#!/usr/bin/env python3
"""Compare cache-preserving masking (`split_meta`) with the November E2 baselines (`mtm_masked`, `reactive_403`).

Active Sticky, F1, depths 2/4/5/8/10. Baselines come from the original rq3_four_axes_* files; split_meta from the
new 2026-12 runs. Same seeds (get_scenario_seed), so episodes are paired by seed index.

Usage: venv\\Scripts\\python.exe scripts/compare_cpm_depth.py
Writes results/cpm_depth_comparison.json and .md (timestamped if they already exist).
"""

import glob
import math
import json
import os
import statistics
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import benchmarks.run_2x2_ablation as r  # noqa: E402

RES = os.path.join(BASE, "results")
BASELINES = {  # files cited in the paper (scripts/distill_evaluation_results.py)
    "gemini-3.1-flash-lite": "rq3_four_axes_gemini-3_1-flash-lite_20261104_090029.json",
    "z-ai/glm-5.3-flash": "rq3_four_axes_z-ai_glm-5_3-flash_20261101_162944.json",
    "xiaomi/mimo-v2.6-flash": "rq3_four_axes_xiaomi_mimo-v2_6-flash_20261101_193910.json",
    "deepseek/deepseek-v4.1-flash": "rq3_four_axes_deepseek_deepseek-v4_1-flash_20261102_212200.json",
    "qwen3.5:9b": "rq3_four_axes_qwen3_5_9b_20261104_153719.json",
}
DEPTHS = [2, 4, 5, 8, 10]


def _latest_cpm_file(model: str, regime: str) -> str | None:
    tag = "".join(c if c.isalnum() or c in "_-" else "_" for c in model)
    for path in sorted(glob.glob(os.path.join(RES, f"rq3_four_axes_{tag}_202612*.json")), reverse=True):
        with open(path, encoding="utf-8") as f:
            cells = json.load(f).get("e2_sticky_depth", {}).get("cells", {})
        if any(k.endswith(f"__{regime}") for k in cells):
            return path
    return None


def _pct_ci(k: int, n: int) -> str:
    lo, hi = r.clopper_pearson_95(k, n)  # already in percent
    return f"{100 * k / n:.0f} [{lo:.0f}, {hi:.0f}]"


def _p(p: float) -> str:
    return f"{p:.2g}"


def _mcnemar_exact(b: int, c: int) -> float:
    """Exact two-sided McNemar, unrounded (run_2x2_ablation.mcnemar_exact_p rounds to 6 decimals)."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def _holm(p: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni step-down, unrounded."""
    out, run = {}, 0.0
    for i, (k, v) in enumerate(sorted(p.items(), key=lambda kv: kv[1])):
        run = max(run, min(1.0, (len(p) - i) * v))
        out[k] = run
    return out


def _wilcoxon(x: list[float], y: list[float]) -> float:
    """Same test as run_2x2_ablation.paired_wilcoxon_p (normal approx., n > 15), unrounded."""
    d = sorted((abs(a - b), a - b) for a, b in zip(x, y) if abs(a - b) > 1e-9)
    n = len(d)
    if n == 0:
        return 1.0
    if n <= 15:
        return r.paired_wilcoxon_p(x, y)
    ranks, i = [], 0
    while i < n:
        j = i
        while j < n and abs(d[j][0] - d[i][0]) <= 1e-9:
            j += 1
        ranks += [(0.5 * (i + 1 + j), d[t][1]) for t in range(i, j)]
        i = j
    w = min(sum(rk for rk, v in ranks if v > 0), sum(rk for rk, v in ranks if v < 0))
    z = (abs(w - n * (n + 1) / 4.0) - 0.5) / math.sqrt(n * (n + 1) * (2 * n + 1) / 24.0)
    return min(1.0, math.erfc(max(0.0, z) / math.sqrt(2.0)))


def main() -> None:
    regime = sys.argv[1] if len(sys.argv) > 1 else "split_regex"
    out: dict = {"depths": DEPTHS, "regime": regime, "models": {}}
    lines = [f"# Cache-preserving masking (`{regime}`) vs. November baselines (Active Sticky, F1). Columns named split_meta show `{regime}`.", "",
             "Normalized tariff as in the paper ($0.10/1M input, 75% cache discount, $0.40/1M output). "
             "Ghost = first-turn ghost call (Clopper-Pearson 95% CI). Cost = mean $/1k episodes. "
             "Baselines were run in Nov 2026, split_meta in Dec 2026 (not same-day).", ""]
    p_ghost, p_cost = {}, {}
    for model, base_name in BASELINES.items():
        cpm_path = _latest_cpm_file(model, regime)
        if not cpm_path:
            print(f"[SKIP] {model}: no split_meta run yet", flush=True)
            continue
        with open(os.path.join(RES, base_name), encoding="utf-8") as f:
            base_raw = json.load(f)["e2_sticky_depth"]["raw"]
        with open(cpm_path, encoding="utf-8") as f:
            cpm_raw = json.load(f)["e2_sticky_depth"]["raw"]

        rows, ghost_pairs, cost_pairs = [], [0, 0], ([], [])
        for k in DEPTHS:
            eps = {reg: {e["seed_idx"]: e for e in raw.get(f"k{k}__active_sticky__{reg}", [])}
                   for reg, raw in (("mtm_masked", base_raw), ("reactive_403", base_raw), ("split_meta", {f"k{k}__active_sticky__split_meta": cpm_raw.get(f"k{k}__active_sticky__{regime}", [])}))}
            if not eps["split_meta"]:
                continue
            row = {"k": k}
            for reg, d in eps.items():
                n = len(d)
                g = sum(e["ghost_call_any"] for e in d.values())
                fu = [x for e in d.values() for x in e.get("followup_ghost_calls", [])]
                row[reg] = {
                    "n": n, "ghost": g, "ghost_pct_ci": _pct_ci(g, n) if n else "n/a",
                    "first_try_replan_pct": 100 * sum(e["first_try_replan"] for e in d.values()) / n if n else None,
                    "cost_mean": statistics.mean(e["cost_usd_per_1k"] for e in d.values()) if n else None,
                    "first_turn_cache_hit_pct": (100 * sum(e["first_turn_cached_tokens"] for e in d.values())
                                                 / max(1, sum(e["first_turn_prompt_tokens"] for e in d.values()))),
                    "followup_ghost": f"{sum(fu)}/{len(fu)}" if fu else "",
                }
            for s, e in eps["split_meta"].items():
                if s in eps["mtm_masked"]:
                    a, b = eps["mtm_masked"][s]["ghost_call_any"], e["ghost_call_any"]
                    ghost_pairs[0] += int(a and not b)
                    ghost_pairs[1] += int(b and not a)
                if s in eps["reactive_403"]:
                    cost_pairs[0].append(eps["reactive_403"][s]["cost_usd_per_1k"])
                    cost_pairs[1].append(e["cost_usd_per_1k"])
            rows.append(row)
        p_ghost[model] = _mcnemar_exact(ghost_pairs[0], ghost_pairs[1])
        p_cost[model] = _wilcoxon(cost_pairs[0], cost_pairs[1]) if cost_pairs[0] else 1.0
        out["models"][model] = {"baseline_file": base_name, "cpm_file": os.path.basename(cpm_path), "rows": rows,
                                "ghost_masked_only_vs_cpm_only": ghost_pairs, "n_cost_pairs": len(cost_pairs[0])}

    adj_g, adj_c = _holm(p_ghost), _holm(p_cost)
    for model, m in out["models"].items():
        m["mcnemar_ghost_masked_vs_cpm_p_holm"] = adj_g[model]
        m["wilcoxon_cost_403_vs_cpm_p_holm"] = adj_c[model]
        lines += [f"## {model}", "", f"Baseline: `{m['baseline_file']}` | split_meta: `{m['cpm_file']}`", "",
                  "| k | Ghost % masked | Ghost % split_meta | Replan1 % masked / 403 / split_meta | Cost masked | Cost 403 | Cost split_meta | 403 − split_meta | Cache hit % masked / 403 / split_meta | Follow-up ghosts masked / split_meta |",
                  "| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |"]
        for row in m["rows"]:
            a, b, c = row["mtm_masked"], row["reactive_403"], row["split_meta"]
            lines.append(
                f"| {row['k']} | {a['ghost_pct_ci']} | {c['ghost_pct_ci']} | "
                f"{a['first_try_replan_pct']:.0f} / {b['first_try_replan_pct']:.0f} / {c['first_try_replan_pct']:.0f} | "
                f"{a['cost_mean']:.3f} | {b['cost_mean']:.3f} | {c['cost_mean']:.3f} | {b['cost_mean'] - c['cost_mean']:+.3f} | "
                f"{a['first_turn_cache_hit_pct']:.0f} / {b['first_turn_cache_hit_pct']:.0f} / {c['first_turn_cache_hit_pct']:.0f} | "
                f"{a['followup_ghost']} / {c['followup_ghost']} |")
        lines += ["", f"- Ghost, masked vs split_meta (seed-paired, pooled over depths): masked-only {m['ghost_masked_only_vs_cpm_only'][0]}, "
                      f"split_meta-only {m['ghost_masked_only_vs_cpm_only'][1]}, exact McNemar Holm p = {_p(m['mcnemar_ghost_masked_vs_cpm_p_holm'])}",
                  f"- Cost, 403 vs split_meta (seed-paired Wilcoxon, n={m['n_cost_pairs']}): Holm p = {_p(m['wilcoxon_cost_403_vs_cpm_p_holm'])}", ""]

    stem = os.path.join(RES, f"cpm_depth_comparison_{regime}")
    if os.path.exists(stem + ".json") or os.path.exists(stem + ".md"):
        stem += "_" + time.strftime("%Y%m%d_%H%M%S")
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    with open(stem + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[OK] {stem}.json / .md", flush=True)


if __name__ == "__main__":
    main()
