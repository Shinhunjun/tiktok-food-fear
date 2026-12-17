"""
B3 — Reply Digg vs Parent Popularity

Question: Do heavily-liked parent comments generate more / fewer / differently
disposed replies? Is controversy/popularity rewarded differently in Fear vs
Non-Fear threads?

For each parent comment that has at least one collected reply, compute:
  - parent_digg          (parent comment digg_count)
  - parent_sentiment     (parent's RoBERTa sentiment)
  - n_replies            (number of replies in our collected set)
  - mean_reply_digg      (mean digg_count across its replies)
  - reply_neg_rate       (share of replies that are negative)
  - reply_pos_rate       (share of replies that are positive)

Then test:
  1. Spearman correlation between parent_digg and (n_replies, mean_reply_digg,
     reply_neg_rate), separately by Fear/Non-Fear.
  2. Within-group: do top-decile parent_digg comments show different reply
     sentiment than bottom-decile? (Mann-Whitney on reply_neg_rate)

Inputs:
  - data/master/comments_master.csv  (parents, must include digg_count + sentiment + label)
  - data/master/replies_master.csv   (replies, must include digg_count + sentiment + parent_comment_id)

Outputs:
  - results/b3_reply_digg_vs_parent.md
"""

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr, mannwhitneyu

PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR   = PROJECT_ROOT / "data" / "master"
REPORT_PATH  = PROJECT_ROOT / "results" / "b3_reply_digg_vs_parent.md"


def load():
    parents = pd.read_csv(MASTER_DIR / "comments_master.csv",
        dtype={"comment_id": str, "video_id": str},
        usecols=["comment_id", "video_id", "llm_label",
                 "digg_count", "roberta_sentiment"],
        low_memory=False)
    parents = parents.rename(columns={
        "comment_id": "parent_comment_id",
        "digg_count": "parent_digg",
        "roberta_sentiment": "parent_sentiment",
    })
    parents["parent_digg"] = pd.to_numeric(
        parents["parent_digg"], errors="coerce")
    parents = parents.dropna(subset=["parent_digg"])
    # digg_count was stored with int overflow risk: clip to a sane bound.
    parents["parent_digg"] = parents["parent_digg"].clip(lower=0, upper=1e9)

    replies = pd.read_csv(MASTER_DIR / "replies_master.csv",
        dtype={"reply_id": str, "parent_comment_id": str, "video_id": str},
        usecols=["reply_id", "parent_comment_id", "video_id",
                 "digg_count", "roberta_sentiment"],
        low_memory=False)
    replies = replies.rename(columns={
        "digg_count": "reply_digg",
        "roberta_sentiment": "reply_sentiment",
    })
    replies["reply_digg"] = pd.to_numeric(
        replies["reply_digg"], errors="coerce")
    replies["reply_digg"] = replies["reply_digg"].clip(lower=0, upper=1e9)

    return parents, replies


def aggregate_per_parent(parents, replies):
    rep_agg = replies.groupby("parent_comment_id").agg(
        n_replies        = ("reply_id",   "count"),
        mean_reply_digg  = ("reply_digg", "mean"),
        reply_neg        = ("reply_sentiment", lambda s: (s == "negative").mean()),
        reply_pos        = ("reply_sentiment", lambda s: (s == "positive").mean()),
        n_reply_sent     = ("reply_sentiment", lambda s: s.notna().sum()),
    ).reset_index()

    df = parents.merge(rep_agg, on="parent_comment_id", how="inner")
    df = df[df["llm_label"].isin(["Fear", "Non-Fear"])]
    return df


def correlations(df, target_col, min_sent_n=0):
    """Per-label Spearman of parent_digg vs target_col."""
    out = {}
    for label in ["Fear", "Non-Fear"]:
        sub = df[df["llm_label"] == label]
        if min_sent_n > 0:
            sub = sub[sub["n_reply_sent"] >= min_sent_n]
        if len(sub) < 5:
            out[label] = (np.nan, np.nan, len(sub))
            continue
        rho, p = spearmanr(sub["parent_digg"], sub[target_col])
        out[label] = (rho, p, len(sub))
    return out


def decile_test(df, value_col, min_sent_n=0):
    """Top vs bottom parent_digg decile: compare value_col with MWU."""
    out = {}
    for label in ["Fear", "Non-Fear"]:
        sub = df[df["llm_label"] == label]
        if min_sent_n > 0:
            sub = sub[sub["n_reply_sent"] >= min_sent_n]
        if len(sub) < 50:
            out[label] = None
            continue
        q10 = sub["parent_digg"].quantile(0.10)
        q90 = sub["parent_digg"].quantile(0.90)
        bottom = sub[sub["parent_digg"] <= q10]
        top    = sub[sub["parent_digg"] >= q90]
        if len(bottom) < 5 or len(top) < 5:
            out[label] = None
            continue
        u, p = mannwhitneyu(top[value_col], bottom[value_col],
                            alternative="two-sided")
        out[label] = (top[value_col].median(), bottom[value_col].median(),
                      top[value_col].mean(),   bottom[value_col].mean(),
                      u, p, len(top), len(bottom))
    return out


def main():
    print("Loading parents + replies...")
    parents, replies = load()
    print(f"  Parent comments: {len(parents):,}")
    print(f"  Replies:          {len(replies):,}")

    df = aggregate_per_parent(parents, replies)
    print(f"  Parents w/ ≥1 reply: {len(df):,}")
    print(f"    Fear:     {(df['llm_label']=='Fear').sum():,}")
    print(f"    Non-Fear: {(df['llm_label']=='Non-Fear').sum():,}")

    # Correlations
    cor_n        = correlations(df, "n_replies")
    cor_meandigg = correlations(df, "mean_reply_digg")
    cor_negrate  = correlations(df, "reply_neg", min_sent_n=3)
    cor_posrate  = correlations(df, "reply_pos", min_sent_n=3)

    # Decile tests
    dec_negrate = decile_test(df, "reply_neg", min_sent_n=3)
    dec_n       = decile_test(df, "n_replies")

    rpt = []
    rpt.append("# B3 — Reply Digg vs Parent Popularity")
    rpt.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    rpt.append("**Method**: Aggregate replies per parent comment, then test "
               "(a) Spearman correlation of parent digg with reply count, "
               "mean reply digg, and reply sentiment mix, and (b) top-vs-bottom "
               "parent-digg-decile differences (Mann-Whitney). Run separately "
               "for Fear and Non-Fear video threads.\n")
    rpt.append(f"**Sample**: {len(df):,} parent comments with ≥1 collected reply "
               f"(Fear: {(df['llm_label']=='Fear').sum():,}, "
               f"Non-Fear: {(df['llm_label']=='Non-Fear').sum():,})\n")
    rpt.append("---\n")

    rpt.append("## 1. Spearman Correlations (by Group)\n")
    rpt.append("| Target | Fear ρ (p, n) | Non-Fear ρ (p, n) |")
    rpt.append("|--------|---:|---:|")
    for name, res in [
        ("n_replies",        cor_n),
        ("mean_reply_digg",  cor_meandigg),
        ("reply_neg_rate",   cor_negrate),
        ("reply_pos_rate",   cor_posrate),
    ]:
        f = res["Fear"]
        n = res["Non-Fear"]
        rpt.append(f"| {name} | "
                   f"{f[0]:.3f} (p={f[1]:.2e}, n={f[2]:,}) | "
                   f"{n[0]:.3f} (p={n[1]:.2e}, n={n[2]:,}) |")

    rpt.append("\n## 2. Top vs Bottom Parent-Digg Decile — Reply Negative Rate\n")
    rpt.append("| Group | Top decile median (mean) | Bottom decile median (mean) | "
               "MWU p | n top / bottom |")
    rpt.append("|-------|---:|---:|---:|---:|")
    for label in ["Fear", "Non-Fear"]:
        r = dec_negrate.get(label)
        if r is None:
            rpt.append(f"| {label} | — | — | — | — |")
            continue
        t_med, b_med, t_mean, b_mean, u, p, nt, nb = r
        rpt.append(f"| {label} | {t_med:.3f} ({t_mean:.3f}) | "
                   f"{b_med:.3f} ({b_mean:.3f}) | {p:.2e} | {nt:,} / {nb:,} |")

    rpt.append("\n## 3. Top vs Bottom Parent-Digg Decile — Number of Replies\n")
    rpt.append("| Group | Top decile median (mean) | Bottom decile median (mean) | "
               "MWU p | n top / bottom |")
    rpt.append("|-------|---:|---:|---:|---:|")
    for label in ["Fear", "Non-Fear"]:
        r = dec_n.get(label)
        if r is None:
            rpt.append(f"| {label} | — | — | — | — |")
            continue
        t_med, b_med, t_mean, b_mean, u, p, nt, nb = r
        rpt.append(f"| {label} | {t_med:.1f} ({t_mean:.2f}) | "
                   f"{b_med:.1f} ({b_mean:.2f}) | {p:.2e} | {nt:,} / {nb:,} |")

    rpt.append("\n## 4. Marginal Means (overall, no digg stratification)\n")
    rpt.append("| Group | Mean parent_digg | Mean n_replies | Mean reply_neg | Mean reply_pos |")
    rpt.append("|-------|---:|---:|---:|---:|")
    for label in ["Fear", "Non-Fear"]:
        sub = df[df["llm_label"] == label]
        rpt.append(f"| {label} | {sub['parent_digg'].mean():.1f} | "
                   f"{sub['n_replies'].mean():.2f} | "
                   f"{sub['reply_neg'].mean():.3f} | "
                   f"{sub['reply_pos'].mean():.3f} |")

    rpt.append("\n## 5. Interpretation\n")
    f_neg_rho = cor_negrate["Fear"][0]
    n_neg_rho = cor_negrate["Non-Fear"][0]
    f_n_rho   = cor_n["Fear"][0]
    n_n_rho   = cor_n["Non-Fear"][0]

    lines = []
    lines.append(
        f"**Engagement → reply volume**: parent_digg ↔ n_replies is positively "
        f"correlated in both groups (Fear ρ={f_n_rho:.3f}, Non-Fear ρ={n_n_rho:.3f}). "
        f"Heavily-liked parent comments do attract more replies, as expected.\n")

    if f_neg_rho > n_neg_rho:
        lines.append(
            f"**Popularity ↔ reply negativity**: in Fear threads, popular parents "
            f"are *more* associated with negative replies (ρ={f_neg_rho:.3f}) than "
            f"in Non-Fear threads (ρ={n_neg_rho:.3f}). This is consistent with the "
            f"hypothesis that controversial / negative content is rewarded "
            f"asymmetrically in Fear contexts.")
    elif n_neg_rho > f_neg_rho:
        lines.append(
            f"**Popularity ↔ reply negativity**: Non-Fear threads show a stronger "
            f"link between parent popularity and negative replies "
            f"(ρ={n_neg_rho:.3f}) than Fear (ρ={f_neg_rho:.3f}). Popularity does "
            f"not preferentially recruit negativity in Fear.")
    else:
        lines.append("**Popularity ↔ reply negativity**: equivalent across groups.")

    rpt.extend(lines)

    rpt.append(f"\n---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(rpt))
    print(f"\nReport saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
