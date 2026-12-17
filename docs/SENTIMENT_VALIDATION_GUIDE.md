# Sentiment Validation Guide

Manual validation of the RoBERTa comment-sentiment classifier
(`cardiffnlp/twitter-roberta-base-sentiment-latest`) that underlies claims C2
(more negative affective environment) and C3 (asymmetric positivity damping).
The goal is to report how well the automatic labels match human judgment, so the
sentiment-dependent results can survive reviewer scrutiny.

## What was sampled

- Source: `data/master/comments_master.csv` (English, labeled comments).
- Design: **stratified** by predicted sentiment (positive / neutral / negative)
  × keyword group (fear / control), **60 per stratum = 360 comments**.
- The sample is **blind**: `data/sentiment_validation/validation_sheet.csv` does
  **not** contain the model label. The model labels live in
  `validation_key.csv` (do not open before labeling).

## How to label

1. Copy the sheet to your own file:
   - Annotator 1 → `data/sentiment_validation/validation_sheet_annotator1.csv`
   - Annotator 2 → `data/sentiment_validation/validation_sheet_annotator2.csv`
2. For each row, read `text` and fill `human_sentiment` with exactly one of:
   `positive`, `neutral`, `negative`.
3. **Do not** look at the key or discuss labels with the other annotator until
   both are done.

### Labeling rubric

- **positive** — expresses approval, gratitude, enthusiasm, reassurance, humor
  that is clearly good-natured (e.g., "this helped me so much, thank you!").
- **negative** — expresses fear, anger, disgust, alarm, blame, or distress
  (e.g., "this is poison, stop eating it").
- **neutral** — factual, a question, or affectively flat (e.g., "what brand is
  that?", "it has 19 ingredients").
- Judge the **comment's own sentiment**, not whether you agree with it and not
  the video's stance. If genuinely mixed/ambiguous, pick the dominant tone;
  use neutral only when there is no clear affective lean.

## How to score

After one or both sheets are filled:

```bash
python scripts/score_sentiment_validation.py \
    data/sentiment_validation/validation_sheet_annotator1.csv \
    data/sentiment_validation/validation_sheet_annotator2.csv   # 2nd is optional
```

This writes `results/sentiment_validation_report.md` with:

- model-vs-human **accuracy**, **macro-F1**, **Cohen's kappa**, per-class
  precision/recall/F1, and a confusion matrix (per annotator);
- **inter-annotator agreement** and RoBERTa accuracy on agreed items (if two
  annotators labeled).

## Reporting in the paper

Add the headline numbers (accuracy, macro-F1, kappa, and per-class recall for the
negative class, which C2/C3 depend on most) to the Data & Methods "Sentiment
Analysis" subsection or a short validation paragraph, and cite the report file.

## Reproducing the sample

```bash
python scripts/build_sentiment_validation_sample.py   # seed=42, 60/stratum
```
