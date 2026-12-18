"""Draw the improvement over the baseline from results/improvement_table.csv.

    python -m scripts.improvement_figure

Writes results/figures/improvement_over_baseline/improvement_over_baseline.png.
Reads saved scores only: no training and no test read.
"""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "results" / "improvement_table.csv"
OUT = ROOT / "results" / "figures" / "improvement_over_baseline" / "improvement_over_baseline.png"
NAMES = ("Baseline\n(raw images)", "+ Cleaning", "+ Standardization", "+ Augmentation\nand synthetic",
         "+ Feature selection\n(48 px input)")
SURFACE, INK, MUTED, GRID, BLUE = "#ffffff", "#191919", "#666666", "#e7e7e7", "#257de0"


def main() -> None:
    with TABLE.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != len(NAMES):
        raise SystemExit(f"expected {len(NAMES)} steps in {TABLE.name}, found {len(rows)}")
    means = [float(r["mean"]) for r in rows]
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=200, facecolor=SURFACE)
    ax.set_facecolor(SURFACE)
    ax.axhline(means[0], color=MUTED, lw=1, ls=(0, (4, 4)), zorder=1)
    ax.plot(range(len(rows)), means, color=BLUE, lw=2, zorder=2)
    for x, (row, mean) in enumerate(zip(rows, means)):
        seeds = [float(row[f"seed{s}"]) for s in range(5)]
        ax.scatter([x + 0.1 + 0.025 * s for s in range(5)], seeds, s=20, color=BLUE, alpha=0.4, lw=0, zorder=3)
        ax.scatter([x], [mean], s=110, color=BLUE, edgecolor=SURFACE, lw=2, zorder=4)
        top = max(seeds + [mean])
        ax.annotate(f"{mean:.2f}", (x, top), xytext=(-22, 25), textcoords="offset points", ha="center",
                    fontsize=14, fontweight="bold", color=INK)
        ax.annotate("reference" if x == 0 else f"{row['delta_vs_baseline']} vs baseline", (x, top), xytext=(-22, 11),
                    textcoords="offset points", ha="center", fontsize=10.5, color=MUTED)
    ax.set_xticks(range(len(rows)), NAMES, fontsize=11.5, color=INK)
    ax.set_xlim(-0.5, len(rows) - 0.4)
    ax.set_ylim(88, 98)
    ax.set_yticks(range(88, 99, 2))
    ax.set_ylabel("Test macro F1 (points)", fontsize=11, color=MUTED)
    ax.tick_params(axis="y", colors=MUTED, length=0)
    ax.tick_params(axis="x", length=0, pad=8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.84, bottom=0.2)
    fig.text(0.08, 0.93, f"Data preparation raised macro F1 from {means[0]:.2f} to {means[-1]:.2f}",
             fontsize=18, fontweight="bold", color=INK)
    fig.text(0.08, 0.885, "Each step is added to the one before it. Same CNN and the same 2,776 test images.",
             fontsize=11.5, color=MUTED)
    fig.text(0.08, 0.035, "Large dot: mean of 5 seeds. Small dots: each seed. Dashed line: baseline. "
             "The axis starts at 88, not 0.", fontsize=10, color=MUTED)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, facecolor=SURFACE)
    print(OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
