"""
RoBERTa Sentiment Analysis on collected reply comments (second-level comments).

Reads replies_master.csv, runs sentiment on English replies, and generates
the Reply Fear vs Non-Fear sentiment comparison report (A1 in the 2026-04-20
plan).

Input:
  - data/master/replies_master.csv
Output:
  - data/master/reply_sentiments_roberta.csv
  - results/reply_sentiment_analysis.md
  - (updates replies_master.csv with roberta_sentiment / roberta_score columns)

Usage:
    python scripts/sentiment_replies_roberta.py
"""

import pandas as pd
import torch
import time
import warnings
from pathlib import Path
from transformers import pipeline
from scipy.stats import chi2_contingency, mannwhitneyu

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR   = PROJECT_ROOT / "data" / "master"
REPLIES_PATH = MASTER_DIR / "replies_master.csv"
OUTPUT_PATH  = MASTER_DIR / "reply_sentiments_roberta.csv"
REPORT_PATH  = PROJECT_ROOT / "results" / "reply_sentiment_analysis.md"

CHECKPOINT_INTERVAL = 5000
BATCH_SIZE          = 64


def main():
    device = "mps" if torch.backends.mps.is_available() else (
        "cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    replies = pd.read_csv(REPLIES_PATH,
        dtype={"video_id": str, "reply_id": str, "parent_comment_id": str},
        low_memory=False)
    print(f"Loaded replies: {len(replies):,}")
    print(f"Unique videos: {replies['video_id'].nunique():,}")

    if "comment_language" in replies.columns:
        eng = replies[replies["comment_language"] == "en"].copy()
    else:
        eng = replies.copy()

    eng = eng.dropna(subset=["text"])
    eng = eng[eng["text"].astype(str).str.strip().str.len() > 0]
    eng = eng.drop_duplicates(subset=["reply_id"], keep="first")
    print(f"English replies to process: {len(eng):,}")

    if "llm_label" in eng.columns:
        fear_cnt = eng[eng["llm_label"] == "Fear"]["video_id"].nunique()
        nf_cnt   = eng[eng["llm_label"] == "Non-Fear"]["video_id"].nunique()
        print(f"  Fear videos: {fear_cnt:,} | Non-Fear videos: {nf_cnt:,}")

    # Resume
    if OUTPUT_PATH.exists():
        existing = pd.read_csv(OUTPUT_PATH, dtype={"reply_id": str, "video_id": str})
        done_ids = set(existing["reply_id"])
        eng = eng[~eng["reply_id"].isin(done_ids)]
        print(f"  Already done: {len(done_ids):,}, Remaining: {len(eng):,}")

    if len(eng) == 0:
        print("All replies already processed!")
        merge_into_master()
        generate_report()
        return

    print("Loading RoBERTa model...")
    classifier = pipeline(
        "sentiment-analysis",
        model="cardiffnlp/twitter-roberta-base-sentiment-latest",
        device=device,
        truncation=True,
        max_length=512,
        batch_size=BATCH_SIZE,
    )
    print("Model loaded.")

    texts       = eng["text"].tolist()
    reply_ids   = eng["reply_id"].tolist()
    video_ids   = eng["video_id"].tolist()
    parent_ids  = eng["parent_comment_id"].tolist()
    llm_labels  = eng["llm_label"].tolist() if "llm_label" in eng.columns else [""] * len(eng)
    kgroups     = eng["keyword_group"].tolist() if "keyword_group" in eng.columns else [""] * len(eng)

    results = []
    start = time.time()

    for i in range(0, len(texts), BATCH_SIZE):
        batch_texts = [str(t)[:512] for t in texts[i:i+BATCH_SIZE]]

        try:
            preds = classifier(batch_texts)
        except Exception:
            preds = []
            for t in batch_texts:
                try:
                    preds.append(classifier(t)[0])
                except Exception:
                    preds.append({"label": "neutral", "score": 0.0})

        for j, pred in enumerate(preds):
            idx = i + j
            results.append({
                "reply_id":          reply_ids[idx],
                "parent_comment_id": parent_ids[idx],
                "video_id":          video_ids[idx],
                "llm_label":         llm_labels[idx],
                "keyword_group":     kgroups[idx],
                "roberta_sentiment": pred["label"],
                "roberta_score":     round(pred["score"], 4),
            })

        processed = min(i + BATCH_SIZE, len(texts))
        if processed % CHECKPOINT_INTERVAL < BATCH_SIZE or processed == len(texts):
            elapsed = time.time() - start
            rate = processed / elapsed if elapsed > 0 else 0
            eta = (len(texts) - processed) / rate if rate > 0 else 0
            print(f"  [{processed:,}/{len(texts):,}] {rate:.0f}/sec, ETA: {eta/60:.1f}min")

            df_out = pd.DataFrame(results)
            if OUTPUT_PATH.exists():
                existing = pd.read_csv(OUTPUT_PATH,
                    dtype={"reply_id": str, "video_id": str})
                df_out = pd.concat([existing, df_out], ignore_index=True)
            df_out.to_csv(OUTPUT_PATH, index=False)
            results = []

    if results:
        df_out = pd.DataFrame(results)
        if OUTPUT_PATH.exists():
            existing = pd.read_csv(OUTPUT_PATH,
                dtype={"reply_id": str, "video_id": str})
            df_out = pd.concat([existing, df_out], ignore_index=True)
        df_out.to_csv(OUTPUT_PATH, index=False)

    total = time.time() - start
    print(f"\nDone! {len(texts):,} replies in {total/60:.1f}min")
    merge_into_master()
    generate_report()


def merge_into_master():
    """Merge sentiment into replies_master.csv."""
    sent = pd.read_csv(OUTPUT_PATH,
        dtype={"reply_id": str, "video_id": str}, low_memory=False)
    sent_sub = sent[["reply_id", "roberta_sentiment", "roberta_score"]]

    replies = pd.read_csv(REPLIES_PATH,
        dtype={"reply_id": str, "video_id": str, "parent_comment_id": str},
        low_memory=False)

    for col in ("roberta_sentiment", "roberta_score"):
        if col in replies.columns:
            replies = replies.drop(columns=[col])
    replies = replies.merge(sent_sub, on="reply_id", how="left")
    replies.to_csv(REPLIES_PATH, index=False, escapechar="\\", quoting=1)
    print(f"Merged sentiment into {REPLIES_PATH} "
          f"({replies['roberta_sentiment'].notna().sum():,} rows labelled)")


def generate_report():
    df = pd.read_csv(OUTPUT_PATH, dtype={"reply_id": str, "video_id": str})

    rpt = []
    rpt.append("# Reply-Level Sentiment Analysis (RoBERTa)")
    rpt.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    rpt.append(f"**Model**: cardiffnlp/twitter-roberta-base-sentiment-latest")
    rpt.append(f"**Total replies analyzed**: {len(df):,}")
    rpt.append(f"**Unique videos**: {df['video_id'].nunique():,}\n")
    rpt.append("This extends the reply-level echo chamber analysis introduced in the 2026-04-13 report §6.5 with actual reply sentiment classification (previously only parent-comment sentiment was available).\n")
    rpt.append("---\n")

    rpt.append("## 1. Overall Reply Sentiment Distribution\n")
    rpt.append("| Sentiment | Count | % |")
    rpt.append("|-----------|------:|--:|")
    for sent, cnt in df["roberta_sentiment"].value_counts().items():
        rpt.append(f"| {sent} | {cnt:,} | {cnt/len(df)*100:.1f}% |")

    if "llm_label" in df.columns and df["llm_label"].notna().any():
        rpt.append("\n## 2. Reply Sentiment by Parent Video Label\n")
        rpt.append("| Video Label | Positive | Neutral | Negative | Total |")
        rpt.append("|-------------|------:|------:|------:|------:|")
        for lbl in ["Fear", "Non-Fear"]:
            sub = df[df["llm_label"] == lbl]
            if len(sub) == 0:
                continue
            pos = (sub["roberta_sentiment"] == "positive").sum()
            neu = (sub["roberta_sentiment"] == "neutral").sum()
            neg = (sub["roberta_sentiment"] == "negative").sum()
            rpt.append(f"| {lbl} | {pos:,} ({pos/len(sub)*100:.1f}%) | "
                       f"{neu:,} ({neu/len(sub)*100:.1f}%) | "
                       f"{neg:,} ({neg/len(sub)*100:.1f}%) | {len(sub):,} |")

        ct = pd.crosstab(df["llm_label"], df["roberta_sentiment"])
        if ct.shape[0] >= 2 and ct.shape[1] >= 2:
            chi2, p, dof, _ = chi2_contingency(ct)
            rpt.append(f"\n**Chi-square (label × sentiment)**: χ²={chi2:.2f}, "
                       f"df={dof}, p={p:.2e}")
            rpt.append(f"{'Significant' if p < 0.05 else 'Not significant'} at α=0.05\n")

        rpt.append("## 3. Video-Level Reply Negative Rate\n")
        rpt.append("Per-video mean of `reply_sentiment == negative`. Compared to the comment-level version in 2026-04-13 §6.5.\n")

        df["is_neg"] = (df["roberta_sentiment"] == "negative").astype(int)
        vid_agg = df.groupby(["video_id", "llm_label"]).agg(
            n_replies=("reply_id", "count"),
            neg_rate=("is_neg", "mean"),
        ).reset_index()
        vid_agg = vid_agg[vid_agg["n_replies"] >= 5]

        rpt.append("| Video Label | Videos (≥5 replies) | Mean Neg Rate | Median Neg Rate |")
        rpt.append("|-------------|--------------------:|--------------:|----------------:|")
        for lbl in ["Fear", "Non-Fear"]:
            sub = vid_agg[vid_agg["llm_label"] == lbl]
            if len(sub) == 0:
                continue
            rpt.append(f"| {lbl} | {len(sub):,} | "
                       f"{sub['neg_rate'].mean():.4f} | "
                       f"{sub['neg_rate'].median():.4f} |")

        fear_rates    = vid_agg[vid_agg["llm_label"] == "Fear"]["neg_rate"]
        nonfear_rates = vid_agg[vid_agg["llm_label"] == "Non-Fear"]["neg_rate"]
        if len(fear_rates) > 0 and len(nonfear_rates) > 0:
            u, p = mannwhitneyu(fear_rates, nonfear_rates, alternative="two-sided")
            rpt.append(f"\n**Mann-Whitney U (per-video neg rate)**: "
                       f"U={u:.0f}, p={p:.2e}")

    rpt.append(f"\n---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')} "
               f"from {OUTPUT_PATH.name}*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(rpt))
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
