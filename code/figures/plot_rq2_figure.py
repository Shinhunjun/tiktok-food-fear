"""Generate Figure 2 (RQ2): affective environment.

(a) Comment/reply negativity by group (C2).
(b) Reply-sentiment transition rates by group (C3), showing that negative->negative
    reinforcement is equal across groups while positivity is asymmetrically damped.

Values are the verified aggregates from:
  results/hypothesis_analysis_master.md   (comment negativity)
  results/reply_sentiment_analysis.md     (reply negativity)
  results/reply_direction_analysis.md     (transitions)
"""
import numpy as np
import matplotlib.pyplot as plt

OUT = "figures/fig_rq2.png"
COLORS = {"Fear": "#c0392b", "Non-Fear": "#2c6fbb"}

# (a) negativity: aggregate negative % at comment and reply level
neg_levels = ["Comments", "Replies"]
neg = {"Fear": [32.5, 29.7], "Non-Fear": [20.9, 23.9]}

# (b) reply transitions (parent -> reply), % of that parent-sentiment row
trans_labels = ["neg$\\rightarrow$neg", "neg$\\rightarrow$pos",
                "pos$\\rightarrow$pos", "pos$\\rightarrow$neg"]
trans = {"Fear": [37.8, 18.9, 39.6, 22.1], "Non-Fear": [37.5, 21.8, 57.8, 13.7]}


def grouped_bars(ax, categories, data, ylabel, title):
    x = np.arange(len(categories))
    w = 0.38
    for i, g in enumerate(["Fear", "Non-Fear"]):
        bars = ax.bar(x + (i - 0.5) * w, data[g], w, label=g,
                      color=COLORS[g], alpha=0.85, edgecolor="white", linewidth=0.6)
        ax.bar_label(bars, fmt="%.1f", fontsize=7, padding=1)
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=11)
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.set_axisbelow(True)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.3),
                             gridspec_kw={"width_ratios": [1, 1.5]})
    grouped_bars(axes[0], neg_levels, neg, "Negative (%)",
                 "(a) Affective environment")
    grouped_bars(axes[1], trans_labels, trans, "Transition rate (%)",
                 "(b) Reply-sentiment transitions")
    # mark the non-significant neg->neg tie
    axes[1].annotate("n.s.", xy=(0, 41), ha="center", fontsize=8, style="italic")
    axes[0].set_ylim(top=36)
    axes[1].legend(frameon=False, fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(OUT, dpi=300, bbox_inches="tight")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
