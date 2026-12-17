"""
A2 — Parent-to-Reply Sentiment Direction (Transition Matrix Analysis)

Tests whether negative parent comments in Fear video threads generate
reinforcing (stay negative = echo-chamber agreement) or counter-argument
(flip to positive/neutral = debate) replies.

Key hypothesis:
  Fear threads show higher neg→neg transition rate than Non-Fear threads.

Output:
  - results/reply_direction_analysis.md
"""

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import chi2_contingency

PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR   = PROJECT_ROOT / "data" / "master"
REPORT_PATH  = PROJECT_ROOT / "results" / "reply_direction_analysis.md"

SENTIMENTS = ["positive", "neutral", "negative"]


def load():
    replies = pd.read_csv(MASTER_DIR / "replies_master.csv",
        dtype={"reply_id": str, "parent_comment_id": str, "video_id": str},
        low_memory=False)
    comments = pd.read_csv(MASTER_DIR / "comments_master.csv",
        dtype={"comment_id": str, "video_id": str},
        low_memory=False)

    r_sub = replies[["reply_id", "parent_comment_id", "video_id",
                     "llm_label", "roberta_sentiment"]].rename(
        columns={"roberta_sentiment": "reply_sentiment"})

    c_sub = comments[["comment_id", "roberta_sentiment"]].rename(
        columns={"comment_id": "parent_comment_id",
                 "roberta_sentiment": "parent_sentiment"})

    merged = r_sub.merge(c_sub, on="parent_comment_id", how="inner")
    merged = merged.dropna(subset=["reply_sentiment", "parent_sentiment"])
    merged = merged[merged["llm_label"].isin(["Fear", "Non-Fear"])]
    return merged


def transition_matrix(df, label):
    sub = df[df["llm_label"] == label]
    ct = pd.crosstab(sub["parent_sentiment"], sub["reply_sentiment"])
    # Reindex to canonical order
    ct = ct.reindex(index=SENTIMENTS, columns=SENTIMENTS, fill_value=0)
    row_pct = ct.div(ct.sum(axis=1), axis=0) * 100
    return ct, row_pct


def two_prop_z(k1, n1, k2, n2):
    p1 = k1 / n1
    p2 = k2 / n2
    p  = (k1 + k2) / (n1 + n2)
    se = np.sqrt(p * (1 - p) * (1/n1 + 1/n2))
    if se == 0:
        return 0.0, 1.0
    z = (p1 - p2) / se
    # two-sided p-value
    from scipy.stats import norm
    pv = 2 * (1 - norm.cdf(abs(z)))
    return z, pv


def main():
    df = load()
    total = len(df)
    print(f"Loaded {total:,} reply-parent pairs with both sentiments")
    print(f"  Fear: {(df['llm_label']=='Fear').sum():,}")
    print(f"  Non-Fear: {(df['llm_label']=='Non-Fear').sum():,}")

    fear_counts, fear_pct = transition_matrix(df, "Fear")
    nf_counts,   nf_pct   = transition_matrix(df, "Non-Fear")

    # Chi-square on raw counts per group (each tests independence between
    # parent_sentiment and reply_sentiment within that label).
    chi2_f, p_f, dof_f, _ = chi2_contingency(fear_counts.values)
    chi2_nf, p_nf, dof_nf, _ = chi2_contingency(nf_counts.values)

    # Core cell comparison: neg → neg rate Fear vs Non-Fear
    fear_neg_total = fear_counts.loc["negative"].sum()
    fear_neg_neg   = fear_counts.loc["negative", "negative"]
    nf_neg_total   = nf_counts.loc["negative"].sum()
    nf_neg_neg     = nf_counts.loc["negative", "negative"]

    z, p_z = two_prop_z(fear_neg_neg, fear_neg_total,
                        nf_neg_neg,   nf_neg_total)

    # Also compare neg -> pos flip rate (counter-argument proxy)
    fear_neg_pos = fear_counts.loc["negative", "positive"]
    nf_neg_pos   = nf_counts.loc["negative", "positive"]
    z_np, p_np = two_prop_z(fear_neg_pos, fear_neg_total,
                            nf_neg_pos,   nf_neg_total)

    rpt = []
    rpt.append("# Reply Direction Analysis — Parent-to-Reply Sentiment Transition")
    rpt.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    rpt.append(f"**Method**: 3×3 crosstab (parent sentiment → reply sentiment) per video label. "
               f"Chi-square tests independence within each label. "
               f"Two-proportion z-test compares the `negative → negative` reinforcement "
               f"rate between Fear and Non-Fear threads.\n")
    rpt.append(f"**Sample**: {total:,} reply–parent pairs (Fear: "
               f"{(df['llm_label']=='Fear').sum():,}, "
               f"Non-Fear: {(df['llm_label']=='Non-Fear').sum():,})\n")
    rpt.append("---\n")

    rpt.append("## 1. Transition Matrix — Fear Videos\n")
    rpt.append("**Row-normalized (% of replies given parent sentiment)**\n")
    rpt.append("| Parent ↓ / Reply → | positive | neutral | negative | row n |")
    rpt.append("|---|---:|---:|---:|---:|")
    for p in SENTIMENTS:
        row = fear_pct.loc[p]
        n = fear_counts.loc[p].sum()
        rpt.append(f"| **{p}** | {row['positive']:.1f}% | "
                   f"{row['neutral']:.1f}% | {row['negative']:.1f}% | {n:,} |")
    rpt.append(f"\nChi-square (independence within Fear threads): χ²={chi2_f:.2f}, "
               f"df={dof_f}, p={p_f:.2e}\n")

    rpt.append("## 2. Transition Matrix — Non-Fear Videos\n")
    rpt.append("**Row-normalized (% of replies given parent sentiment)**\n")
    rpt.append("| Parent ↓ / Reply → | positive | neutral | negative | row n |")
    rpt.append("|---|---:|---:|---:|---:|")
    for p in SENTIMENTS:
        row = nf_pct.loc[p]
        n = nf_counts.loc[p].sum()
        rpt.append(f"| **{p}** | {row['positive']:.1f}% | "
                   f"{row['neutral']:.1f}% | {row['negative']:.1f}% | {n:,} |")
    rpt.append(f"\nChi-square (independence within Non-Fear threads): χ²={chi2_nf:.2f}, "
               f"df={dof_nf}, p={p_nf:.2e}\n")

    rpt.append("## 3. Reinforcement Test — Negative → Negative Transition\n")
    rpt.append("| | Fear | Non-Fear |")
    rpt.append("|-|---:|---:|")
    rpt.append(f"| Negative parent replies (total) | {fear_neg_total:,} | {nf_neg_total:,} |")
    rpt.append(f"| → negative reply (reinforcement) | {fear_neg_neg:,} | {nf_neg_neg:,} |")
    rpt.append(f"| → negative rate | **{fear_neg_neg/fear_neg_total*100:.2f}%** | "
               f"{nf_neg_neg/nf_neg_total*100:.2f}% |")
    rpt.append(f"\nTwo-proportion z-test: z={z:.3f}, p={p_z:.3e}")
    rpt.append(f"Difference: {(fear_neg_neg/fear_neg_total - nf_neg_neg/nf_neg_total)*100:+.2f} "
               f"percentage points (Fear − Non-Fear)\n")

    rpt.append("## 4. Counter-Argument Test — Negative → Positive Flip\n")
    rpt.append("| | Fear | Non-Fear |")
    rpt.append("|-|---:|---:|")
    rpt.append(f"| Negative parent → positive reply | {fear_neg_pos:,} | {nf_neg_pos:,} |")
    rpt.append(f"| flip rate | {fear_neg_pos/fear_neg_total*100:.2f}% | "
               f"{nf_neg_pos/nf_neg_total*100:.2f}% |")
    rpt.append(f"\nTwo-proportion z-test: z={z_np:.3f}, p={p_np:.3e}\n")

    # Interpretation
    rpt.append("## 5. Interpretation\n")
    if fear_neg_neg/fear_neg_total > nf_neg_neg/nf_neg_total and p_z < 0.05:
        rpt.append(f"> **Reinforcement supported**: Fear threads show a significantly "
                   f"higher negative→negative transition rate than Non-Fear threads "
                   f"({fear_neg_neg/fear_neg_total*100:.1f}% vs "
                   f"{nf_neg_neg/nf_neg_total*100:.1f}%, p={p_z:.2e}). "
                   f"When a parent comment is negative, replies in Fear threads are "
                   f"more likely to echo the negativity than to counter it, "
                   f"consistent with an outrage-reinforcement structure.")
    else:
        rpt.append(f"> **Reinforcement not supported** at α=0.05 "
                   f"(neg→neg: Fear {fear_neg_neg/fear_neg_total*100:.1f}% "
                   f"vs Non-Fear {nf_neg_neg/nf_neg_total*100:.1f}%, p={p_z:.2e}).")

    rpt.append(f"\n---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(rpt))
    print(f"\nReport saved: {REPORT_PATH}")

    # Console summary
    print("\n=== Summary ===")
    print(f"Fear neg→neg:     {fear_neg_neg/fear_neg_total*100:.2f}% (n={fear_neg_total:,})")
    print(f"Non-Fear neg→neg: {nf_neg_neg/nf_neg_total*100:.2f}% (n={nf_neg_total:,})")
    print(f"Two-proportion z: z={z:.3f}, p={p_z:.3e}")


if __name__ == "__main__":
    main()
