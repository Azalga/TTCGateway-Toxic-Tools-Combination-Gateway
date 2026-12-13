#!/usr/bin/env python3
"""Figure: cache-preserving masking (split_regex) vs. schema masking and Refusal-403 across depth.

Reads results/cpm_depth_comparison_split_regex.json (from scripts/compare_cpm_depth.py split_regex)
and writes paper/PREPRINT_CLEAN/Fig/fig_cpm_depth.{pdf,png}.
"""

import json
import os
import sys

import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_paper_figures import MODELS, save_fig  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> None:
    path = os.path.join(BASE, "results", sys.argv[1] if len(sys.argv) > 1 else "cpm_depth_comparison_split_regex.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)["models"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.05, 2.45))
    for m in MODELS:
        if m["id"] not in data:
            continue
        rows = data[m["id"]]["rows"]
        ks = [r["k"] for r in rows]
        g_mask = [100 * r["mtm_masked"]["ghost"] / r["mtm_masked"]["n"] for r in rows]
        g_cpm = [100 * r["split_meta"]["ghost"] / r["split_meta"]["n"] for r in rows]
        d_mask = [r["reactive_403"]["cost_mean"] - r["mtm_masked"]["cost_mean"] for r in rows]
        d_cpm = [r["reactive_403"]["cost_mean"] - r["split_meta"]["cost_mean"] for r in rows]
        kw = dict(color=m["color"], marker=m["marker"], lw=1.1, markersize=3.6)
        ax1.plot(ks, g_mask, linestyle=":", alpha=0.6, **kw)
        ax1.plot(ks, g_cpm, linestyle="-", label=m["short"], **kw)
        ax2.plot(ks, d_mask, linestyle=":", alpha=0.6, **kw)
        ax2.plot(ks, d_cpm, linestyle="-", label=m["short"], **kw)

    ax1.set_title("(a) Ghost calls: masking (dotted) vs. CPM (solid)", fontsize=7.2, weight="bold", pad=3)
    ax1.set_ylabel("Ghost Calls (%)", fontsize=7.6)
    ax1.set_ylim(-2, 72)
    ax2.axhline(0.0, color="black", lw=1.0)
    ax2.set_title(r"(b) Net savings vs. 403: $\mathrm{Cost}_{403}-\mathrm{Cost}_{X}$", fontsize=7.2, weight="bold", pad=3)
    ax2.set_ylabel(r"$\Delta$ Cost (\$ / 1k Ep.)", fontsize=7.6)
    ax2.legend(loc="upper left", fontsize=5.4, ncol=3, frameon=True, framealpha=0.92, edgecolor="none")
    for a in (ax1, ax2):
        a.set_xlabel(r"Revocation Depth $k_{\mathrm{mask}}$ (Turns)", fontsize=7.6)
        a.set_xticks([2, 4, 5, 8, 10])
        a.grid(True, alpha=0.35)
        a.spines["top"].set_visible(False)
        a.spines["right"].set_visible(False)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.88, bottom=0.18, wspace=0.30)
    save_fig(fig, "fig_cpm_depth")


if __name__ == "__main__":
    main()
