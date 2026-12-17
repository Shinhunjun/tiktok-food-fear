"""
N1: Multi-label emotion classification of comments on Fear vs. Non-Fear videos.

Model: cardiffnlp/twitter-roberta-base-emotion-multilabel-latest (11 labels,
sigmoid, threshold 0.5). Stratified sample of 75,000 English comments per group.

Steps:
  1. Sample and classify (checkpointed to data/master/comment_emotions_sample.csv)
  2. Comment-level prevalence: two-proportion z-test, Cohen's h, Holm correction
  3. Per-video prevalence (>=5 sampled comments): Mann-Whitney U + Cliff's delta
  4. Creator-clustered logistic regression with controls (log views, year FE,
     keyword-group FE)

Outputs:
  data/master/comment_emotions_sample.csv
  results/tables/emotion_prevalence_master.csv
  results/emotion_analysis_master.md
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
import torch
from scipy.stats import mannwhitneyu
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.proportion import proportions_ztest
from transformers import AutoModelForSequenceClassification, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL = "cardiffnlp/twitter-roberta-base-emotion-multilabel-latest"
OUT = ROOT / "data/master/comment_emotions_sample.csv"
N_PER_GROUP = 75_000
BATCH = 128
CHUNK = 5_000
GROUPS = ["Fear", "Non-Fear"]
KEY = ["fear", "anger", "disgust", "trust", "joy", "optimism", "pessimism"]
REG_LABELS = ["fear", "anger", "disgust", "trust"]


def sample_comments():
    c = pd.read_csv(ROOT / "data/master/comments_master.csv",
                    usecols=["comment_id", "video_id", "llm_label", "comment_language", "text"],
                    dtype={"comment_id": str, "video_id": str}, low_memory=False)
    c = c[(c["comment_language"] == "en") & c["llm_label"].isin(GROUPS)]
    c = c[c["text"].fillna("").str.strip() != ""].drop_duplicates("comment_id")
    return pd.concat([c[c["llm_label"] == g].sample(N_PER_GROUP, random_state=0) for g in GROUPS])


def classify(sample):
    done = set()
    if OUT.exists():
        done = set(pd.read_csv(OUT, usecols=["comment_id"], dtype=str, escapechar="\\")["comment_id"])
    todo = sample[~sample["comment_id"].isin(done)]
    print(f"classify: {len(done):,} done, {len(todo):,} to go")
    if todo.empty:
        return
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).to(device).eval()
    labels = [model.config.id2label[i] for i in range(model.config.num_labels)]
    for start in range(0, len(todo), CHUNK):
        chunk = todo.iloc[start:start + CHUNK]
        probs = []
        texts = chunk["text"].astype(str).tolist()
        for b in range(0, len(texts), BATCH):
            enc = tok(texts[b:b + BATCH], truncation=True, max_length=128,
                      padding=True, return_tensors="pt").to(device)
            with torch.no_grad():
                probs.append(torch.sigmoid(model(**enc).logits).cpu().numpy())
        p = pd.DataFrame(np.vstack(probs), columns=[f"p_{l}" for l in labels], index=chunk.index)
        out = pd.concat([chunk[["comment_id", "video_id", "llm_label", "text"]], p.round(4)], axis=1)
        out.to_csv(OUT, mode="a", header=not OUT.exists(), index=False, escapechar="\\", quoting=1)
        print(f"  {start + len(chunk):,}/{len(todo):,}")


def cohens_h(p1, p2):
    return 2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2))


def cliffs_delta(x, y):
    u = mannwhitneyu(x, y).statistic
    return 2 * u / (len(x) * len(y)) - 1


def main():
    classify(sample_comments())
    e = pd.read_csv(OUT, dtype={"comment_id": str, "video_id": str}, escapechar="\\", low_memory=False)
    e = e.drop_duplicates("comment_id")
    labels = [c[2:] for c in e.columns if c.startswith("p_")]
    for l in labels:
        e[l] = (e[f"p_{l}"] >= 0.5).astype(int)
    e["any"] = e[labels].max(axis=1)
    fear = e["llm_label"] == "Fear"

    # 2. comment-level prevalence
    rows = []
    for l in labels:
        k = [e.loc[fear, l].sum(), e.loc[~fear, l].sum()]
        n = [fear.sum(), (~fear).sum()]
        z, p = proportions_ztest(k, n)
        p1, p2 = k[0] / n[0], k[1] / n[1]
        rows.append(dict(label=l, fear_pct=100 * p1, nonfear_pct=100 * p2, diff_pp=100 * (p1 - p2),
                         ratio=p1 / p2 if p2 else np.nan, cohens_h=cohens_h(p1, p2), z=z, p=p))
    prev = pd.DataFrame(rows)
    prev["p_holm"] = multipletests(prev["p"], method="holm")[1]

    # 3. per-video prevalence
    vrows = []
    pv = e.groupby(["video_id", "llm_label"]).filter(lambda x: len(x) >= 5)
    pv = pv.groupby(["video_id", "llm_label"])[KEY].mean().reset_index()
    for l in KEY:
        x, y = pv.loc[pv["llm_label"] == "Fear", l], pv.loc[pv["llm_label"] == "Non-Fear", l]
        vrows.append(dict(label=l, fear_mean=x.mean(), nonfear_mean=y.mean(),
                          cliffs_delta=cliffs_delta(x, y), p=mannwhitneyu(x, y).pvalue,
                          n_fear=len(x), n_nonfear=len(y)))
    vid = pd.DataFrame(vrows)
    vid["p_holm"] = multipletests(vid["p"], method="holm")[1]

    # 4. controlled, creator-clustered logistic regression
    v = pd.read_csv(ROOT / "data/master/videos_master.csv",
                    usecols=["video_id", "author_unique_id", "play_count", "year", "group"],
                    dtype={"video_id": str, "author_unique_id": str}, low_memory=False)
    d = e.merge(v, on="video_id")
    d = d[d["play_count"] > 0].dropna(subset=["author_unique_id"])
    d["log_views"] = np.log(d["play_count"])
    d["fear_video"] = (d["llm_label"] == "Fear").astype(int)
    groups = pd.factorize(d["author_unique_id"])[0]
    reg = []
    for l in REG_LABELS:
        for spec, f in [("unadjusted", f"{l} ~ fear_video"),
                        ("controls", f"{l} ~ fear_video + log_views + C(year) + C(group)")]:
            r = smf.glm(f, d, family=sm.families.Binomial()).fit(
                cov_type="cluster", cov_kwds={"groups": groups})
            b, se = r.params["fear_video"], r.bse["fear_video"]
            reg.append(dict(label=l, spec=spec, odds_ratio=np.exp(b), ci_lo=np.exp(b - 1.96 * se),
                            ci_hi=np.exp(b + 1.96 * se), p=r.pvalues["fear_video"], n=int(r.nobs)))
    reg = pd.DataFrame(reg)

    prev.to_csv(ROOT / "results/tables/emotion_prevalence_master.csv", index=False)
    vid.to_csv(ROOT / "results/tables/emotion_per_video_master.csv", index=False)
    reg.to_csv(ROOT / "results/tables/emotion_regression_master.csv", index=False)
    write_report(e, fear, prev, vid, reg, d)
    print(prev.round(3).to_string())
    print(vid.round(3).to_string())
    print(reg.round(3).to_string())


def write_report(e, fear, prev, vid, reg, d):
    L = ["# N1: Comment Emotions on Fear vs. Non-Fear Videos", "",
         f"Model: `{MODEL}` (multi-label, sigmoid >= 0.5). Stratified random sample of English "
         f"comments: Fear n={fear.sum():,}, Non-Fear n={(~fear).sum():,} (seed 0). "
         f"Comments with no label above threshold: Fear {100 * (1 - e.loc[fear, 'any'].mean()):.1f}%, "
         f"Non-Fear {100 * (1 - e.loc[~fear, 'any'].mean()):.1f}%.", "",
         "## 1. Comment-level prevalence", "",
         "Two-proportion z-test; Cohen's h (|h| 0.2 small, 0.5 medium); p Holm-corrected over 11 labels.", "",
         "| Emotion | Fear % | Non-Fear % | Diff (pp) | Ratio | Cohen's h | p (Holm) |",
         "|---|---:|---:|---:|---:|---:|---:|"]
    for r in prev.sort_values("cohens_h", ascending=False).itertuples():
        L.append(f"| {r.label} | {r.fear_pct:.1f} | {r.nonfear_pct:.1f} | {r.diff_pp:+.1f} | "
                 f"{r.ratio:.2f} | {r.cohens_h:+.3f} | {r.p_holm:.1e} |")
    L += ["", "## 2. Per-video prevalence (videos with >= 5 sampled comments)", "",
          "Mann-Whitney U; Cliff's delta (|d| 0.147 small, 0.33 medium); p Holm-corrected over 7 labels.", "",
          "| Emotion | Fear mean | Non-Fear mean | Cliff's delta | p (Holm) | n videos (F / NF) |",
          "|---|---:|---:|---:|---:|---|"]
    for r in vid.itertuples():
        L.append(f"| {r.label} | {r.fear_mean:.3f} | {r.nonfear_mean:.3f} | {r.cliffs_delta:+.3f} | "
                 f"{r.p_holm:.1e} | {r.n_fear:,} / {r.n_nonfear:,} |")
    L += ["", "## 3. Controlled logistic regression", "",
          "Comment-level Binomial GLM; controls: log views, upload-year FE, keyword-group FE; "
          "SEs clustered by creator. Odds ratio for Fear vs. Non-Fear video.", "",
          "| Emotion | Spec | OR | 95% CI | p | n |", "|---|---|---:|---|---:|---:|"]
    for r in reg.itertuples():
        L.append(f"| {r.label} | {r.spec} | {r.odds_ratio:.2f} | [{r.ci_lo:.2f}, {r.ci_hi:.2f}] | "
                 f"{r.p:.1e} | {r.n:,} |")

    pr = prev.set_index("label")
    L += ["", "## 4. Interpretation", "",
          f"Comments on fear videos carry more fear ({pr.loc['fear', 'fear_pct']:.1f}% vs "
          f"{pr.loc['fear', 'nonfear_pct']:.1f}%), anger ({pr.loc['anger', 'fear_pct']:.1f}% vs "
          f"{pr.loc['anger', 'nonfear_pct']:.1f}%) and disgust ({pr.loc['disgust', 'fear_pct']:.1f}% vs "
          f"{pr.loc['disgust', 'nonfear_pct']:.1f}%), and less joy, love, and optimism; see the tables "
          "for effect sizes. The largest shifts are not in fear itself (small effect) but in disgust "
          "and anger (up) and joy, love, and optimism (down). Read through the Extended Parallel "
          "Process Model, a large anger/disgust share alongside reduced optimism, with little added "
          "fear, is consistent with a fear-control (reactance, rejection) response rather than "
          "danger control. Trust is near zero in both groups (the classifier almost never assigns "
          "it) and is not interpretable. These are descriptive associations from "
          "an automatic classifier and do not identify individual-level psychological processes.", "",
          "**Caveats.** The model is trained on tweets (SemEval-2018 E-c), not TikTok comments; "
          "labels are thresholded at 0.5 without TikTok-specific calibration; `trust` and "
          "`anticipation` are known to be the weakest classes for this model family. Sarcasm and "
          "emoji-only comments are a likely error source. No human validation of emotion labels yet.",
          "", "## 5. Examples for eyeballing (5 random per key label x group)", ""]
    rng = np.random.default_rng(1)
    for l in KEY:
        L.append(f"### {l}")
        for g in GROUPS:
            pool = e[(e["llm_label"] == g) & (e[l] == 1)]
            ex = pool.sample(min(5, len(pool)), random_state=rng.integers(1e9))
            L.append(f"- **{g}**")
            for t, p in zip(ex["text"], ex[f"p_{l}"]):
                t = str(t).replace("\n", " ").replace("|", "/")[:160]
                L.append(f"  - ({p:.2f}) {t}")
        L.append("")
    (ROOT / "results/emotion_analysis_master.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
