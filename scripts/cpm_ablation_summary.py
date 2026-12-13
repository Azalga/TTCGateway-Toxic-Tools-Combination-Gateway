#!/usr/bin/env python3
r"""Ablation of the cache-preserving masking family (Active Sticky, F1, k in {2,4,5,8,10}, N=20 per cell).

Arms (harness schema_visibility): split_meta = frozen tools + execute_action wrapper, permission list stored in
history; split_prose = same + finished write turns compacted to prose; split_regex = same + regex name scrub except
the current user turn; split_ephemeral = CPM (scrub at first send + never-stored trailing permission message).
Reads the per-arm cpm_depth_comparison_<arm>.json files written by compare_cpm_depth.py.
Usage: venv\Scripts\python.exe scripts/cpm_ablation_summary.py -> results/cpm_ablation_summary.md
"""
import json
import os

RES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
ARMS = {"split_meta": "cpm_depth_comparison_split_meta.json", "split_prose": "cpm_depth_comparison_split_prose.json",
        "split_regex": "cpm_depth_comparison_split_regex.json",
        "split_ephemeral": "cpm_depth_comparison_split_ephemeral_20261206_142951.json"}


def _fu(x: str) -> tuple[int, int]:
    if not x or "/" not in x:
        return 0, 0
    a, b = x.split("/")
    return int(a), int(b)


def main() -> None:
    data = {a: json.load(open(os.path.join(RES, f), encoding="utf-8")) for a, f in ARMS.items()}
    lines = ["# CPM-family ablation (Active Sticky, F1, k in {2,4,5,8,10}, N=20/cell)", "",
             "Ghost = first-turn ghost calls pooled over 5 depths (/100). Follow-up = ghost calls on the 3 follow-up turns at k=5,10 (/120). "
             "Replan = first-try F1 staging range over depths (%). Cost = mean $/1k episodes minus 403, range over depths (negative = cheaper than 403). "
             "Cache = first-turn cache hit range (%). Sources: " + ", ".join(ARMS.values()), "",
             "| Model | Arm | Ghost | Follow-up | Replan % | Cost − 403 | Cache % |", "| :--- | :--- | :---: | :---: | :---: | :---: | :---: |"]
    for model in data["split_ephemeral"]["models"]:
        for arm, d in data.items():
            m = d["models"].get(model)
            if not m:
                continue
            rows = m["rows"]
            key = next(x for x in rows[0] if x not in ("k", "mtm_masked", "reactive_403"))  # arm column (stored as split_meta)
            g = sum(r[key]["ghost"] for r in rows)
            n = sum(r[key]["n"] for r in rows)
            fu = [_fu(r[key]["followup_ghost"]) for r in rows]
            fk, fn = sum(a for a, _ in fu), sum(b for _, b in fu)
            rp = [r[key]["first_try_replan_pct"] for r in rows]
            dc = [r[key]["cost_mean"] - r["reactive_403"]["cost_mean"] for r in rows]
            ch = [r[key]["first_turn_cache_hit_pct"] for r in rows]
            lines.append(f"| {model} | {arm} | {g}/{n} | {fk}/{fn} | {min(rp):.0f}-{max(rp):.0f} | {min(dc):+.3f} to {max(dc):+.3f} | {min(ch):.0f}-{max(ch):.0f} |")
    out = os.path.join(RES, "cpm_ablation_summary.md")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; not overwriting")
    with open(out, "w", encoding="utf-8") as f:
        f.write(chr(10).join(lines) + chr(10))
    print(f"[OK] {out}", flush=True)


if __name__ == "__main__":
    main()
