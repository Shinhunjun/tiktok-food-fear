"""
RoBERTa Sentiment Analysis on all collected comments (fear + control groups).

Reads comments_fear.csv and comments_control.csv, runs sentiment on English
comments, and generates a Fear vs Non-Fear sentiment comparison report.

Input:
  - data/multimodal_sample/comments_fear.csv
  - data/multimodal_sample/comments_control.csv
Output:
  - data/multimodal_sample/comment_sentiments_roberta.csv
  - results/comment_sentiment_analysis.md

Usage:
    python scripts/sentiment_comments_roberta.py
"""

import pandas as pd
import numpy as np
import torch
import time
import warnings
from pathlib import Path
from transformers import pipeline
from scipy.stats import chi2_contingency, mannwhitneyu

warnings.filterwarnings("ignore")

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "multimodal_sample"
FEAR_PATH    = DATA_DIR / "comments_fear.csv"
CONTROL_PATH = DATA_DIR / "comments_control.csv"
OUTPUT_PATH  = DATA_DIR / "comment_sentiments_roberta.csv"
REPORT_PATH  = PROJECT_ROOT / "results" / "comment_sentiment_analysis.md"

CHECKPOINT_INTERVAL = 5000


def main():
    device = "mps" if torch.backends.mps.is_available() else (
        "cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    # Load comments from both groups
    parts = []
    for path, label in [(FEAR_PATH, "fear"), (CONTROL_PATH, "control")]:
        if path.exists():
            df_part = pd.read_csv(path, dtype={"video_id": str, "comment_id": str})
            print(f"Loaded {label}: {len(df_part):,} rows")
            parts.append(df_part)
        else:
            print(f"WARNING: {path} not found, skipping.")
    if not parts:
        print("ERROR: No comment files found.")
        return
    comments = pd.concat(parts, ignore_index=True)
    comments = comments.drop_duplicates(subset=["comment_id"], keep="first")
    print(f"Total comments: {len(comments):,}")
    print(f"Unique videos: {comments['video_id'].nunique():,}")

    # Filter to English, non-empty
    if "comment_language" in comments.columns:
        eng = comments[comments["comment_language"] == "en"].copy()
    else:
        eng = comments.copy()

    eng = eng.dropna(subset=["text"])
    eng = eng[eng["text"].str.strip().str.len() > 0]
    eng = eng.drop_duplicates(subset=["comment_id"], keep="first")
    print(f"English comments to process: {len(eng):,}")

    if "llm_label" in eng.columns:
        print(f"  Fear videos: {eng[eng['llm_label']=='Fear']['video_id'].nunique():,}")
        print(f"  Non-Fear videos: {eng[eng['llm_label']=='Non-Fear']['video_id'].nunique():,}")

    # Resume
    if OUTPUT_PATH.exists():
        existing = pd.read_csv(OUTPUT_PATH, dtype={"video_id": str, "comment_id": str})
        done_ids = set(existing["comment_id"])
        eng = eng[~eng["comment_id"].isin(done_ids)]
        print(f"  Already done: {len(done_ids):,}, Remaining: {len(eng):,}")

    if len(eng) == 0:
        print("All comments already processed!")
        generate_report()
        return

    # Load model
    print("Loading RoBERTa model...")
    classifier = pipeline(
        "sentiment-analysis",
        model="cardiffnlp/twitter-roberta-base-sentiment-latest",
        device=device,
        truncation=True,
        max_length=512,
        batch_size=64,
    )
    print("Model loaded.")

    texts = eng["text"].tolist()
    comment_ids = eng["comment_id"].tolist()
    video_ids = eng["video_id"].tolist()
    llm_labels = eng["llm_label"].tolist() if "llm_label" in eng.columns else [""] * len(eng)
    kgroups = eng["keyword_group"].tolist() if "keyword_group" in eng.columns else [""] * len(eng)

    results = []
    batch_size = 64
    start = time.time()

    for i in range(0, len(texts), batch_size):
        batch_texts = [str(t)[:512] for t in texts[i:i+batch_size]]
        b_cids = comment_ids[i:i+batch_size]
        b_vids = video_ids[i:i+batch_size]
        b_labels = llm_labels[i:i+batch_size]
        b_kgs = kgroups[i:i+batch_size]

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
            results.append({
                "comment_id": b_cids[j],
                "video_id": b_vids[j],
                "llm_label": b_labels[j],
                "keyword_group": b_kgs[j],
                "roberta_sentiment": pred["label"],
                "roberta_score": round(pred["score"], 4),
            })

        processed = min(i + batch_size, len(texts))
        if processed % CHECKPOINT_INTERVAL < batch_size or processed == len(texts):
            elapsed = time.time() - start
            rate = processed / elapsed if elapsed > 0 else 0
            eta = (len(texts) - processed) / rate if rate > 0 else 0
            print(f"  [{processed:,}/{len(texts):,}] {rate:.0f}/sec, ETA: {eta/60:.1f}min")

            df_out = pd.DataFrame(results)
            if OUTPUT_PATH.exists():
                existing = pd.read_csv(OUTPUT_PATH, dtype={"video_id": str, "comment_id": str})
                df_out = pd.concat([existing, df_out], ignore_index=True)
            df_out.to_csv(OUTPUT_PATH, index=False)
            results = []

    if results:
        df_out = pd.DataFrame(results)
        if OUTPUT_PATH.exists():
            existing = pd.read_csv(OUTPUT_PATH, dtype={"video_id": str, "comment_id": str})
            df_out = pd.concat([existing, df_out], ignore_index=True)
        df_out.to_csv(OUTPUT_PATH, index=False)

    total = time.time() - start
    print(f"\nDone! {len(texts):,} comments in {total/60:.1f}min")
    generate_report()


def generate_report():
    """Generate markdown report comparing comment sentiment across labels."""
    df = pd.read_csv(OUTPUT_PATH, dtype={"video_id": str, "comment_id": str})

    report = []
    report.append("# Comment Sentiment Analysis (RoBERTa)")
    report.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    report.append(f"**Model**: cardiffnlp/twitter-roberta-base-sentiment-latest")
    report.append(f"**Total comments**: {len(df):,}")
    report.append(f"**Unique videos**: {df['video_id'].nunique():,}\n")
    report.append("---\n")

    # Overall
    report.append("## 1. Overall Sentiment Distribution\n")
    report.append("| Sentiment | Count | % |")
    report.append("|-----------|------:|--:|")
    for sent, cnt in df["roberta_sentiment"].value_counts().items():
        report.append(f"| {sent} | {cnt:,} | {cnt/len(df)*100:.1f}% |")

    # By LLM label
    if "llm_label" in df.columns and df["llm_label"].notna().any():
        report.append("\n## 2. Comment Sentiment by Video Label (Fear vs Non-Fear)\n")
        report.append("| Video Label | Positive | Neutral | Negative | Total |")
        report.append("|-------------|------:|------:|------:|------:|")
        for lbl in ["Fear", "Non-Fear"]:
            sub = df[df["llm_label"] == lbl]
            if len(sub) == 0:
                continue
            pos = (sub["roberta_sentiment"] == "positive").sum()
            neu = (sub["roberta_sentiment"] == "neutral").sum()
            neg = (sub["roberta_sentiment"] == "negative").sum()
            report.append(f"| {lbl} | {pos:,} ({pos/len(sub)*100:.1f}%) | "
                          f"{neu:,} ({neu/len(sub)*100:.1f}%) | "
                          f"{neg:,} ({neg/len(sub)*100:.1f}%) | {len(sub):,} |")

        # Chi-square
        ct = pd.crosstab(df["llm_label"], df["roberta_sentiment"])
        if ct.shape[0] >= 2 and ct.shape[1] >= 2:
            chi2, p, dof, _ = chi2_contingency(ct)
            report.append(f"\n**Chi-square test**: χ²={chi2:.2f}, df={dof}, p={p:.2e}")
            report.append(f"{'Significant' if p < 0.05 else 'Not significant'} at α=0.05\n")

        # Video-level aggregation
        report.append("## 3. Video-Level Sentiment (Mean Negative Rate per Video)\n")
        report.append("Do Fear-labeled videos attract more negative comments?\n")

        df["is_neg"] = (df["roberta_sentiment"] == "negative").astype(int)
        vid_agg = df.groupby(["video_id", "llm_label"]).agg(
            n_comments=("comment_id", "count"),
            neg_rate=("is_neg", "mean"),
        ).reset_index()
        vid_agg = vid_agg[vid_agg["n_comments"] >= 3]  # min 3 comments

        report.append("| Video Label | Videos (≥3 comments) | Mean Neg Rate | Median Neg Rate |")
        report.append("|-------------|---------------------:|--------------:|----------------:|")
        for lbl in ["Fear", "Non-Fear"]:
            sub = vid_agg[vid_agg["llm_label"] == lbl]
            if len(sub) == 0:
                continue
            report.append(f"| {lbl} | {len(sub):,} | {sub['neg_rate'].mean():.4f} | "
                          f"{sub['neg_rate'].median():.4f} |")

        fear_rates = vid_agg[vid_agg["llm_label"] == "Fear"]["neg_rate"]
        nonfear_rates = vid_agg[vid_agg["llm_label"] == "Non-Fear"]["neg_rate"]
        if len(fear_rates) > 0 and len(nonfear_rates) > 0:
            u, p = mannwhitneyu(fear_rates, nonfear_rates, alternative="two-sided")
            report.append(f"\n**Mann-Whitney U**: U={u:.0f}, p={p:.2e}\n")

    # By keyword group
    if "keyword_group" in df.columns:
        report.append("## 4. Sentiment by Keyword Group\n")
        report.append("| Group | Positive | Neutral | Negative | Total |")
        report.append("|-------|------:|------:|------:|------:|")
        for kg in sorted(df["keyword_group"].dropna().unique()):
            sub = df[df["keyword_group"] == kg]
            pos = (sub["roberta_sentiment"] == "positive").sum()
            neu = (sub["roberta_sentiment"] == "neutral").sum()
            neg = (sub["roberta_sentiment"] == "negative").sum()
            report.append(f"| {kg} | {pos:,} ({pos/len(sub)*100:.1f}%) | "
                          f"{neu:,} ({neu/len(sub)*100:.1f}%) | "
                          f"{neg:,} ({neg/len(sub)*100:.1f}%) | {len(sub):,} |")

    report.append(f"\n---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d')} from live data*")

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report))
    print(f"Report saved to: {REPORT_PATH}")


if __name__ == "__main__":
    main()
