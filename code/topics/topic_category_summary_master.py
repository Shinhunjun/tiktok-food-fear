"""
Build paper-facing topic category tables from manually audited BERTopic topics.

This script does not refit BERTopic. It collapses manually checked topic IDs
into interpretable categories and records noisy/off-domain topics that should
not be used as headline evidence.

Outputs:
  - results/topic_category_summary_master.md
  - results/tables/topic_category_summary_master.csv
  - results/tables/topic_category_exclusions_master.csv
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(__file__).parent.parent
TABLE_DIR = ROOT / "results" / "tables"
RESULTS_DIR = ROOT / "results"


CATEGORY_MAP = [
    # Fear-overrepresented, comment topics.
    ("comments", 336, "Fear-overrepresented", "GMO / bioengineered / industrial ingredients", "GMO and genetically modified crop debate"),
    ("comments", 546, "Fear-overrepresented", "GMO / bioengineered / industrial ingredients", "Bioengineered ingredients"),
    ("comments", 218, "Fear-overrepresented", "Seed oils and industrial fats", "Seed oils, canola oil"),
    ("comments", 588, "Fear-overrepresented", "Seed oils and industrial fats", "Palm oil"),
    ("comments", 1455, "Fear-overrepresented", "Seed oils and industrial fats", "Seed oil good/bad debate"),
    ("comments", 421, "Fear-overrepresented", "Toxicity and food-safety risk", "Grapes toxic to dogs"),
    ("comments", 938, "Fear-overrepresented", "Toxicity and food-safety risk", "Cyanide/arsenic and toxic substances"),
    ("comments", 874, "Fear-overrepresented", "Toxicity and food-safety risk", "Raw food and travel-related food risk"),
    ("comments", 787, "Fear-overrepresented", "Toxicity and food-safety risk", "Raw shrimp / lime / raw seafood"),
    ("comments", 443, "Fear-overrepresented", "Chemicals, pesticides, and additives", "Chemicals and pesticides"),
    ("comments", 466, "Fear-overrepresented", "Chemicals, pesticides, and additives", "US-vs-Europe ingredient comparison"),
    ("comments", 404, "Fear-overrepresented", "Institutional distrust", "FDA, pharma, government, corporations"),
    ("comments", 775, "Fear-overrepresented", "Institutional distrust", "Gates/WEF/population-control framing"),
    ("comments", 1006, "Fear-overrepresented", "Institutional distrust", "Population agenda/control framing"),
    ("comments", 430, "Fear-overrepresented", "Organic / purity skepticism", "Organic, USDA, certified food skepticism"),
    ("comments", 295, "Fear-overrepresented", "Body metrics and health anxiety", "Weight/height adequacy discussion"),
    ("comments", 1045, "Fear-overrepresented", "Metabolic and chronic-health concern", "Blood sugar, thyroid, healthcare"),
    # Fear-overrepresented, transcript topics.
    ("transcripts", 15, "Fear-overrepresented", "Hormone-risk food lists", "Testosterone-lowering food lists"),
    ("transcripts", 55, "Fear-overrepresented", "Zoonotic disease and outbreak risk", "Animal-to-human virus spread"),
    ("transcripts", 47, "Fear-overrepresented", "Foodborne illness and raw-food risk", "Raw sprouts/oysters/food poisoning"),
    ("transcripts", 16, "Fear-overrepresented", "Institutional distrust", "Poisoned food/water and system distrust"),
    ("transcripts", 4, "Fear-overrepresented", "Kitchen plastics and microplastics", "Plastic cutting boards, PFAS, dishwasher pods"),
    ("transcripts", 9, "Fear-overrepresented", "Natural-medicine and health-risk claims", "Garlic, blood pressure, heavy metals"),
    ("transcripts", 18, "Fear-overrepresented", "Natural-medicine and health-risk claims", "Honey authenticity and natural-health discourse"),
    # Non-Fear-overrepresented, comment topics.
    ("comments", 636, "Non-Fear-overrepresented", "Recipes and cooking practice", "Batch cooking"),
    ("comments", 659, "Non-Fear-overrepresented", "Recipes and cooking practice", "Zucchini cooking"),
    ("comments", 363, "Non-Fear-overrepresented", "Recipes and cooking practice", "Cookbook and recipe requests"),
    ("comments", 352, "Non-Fear-overrepresented", "Kitchen tools and storage", "Containers and food storage"),
    ("comments", 292, "Non-Fear-overrepresented", "Taste reactions and compliments", "Looks delish / positive food reaction"),
    ("comments", 752, "Non-Fear-overrepresented", "Taste reactions and compliments", "Yum / looks good"),
    ("comments", 300, "Non-Fear-overrepresented", "Supportive social feedback", "Proud / doing amazing"),
    ("comments", 473, "Non-Fear-overrepresented", "Supportive social feedback", "Talent compliments"),
    # Non-Fear-overrepresented, transcript topics.
    ("transcripts", 22, "Non-Fear-overrepresented", "Kitchen skills and tools", "Cutting/chopping/knife skills"),
    ("transcripts", 8, "Non-Fear-overrepresented", "Kitchen hacks and home improvement", "Kitchen hacks and space"),
    ("transcripts", 17, "Non-Fear-overrepresented", "Kitchen cleaning and maintenance", "Cleaning kitchen tools"),
    ("transcripts", 45, "Non-Fear-overrepresented", "Gratitude / celebratory affect", "Beautiful day / gratitude"),
    ("transcripts", 49, "Non-Fear-overrepresented", "Gratitude / celebratory affect", "Happy birthday / celebration"),
]


EXCLUSIONS = [
    ("comments", 921, "repeated short phrase", "fast food lies"),
    ("comments", 877, "repeated request phrase", "offer please"),
    ("comments", 873, "repeated short phrase", "no more burgers"),
    ("comments", 493, "brand pun / meme-like cluster", "unlucky/lucky charms"),
    ("comments", 348, "off-domain recovery/religious support", "May Allah grant shifa"),
    ("comments", 323, "off-domain event-specific cluster", "pilot/emergency story"),
    ("comments", 330, "off-domain relationship/life story", "first love/marriage"),
    ("comments", 335, "repeated code phrase", "Manuscript67"),
    ("comments", 383, "repeated code phrase", "Manuscript 67"),
    ("comments", 327, "animal-health support but not food-fear mechanism", "puppy/parvo support"),
    ("transcripts", 23, "mostly non-English / mixed relevance", "multi-language harmful foods"),
    ("transcripts", 7, "mostly non-English / mixed relevance", "Chinese food/health clips"),
    ("transcripts", 28, "comedy/off-domain", "coworker food poisoning joke"),
    ("transcripts", 35, "scripted comedy/off-domain", "poisoned food joke"),
    ("transcripts", 42, "off-domain day-of-week audio", "Monday-Friday audio"),
]


def load_stats(mode: str) -> pd.DataFrame:
    return pd.read_csv(TABLE_DIR / f"{mode}_bertopic_master_topic_stats.csv")


def build_category_rows() -> pd.DataFrame:
    stats = {
        "comments": load_stats("comments"),
        "transcripts": load_stats("transcripts"),
    }
    mapping = pd.DataFrame(
        CATEGORY_MAP,
        columns=["mode", "topic", "direction", "category", "manual_note"],
    )
    rows = []
    for (mode, direction, category), group in mapping.groupby(["mode", "direction", "category"], sort=False):
        s = stats[mode]
        merged = group.merge(s, on="topic", how="left")
        if merged["total"].isna().any():
            missing = merged[merged["total"].isna()]["topic"].tolist()
            raise ValueError(f"Missing topics for {mode}: {missing}")
        fear = int(merged["fear"].sum())
        nonfear = int(merged["nonfear"].sum())
        total = fear + nonfear
        overall = float(merged["overall_fear_pct"].iloc[0])
        fear_pct = fear / total * 100 if total else 0
        rows.append(
            {
                "mode": mode,
                "direction": direction,
                "category": category,
                "topic_ids": ", ".join(str(int(t)) for t in merged["topic"]),
                "n_topics": len(merged),
                "fear": fear,
                "nonfear": nonfear,
                "total": total,
                "fear_pct": fear_pct,
                "overall_fear_pct": overall,
                "fear_lift_vs_overall": fear_pct - overall,
                "manual_notes": "; ".join(merged["manual_note"]),
            }
        )
    return pd.DataFrame(rows)


def build_exclusion_rows() -> pd.DataFrame:
    stats = {
        "comments": load_stats("comments"),
        "transcripts": load_stats("transcripts"),
    }
    rows = []
    for mode, topic, reason, note in EXCLUSIONS:
        s = stats[mode]
        match = s[s["topic"] == topic]
        if match.empty:
            continue
        row = match.iloc[0].to_dict()
        rows.append(
            {
                "mode": mode,
                "topic": topic,
                "reason": reason,
                "manual_note": note,
                "representation": row["representation"],
                "fear": int(row["fear"]),
                "nonfear": int(row["nonfear"]),
                "total": int(row["total"]),
                "fear_pct": float(row["fear_pct"]),
                "overall_fear_pct": float(row["overall_fear_pct"]),
            }
        )
    return pd.DataFrame(rows)


def write_report(categories: pd.DataFrame, exclusions: pd.DataFrame) -> None:
    lines = [
        "# Topic Category Summary: Manually Audited BERTopic Topics",
        f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}",
        "",
        "This report collapses manually checked BERTopic topics into higher-level categories for paper presentation. It is a presentation/robustness layer on top of the full BERTopic outputs, not a new topic model.",
        "",
        "## Category Summary",
        "",
        "| Mode | Direction | Category | Topic IDs | Fear/Total | Fear % | Lift vs baseline | Notes |",
        "|---|---|---|---|---:|---:|---:|---|",
    ]
    for _, row in categories.sort_values(["direction", "mode", "fear_lift_vs_overall"], ascending=[True, True, False]).iterrows():
        lines.append(
            f"| {row['mode']} | {row['direction']} | {row['category']} | {row['topic_ids']} | "
            f"{int(row['fear'])}/{int(row['total'])} | {row['fear_pct']:.1f}% | "
            f"{row['fear_lift_vs_overall']:+.1f}pp | {row['manual_notes']} |"
        )

    lines += [
        "",
        "## Excluded or Appendix-Only Topics",
        "",
        "These topics were manually checked and should not be used as headline evidence because they are repetitive, off-domain, event-specific, mostly non-English, or otherwise weak for the paper claim.",
        "",
        "| Mode | Topic | Reason | Fear/Total | Fear % | Representation | Manual note |",
        "|---|---:|---|---:|---:|---|---|",
    ]
    for _, row in exclusions.sort_values(["mode", "reason", "topic"]).iterrows():
        lines.append(
            f"| {row['mode']} | {int(row['topic'])} | {row['reason']} | "
            f"{int(row['fear'])}/{int(row['total'])} | {row['fear_pct']:.1f}% | "
            f"{row['representation']} | {row['manual_note']} |"
        )

    lines += [
        "",
        "## Recommended Paper Use",
        "",
        "- Use the category summary rather than raw BERTopic word labels.",
        "- Present topic modeling as mechanism/qualitative evidence, not primary causal identification.",
        "- Report Fear-overrepresentation relative to the corpus baseline rather than implying all selected topics are Fear-majority.",
        "- Move excluded/noisy topics to appendix or omit them from paper figures.",
        "",
        "---",
        f"*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}*",
    ]
    (RESULTS_DIR / "topic_category_summary_master.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    categories = build_category_rows()
    exclusions = build_exclusion_rows()
    categories.to_csv(TABLE_DIR / "topic_category_summary_master.csv", index=False)
    exclusions.to_csv(TABLE_DIR / "topic_category_exclusions_master.csv", index=False)
    write_report(categories, exclusions)
    print(f"Wrote {RESULTS_DIR / 'topic_category_summary_master.md'}")
    print(f"Wrote {TABLE_DIR / 'topic_category_summary_master.csv'}")
    print(f"Wrote {TABLE_DIR / 'topic_category_exclusions_master.csv'}")


if __name__ == "__main__":
    main()
