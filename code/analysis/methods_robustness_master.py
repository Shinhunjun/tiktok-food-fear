"""
Methods robustness for the WWW 2027 paper.

(1) Right-censoring: t50 on videos >= 365 days old at comment collection.
(2) Collection cap: t50 excluding videos that hit the ~500-comment cap.
(3) Effect sizes + Holm correction for every headline test
    (Cliff's delta for Mann-Whitney U, Cohen's h for proportions).
(N3) Comment decay exponent: per-video truncated power-law MLE of comment
     arrival times on [15 min, 365 d]; smaller alpha = slower decay.

Outputs:
  results/tables/effect_sizes_master.csv
  results/tables/t50_censoring_cap_master.csv
  results/tables/decay_exponent_per_video.csv
  results/methods_robustness_master.md
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.optimize import minimize_scalar
from scipy.stats import mannwhitneyu, norm
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
TABLES = ROOT / "results" / "tables"
GROUPS = ["Fear", "Non-Fear"]
CAP = 500
TMIN, TMAX = 0.01, 365.0
SENTS = ["positive", "neutral", "negative"]


# ---------- effect sizes ----------
def mwu(a, b, name):
    a, b = np.asarray(a, float), np.asarray(b, float)
    a, b = a[~np.isnan(a)], b[~np.isnan(b)]
    u, p = mannwhitneyu(a, b, alternative="two-sided")
    return dict(test=name, kind="MWU", fear=np.median(a), nonfear=np.median(b),
                effect=2 * u / (len(a) * len(b)) - 1, effect_name="Cliff's delta",
                p=p, n_fear=len(a), n_nonfear=len(b))


def prop(k1, n1, k2, n2, name):
    p1, p2 = k1 / n1, k2 / n2
    pp = (k1 + k2) / (n1 + n2)
    z = (p1 - p2) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    return dict(test=name, kind="2-prop z", fear=p1, nonfear=p2,
                effect=2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2)),
                effect_name="Cohen's h", p=2 * norm.sf(abs(z)), n_fear=n1, n_nonfear=n2)


def magnitude(name, e):
    e = abs(e)
    if name == "Cliff's delta":
        return "negligible" if e < 0.147 else "small" if e < 0.33 else "medium" if e < 0.474 else "large"
    return "negligible" if e < 0.2 else "small" if e < 0.5 else "medium" if e < 0.8 else "large"


# ---------- loading ----------
def load_videos():
    v = pd.read_csv(MASTER / "videos_master.csv", dtype={"video_id": str, "author_unique_id": str},
                    usecols=["video_id", "llm_label", "create_time", "group", "year", "duration",
                             "author_unique_id", "play_count", "digg_count", "share_rate",
                             "digg_rate", "comment_rate"], low_memory=False)
    return v[v["llm_label"].isin(GROUPS)].rename(columns={"create_time": "video_ts"})


def load_comments(v):
    c = pd.read_csv(MASTER / "comments_master.csv",
                    usecols=["comment_id", "video_id", "create_time", "collected_at", "roberta_sentiment"],
                    dtype={"comment_id": str, "video_id": str}, low_memory=False)
    c = c.drop_duplicates("comment_id")
    n_collected = c.groupby("video_id").size()
    collected = pd.to_datetime(c["collected_at"], format="mixed", errors="coerce").groupby(c["video_id"]).min()
    v["n_collected"] = v["video_id"].map(n_collected)
    v["age_days"] = (v["video_id"].map(collected) - pd.to_datetime(v["video_ts"], unit="s")).dt.days
    c = c.merge(v[["video_id", "video_ts", "llm_label"]], on="video_id")
    c["delta"] = (pd.to_numeric(c["create_time"], errors="coerce") - c["video_ts"]) / 86400
    return c, v


# ---------- decay exponent ----------
def powerlaw_alpha(t):
    lt = np.log(t)
    s, n = lt.sum(), len(t)

    def nll(a):
        if abs(a - 1) < 1e-6:
            norm_c = np.log(np.log(TMAX / TMIN))
        else:
            norm_c = np.log(abs((TMAX ** (1 - a) - TMIN ** (1 - a)) / (1 - a)))
        return a * s + n * norm_c

    return minimize_scalar(nll, bounds=(0.01, 3.0), method="bounded").x


def cluster_ols(formula, df):
    groups = pd.factorize(df["author_unique_id"])[0]
    res = smf.ols(formula, df).fit(cov_type="cluster", cov_kwds={"groups": groups})
    b, se = res.params["fear"], res.bse["fear"]
    return b, b - 1.96 * se, b + 1.96 * se, res.pvalues["fear"], int(res.nobs)


def main():
    v = load_videos()
    c, v = load_comments(v)
    rows = []

    # --- engagement (per video) ---
    for col, name in [("play_count", "Views"), ("digg_count", "Likes"), ("share_rate", "Share rate"),
                      ("digg_rate", "Like rate"), ("comment_rate", "Comment rate")]:
        rows.append(mwu(v.loc[v.llm_label == "Fear", col], v.loc[v.llm_label == "Non-Fear", col], name))

    # --- comment timing (per video, >=5 comments in 0-365 d window) ---
    w = c[(c["delta"] >= 0) & (c["delta"] <= TMAX)]
    q = w.groupby("video_id")["delta"].agg(
        n="size", t25=lambda x: x.quantile(.25), t50="median", t75=lambda x: x.quantile(.75))
    q = q[q["n"] >= 5].join(v.set_index("video_id")[["llm_label", "age_days", "n_collected", "group",
                                                     "year", "duration", "author_unique_id", "play_count"]])
    for col in ["t25", "t50", "t75"]:
        rows.append(mwu(q.loc[q.llm_label == "Fear", col], q.loc[q.llm_label == "Non-Fear", col],
                        f"Comment {col} (days)"))

    # --- negativity ---
    cs = c[c["roberta_sentiment"].isin(SENTS)]
    neg = cs.assign(neg=cs["roberta_sentiment"] == "negative").groupby("llm_label")["neg"].agg(["sum", "size"])
    rows.append(prop(neg.loc["Fear", "sum"], neg.loc["Fear", "size"], neg.loc["Non-Fear", "sum"],
                     neg.loc["Non-Fear", "size"], "Comment negative share (aggregate)"))
    pv = cs.assign(neg=cs["roberta_sentiment"] == "negative").groupby(["video_id", "llm_label"])["neg"].agg(["mean", "size"])
    pv = pv[pv["size"] >= 5].reset_index()
    rows.append(mwu(pv.loc[pv.llm_label == "Fear", "mean"], pv.loc[pv.llm_label == "Non-Fear", "mean"],
                    "Comment negative rate (per video, >=5)"))

    r = pd.read_csv(MASTER / "replies_master.csv", usecols=["reply_id", "parent_comment_id", "video_id",
                    "llm_label", "roberta_sentiment"], dtype={"reply_id": str, "parent_comment_id": str,
                    "video_id": str}, low_memory=False)
    r = r[r["llm_label"].isin(GROUPS) & r["roberta_sentiment"].isin(SENTS)]
    rn = r.assign(neg=r["roberta_sentiment"] == "negative").groupby("llm_label")["neg"].agg(["sum", "size"])
    rows.append(prop(rn.loc["Fear", "sum"], rn.loc["Fear", "size"], rn.loc["Non-Fear", "sum"],
                     rn.loc["Non-Fear", "size"], "Reply negative share (aggregate)"))
    rpv = r.assign(neg=r["roberta_sentiment"] == "negative").groupby(["video_id", "llm_label"])["neg"].agg(["mean", "size"])
    rpv = rpv[rpv["size"] >= 5].reset_index()
    rows.append(mwu(rpv.loc[rpv.llm_label == "Fear", "mean"], rpv.loc[rpv.llm_label == "Non-Fear", "mean"],
                    "Reply negative rate (per video, >=5)"))

    # --- reply transitions (same join as reply_direction_analysis.py) ---
    pairs = r.rename(columns={"roberta_sentiment": "reply_s"}).merge(
        c[["comment_id", "roberta_sentiment"]].rename(columns={"comment_id": "parent_comment_id",
                                                              "roberta_sentiment": "parent_s"}),
        on="parent_comment_id")
    pairs = pairs[pairs["parent_s"].isin(SENTS)]
    for ps, rs in [("negative", "negative"), ("negative", "positive"), ("positive", "positive"),
                   ("positive", "negative")]:
        k = {g: ((pairs.llm_label == g) & (pairs.parent_s == ps) & (pairs.reply_s == rs)).sum() for g in GROUPS}
        n = {g: ((pairs.llm_label == g) & (pairs.parent_s == ps)).sum() for g in GROUPS}
        rows.append(prop(k["Fear"], n["Fear"], k["Non-Fear"], n["Non-Fear"], f"Transition {ps[:3]}->{rs[:3]}"))

    es = pd.DataFrame(rows)
    es["p_holm"] = multipletests(es["p"], method="holm")[1]
    es["magnitude"] = [magnitude(a, b) for a, b in zip(es["effect_name"], es["effect"])]
    es.to_csv(TABLES / "effect_sizes_master.csv", index=False)

    # --- (1)(2) censoring / cap subsets for t50 ---
    q["fear"] = (q["llm_label"] == "Fear").astype(int)
    q["log_t50"] = np.log(q["t50"])
    q["log_n"] = np.log(q["n"])
    q["log_views"] = np.log(q["play_count"].clip(lower=1))
    q["dur_bin"] = pd.cut(q["duration"], [-1, 0, 15, 30, 60, 180, np.inf],
                          labels=["unknown", "<=15", "15-30", "30-60", "60-180", ">180"])
    subsets = {
        "All videos": q,
        "Uncensored (age >= 365 d)": q[q["age_days"] >= 365],
        "Uncapped (< 500 collected)": q[q["n_collected"] < CAP],
        "Uncensored and uncapped": q[(q["age_days"] >= 365) & (q["n_collected"] < CAP)],
    }
    cens = []
    for name, d in subsets.items():
        m = mwu(d.loc[d.fear == 1, "t50"], d.loc[d.fear == 0, "t50"], name)
        b, lo, hi, p, n = cluster_ols("log_t50 ~ fear + log_views + log_n + C(dur_bin) + C(year) + C(group)", d)
        cens.append(dict(subset=name, n_fear=m["n_fear"], n_nonfear=m["n_nonfear"],
                         t50_fear=m["fear"], t50_nonfear=m["nonfear"], ratio=m["fear"] / m["nonfear"],
                         cliffs_delta=m["effect"], p_mwu=m["p"], adj_ratio=np.exp(b),
                         adj_lo=np.exp(lo), adj_hi=np.exp(hi), p_adj=p))
    cens = pd.DataFrame(cens)
    cens.to_csv(TABLES / "t50_censoring_cap_master.csv", index=False)
    share_short = (v.dropna(subset=["age_days"]).assign(s=lambda d: d.age_days < 365)
                   .groupby("llm_label")["s"].mean())

    # --- (N3) decay exponent ---
    keep = q[(q["age_days"] >= 365) & (q["n_collected"] < CAP)].index
    dw = w[w["video_id"].isin(keep) & (w["delta"] >= TMIN)]
    dw = dw.groupby("video_id").filter(lambda x: len(x) >= 20)
    alpha = dw.groupby("video_id")["delta"].apply(lambda x: powerlaw_alpha(x.to_numpy())).rename("alpha")
    dec = q.loc[alpha.index].join(alpha)
    dec[["llm_label", "n", "alpha"]].to_csv(TABLES / "decay_exponent_per_video.csv")
    dm = mwu(dec.loc[dec.fear == 1, "alpha"], dec.loc[dec.fear == 0, "alpha"], "Decay exponent alpha")
    db, dlo, dhi, dp, dn = cluster_ols("alpha ~ fear + log_views + log_n + C(dur_bin) + C(year) + C(group)", dec)

    # --- report ---
    L = ["# Methods Robustness (WWW 2027)", "",
         "## 1. Effect sizes and Holm correction", "",
         f"{len(es)} headline tests. Cliff's delta (MWU) thresholds: 0.147 / 0.33 / 0.474; "
         "Cohen's h thresholds: 0.2 / 0.5 / 0.8. Positive effect = larger for Fear.", "",
         "| Test | Fear | Non-Fear | Effect | Size | p (Holm) | n Fear / Non-Fear |", "|---|---:|---:|---:|---|---:|---:|"]
    for e in es.itertuples():
        f = (lambda x: f"{x:.4g}")
        L.append(f"| {e.test} | {f(e.fear)} | {f(e.nonfear)} | {e.effect_name.split()[0]} {e.effect:+.3f} | "
                 f"{e.magnitude} | {e.p_holm:.1e} | {e.n_fear:,} / {e.n_nonfear:,} |")
    L += ["", "## 2. Right-censoring and collection cap (comment t50)", "",
          f"Comments were collected {pd.to_datetime(c['collected_at'], format='mixed', errors='coerce').min():%Y-%m-%d}"
          f" to {pd.to_datetime(c['collected_at'], format='mixed', errors='coerce').max():%Y-%m-%d}. "
          f"Share of videos younger than 365 days at collection: Fear {share_short['Fear']:.1%}, "
          f"Non-Fear {share_short['Non-Fear']:.1%}. Censoring shortens observed t50 and hits Fear more, "
          f"so it biases against the finding. {int((v['n_collected'] >= CAP).sum())} videos hit the "
          f"~{CAP}-comment cap.", "",
          "| Subset | n Fear / Non-Fear | median t50 Fear | Non-Fear | Ratio | Cliff's delta | Adjusted ratio [95% CI] | p (adj) |",
          "|---|---:|---:|---:|---:|---:|---|---:|"]
    for e in cens.itertuples():
        L.append(f"| {e.subset} | {e.n_fear:,} / {e.n_nonfear:,} | {e.t50_fear:.2f} | {e.t50_nonfear:.2f} | "
                 f"{e.ratio:.2f}x | {e.cliffs_delta:+.3f} | {e.adj_ratio:.2f}x [{e.adj_lo:.2f}, {e.adj_hi:.2f}] | {e.p_adj:.1e} |")
    L += ["", "Adjusted = OLS on log t50 with log views, log #comments, duration bin, year FE, keyword-group FE; "
          "creator-clustered SEs.", "",
          "## 3. Comment decay exponent (N3)", "",
          f"Truncated power-law MLE of comment arrival times on [{TMIN} d, {TMAX:.0f} d] per video "
          f"(uncensored, uncapped videos with >= 20 comments in range). Smaller alpha = slower decay.", "",
          f"- median alpha: Fear {dm['fear']:.3f} (n={dm['n_fear']:,}) vs Non-Fear {dm['nonfear']:.3f} "
          f"(n={dm['n_nonfear']:,}); Cliff's delta {dm['effect']:+.3f}, MWU p={dm['p']:.1e}",
          f"- adjusted difference (Fear - Non-Fear): {db:+.3f} [{dlo:+.3f}, {dhi:+.3f}], p={dp:.1e}, n={dn:,}"]
    (ROOT / "results" / "methods_robustness_master.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
