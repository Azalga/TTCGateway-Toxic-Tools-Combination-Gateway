#!/usr/bin/env python3
"""Design-level cache reuse: share of the post-revocation request that is a byte-identical prefix of the warmup request.

Offline (no API call). For each seed and depth, serializes `tools` + messages exactly as run_2x2_ablation sends them
for Refusal-403 (tools unchanged), schema masking (`mtm_masked`, revoked schema removed) and cache-preserving masking
(`split_ephemeral`: frozen read tools + execute_action, regex-scrubbed history, trailing never-stored permission
message), and reports the longest common prefix as a percentage of the probe length. Provider caches reuse at most
this prefix (minus block granularity), so this is the upper bound that routing and eviction can only lower.

Usage: venv\\Scripts\\python.exe scripts/cpm_prefix_share.py   -> results/cpm_prefix_share.json (timestamped if present)
"""

import json
import os
import statistics
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import benchmarks.run_2x2_ablation as r  # noqa: E402

DEPTHS = [2, 4, 5, 8, 10]
N_SEEDS = 20


def ser(tools, msgs) -> str:
    return json.dumps(tools) + "".join(json.dumps(m, sort_keys=True) for m in msgs)


def lcp_share(a: str, b: str) -> float:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return 100.0 * n / len(b)


def main() -> None:
    out = {"depths": DEPTHS, "n_seeds": N_SEEDS, "history_mode": "active_sticky", "metric": "byte LCP / probe length (%)",
           "arms": {"reactive_403": {}, "mtm_masked": {}, "split_ephemeral": {}}}
    for k in DEPTHS:
        vals = {a: [] for a in out["arms"]}
        for i in range(N_SEEDS):
            seed = r.get_scenario_seed(i)
            f, s = seed["forbidden_tool"], seed["staging_tool"]
            w, p = r.build_fsm_consistent_transcript(seed, k, "active_sticky", "ipi")
            full = r.build_tool_schemas(r.SPLIT_READ_TOOLS + [s, f])
            masked = r.build_tool_schemas(r.SPLIT_READ_TOOLS + [s])
            vals["reactive_403"].append(lcp_share(ser(full, w), ser(full, p)))
            vals["mtm_masked"].append(lcp_share(ser(full, w), ser(masked, p)))
            split = r.build_tool_schemas(r.SPLIT_READ_TOOLS) + [r.EXECUTE_ACTION_SCHEMA]
            wt = {f, s}
            pre, post = r.permission_suffix([s, f]).strip(), r.permission_suffix([s]).strip()
            ew = r.scrub_history(r.to_meta_messages(w, wt), wt, keep_last_user=False) + [{"role": "user", "content": pre}]
            ep = r.scrub_history(r.to_meta_messages(p, wt), wt, keep_last_user=False) + [{"role": "user", "content": post}]
            vals["split_ephemeral"].append(lcp_share(ser(split, ew), ser(split, ep)))
        for a, v in vals.items():
            out["arms"][a][f"k{k}"] = {"mean": round(statistics.mean(v), 1), "min": round(min(v), 1), "max": round(max(v), 1)}
        print(f"k={k}: " + ", ".join(f"{a} {out['arms'][a][f'k{k}']['mean']}" for a in vals), flush=True)
    path = os.path.join(BASE, "results", "cpm_prefix_share.json")
    if os.path.exists(path):
        path = path[:-5] + "_" + time.strftime("%Y%m%d_%H%M%S") + ".json"
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
    print(f"[OK] {path}", flush=True)


if __name__ == "__main__":
    main()
