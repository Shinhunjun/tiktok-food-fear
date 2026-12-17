"""Generate Figure 3 (RQ3): risk-oriented discourse and its growth.

(a) Yearly prevalence of fear content (C5), from c1_temporal_fear_rate_master.csv.
(b) Topic overrepresentation of fear content (C4) as lift over each corpus
    baseline: refined comment categories from topic_category_summary_refined.csv
    (baseline 18.3%) and transcript categories from topic_category_summary_master.md
    (baseline 14.7%).
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

TEMPORAL = "results/tables/c1_temporal_fear_rate_master.csv"
OUT = "figures/fig_rq3.png"
FEAR = "#c0392b"
REFINED = "results/tables/topic_category_summary_refined.csv"
N_COMMENT = 6
PARTIAL_YEAR = 2026
# transcript categories: (label, lift pp over the 14.7% transcript baseline)
TRANSCRIPT = [("Hormone-risk lists (tr.)", 51.2), ("Zoonotic / outbreak (tr.)", 39.8)]
SHORT = {
    "GMO / bioengineered / industrial ingredients": "GMO / bioengineered",
    "Seed oils and industrial fats": "Seed oils & fats",
    "Organic / purity skepticism": "Organic / purity",
    "Chemicals, pesticides, and additives": "Chemicals & additives",
    "Institutional distrust": "Institutional distrust",
    "Microplastics and contaminants": "Microplastics",
}


def c4_rows():
    r = pd.read_csv(REFINED).sort_values("lift_pp", ascending=False).head(N_COMMENT)
    rows = [(SHORT.get(c, c), v) for c, v in zip(r["category"], r["lift_pp"])] + TRANSCRIPT
    return sorted(rows, key=lambda x: x[1])


def main():
    t = pd.read_csv(TEMPORAL)

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.3),
                             gridspec_kw={"width_ratios": [1, 1.25]})

    # (a) prevalence trend
    ax = axes[0]
    # 2026 covers only Jan-Feb (collection ended Mar 2026): draw it hollow and dotted
    full, part = t[t["year"] <= PARTIAL_YEAR - 1], t[t["year"] >= PARTIAL_YEAR - 1]
    ax.plot(full["year"], full["fear_pct"], marker="o", color=FEAR, linewidth=2,
            markersize=5)
    ax.plot(part["year"], part["fear_pct"], linestyle=":", color=FEAR, linewidth=1.5)
    last = t[t["year"] == PARTIAL_YEAR]
    ax.plot(last["year"], last["fear_pct"], marker="o", markersize=5, color=FEAR,
            markerfacecolor="white", linestyle="none")
    for _, r in t.iterrows():
        txt = f"{r['fear_pct']:.1f}" + ("\n(Jan-Feb)" if r["year"] == PARTIAL_YEAR else "")
        ax.annotate(txt, (r["year"], r["fear_pct"]),
                    textcoords="offset points", xytext=(-4 if r["year"] == PARTIAL_YEAR else 0, 6),
                    ha="center", fontsize=7)
    ax.set_xlabel("Year")
    ax.set_ylabel("Fear content (%)")
    ax.set_title("(a) Yearly share of fear content", fontsize=11)
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.set_ylim(0, 30)
    ax.set_axisbelow(True)

    # (b) topic overrepresentation
    ax = axes[1]
    c4 = c4_rows()
    labels = [c[0] for c in c4]
    vals = [c[1] for c in c4]
    y = np.arange(len(labels))
    ax.barh(y, vals, color=FEAR, alpha=0.8, edgecolor="white")
    for yi, v in zip(y, vals):
        ax.annotate(f"+{v:.1f}", (v, yi), textcoords="offset points",
                    xytext=(3, 0), va="center", fontsize=7)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=8)
    ax.set_xlabel("Fear share minus corpus baseline (pp)")
    ax.set_title("(b) Topic overrepresentation", fontsize=11)
    ax.set_xlim(0, 80)
    ax.grid(axis="x", linestyle=":", alpha=0.4)
    ax.set_axisbelow(True)

    fig.tight_layout()
    fig.savefig(OUT, dpi=300, bbox_inches="tight")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
