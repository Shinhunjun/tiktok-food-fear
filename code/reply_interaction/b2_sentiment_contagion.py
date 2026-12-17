"""
B2 — Sentiment Contagion in Comment Threads

Per video, sort comments by `create_time`. Compute the negative-comment rate
in the first FIRST_N comments (early window) and in the next LATE_N comments
(late window). Test:
  (a) Does early-window neg rate predict late-window neg rate?
  (b) Is the relationship stronger for Fear videos than Non-Fear?

Methods:
  - Pearson + Spearman correlation, separately by label
  - Linear regression with interaction:
      late_neg_rate ~ early_neg_rate * label
    Hypothesis: interaction(Fear) > 0 → Fear has steeper contagion slope.

Inputs:
  - data/master/comments_master.csv (must include roberta_sentiment, create_time)

Outputs:
  - results/b2_sentiment_contagion.md
  - results/figures/b2_contagion_scatter.png
"""

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import pearsonr, spearmanr
import statsmodels.api as sm

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR   = PROJECT_ROOT / "data" / "master"
REPORT_PATH  = PROJECT_ROOT / "results" / "b2_sentiment_contagion.md"
FIG_DIR      = PROJECT_ROOT / "results" / "figures"

FIRST_N = 10
LATE_N  = 100   # Up to next 100 comments after the first 10
MIN_LATE = 20   # Require at least this many late comments to be meaningful


def load():
    cols = ["video_id", "create_time", "roberta_sentiment", "llm_label"]
    df = pd.read_csv(MASTER_DIR / "comments_master.csv",
        dtype={"video_id": str}, usecols=cols, low_memory=False)
    df = df.dropna(subset=["roberta_sentiment", "create_time", "llm_label"])
    df = df[df["llm_label"].isin(["Fear", "Non-Fear"])]
    df["create_time_num"] = pd.to_numeric(df["create_time"], errors="coerce")
    df = df.dropna(subset=["create_time_num"])
    return df


def per_video_windows(df):
    """For each video, return early/late neg-rate stats."""
    rows = []
    for vid, sub in df.groupby("video_id"):
        if len(sub) < FIRST_N + MIN_LATE:
            continue
        s = sub.sort_values("create_time_num")
        early = s.iloc[:FIRST_N]
        late  = s.iloc[FIRST_N:FIRST_N + LATE_N]
        if len(late) < MIN_LATE:
            continue
        early_neg = (early["roberta_sentiment"] == "negative").mean()
        early_pos = (early["roberta_sentiment"] == "positive").mean()
        late_neg  = (late["roberta_sentiment"] == "negative").mean()
        late_pos  = (late["roberta_sentiment"] == "positive").mean()
        rows.append({
            "video_id":   vid,
            "llm_label":  s["llm_label"].iloc[0],
            "n_late":     len(late),
            "early_neg":  early_neg,
            "early_pos":  early_pos,
            "late_neg":   late_neg,
            "late_pos":   late_pos,
        })
    return pd.DataFrame(rows)


def regress_interaction(vid_df):
    """late_neg ~ early_neg * label, with Fear as reference."""
    d = vid_df.copy()
    d["fear"] = (d["llm_label"] == "Fear").astype(int)
    d["interaction"] = d["early_neg"] * d["fear"]
    X = sm.add_constant(d[["early_neg", "fear", "interaction"]])
    y = d["late_neg"]
    model = sm.OLS(y, X).fit()
    return model


def plot_scatter(vid_df):
    fig, ax = plt.subplots(figsize=(8, 6))
    for label, color in [("Non-Fear", "#2980b9"), ("Fear", "#c0392b")]:
        sub = vid_df[vid_df["llm_label"] == label]
        ax.scatter(sub["early_neg"], sub["late_neg"],
                   s=8, alpha=0.25, color=color, label=f"{label} (n={len(sub):,})")
        # Per-group OLS fit line
        if len(sub) >= 5:
            x = sub["early_neg"].values
            y = sub["late_neg"].values
            b = np.polyfit(x, y, 1)
            xs = np.linspace(0, 1, 50)
            ax.plot(xs, np.polyval(b, xs), color=color, lw=2,
                    label=f"{label} fit (slope={b[0]:.2f})")
    ax.set_xlabel(f"Early-window negative rate (first {FIRST_N} comments)")
    ax.set_ylabel(f"Late-window negative rate (next ≤{LATE_N} comments)")
    ax.set_title("B2 — Sentiment Contagion: Early vs Late Negative Rate")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / "b2_contagion_scatter.png", dpi=120)
    plt.close(fig)


def main():
    print("Loading comments...")
    df = load()
    print(f"  Comments with sentiment: {len(df):,}")

    print("Computing per-video early/late windows...")
    vid_df = per_video_windows(df)
    print(f"  Eligible videos (≥{FIRST_N + MIN_LATE} comments): {len(vid_df):,}")
    print(f"    Fear:     {(vid_df['llm_label']=='Fear').sum():,}")
    print(f"    Non-Fear: {(vid_df['llm_label']=='Non-Fear').sum():,}")

    fear  = vid_df[vid_df["llm_label"] == "Fear"]
    nfear = vid_df[vid_df["llm_label"] == "Non-Fear"]

    fear_pearson  = pearsonr(fear["early_neg"], fear["late_neg"])
    nfear_pearson = pearsonr(nfear["early_neg"], nfear["late_neg"])
    fear_spear    = spearmanr(fear["early_neg"], fear["late_neg"])
    nfear_spear   = spearmanr(nfear["early_neg"], nfear["late_neg"])

    model = regress_interaction(vid_df)

    plot_scatter(vid_df)

    rpt = []
    rpt.append("# B2 — Sentiment Contagion")
    rpt.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    rpt.append(f"**Method**: Per video, sort comments chronologically. "
               f"Compute negative-comment rate in the first {FIRST_N} comments "
               f"(early window) and the next ≤{LATE_N} comments (late window, "
               f"≥{MIN_LATE} required). Test whether early predicts late, and "
               f"whether the relationship is steeper for Fear videos.\n")
    rpt.append(f"**Sample**: Fear {len(fear):,} videos, Non-Fear {len(nfear):,} videos\n")
    rpt.append("---\n")

    rpt.append("## 1. Within-Group Correlation (early_neg → late_neg)\n")
    rpt.append("| Group | Pearson r | Pearson p | Spearman ρ | Spearman p |")
    rpt.append("|-------|---------:|---------:|----------:|----------:|")
    rpt.append(f"| Fear     | {fear_pearson.statistic:.3f} | {fear_pearson.pvalue:.2e} | "
               f"{fear_spear.statistic:.3f} | {fear_spear.pvalue:.2e} |")
    rpt.append(f"| Non-Fear | {nfear_pearson.statistic:.3f} | {nfear_pearson.pvalue:.2e} | "
               f"{nfear_spear.statistic:.3f} | {nfear_spear.pvalue:.2e} |")

    rpt.append("\n## 2. Marginal Distributions\n")
    rpt.append("| Group | Mean early_neg | Mean late_neg | Δ (late − early) |")
    rpt.append("|-------|--------------:|-------------:|-----------------:|")
    rpt.append(f"| Fear     | {fear['early_neg'].mean():.3f} | "
               f"{fear['late_neg'].mean():.3f} | "
               f"{fear['late_neg'].mean() - fear['early_neg'].mean():+.3f} |")
    rpt.append(f"| Non-Fear | {nfear['early_neg'].mean():.3f} | "
               f"{nfear['late_neg'].mean():.3f} | "
               f"{nfear['late_neg'].mean() - nfear['early_neg'].mean():+.3f} |")

    rpt.append("\n## 3. OLS with Interaction\n")
    rpt.append("Model: `late_neg ~ early_neg + fear + early_neg:fear`. "
               "`fear` is 1 if video is Fear-labeled, 0 if Non-Fear. "
               "Reference group is Non-Fear.\n")
    rpt.append("| Term | Coefficient | Std Err | t | p |")
    rpt.append("|------|-----------:|-------:|---:|--:|")
    for term in ["const", "early_neg", "fear", "interaction"]:
        c = model.params[term]
        se = model.bse[term]
        t = model.tvalues[term]
        p = model.pvalues[term]
        rpt.append(f"| {term} | {c:.4f} | {se:.4f} | {t:.2f} | {p:.2e} |")
    rpt.append(f"\nR² = {model.rsquared:.4f}, adj R² = {model.rsquared_adj:.4f}, "
               f"n = {int(model.nobs)}")

    rpt.append("\n## 4. Interpretation\n")
    interaction_p = model.pvalues["interaction"]
    interaction_c = model.params["interaction"]
    base_slope    = model.params["early_neg"]
    fear_slope    = base_slope + interaction_c
    rpt.append(
        f"Non-Fear contagion slope (late_neg per unit early_neg) = "
        f"**{base_slope:.3f}**; Fear slope = **{fear_slope:.3f}** "
        f"(difference = {interaction_c:+.3f}, p = {interaction_p:.2e}).")
    if interaction_p < 0.05 and interaction_c > 0:
        rpt.append(
            "\nFear threads show a **steeper early-to-late negative carry-over** "
            "than Non-Fear at α=0.05. Negative sentiment seeded by the first "
            f"{FIRST_N} comments is more strongly amplified into the next ≤{LATE_N} "
            "comments under Fear framing — consistent with stronger contagion.")
    elif interaction_p < 0.05 and interaction_c < 0:
        rpt.append(
            "\nFear threads show a **shallower** early-to-late slope, suggesting "
            "Non-Fear is the stronger contagion environment.")
    else:
        rpt.append(
            "\nThe slope difference is not significant at α=0.05; we cannot "
            "claim differential contagion strength between Fear and Non-Fear "
            "from this comparison.")

    rpt.append("\n## 5. Figure\n")
    rpt.append("- `figures/b2_contagion_scatter.png` — early-vs-late scatter "
               "with per-group OLS fit lines\n")

    rpt.append(f"---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(rpt))
    print(f"\nReport saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
