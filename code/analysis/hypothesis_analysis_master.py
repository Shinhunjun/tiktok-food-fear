"""
C1 — Full-scale hypothesis re-verification on the master dataset.

Inputs:
  - data/master/videos_master.csv
  - data/master/comments_master.csv

Outputs:
  - results/hypothesis_analysis_master.md
  - results/tables/c1_engagement_tests_master.csv
  - results/tables/c1_comment_sentiment_master.csv
  - results/tables/c1_temporal_fear_rate_master.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, mannwhitneyu, spearmanr


PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR = PROJECT_ROOT / "data" / "master"
RESULTS_DIR = PROJECT_ROOT / "results"
TABLE_DIR = RESULTS_DIR / "tables"
REPORT_PATH = RESULTS_DIR / "hypothesis_analysis_master.md"


def fmt_p(value: float) -> str:
    if value < 0.001:
        return "p < 0.001"
    return f"p = {value:.4f}"


def cohens_d(a: pd.Series, b: pd.Series) -> float:
    a = a.dropna().astype(float)
    b = b.dropna().astype(float)
    if len(a) < 2 or len(b) < 2:
        return np.nan
    pooled = np.sqrt(
        ((len(a) - 1) * a.std(ddof=1) ** 2 + (len(b) - 1) * b.std(ddof=1) ** 2)
        / (len(a) + len(b) - 2)
    )
    if pooled == 0 or np.isnan(pooled):
        return 0.0
    return (a.mean() - b.mean()) / pooled


def cramers_v(table: pd.DataFrame) -> float:
    chi2, _, _, _ = chi2_contingency(table)
    n = table.to_numpy().sum()
    if n == 0:
        return np.nan
    r, k = table.shape
    return np.sqrt((chi2 / n) / max(min(k - 1, r - 1), 1))


def load_videos() -> pd.DataFrame:
    usecols = [
        "video_id",
        "group",
        "sample_type",
        "year",
        "play_count",
        "digg_count",
        "comment_count",
        "share_count",
        "collect_count",
        "share_rate",
        "comment_rate",
        "digg_rate",
        "collect_rate",
        "llm_label",
    ]
    videos = pd.read_csv(
        MASTER_DIR / "videos_master.csv",
        usecols=usecols,
        dtype={"video_id": str},
        low_memory=False,
    )
    videos = videos[videos["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    for col in [
        "play_count",
        "digg_count",
        "comment_count",
        "share_count",
        "collect_count",
        "share_rate",
        "comment_rate",
        "digg_rate",
        "collect_rate",
        "year",
    ]:
        videos[col] = pd.to_numeric(videos[col], errors="coerce")
    return videos


def load_comments() -> pd.DataFrame:
    usecols = ["comment_id", "video_id", "llm_label", "roberta_sentiment"]
    comments = pd.read_csv(
        MASTER_DIR / "comments_master.csv",
        usecols=usecols,
        dtype={"comment_id": str, "video_id": str},
        low_memory=False,
    )
    comments = comments[comments["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    comments = comments[comments["roberta_sentiment"].isin(["positive", "neutral", "negative"])]
    return comments


def engagement_tests(videos: pd.DataFrame) -> pd.DataFrame:
    metrics = [
        ("play_count", "Views"),
        ("digg_count", "Likes"),
        ("comment_count", "Comments"),
        ("share_count", "Shares"),
        ("collect_count", "Saves"),
        ("digg_rate", "Like rate"),
        ("comment_rate", "Comment rate"),
        ("share_rate", "Share rate"),
        ("collect_rate", "Save rate"),
    ]
    rows = []
    fear = videos[videos["llm_label"] == "Fear"]
    nonfear = videos[videos["llm_label"] == "Non-Fear"]

    for col, label in metrics:
        a = fear[col].dropna()
        b = nonfear[col].dropna()
        if len(a) < 5 or len(b) < 5:
            continue
        u_stat, p_value = mannwhitneyu(a, b, alternative="two-sided")
        rows.append(
            {
                "metric": label,
                "column": col,
                "fear_n": len(a),
                "fear_mean": a.mean(),
                "fear_median": a.median(),
                "nonfear_n": len(b),
                "nonfear_mean": b.mean(),
                "nonfear_median": b.median(),
                "median_ratio_fear_to_nonfear": a.median() / b.median()
                if b.median() != 0
                else np.nan,
                "mann_whitney_u": u_stat,
                "p_value": p_value,
                "cohens_d": cohens_d(a, b),
            }
        )
    return pd.DataFrame(rows)


def sentiment_tests(comments: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    counts = pd.crosstab(comments["llm_label"], comments["roberta_sentiment"])
    counts = counts.reindex(index=["Fear", "Non-Fear"], columns=["positive", "neutral", "negative"], fill_value=0)
    chi2, p_value, dof, _ = chi2_contingency(counts)
    cv = cramers_v(counts)

    rows = []
    for label in ["Fear", "Non-Fear"]:
        row = counts.loc[label]
        total = row.sum()
        rows.append(
            {
                "llm_label": label,
                "positive": row["positive"],
                "neutral": row["neutral"],
                "negative": row["negative"],
                "total": total,
                "positive_pct": row["positive"] / total * 100,
                "neutral_pct": row["neutral"] / total * 100,
                "negative_pct": row["negative"] / total * 100,
            }
        )

    comments = comments.assign(is_negative=(comments["roberta_sentiment"] == "negative").astype(int))
    per_video = (
        comments.groupby(["video_id", "llm_label"])
        .agg(total_comments=("comment_id", "count"), neg_rate=("is_negative", "mean"))
        .reset_index()
    )
    per_video = per_video[per_video["total_comments"] >= 5]

    fear_rates = per_video[per_video["llm_label"] == "Fear"]["neg_rate"]
    nonfear_rates = per_video[per_video["llm_label"] == "Non-Fear"]["neg_rate"]
    u_stat, u_p = mannwhitneyu(fear_rates, nonfear_rates, alternative="two-sided")

    stats = {
        "chi2": chi2,
        "chi2_p": p_value,
        "dof": dof,
        "cramers_v": cv,
        "per_video_u": u_stat,
        "per_video_p": u_p,
        "fear_video_n": len(fear_rates),
        "nonfear_video_n": len(nonfear_rates),
        "fear_neg_rate_mean": fear_rates.mean(),
        "fear_neg_rate_median": fear_rates.median(),
        "nonfear_neg_rate_mean": nonfear_rates.mean(),
        "nonfear_neg_rate_median": nonfear_rates.median(),
    }
    return pd.DataFrame(rows), per_video, stats


def temporal_tests(videos: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    year_df = videos.dropna(subset=["year"]).copy()
    year_df["year"] = year_df["year"].astype(int)
    year_df = year_df[year_df["year"].between(2020, 2026)]

    counts = pd.crosstab(year_df["year"], year_df["llm_label"])
    counts = counts.reindex(columns=["Fear", "Non-Fear"], fill_value=0)
    counts["total"] = counts["Fear"] + counts["Non-Fear"]
    counts["fear_pct"] = counts["Fear"] / counts["total"] * 100
    out = counts.reset_index()

    rho, rho_p = spearmanr(out["year"], out["fear_pct"])
    chi2, chi2_p, dof, _ = chi2_contingency(counts[["Fear", "Non-Fear"]])
    return out, {"rho": rho, "rho_p": rho_p, "chi2": chi2, "chi2_p": chi2_p, "dof": dof}


def write_report(
    videos: pd.DataFrame,
    comments: pd.DataFrame,
    engagement: pd.DataFrame,
    sentiment: pd.DataFrame,
    sentiment_stats: dict,
    temporal: pd.DataFrame,
    temporal_stats: dict,
) -> None:
    lines = []
    lines.append("# C1 Full-Scale Hypothesis Re-Verification")
    lines.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    lines.append("**Dataset**: `data/master/videos_master.csv` + `data/master/comments_master.csv`")
    lines.append("")
    lines.append("## 1. Analysis Sample")
    lines.append("")
    lines.append(f"- Classified videos: {len(videos):,}")
    lines.append(f"- Fear videos: {(videos['llm_label'] == 'Fear').sum():,}")
    lines.append(f"- Non-Fear videos: {(videos['llm_label'] == 'Non-Fear').sum():,}")
    lines.append(f"- Sentiment-labeled comments used: {len(comments):,}")
    lines.append("")

    lines.append("## 2. H1 Engagement")
    lines.append("")
    lines.append("| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value | Cohen's d |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for _, row in engagement.iterrows():
        lines.append(
            f"| {row['metric']} | {row['fear_median']:.4g} | {row['nonfear_median']:.4g} | "
            f"{row['median_ratio_fear_to_nonfear']:.2f}x | {fmt_p(row['p_value'])} | {row['cohens_d']:.3f} |"
        )
    lines.append("")

    lines.append("## 3. H3 Comment Sentiment")
    lines.append("")
    lines.append("| Video label | Positive | Neutral | Negative | Total | Negative % |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for _, row in sentiment.iterrows():
        lines.append(
            f"| {row['llm_label']} | {int(row['positive']):,} | {int(row['neutral']):,} | "
            f"{int(row['negative']):,} | {int(row['total']):,} | {row['negative_pct']:.1f}% |"
        )
    lines.append("")
    lines.append(
        f"Chi-square label x sentiment: χ²={sentiment_stats['chi2']:.2f}, "
        f"df={sentiment_stats['dof']}, {fmt_p(sentiment_stats['chi2_p'])}, "
        f"Cramer's V={sentiment_stats['cramers_v']:.3f}."
    )
    lines.append(
        f"Per-video negative rate (videos with >=5 sentiment-labeled comments): "
        f"Fear mean={sentiment_stats['fear_neg_rate_mean']:.3f}, "
        f"median={sentiment_stats['fear_neg_rate_median']:.3f}, "
        f"n={sentiment_stats['fear_video_n']:,}; "
        f"Non-Fear mean={sentiment_stats['nonfear_neg_rate_mean']:.3f}, "
        f"median={sentiment_stats['nonfear_neg_rate_median']:.3f}, "
        f"n={sentiment_stats['nonfear_video_n']:,}. "
        f"Mann-Whitney U={sentiment_stats['per_video_u']:.0f}, "
        f"{fmt_p(sentiment_stats['per_video_p'])}."
    )
    lines.append("")

    lines.append("## 4. H4 Temporal Fear-Rate Trend")
    lines.append("")
    lines.append("| Year | Fear | Non-Fear | Total | Fear % |")
    lines.append("|---:|---:|---:|---:|---:|")
    for _, row in temporal.iterrows():
        lines.append(
            f"| {int(row['year'])} | {int(row['Fear']):,} | {int(row['Non-Fear']):,} | "
            f"{int(row['total']):,} | {row['fear_pct']:.1f}% |"
        )
    lines.append("")
    lines.append(
        f"Spearman year vs Fear%: ρ={temporal_stats['rho']:.3f}, "
        f"{fmt_p(temporal_stats['rho_p'])}. "
        f"Chi-square year x label: χ²={temporal_stats['chi2']:.2f}, "
        f"df={temporal_stats['dof']}, {fmt_p(temporal_stats['chi2_p'])}."
    )
    lines.append("")

    share_row = engagement[engagement["column"] == "share_rate"].iloc[0]
    comment_row = engagement[engagement["column"] == "comment_rate"].iloc[0]
    lines.append("## 5. Summary")
    lines.append("")
    lines.append(
        f"- H1: Fear videos have a {share_row['median_ratio_fear_to_nonfear']:.2f}x median share-rate ratio "
        f"but a {comment_row['median_ratio_fear_to_nonfear']:.2f}x median comment-rate ratio relative to Non-Fear."
    )
    lines.append(
        f"- H3: Fear comments are more negative at the aggregate level "
        f"({sentiment.loc[sentiment['llm_label'] == 'Fear', 'negative_pct'].iloc[0]:.1f}% vs "
        f"{sentiment.loc[sentiment['llm_label'] == 'Non-Fear', 'negative_pct'].iloc[0]:.1f}%)."
    )
    lines.append(
        f"- H4: Fear prevalence varies significantly by year; the monotonic year correlation is "
        f"ρ={temporal_stats['rho']:.3f}."
    )
    lines.append("")
    lines.append(f"---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.write_text("\n".join(lines))


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)

    videos = load_videos()
    comments = load_comments()

    engagement = engagement_tests(videos)
    sentiment, per_video_sentiment, sentiment_stats = sentiment_tests(comments)
    temporal, temporal_stats = temporal_tests(videos)

    engagement.to_csv(TABLE_DIR / "c1_engagement_tests_master.csv", index=False)
    sentiment.to_csv(TABLE_DIR / "c1_comment_sentiment_master.csv", index=False)
    per_video_sentiment.to_csv(TABLE_DIR / "c1_per_video_negative_rates_master.csv", index=False)
    temporal.to_csv(TABLE_DIR / "c1_temporal_fear_rate_master.csv", index=False)

    write_report(videos, comments, engagement, sentiment, sentiment_stats, temporal, temporal_stats)

    print(f"Videos analyzed: {len(videos):,}")
    print(f"Comments analyzed: {len(comments):,}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
