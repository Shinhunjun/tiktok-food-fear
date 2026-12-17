"""
B1 — Temporal Comment Cascade

For each video, compute the distribution of comment arrival times (relative to
video upload). Compare cumulative arrival curves between Fear and Non-Fear:
do Fear threads show a delayed / sustained pattern vs. Non-Fear's
spike-and-fade?

Inputs:
  - data/master/videos_master.csv  (video_id, create_time, llm_label)
  - data/master/comments_master.csv (video_id, create_time)

Outputs:
  - results/b1_temporal_cascade.md
  - results/figures/b1_cumulative_arrival.png
  - results/figures/b1_hazard.png
"""

import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import mannwhitneyu

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR   = PROJECT_ROOT / "data" / "master"
REPORT_PATH  = PROJECT_ROOT / "results" / "b1_temporal_cascade.md"
FIG_DIR      = PROJECT_ROOT / "results" / "figures"

# Bound the lookback window so a few outlier-old comments don't distort curves.
WINDOW_DAYS    = 30
MIN_COMMENTS   = 20  # per video, to compute meaningful percentiles


def load():
    videos = pd.read_csv(MASTER_DIR / "videos_master.csv",
        dtype={"video_id": str}, low_memory=False,
        usecols=["video_id", "create_time", "llm_label"])
    videos = videos[videos["llm_label"].isin(["Fear", "Non-Fear"])].copy()
    videos["video_create_time"] = pd.to_datetime(
        pd.to_numeric(videos["create_time"], errors="coerce"),
        unit="s", errors="coerce", utc=True)
    videos = videos.dropna(subset=["video_create_time"])
    videos = videos[["video_id", "llm_label", "video_create_time"]]

    comments = pd.read_csv(MASTER_DIR / "comments_master.csv",
        dtype={"comment_id": str, "video_id": str}, low_memory=False,
        usecols=["comment_id", "video_id", "create_time"])
    comments["comment_create_time"] = pd.to_datetime(
        pd.to_numeric(comments["create_time"], errors="coerce"),
        unit="s", errors="coerce", utc=True)
    comments = comments.dropna(subset=["comment_create_time"])

    df = comments.merge(videos, on="video_id", how="inner")
    df["delta_hours"] = (
        df["comment_create_time"] - df["video_create_time"]
    ).dt.total_seconds() / 3600.0

    df = df[(df["delta_hours"] >= 0) & (df["delta_hours"] <= WINDOW_DAYS * 24)]
    return df, videos


def per_video_percentiles(df):
    """Per video, return time (hours) at which the kth percentile of comments arrived."""
    pcts = [10, 25, 50, 75, 90]
    rows = []
    for vid, sub in df.groupby("video_id"):
        if len(sub) < MIN_COMMENTS:
            continue
        deltas = sub["delta_hours"].values
        q = np.percentile(deltas, pcts)
        rows.append({
            "video_id": vid,
            "llm_label": sub["llm_label"].iloc[0],
            "n_comments_window": len(sub),
            **{f"p{p}_hours": q[i] for i, p in enumerate(pcts)},
        })
    return pd.DataFrame(rows), pcts


def cumulative_curve(df, label, hours_grid):
    """Average cumulative-share curve across videos for a label."""
    sub = df[df["llm_label"] == label]
    # Per video, sort by delta and compute share at each grid point
    per_vid = []
    for vid, vsub in sub.groupby("video_id"):
        if len(vsub) < MIN_COMMENTS:
            continue
        sorted_d = np.sort(vsub["delta_hours"].values)
        n = len(sorted_d)
        # share = (# comments with delta <= h) / n
        shares = np.searchsorted(sorted_d, hours_grid, side="right") / n
        per_vid.append(shares)
    arr = np.vstack(per_vid)
    return arr.mean(axis=0), arr.shape[0]


def plot_cumulative(df):
    hours_grid = np.linspace(0, WINDOW_DAYS * 24, 200)
    fear_curve, nf_n  = cumulative_curve(df, "Fear", hours_grid)
    nfear_curve, f_n  = cumulative_curve(df, "Non-Fear", hours_grid)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(hours_grid / 24, fear_curve, label=f"Fear (n={nf_n} videos)",
            color="#c0392b", lw=2)
    ax.plot(hours_grid / 24, nfear_curve, label=f"Non-Fear (n={f_n} videos)",
            color="#2980b9", lw=2)
    ax.set_xlabel("Days since video upload")
    ax.set_ylabel("Mean cumulative share of comments")
    ax.set_title("B1 — Cumulative Comment Arrival (avg across videos)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG_DIR / "b1_cumulative_arrival.png", dpi=120)
    plt.close(fig)
    return hours_grid, fear_curve, nfear_curve, nf_n, f_n


def plot_hazard(df):
    """Comment-arrival rate per hour, normalized to per-video share."""
    bins = np.arange(0, WINDOW_DAYS * 24 + 1, 6)  # 6-hour bins
    centers = (bins[:-1] + bins[1:]) / 2
    fig, ax = plt.subplots(figsize=(8, 5))
    for label, color in [("Fear", "#c0392b"), ("Non-Fear", "#2980b9")]:
        sub = df[df["llm_label"] == label]
        per_vid = []
        for vid, vsub in sub.groupby("video_id"):
            if len(vsub) < MIN_COMMENTS:
                continue
            counts, _ = np.histogram(vsub["delta_hours"].values, bins=bins)
            per_vid.append(counts / counts.sum())
        arr = np.vstack(per_vid)
        ax.plot(centers / 24, arr.mean(axis=0), label=f"{label} (n={arr.shape[0]})",
                color=color, lw=2)
    ax.set_xlabel("Days since video upload")
    ax.set_ylabel("Mean share of comments per 6h bin")
    ax.set_title("B1 — Comment Arrival Hazard (avg across videos)")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "b1_hazard.png", dpi=120)
    plt.close(fig)


def main():
    print("Loading data...")
    df, videos = load()
    print(f"  Videos with valid timestamps: {videos['video_id'].nunique():,}")
    print(f"  Comment-rows in window (≤{WINDOW_DAYS}d): {len(df):,}")

    print("Computing per-video percentiles...")
    pct_df, pcts = per_video_percentiles(df)
    print(f"  Videos with ≥{MIN_COMMENTS} comments: {len(pct_df):,}")
    print(f"    Fear:     {(pct_df['llm_label']=='Fear').sum():,}")
    print(f"    Non-Fear: {(pct_df['llm_label']=='Non-Fear').sum():,}")

    fear_pct = pct_df[pct_df["llm_label"] == "Fear"]
    nf_pct   = pct_df[pct_df["llm_label"] == "Non-Fear"]

    # Mann-Whitney on each percentile
    mw_results = {}
    for p in pcts:
        col = f"p{p}_hours"
        u, pv = mannwhitneyu(fear_pct[col], nf_pct[col], alternative="two-sided")
        mw_results[p] = (u, pv,
                         fear_pct[col].median(), nf_pct[col].median(),
                         fear_pct[col].mean(),   nf_pct[col].mean())

    print("Plotting cumulative curve...")
    hours_grid, fear_curve, nfear_curve, fear_n, nf_n = plot_cumulative(df)
    print("Plotting hazard...")
    plot_hazard(df)

    # Find share-at-24h and share-at-7d for tabular reporting
    def share_at(hours, curve):
        idx = np.argmin(np.abs(hours_grid - hours))
        return curve[idx]
    snap_hours = [6, 24, 72, 168, 720]  # 6h, 1d, 3d, 7d, 30d

    rpt = []
    rpt.append("# B1 — Temporal Comment Cascade")
    rpt.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    rpt.append(f"**Method**: For each video with ≥{MIN_COMMENTS} comments arriving "
               f"within {WINDOW_DAYS} days of upload, compute the time-to-kth-percentile "
               f"of comment arrival. Compare distributions between Fear and Non-Fear "
               f"using Mann-Whitney U.\n")
    rpt.append(f"**Sample**: Fear {fear_n:,} videos, Non-Fear {nf_n:,} videos\n")
    rpt.append("---\n")

    rpt.append("## 1. Cumulative Arrival Snapshot\n")
    rpt.append("Mean share of a video's comments that have arrived by time t (averaged across videos).\n")
    rpt.append("| Time after upload | Fear | Non-Fear | Δ (Fear − NF) |")
    rpt.append("|---|---:|---:|---:|")
    for h in snap_hours:
        f_share = share_at(h, fear_curve)
        n_share = share_at(h, nfear_curve)
        label = (f"{h}h" if h < 48 else f"{h//24}d")
        rpt.append(f"| {label} | {f_share:.3f} | {n_share:.3f} | "
                   f"{f_share - n_share:+.3f} |")

    rpt.append("\n## 2. Per-Video Time-to-Percentile (hours)\n")
    rpt.append("Median (mean) hours from upload at which the kth comment arrived, per video.\n")
    rpt.append("| Percentile | Fear median (mean) | Non-Fear median (mean) | MWU p |")
    rpt.append("|---|---:|---:|---:|")
    for p in pcts:
        u, pv, f_med, n_med, f_mean, n_mean = mw_results[p]
        rpt.append(f"| p{p} | {f_med:.1f} ({f_mean:.1f}) | "
                   f"{n_med:.1f} ({n_mean:.1f}) | {pv:.2e} |")

    rpt.append("\n## 3. Figures\n")
    rpt.append("- `figures/b1_cumulative_arrival.png` — average cumulative share over time")
    rpt.append("- `figures/b1_hazard.png` — average per-bin share (arrival hazard)\n")

    rpt.append("## 4. Interpretation\n")
    # Direction at p50: which group reaches median later?
    f_med_50 = mw_results[50][2]
    n_med_50 = mw_results[50][3]
    if f_med_50 > n_med_50:
        direction = (f"Fear videos reach their 50th-percentile comment later "
                     f"(median {f_med_50:.1f}h) than Non-Fear ({n_med_50:.1f}h), "
                     f"consistent with a more *sustained* arrival pattern.")
    elif f_med_50 < n_med_50:
        direction = (f"Fear videos reach their 50th-percentile comment earlier "
                     f"(median {f_med_50:.1f}h) than Non-Fear ({n_med_50:.1f}h), "
                     f"consistent with a sharper *spike-and-fade* in Fear.")
    else:
        direction = "Median-arrival times are equal across groups."
    rpt.append(direction)

    rpt.append(f"\n---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(rpt))
    print(f"\nReport saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
