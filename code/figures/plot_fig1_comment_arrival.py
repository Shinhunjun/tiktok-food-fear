"""Generate the teaser figure: cumulative comment arrival for Fear vs. Non-Fear videos.

For each video, compute the share of its comments that arrived within x days of
upload (0-365 day window), then average across videos per group with a 95%
video-level bootstrap band. Videos are kept only if they:
  - have >= 5 comments in the window (same rule as the t50 analysis),
  - were >= 365 days old at comment collection (no right-censoring),
  - did not hit the ~500-comment collection cap.

Outputs:
  tiktok-fear-paper/figures/fig_arrival.{png,pdf}
  results/tables/fig1_comment_arrival_curve.csv
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

COMMENTS = "data/master/comments_master.csv"
VIDEOS = "data/master/videos_master.csv"
OUT = "figures/fig_arrival"
TABLE = "results/tables/fig1_comment_arrival_curve.csv"

GROUPS = ["Fear", "Non-Fear"]
COLORS = {"Fear": "#c0392b", "Non-Fear": "#2c6fbb"}  # matches fig_c1
CAP = 500
GRID = np.logspace(-2, np.log10(365), 200)
RNG = np.random.default_rng(0)


def load():
    c = pd.read_csv(COMMENTS, usecols=["video_id", "create_time", "collected_at"],
                    dtype={"video_id": str}, low_memory=False)
    v = pd.read_csv(VIDEOS, usecols=["video_id", "create_time", "llm_label"],
                    dtype={"video_id": str}, low_memory=False)
    v = v[v["llm_label"].isin(GROUPS)].rename(columns={"create_time": "video_ts"})

    n_collected = c.groupby("video_id").size()
    collected = pd.to_datetime(c["collected_at"], format="mixed", errors="coerce").groupby(c["video_id"]).min()
    v["n_collected"] = v["video_id"].map(n_collected)
    v["age_days"] = (v["video_id"].map(collected) - pd.to_datetime(v["video_ts"], unit="s")).dt.days
    v = v[(v["age_days"] >= 365) & (v["n_collected"] < CAP)]

    c = c.merge(v[["video_id", "video_ts", "llm_label"]], on="video_id")
    c["delta"] = (pd.to_numeric(c["create_time"], errors="coerce") - c["video_ts"]) / 86400
    c = c[(c["delta"] >= 0) & (c["delta"] <= 365)]
    return c.groupby("video_id").filter(lambda x: len(x) >= 5)


def per_video_curves(c):
    curves, t50 = {}, {}
    for g in GROUPS:
        rows, meds = [], []
        for _, d in c[c["llm_label"] == g].groupby("video_id"):
            t = np.sort(d["delta"].to_numpy())
            rows.append(np.searchsorted(t, GRID, side="right") / len(t))
            meds.append(np.median(t))
        curves[g], t50[g] = np.vstack(rows), np.median(meds)
    return curves, t50


def bootstrap_band(m, n_boot=1000):
    idx = RNG.integers(0, len(m), size=(n_boot, len(m)))
    means = np.stack([m[i].mean(axis=0) for i in idx])
    return np.percentile(means, [2.5, 97.5], axis=0)


def main():
    curves, t50 = per_video_curves(load())

    plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    table = {"days": GRID}
    for g in GROUPS:
        mean = curves[g].mean(axis=0)
        lo, hi = bootstrap_band(curves[g])
        table.update({f"{g}_mean": mean, f"{g}_lo": lo, f"{g}_hi": hi})
        ax.fill_between(GRID, lo, hi, color=COLORS[g], alpha=0.18, linewidth=0)
        ax.plot(GRID, mean, color=COLORS[g], linewidth=1.8,
                label=f"{g} (n={len(curves[g]):,}; median $t_{{50}}$={t50[g]:.2f} d)")
        ax.axvline(t50[g], color=COLORS[g], linestyle=":", linewidth=1)

    for x in (1, 7, 30):
        i = np.searchsorted(GRID, x)
        print(f"day {x:>3}: " + ", ".join(f"{g} {table[f'{g}_mean'][i]:.1%}" for g in GROUPS))

    ax.set_xscale("log")
    ax.set_xlim(GRID[0], 365)
    ax.set_ylim(0, 1)
    ax.set_xticks([0.01, 0.1, 1, 7, 30, 365])
    ax.set_xticklabels(["15 min", "2.4 h", "1 d", "1 wk", "1 mo", "1 yr"])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.axhline(0.5, color="#888", linewidth=0.6, linestyle="--")
    ax.set_xlabel("Time since upload (log scale)")
    ax.set_ylabel("Share of comments arrived")
    ax.grid(axis="y", linestyle=":", alpha=0.4)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), frameon=False, fontsize=6.8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{OUT}.{ext}", dpi=300, bbox_inches="tight")
    pd.DataFrame(table).to_csv(TABLE, index=False)
    print(f"wrote {OUT}.png/.pdf; median t50: {t50}")


if __name__ == "__main__":
    main()
