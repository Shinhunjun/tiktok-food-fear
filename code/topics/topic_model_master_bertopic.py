"""
Master-dataset BERTopic analysis for transcript or comment topics.

This is the reproducible master-input replacement for older topic scripts that
read from data/multimodal_sample/.

Examples:
  python scripts/topic_model_master_bertopic.py --mode transcripts
  python scripts/topic_model_master_bertopic.py --mode comments --max-docs 100000

Outputs:
  - results/{mode}_bertopic_master.md
  - results/tables/{mode}_bertopic_master_topic_stats.csv
  - results/tables/{mode}_bertopic_master_doc_topics.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import torch
from bertopic import BERTopic
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer


PROJECT_ROOT = Path(__file__).parent.parent
MASTER_DIR = PROJECT_ROOT / "data" / "master"
RESULTS_DIR = PROJECT_ROOT / "results"
TABLE_DIR = RESULTS_DIR / "tables"


def load_docs(mode: str) -> pd.DataFrame:
    if mode == "transcripts":
        usecols = [
            "video_id",
            "group",
            "llm_label",
            "transcript",
            "transcript_status",
            "word_count",
        ]
        df = pd.read_csv(
            MASTER_DIR / "videos_master.csv",
            usecols=usecols,
            dtype={"video_id": str},
            low_memory=False,
        )
        df = df[df["llm_label"].isin(["Fear", "Non-Fear"])].copy()
        df = df[df["transcript_status"] == "success"].copy()
        df = df.dropna(subset=["transcript"])
        df["text"] = df["transcript"].astype(str).str.strip()
        df = df[df["text"].str.len() > 30]
        df = df.drop_duplicates(subset=["video_id"])
        return df[["video_id", "group", "llm_label", "text", "word_count"]]

    if mode == "comments":
        usecols = [
            "comment_id",
            "video_id",
            "keyword_group",
            "llm_label",
            "text",
            "comment_language",
        ]
        df = pd.read_csv(
            MASTER_DIR / "comments_master.csv",
            usecols=usecols,
            dtype={"comment_id": str, "video_id": str},
            low_memory=False,
        )
        df = df[df["llm_label"].isin(["Fear", "Non-Fear"])].copy()
        df = df[df["comment_language"] == "en"].copy()
        df = df.dropna(subset=["text"])
        df["text"] = df["text"].astype(str).str.strip()
        df = df[df["text"].str.len() > 10]
        df = df.drop_duplicates(subset=["comment_id"])
        return df[["comment_id", "video_id", "keyword_group", "llm_label", "text"]]

    raise ValueError(f"Unsupported mode: {mode}")


def stratified_sample(df: pd.DataFrame, max_docs: int | None) -> pd.DataFrame:
    if not max_docs or len(df) <= max_docs:
        return df.reset_index(drop=True)

    parts = []
    for label, sub in df.groupby("llm_label"):
        n = round(max_docs * len(sub) / len(df))
        parts.append(sub.sample(n=min(n, len(sub)), random_state=42))
    sampled = pd.concat(parts, ignore_index=True)

    if len(sampled) > max_docs:
        sampled = sampled.sample(n=max_docs, random_state=42)
    return sampled.sample(frac=1, random_state=42).reset_index(drop=True)


def fit_topics(docs: list[str], device: str, min_topic_size: int) -> tuple[BERTopic, list[int]]:
    embedding_model = SentenceTransformer("all-MiniLM-L6-v2", device=device)
    vectorizer = CountVectorizer(
        stop_words="english",
        min_df=10,
        max_df=0.95,
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]{2,}\b",
    )
    model = BERTopic(
        embedding_model=embedding_model,
        vectorizer_model=vectorizer,
        nr_topics="auto",
        min_topic_size=min_topic_size,
        verbose=True,
    )
    topics, _ = model.fit_transform(docs)
    return model, topics


def topic_representation(model: BERTopic, topic_id: int, n_words: int = 6) -> str:
    words = model.get_topic(topic_id)
    if not words:
        return ""
    return ", ".join(word for word, _ in words[:n_words])


def build_topic_stats(df: pd.DataFrame, model: BERTopic) -> pd.DataFrame:
    rows = []
    overall_fear = (df["llm_label"] == "Fear").mean() * 100
    for topic_id in sorted(t for t in df["topic"].unique() if t != -1):
        sub = df[df["topic"] == topic_id]
        fear = (sub["llm_label"] == "Fear").sum()
        nonfear = (sub["llm_label"] == "Non-Fear").sum()
        total = fear + nonfear
        if total == 0:
            continue
        rows.append(
            {
                "topic": topic_id,
                "representation": topic_representation(model, topic_id),
                "fear": fear,
                "nonfear": nonfear,
                "total": total,
                "fear_pct": fear / total * 100,
                "overall_fear_pct": overall_fear,
                "fear_lift_vs_overall": (fear / total * 100) - overall_fear,
            }
        )
    return pd.DataFrame(rows).sort_values(["fear_pct", "total"], ascending=[False, False])


def write_report(mode: str, df: pd.DataFrame, model: BERTopic, topic_stats: pd.DataFrame, args) -> Path:
    report_path = RESULTS_DIR / f"{mode}_bertopic_master.md"
    topic_info = model.get_topic_info()
    n_topics = len([t for t in df["topic"].unique() if t != -1])
    overall_fear = (df["llm_label"] == "Fear").mean() * 100

    lines = []
    title = "Transcript" if mode == "transcripts" else "Comment"
    lines.append(f"# BERTopic Analysis: Master {title} Topics")
    lines.append(f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
    lines.append(f"**Input**: `data/master/{'videos_master.csv' if mode == 'transcripts' else 'comments_master.csv'}`")
    lines.append(f"**Documents analyzed**: {len(df):,}")
    if args.max_docs:
        lines.append(f"**Max docs cap**: {args.max_docs:,} (stratified by `llm_label`)")
    lines.append(f"**Fear documents**: {(df['llm_label'] == 'Fear').sum():,}")
    lines.append(f"**Non-Fear documents**: {(df['llm_label'] == 'Non-Fear').sum():,}")
    lines.append(f"**Overall Fear %**: {overall_fear:.1f}%")
    lines.append(f"**Topics found**: {n_topics}")
    lines.append("")

    lines.append("## Top Topics")
    lines.append("")
    lines.append("| Topic | Count | Representation |")
    lines.append("|---:|---:|---|")
    for _, row in topic_info.head(26).iterrows():
        if row["Topic"] == -1:
            continue
        rep = row.get("Representation", row.get("Name", ""))
        if isinstance(rep, list):
            rep = ", ".join(rep[:6])
        lines.append(f"| {int(row['Topic'])} | {int(row['Count']):,} | {rep} |")
    lines.append("")

    lines.append("## Fear-Dominant Topics")
    lines.append("")
    lines.append("| Topic | Representation | Fear/Total | Fear % | Lift vs Overall |")
    lines.append("|---:|---|---:|---:|---:|")
    fear_dom = topic_stats[topic_stats["fear_pct"] > topic_stats["overall_fear_pct"]].head(20)
    for _, row in fear_dom.iterrows():
        lines.append(
            f"| {int(row['topic'])} | {row['representation']} | "
            f"{int(row['fear'])}/{int(row['total'])} | **{row['fear_pct']:.1f}%** | "
            f"{row['fear_lift_vs_overall']:+.1f}pp |"
        )
    lines.append("")

    lines.append("## Non-Fear-Dominant Topics")
    lines.append("")
    lines.append("| Topic | Representation | Fear/Total | Fear % | Lift vs Overall |")
    lines.append("|---:|---|---:|---:|---:|")
    nonfear_dom = topic_stats[topic_stats["fear_pct"] < topic_stats["overall_fear_pct"]].sort_values(
        ["fear_pct", "total"], ascending=[True, False]
    ).head(20)
    for _, row in nonfear_dom.iterrows():
        lines.append(
            f"| {int(row['topic'])} | {row['representation']} | "
            f"{int(row['fear'])}/{int(row['total'])} | {row['fear_pct']:.1f}% | "
            f"{row['fear_lift_vs_overall']:+.1f}pp |"
        )
    lines.append("")

    if mode == "comments":
        lines.append("## Notes")
        lines.append("")
        lines.append("Comment BERTopic is run on English comments only and capped by `--max-docs` when specified.")
        lines.append("Use these topics as discourse-mechanism support, not as the primary causal evidence.")
        lines.append("")

    lines.append(f"---\n*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*")
    report_path.write_text("\n".join(lines))
    return report_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["transcripts", "comments"], required=True)
    parser.add_argument("--max-docs", type=int, default=None)
    parser.add_argument("--min-topic-size", type=int, default=None)
    args = parser.parse_args()

    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    device = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}")

    df = load_docs(args.mode)
    print(f"Loaded {len(df):,} {args.mode}")
    print(f"  Fear: {(df['llm_label'] == 'Fear').sum():,}")
    print(f"  Non-Fear: {(df['llm_label'] == 'Non-Fear').sum():,}")

    df = stratified_sample(df, args.max_docs)
    print(f"Analyzing {len(df):,} docs")
    print(f"  Fear: {(df['llm_label'] == 'Fear').sum():,}")
    print(f"  Non-Fear: {(df['llm_label'] == 'Non-Fear').sum():,}")

    default_min_topic_size = 50 if args.mode == "comments" else 30
    min_topic_size = args.min_topic_size or default_min_topic_size
    model, topics = fit_topics(df["text"].tolist(), device, min_topic_size)
    df["topic"] = topics

    topic_stats = build_topic_stats(df, model)
    topic_stats.to_csv(TABLE_DIR / f"{args.mode}_bertopic_master_topic_stats.csv", index=False)

    id_cols = ["video_id", "llm_label", "topic"]
    if args.mode == "comments":
        id_cols = ["comment_id", "video_id", "llm_label", "topic"]
    df[id_cols].to_csv(TABLE_DIR / f"{args.mode}_bertopic_master_doc_topics.csv", index=False)

    report_path = write_report(args.mode, df, model, topic_stats, args)
    print(f"Topics found: {len([t for t in set(topics) if t != -1])}")
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
