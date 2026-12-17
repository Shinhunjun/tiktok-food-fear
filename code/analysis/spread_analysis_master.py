"""
C2 — Cinelli-style spread re-verification on the master dataset.

Inputs:
  - data/master/videos_master.csv
  - data/master/comments_master.csv

Outputs:
  - results/spread_analysis_master.md
  - results/tables/c2_engagement_rates_master.csv
  - results/tables/c2_comment_velocity_master.csv
  - results/tables/c2_growth_rates_master.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import curve_fit


PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR = PROJECT_ROOT / "data" / "master"
RESULTS_DIR = PROJECT_ROOT / "results"
TABLE_DIR = RESULTS_DIR / "tables"
REPORT_PATH = RESULTS_DIR / "spread_analysis_master.md"


def fmt_p(value: float) -> str:
    if np.isnan(value):
        return "NA"
    if value < 0.001:
        return f"{value:.2e}"
    return f"{value:.4f}"


def exp_growth(t, a, r):
    return a * np.exp(r * t)


def fit_growth(series: pd.Series) -> float:
    cumsum = series.fillna(0).cumsum().to_numpy(dtype=float)
    if len(cumsum) < 3 or cumsum[-1] <= 0:
        return np.nan
    t = np.arange(len(cumsum), dtype=float)
    try:
        params, _ = curve_fit(exp_growth, t, cumsum, p0=[max(cumsum[0], 1), 0.05], maxfev=5000)
        return params[1]
    except Exception:
        return np.nan


def mwu_row(fear: pd.Series, nonfear: pd.Series, metric: str) -> dict:
    fear = fear.dropna()
    nonfear = nonfear.dropna()
    u_stat, p_value = stats.mannwhitneyu(fear, nonfear, alternative="two-sided")
    return {
        "metric": metric,
        "fear_n": len(fear),
        "fear_median": fear.median(),
        "fear_mean": fear.mean(),
        "nonfear_n": len(nonfear),
        "nonfear_median": nonfear.median(),
        "nonfear_mean": nonfear.mean(),
        "fear_to_nonfear_median_ratio": fear.median() / nonfear.median()
        if nonfear.median() != 0
        else np.nan,
        "mann_whitney_u": u_stat,
        "p_value": p_value,
    }


def load_videos() -> pd.DataFrame:
    usecols = [
        "video_id",
        "year",
        "create_time",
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
    for col in usecols:
        if col not in {"video_id", "llm_label"}:
            videos[col] = pd.to_numeric(videos[col], errors="coerce")
    videos["video_dt"] = pd.to_datetime(videos["create_time"], unit="s", errors="coerce")
    videos["year_month"] = videos["video_dt"].dt.to_period("M")
    return videos


def load_comments(video_times: pd.DataFrame) -> pd.DataFrame:
    usecols = ["comment_id", "video_id", "llm_label", "create_time"]
    comments = pd.read_csv(
        MASTER_DIR / "comments_master.csv",
        usecols=usecols,
        dtype={"comment_id": str, "video_id": str},
        low_memory=False,
    )
    comments = comments[comments["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    comments["comment_ts"] = pd.to_numeric(comments["create_time"], errors="coerce")
    comments = comments.merge(video_times, on="video_id", how="inner")
    comments["delta_days"] = (comments["comment_ts"] - comments["video_ts"]) / 86400
    comments = comments[(comments["delta_days"] >= 0) & (comments["delta_days"] <= 365)]
    return comments


def engagement_and_rates(videos: pd.DataFrame) -> pd.DataFrame:
    metrics = [
        "play_count",
        "digg_count",
        "comment_count",
        "share_count",
        "collect_count",
        "share_rate",
        "comment_rate",
        "digg_rate",
        "collect_rate",
    ]
    rows = []
    fear = videos[videos["llm_label"] == "Fear"]
    nonfear = videos[videos["llm_label"] == "Non-Fear"]
    for metric in metrics:
        rows.append(mwu_row(fear[metric], nonfear[metric], metric))
    return pd.DataFrame(rows)


def comment_velocity(comments: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    eligible = comments.groupby(["video_id", "llm_label"]).filter(lambda x: len(x) >= 5)

    rows = []
    for (video_id, label), group in eligible.groupby(["video_id", "llm_label"]):
        times = np.sort(group["delta_days"].to_numpy(dtype=float))
        rows.append(
            {
                "video_id": video_id,
                "llm_label": label,
                "n_comments": len(times),
                "t25_days": np.quantile(times, 0.25),
                "t50_days": np.quantile(times, 0.50),
                "t75_days": np.quantile(times, 0.75),
                "t90_days": np.quantile(times, 0.90),
                "mean_arrival_days": times.mean(),
            }
        )
    per_video = pd.DataFrame(rows)

    stat_rows = []
    fear = per_video[per_video["llm_label"] == "Fear"]
    nonfear = per_video[per_video["llm_label"] == "Non-Fear"]
    for metric in ["t25_days", "t50_days", "t75_days", "t90_days", "mean_arrival_days"]:
        stat_rows.append(mwu_row(fear[metric], nonfear[metric], metric))
    return per_video, pd.DataFrame(stat_rows)


def growth_rates(videos: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for metric in ["play_count", "share_count", "comment_count", "collect_count"]:
        row = {"metric": metric}
        for label in ["Fear", "Non-Fear"]:
            monthly = (
                videos[videos["llm_label"] == label]
                .groupby("year_month")[metric]
                .sum()
                .sort_index()
            )
            row[label] = fit_growth(monthly)
        row["fear_minus_nonfear"] = row["Fear"] - row["Non-Fear"]
        rows.append(row)
    return pd.DataFrame(rows)


def monthly_volume(videos: pd.DataFrame) -> pd.DataFrame:
    counts = pd.crosstab(videos["year_month"], videos["llm_label"])
    counts = counts.reindex(columns=["Fear", "Non-Fear"], fill_value=0)
    counts["total"] = counts["Fear"] + counts["Non-Fear"]
    counts["fear_pct"] = counts["Fear"] / counts["total"] * 100
    return counts.reset_index().tail(24)


def write_report(
    videos: pd.DataFrame,
    comments: pd.DataFrame,
    engagement: pd.DataFrame,
    velocity_stats: pd.DataFrame,
    growth: pd.DataFrame,
    monthly: pd.DataFrame,
) -> None:
    lines = []
    lines.append("# C2 Spread Analysis Re-Verification")
    lines.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    lines.append("**Dataset**: `data/master/videos_master.csv` + `data/master/comments_master.csv`")
    lines.append("")
    lines.append(f"**Videos**: Fear={(videos['llm_label'] == 'Fear').sum():,} / Non-Fear={(videos['llm_label'] == 'Non-Fear').sum():,}")
    lines.append(f"**Comments in velocity window**: Fear={(comments['llm_label'] == 'Fear').sum():,} / Non-Fear={(comments['llm_label'] == 'Non-Fear').sum():,}")
    lines.append("")

    lines.append("## 1. Engagement and Play-Normalized Rates")
    lines.append("")
    lines.append("| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value |")
    lines.append("|---|---:|---:|---:|---:|")
    for _, row in engagement.iterrows():
        lines.append(
            f"| {row['metric']} | {row['fear_median']:.4g} | {row['nonfear_median']:.4g} | "
            f"{row['fear_to_nonfear_median_ratio']:.2f}x | {fmt_p(row['p_value'])} |"
        )
    lines.append("")

    lines.append("## 2. Comment Velocity")
    lines.append("")
    lines.append("Videos with at least 5 comments; times are days from video upload.")
    lines.append("")
    lines.append("| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value |")
    lines.append("|---|---:|---:|---:|---:|")
    for _, row in velocity_stats.iterrows():
        lines.append(
            f"| {row['metric']} | {row['fear_median']:.3g} | {row['nonfear_median']:.3g} | "
            f"{row['fear_to_nonfear_median_ratio']:.2f}x | {fmt_p(row['p_value'])} |"
        )
    lines.append("")

    lines.append("## 3. Cumulative Growth Rates")
    lines.append("")
    lines.append("Monthly cumulative sums fitted to `A * exp(r * t)`.")
    lines.append("")
    lines.append("| Metric | Fear r | Non-Fear r | Fear - Non-Fear |")
    lines.append("|---|---:|---:|---:|")
    for _, row in growth.iterrows():
        lines.append(f"| {row['metric']} | {row['Fear']:.4f} | {row['Non-Fear']:.4f} | {row['fear_minus_nonfear']:+.4f} |")
    lines.append("")

    lines.append("## 4. Monthly Volume, Last 24 Months")
    lines.append("")
    lines.append("| Month | Fear | Non-Fear | Fear % |")
    lines.append("|---|---:|---:|---:|")
    for _, row in monthly.iterrows():
        lines.append(
            f"| {row['year_month']} | {int(row['Fear']):,} | {int(row['Non-Fear']):,} | {row['fear_pct']:.1f}% |"
        )
    lines.append("")

    share = engagement[engagement["metric"] == "share_rate"].iloc[0]
    half_life = velocity_stats[velocity_stats["metric"] == "t50_days"].iloc[0]
    lines.append("## 5. Summary")
    lines.append("")
    lines.append(
        f"- Fear share rate remains higher: median {share['fear_median']:.5f} vs "
        f"{share['nonfear_median']:.5f} ({share['fear_to_nonfear_median_ratio']:.2f}x)."
    )
    lines.append(
        f"- Fear comment half-life remains slower/sustained: median {half_life['fear_median']:.2f} days vs "
        f"{half_life['nonfear_median']:.2f} days ({half_life['fear_to_nonfear_median_ratio']:.2f}x)."
    )
    play_growth = growth[growth["metric"] == "play_count"].iloc[0]
    lines.append(
        f"- Cumulative play growth r: Fear={play_growth['Fear']:.4f}, "
        f"Non-Fear={play_growth['Non-Fear']:.4f}."
    )
    lines.append("")
    lines.append(f"---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.write_text("\n".join(lines))


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    videos = load_videos()
    comments = load_comments(videos[["video_id", "create_time"]].rename(columns={"create_time": "video_ts"}))

    engagement = engagement_and_rates(videos)
    per_video_velocity, velocity_stats = comment_velocity(comments)
    growth = growth_rates(videos)
    monthly = monthly_volume(videos)

    engagement.to_csv(TABLE_DIR / "c2_engagement_rates_master.csv", index=False)
    per_video_velocity.to_csv(TABLE_DIR / "c2_per_video_comment_velocity_master.csv", index=False)
    velocity_stats.to_csv(TABLE_DIR / "c2_comment_velocity_master.csv", index=False)
    growth.to_csv(TABLE_DIR / "c2_growth_rates_master.csv", index=False)
    monthly.to_csv(TABLE_DIR / "c2_monthly_volume_master.csv", index=False)

    write_report(videos, comments, engagement, velocity_stats, growth, monthly)
    print(f"Videos analyzed: {len(videos):,}")
    print(f"Comments analyzed for velocity: {len(comments):,}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
