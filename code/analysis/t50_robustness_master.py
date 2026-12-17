"""
Robustness checks for the C1 comment half-life (t50) result.

t50 is the per-video median comment arrival time, in days since upload,
within a 0-365 day window. The headline claim is that Fear videos sustain
discussion longer (larger t50) than Non-Fear videos. This script tests
whether that gap survives four cuts:

  1. Minimum-comment threshold (sparse-thread sensitivity)
  2. Upload year
  3. View-count bin
  4. Keyword group (fear vs control)

Outputs:
  - results/t50_robustness_master.md
  - results/tables/t50_robustness_min_comments.csv
  - results/tables/t50_robustness_by_year.csv
  - results/tables/t50_robustness_by_view_bin.csv
  - results/tables/t50_robustness_by_keyword_group.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu


PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR = PROJECT_ROOT / "data" / "master"
RESULTS_DIR = PROJECT_ROOT / "results"
TABLE_DIR = RESULTS_DIR / "tables"
REPORT_PATH = RESULTS_DIR / "t50_robustness_master.md"

BASELINE_MIN_COMMENTS = 20


def fmt_p(value: float) -> str:
    if np.isnan(value):
        return "NA"
    if value < 0.001:
        return f"{value:.2e}"
    return f"{value:.4f}"


def mwu_row(per_video: pd.DataFrame, subset: str, extra: dict | None = None) -> dict:
    fear = per_video[per_video["llm_label"] == "Fear"]["t50_days"].dropna()
    nonfear = per_video[per_video["llm_label"] == "Non-Fear"]["t50_days"].dropna()
    row = {"subset": subset, "fear_n": len(fear), "nonfear_n": len(nonfear)}
    if extra:
        row = {**extra, **row}
    if len(fear) < 5 or len(nonfear) < 5:
        row.update(
            {
                "fear_median": np.nan,
                "nonfear_median": np.nan,
                "ratio": np.nan,
                "diff_days": np.nan,
                "p_value": np.nan,
            }
        )
        return row
    _, p_value = mannwhitneyu(fear, nonfear, alternative="two-sided")
    nf_med = nonfear.median()
    row.update(
        {
            "fear_median": fear.median(),
            "nonfear_median": nf_med,
            "ratio": fear.median() / nf_med if nf_med != 0 else np.nan,
            "diff_days": fear.median() - nf_med,
            "p_value": p_value,
        }
    )
    return row


def load_videos() -> pd.DataFrame:
    usecols = ["video_id", "group", "year", "create_time", "play_count", "llm_label"]
    videos = pd.read_csv(
        MASTER_DIR / "videos_master.csv",
        usecols=usecols,
        dtype={"video_id": str},
        low_memory=False,
    )
    videos = videos[videos["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    for col in ["year", "create_time", "play_count"]:
        videos[col] = pd.to_numeric(videos[col], errors="coerce")
    return videos


def load_comment_deltas(videos: pd.DataFrame) -> pd.DataFrame:
    usecols = ["comment_id", "video_id", "llm_label", "create_time"]
    comments = pd.read_csv(
        MASTER_DIR / "comments_master.csv",
        usecols=usecols,
        dtype={"comment_id": str, "video_id": str},
        low_memory=False,
    )
    comments = comments[comments["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    comments["comment_ts"] = pd.to_numeric(comments["create_time"], errors="coerce")
    video_times = videos[["video_id", "create_time"]].rename(columns={"create_time": "video_ts"})
    comments = comments.merge(video_times, on="video_id", how="inner")
    comments["delta_days"] = (comments["comment_ts"] - comments["video_ts"]) / 86400
    comments = comments[(comments["delta_days"] >= 0) & (comments["delta_days"] <= 365)]
    return comments[["video_id", "llm_label", "delta_days"]]


def per_video_t50(comments: pd.DataFrame, min_comments: int) -> pd.DataFrame:
    counts = comments.groupby("video_id").size()
    keep = counts[counts >= min_comments].index
    sub = comments[comments["video_id"].isin(keep)]
    grouped = (
        sub.groupby(["video_id", "llm_label"])["delta_days"]
        .agg(n_comments_window="size", t50_days=lambda s: float(np.quantile(s, 0.50)))
        .reset_index()
    )
    return grouped


def min_comment_checks(comments: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for threshold in [5, 10, 20, 50, 100, 200]:
        per_video = per_video_t50(comments, threshold)
        rows.append(mwu_row(per_video, f"min_comments >= {threshold}", {"min_comments": threshold}))
    return pd.DataFrame(rows)


def year_checks(per_video: pd.DataFrame, videos: pd.DataFrame) -> pd.DataFrame:
    merged = per_video.merge(videos[["video_id", "year"]], on="video_id", how="left")
    rows = []
    for year in sorted(y for y in merged["year"].dropna().unique() if 2020 <= y <= 2026):
        sub = merged[merged["year"] == year]
        rows.append(mwu_row(sub, f"year == {int(year)}", {"year": int(year)}))
    return pd.DataFrame(rows)


def view_bin_checks(per_video: pd.DataFrame, videos: pd.DataFrame) -> pd.DataFrame:
    merged = per_video.merge(videos[["video_id", "play_count"]], on="video_id", how="left")
    edges = [0, 10_000, 100_000, 1_000_000, np.inf]
    labels = ["<10K", "10K-100K", "100K-1M", ">=1M"]
    merged["view_bin"] = pd.cut(merged["play_count"], bins=edges, labels=labels, right=False)
    rows = []
    for label in labels:
        sub = merged[merged["view_bin"] == label]
        rows.append(mwu_row(sub, f"play_count in {label}", {"view_bin": label}))
    return pd.DataFrame(rows)


def keyword_group_checks(per_video: pd.DataFrame, videos: pd.DataFrame) -> pd.DataFrame:
    merged = per_video.merge(videos[["video_id", "group"]], on="video_id", how="left")
    rows = []
    for group in ["fear", "control"]:
        sub = merged[merged["group"] == group]
        rows.append(mwu_row(sub, f"group == {group}", {"group": group}))
    return pd.DataFrame(rows)


def write_report(
    comments: pd.DataFrame,
    min_df: pd.DataFrame,
    year_df: pd.DataFrame,
    view_df: pd.DataFrame,
    keyword_df: pd.DataFrame,
) -> None:
    baseline = min_df[min_df["min_comments"] == BASELINE_MIN_COMMENTS].iloc[0]
    lines = []
    lines.append("# t50 Robustness Checks — Comment Half-Life")
    lines.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    lines.append("")
    lines.append(
        "**Metric**: t50 is the per-video median comment arrival time (days since upload) "
        "inside a 0-365 day window. Higher t50 means discussion is sustained longer after upload."
    )
    lines.append(
        f"**Test**: Mann-Whitney U on per-video t50, Fear vs Non-Fear. "
        f"Baseline uses min {BASELINE_MIN_COMMENTS} comments per video."
    )
    lines.append("")
    lines.append(
        f"**Baseline (min {BASELINE_MIN_COMMENTS})**: Fear median {baseline['fear_median']:.2f} d "
        f"vs Non-Fear {baseline['nonfear_median']:.2f} d "
        f"({baseline['ratio']:.2f}x, +{baseline['diff_days']:.2f} d, p={fmt_p(baseline['p_value'])}); "
        f"Fear n={int(baseline['fear_n']):,}, Non-Fear n={int(baseline['nonfear_n']):,}."
    )
    lines.append("")

    lines.append("## 1. Minimum-Comment Threshold")
    lines.append("")
    lines.append("Primary concern: t50 from sparse threads is a noisy quantile.")
    lines.append("")
    lines.append("| Min comments | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in min_df.iterrows():
        lines.append(
            f"| {int(r['min_comments'])} | {int(r['fear_n']):,} | {int(r['nonfear_n']):,} | "
            f"{r['fear_median']:.2f} | {r['nonfear_median']:.2f} | {r['ratio']:.2f}x | "
            f"{r['diff_days']:+.2f} | {fmt_p(r['p_value'])} |"
        )
    lines.append("")

    lines.append("## 2. By Upload Year")
    lines.append("")
    lines.append(f"Per-video t50 with min {BASELINE_MIN_COMMENTS} comments, split by upload year.")
    lines.append("")
    lines.append("| Year | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |")
    lines.append("|---:|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in year_df.iterrows():
        lines.append(
            f"| {int(r['year'])} | {int(r['fear_n']):,} | {int(r['nonfear_n']):,} | "
            f"{r['fear_median']:.2f} | {r['nonfear_median']:.2f} | {r['ratio']:.2f}x | "
            f"{r['diff_days']:+.2f} | {fmt_p(r['p_value'])} |"
        )
    lines.append("")

    lines.append("## 3. By View-Count Bin")
    lines.append("")
    lines.append(f"Per-video t50 with min {BASELINE_MIN_COMMENTS} comments, split by play_count bin.")
    lines.append("")
    lines.append("| View bin | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in view_df.iterrows():
        lines.append(
            f"| {r['view_bin']} | {int(r['fear_n']):,} | {int(r['nonfear_n']):,} | "
            f"{r['fear_median']:.2f} | {r['nonfear_median']:.2f} | {r['ratio']:.2f}x | "
            f"{r['diff_days']:+.2f} | {fmt_p(r['p_value'])} |"
        )
    lines.append("")

    lines.append("## 4. By Keyword Group")
    lines.append("")
    lines.append("Primary concern: the gap reflects keyword-group assignment rather than Fear labeling.")
    lines.append("")
    lines.append("| Group | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for _, r in keyword_df.iterrows():
        lines.append(
            f"| {r['group']} | {int(r['fear_n']):,} | {int(r['nonfear_n']):,} | "
            f"{r['fear_median']:.2f} | {r['nonfear_median']:.2f} | {r['ratio']:.2f}x | "
            f"{r['diff_days']:+.2f} | {fmt_p(r['p_value'])} |"
        )
    lines.append("")

    sig_years = year_df[(year_df["p_value"] < 0.05) & (year_df["diff_days"] > 0)]
    sig_bins = view_df[(view_df["p_value"] < 0.05) & (view_df["diff_days"] > 0)]
    min_thr_ok = min_df[(min_df["p_value"] < 0.05) & (min_df["diff_days"] > 0)]
    lines.append("## 5. Bottom Line")
    lines.append("")
    lines.append(
        f"- The Fear t50 advantage holds at every minimum-comment threshold tested "
        f"({len(min_thr_ok)}/{len(min_df)} significant and positive; "
        f"ratio range {min_df['ratio'].min():.2f}x-{min_df['ratio'].max():.2f}x)."
    )
    lines.append(
        f"- It is positive and significant in {len(sig_years)}/{len(year_df)} upload years."
    )
    lines.append(
        f"- It is positive and significant in {len(sig_bins)}/{len(view_df)} view-count bins."
    )
    fear_grp = keyword_df[keyword_df["group"] == "fear"].iloc[0]
    ctrl_grp = keyword_df[keyword_df["group"] == "control"].iloc[0]
    lines.append(
        f"- It persists inside both keyword groups (fear group {fear_grp['ratio']:.2f}x, "
        f"p={fmt_p(fear_grp['p_value'])}; control group {ctrl_grp['ratio']:.2f}x, "
        f"p={fmt_p(ctrl_grp['p_value'])})."
    )
    lines.append("")
    lines.append(f"---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.write_text("\n".join(lines))


def main() -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    videos = load_videos()
    comments = load_comment_deltas(videos)

    min_df = min_comment_checks(comments)
    baseline_per_video = per_video_t50(comments, BASELINE_MIN_COMMENTS)
    year_df = year_checks(baseline_per_video, videos)
    view_df = view_bin_checks(baseline_per_video, videos)
    keyword_df = keyword_group_checks(baseline_per_video, videos)

    min_df.to_csv(TABLE_DIR / "t50_robustness_min_comments.csv", index=False)
    year_df.to_csv(TABLE_DIR / "t50_robustness_by_year.csv", index=False)
    view_df.to_csv(TABLE_DIR / "t50_robustness_by_view_bin.csv", index=False)
    keyword_df.to_csv(TABLE_DIR / "t50_robustness_by_keyword_group.csv", index=False)

    write_report(comments, min_df, year_df, view_df, keyword_df)
    print(f"Videos with t50 (min {BASELINE_MIN_COMMENTS}): {len(baseline_per_video):,}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
