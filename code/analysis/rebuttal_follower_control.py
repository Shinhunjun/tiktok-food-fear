"""Follower-count control for the headline gaps (WWW 2027 rebuttal, jahm W1).

On videos of creators with collected follower counts (collect_creator_followers.py),
fit the paper's M1 twice on the same sample: as published, and with
log(1 + followers) and is_verified added. Re-run as more days are collected.
Output: results/rebuttal_follower_control.md
"""

from pathlib import Path

import numpy as np
import pandas as pd

from controlled_models_master import CONTROLS, fit, load

ROOT = Path(__file__).resolve().parents[1]
OUTCOMES = [
    ("Share rate PPML (ratio)", "v", "share_count", "ppml", ""),
    ("Share rate OLS log (ratio)", "v", "log_share_rate", "log", ""),
    ("Comment t50 (ratio)", "t50", "log_t50", "log", " + log_n"),
    ("Negative-comment rate (diff)", "neg", "neg_rate", "ols", " + log_n"),
]


def main():
    f = pd.read_csv(ROOT / "data/creator_followers/creator_followers.csv")
    f = f[f.status == "ok"].copy()
    f["log_followers"] = np.log1p(pd.to_numeric(f.follower_count))
    f["verified"] = f.is_verified.astype(str).str.lower().eq("true").astype(int)
    f = f[["author_unique_id", "log_followers", "verified"]]

    v, t50, neg = load()
    frames = {k: d.merge(f, on="author_unique_id") for k, d in
              {"v": v, "t50": t50, "neg": neg}.items()}
    v_s = frames["v"]
    lines = ["# Follower-count control (rebuttal)", "",
             f"Creators with follower data: {len(f):,}; videos: {len(v_s):,} "
             f"(Fear {int(v_s.fear.sum()):,}).", "",
             f"Median followers, creators of Fear vs Non-Fear videos: "
             f"{np.expm1(v_s[v_s.fear == 1].log_followers.median()):,.0f} vs "
             f"{np.expm1(v_s[v_s.fear == 0].log_followers.median()):,.0f}; "
             f"verified share {v_s[v_s.fear == 1].verified.mean():.1%} vs "
             f"{v_s[v_s.fear == 0].verified.mean():.1%}.", "",
             "| Outcome | M1 (same sample) | M1 + log followers + verified | n (Fear) |",
             "|---|---|---|---:|"]
    for name, which, dv, kind, extra in OUTCOMES:
        d = frames[which]
        base = fit(f"{dv} ~ fear + {CONTROLS}{extra}", d, kind)
        ctrl = fit(f"{dv} ~ fear + {CONTROLS}{extra} + log_followers + verified", d, kind)
        cell = lambda r: f"{r['effect']:.3f} [{r['ci_lo']:.3f}, {r['ci_hi']:.3f}], p={r['p']:.1e}"
        lines.append(f"| {name} | {cell(base)} | {cell(ctrl)} | {base['n']:,} ({int(d.fear.sum()):,}) |")
        print(lines[-1])
    out = ROOT / "results" / "rebuttal_follower_control.md"
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
