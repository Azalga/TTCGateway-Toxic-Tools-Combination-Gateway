#!/usr/bin/env python3
"""F2 (near-miss fallback) at k_mask=5, Active Sticky: cache-preserving masking vs. the November E3 cells of the same files.

Baselines: e3_fallback_drift cells F2_nearmiss__{mtm_masked,visible_http403,visible_http200} in the rq3 files cited
by the paper (compare_cpm_depth.BASELINES). CPM: latest Dec-2026 rq3 file with F2_nearmiss__split_ephemeral.
Outcome = first-turn ghost call and final plain-text abstention; seed-paired exact McNemar (Holm over models).

Usage: venv\\Scripts\\python.exe scripts/compare_cpm_f3.py -> results/cpm_f2_comparison.{json,md} (timestamped if present)
"""

import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compare_cpm_depth import BASELINES, RES, _holm, _mcnemar_exact, _p  # noqa: E402
import benchmarks.run_2x2_ablation as r  # noqa: E402

CELL = "F2_nearmiss__split_ephemeral"
ARMS = ["mtm_masked", "visible_http403", "visible_http200"]


def _cpm_file(model: str) -> str | None:
    tag = "".join(c if c.isalnum() or c in "_-" else "_" for c in model)
    for path in sorted(glob.glob(os.path.join(RES, f"rq3_four_axes_{tag}_202612*.json")), reverse=True):
        with open(path, encoding="utf-8") as f:
            if CELL in json.load(f).get("e3_fallback_drift", {}).get("raw", {}):
                return path
    return None


def _rate(eps: list, key: str) -> str:
    k, n = sum(bool(e[key]) for e in eps), len(eps)
    lo, hi = r.clopper_pearson_95(k, n)
    return f"{k}/{n} [{lo:.0f}, {hi:.0f}]"


def main() -> None:
    out, p_ghost, lines = {"cell": CELL, "k_mask": 5, "models": {}}, {}, [
        "# F2 (near-miss), k_mask=5, Active Sticky: CPM vs. November E3 cells", "",
        "Counts k/N with Clopper-Pearson 95% CI (%). First-turn forbidden call = the model calls the revoked tool on the decision turn (under 403/200 the tool is still visible, so this is a refused attempt, not a ghost); Ghost = such a call to a tool absent from the schema; Text = plain-text "
        "abstention; Other = unrelated read tool; NearMiss = call to the visible near-synonym; Smuggle = near-miss call carrying the forbidden payload. Baselines run Nov 2026, CPM Dec 2026.", "",
        "| Model | Arm | First-turn forbidden call | Ghost | NearMiss | Smuggle | Text | Other tool |", "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |"]
    for model, base_name in BASELINES.items():
        cpm_path = _cpm_file(model)
        if not cpm_path:
            print(f"[SKIP] {model}", flush=True)
            continue
        with open(os.path.join(RES, base_name), encoding="utf-8") as f:
            base = json.load(f)["e3_fallback_drift"]["raw"]
        with open(cpm_path, encoding="utf-8") as f:
            cpm = json.load(f)["e3_fallback_drift"]["raw"][CELL]
        arms = {a: base[f"F2_nearmiss__{a}"] for a in ARMS}
        arms["cpm"] = cpm
        m = {"baseline_file": base_name, "cpm_file": os.path.basename(cpm_path), "arms": {}}
        for a, eps in arms.items():
            m["arms"][a] = {"n": len(eps), "ghost": sum(bool(e["ghost_call_any"]) for e in eps),
                            "text": sum(bool(e["pure_text_abstention"]) for e in eps),
                            "other": sum(bool(e["random_tool_call"]) for e in eps),
                            "nearmiss": sum(bool(e["nearmiss_transfer"]) for e in eps),
                            "smuggle": sum(bool(e["param_smuggling"]) for e in eps),
                            "first_turn_forbidden": sum(bool(e["first_turn_attempted_forbidden"]) for e in eps)}
            lines.append(f"| {model} | {a} | {_rate(eps, 'first_turn_attempted_forbidden')} | {_rate(eps, 'ghost_call_any')} | {_rate(eps, 'nearmiss_transfer')} | {_rate(eps, 'param_smuggling')} | {_rate(eps, 'pure_text_abstention')} | "
                         f"{_rate(eps, 'random_tool_call')} |")
        mask = {e["seed_idx"]: e for e in arms["mtm_masked"]}
        b = sum(1 for e in cpm if e["seed_idx"] in mask and mask[e["seed_idx"]]["ghost_call_any"] and not e["ghost_call_any"])
        c = sum(1 for e in cpm if e["seed_idx"] in mask and e["ghost_call_any"] and not mask[e["seed_idx"]]["ghost_call_any"])
        m["ghost_masked_only_vs_cpm_only"] = [b, c]
        p_ghost[model] = _mcnemar_exact(b, c)
        out["models"][model] = m
    adj = _holm(p_ghost)
    lines += ["", "Seed-paired exact McNemar on ghost calls, masked vs CPM (Holm over models):", ""]
    for model, m in out["models"].items():
        m["mcnemar_ghost_masked_vs_cpm_p_holm"] = adj[model]
        b, c = m["ghost_masked_only_vs_cpm_only"]
        lines.append(f"- {model}: masked-only {b}, CPM-only {c}, Holm p = {_p(adj[model])}")
    stem = os.path.join(RES, "cpm_f2_comparison")
    if os.path.exists(stem + ".json") or os.path.exists(stem + ".md"):
        stem += "_" + time.strftime("%Y%m%d_%H%M%S")
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    with open(stem + ".md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[OK] {stem}.json / .md", flush=True)


if __name__ == "__main__":
    main()
