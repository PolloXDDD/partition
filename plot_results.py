"""Rebuild the GitHub figure with matplotlib from the one-million-attempt rows."""

import csv
from bisect import bisect_right
from pathlib import Path
from statistics import median

import matplotlib as mpl
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
SERIES = {
    "H21": ("#007C65", "o"),
    "G21": ("#2764BE", "s"),
    "I23": ("#A35404", "^"),
    "J23": ("#883F9F", "D"),
}
INK, MUTED, GRID = "#17293B", "#4B5E71", "#DDE4EA"


def draw():
    with (ROOT / "data/shuffle.csv").open(encoding="utf-8") as stream:
        rows = [r for r in csv.DictReader(stream) if r["K"] == "1000000"]
    mpl.rcParams.update({"font.family": "DejaVu Sans", "svg.hashsalt": "partition",
                         "svg.fonttype": "none", "text.color": INK})
    fig = plt.figure(figsize=(12, 5.4), facecolor="white")
    fig.text(.055, .9, "How often did a larger shuffle budget work?", fontsize=21, weight="bold")
    fig.text(.055, .831, "Share of 101 seeds that found a partition by each attempt, for the four cases that defeat decimal shuffling.",
             fontsize=11.5, color=MUTED)
    ax = fig.add_axes([.089, .18, .55, .57])
    ax.set_xscale("log")
    ax.set_xlim(500, 1_100_000)
    ax.set_ylim(-.03, 1.04)
    ax.set_xticks([1000, 10000, 100000, 1000000], ["1,000", "10,000", "100,000", "1,000,000"])
    ax.set_yticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.minorticks_off()
    ax.tick_params(length=0, colors=MUTED, labelsize=11, pad=8)
    ax.set_xlabel("Attempt budget per input  (log scale)", fontsize=11, labelpad=12, color=MUTED)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="both", color=GRID, linewidth=.8)
    ax.set_axisbelow(True)
    for x, title, align in [(.714, "Case", "left"), (.853, "Median", "right"), (.964, "Last hit", "right")]:
        fig.text(x, .686, title, ha=align, color=MUTED, fontsize=11)
    for i, (name, (color, marker)) in enumerate(SERIES.items()):
        group = [r for r in rows if r["case"] == name]
        assert len(group) == len({r["seed"] for r in group}) == 101
        assert all(r["final_message"] == "Success" for r in group)
        hits = sorted(int(r["attempts"]) for r in group)
        ax.step([500, *hits, 1_000_000], [0, *[j/101 for j in range(1, 102)], 1],
                where="post", color=color, lw=1.9)
        for k in [10_000, 100_000]:
            ax.scatter([k], [bisect_right(hits, k)/101], s=58, marker=marker, c=color, zorder=5)
        y = .595 - i * .086
        ax.scatter([.696], [y + .008], transform=fig.transFigure, s=60, marker=marker,
                   c=color, clip_on=False)
        fig.text(.714, y, name, color=color, weight="bold", fontsize=12)
        for x, value in ((.853, median(hits)), (.964, hits[-1])):
            fig.text(x, y, f"{value:,}", ha="right", fontsize=12)
    fig.text(.686, .213, "Median and last hit count attempts.\nEach run stops at its first solution.",
             fontsize=10.5, color=MUTED, linespacing=1.6)
    fig.text(.055, .033, "With the original decimal shuffle, none of these four inputs can succeed, regardless of the budget.",
             color=INK, fontsize=10.5)
    return fig


if __name__ == "__main__":
    draw().savefig(ROOT / "data/shuffle.svg", metadata={"Date": None})
