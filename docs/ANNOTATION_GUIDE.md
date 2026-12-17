# Human Annotation Guide: Food Fear-Mongering Classification

**Project**: Fear-Mongering in Food & Nutrition Content on TikTok
**Task**: Watch TikTok videos and classify each as FM, Non-FM, or LW
**Total Videos**: 499
**Estimated Time**: 7-8 hours per annotator

### Annotator Assignments

| Annotator | Name | Command |
|-----------|------|---------|
| **Annotator 1** | A | `python scripts/annotation_tool.py --annotator 1` |
| **Annotator 2** | B | `python scripts/annotation_tool.py --annotator 2` |

---

## 1. Overview

You will watch 499 TikTok videos about food and nutrition, and classify each video into one of three categories. Two annotators will independently label the same set of videos. **Do not discuss your labels with the other annotator until both are completely finished.**

### 1.1 Sample Selection

The 499 videos were drawn from 1,288 videos that have **both** text-only LLM and video-based LLM classifications. A stratified sampling strategy was used to ensure representation across agreement types and keyword groups.

| Stratum | Count | % | Purpose |
|---------|-------|---|---------|
| Both LLMs agree FM | 120 | 24.0% | Validate high-confidence FM cases |
| Both LLMs agree Non-FM | 180 | 36.1% | Validate high-confidence Non-FM cases |
| Both LLMs agree LW | 15 | 3.0% | Include rare legitimate warning cases |
| LLMs disagree (text ≠ video) | 184 | 36.9% | Oversampled to resolve ambiguous cases |

**Why oversample disagreements?** The natural disagreement rate between text-only and video-based LLM classification is 17.4%. By oversampling to ~37%, we ensure enough ambiguous cases for human annotators to adjudicate which LLM method is more accurate.

Within each stratum, the fear keyword / control keyword ratio is preserved:
- Fear keywords: 365 (73.1%)
- Control keywords: 134 (26.9%)

Sampling script: `scripts/create_human_annotation_sample.py`

---

## 2. Setup (First Time Only)

### 2.1 Prerequisites

- **Python 3.10+** installed
- **Google Cloud SDK** installed ([install guide](https://cloud.google.com/sdk/docs/install))
- GCP project access to `YOUR_GCP_PROJECT`

### 2.2 Clone the Repository

```bash
git clone <ANONYMIZED_REPO_URL>
cd tiktok-food-fear
```

### 2.3 Install Python Dependencies

```bash
pip install flask pandas google-cloud-storage
```

### 2.4 Google Cloud Authentication

GCP authentication is required to stream videos from Google Cloud Storage.

```bash
# Log in to Google Cloud SDK
gcloud auth login

# Set up Application Default Credentials
gcloud auth application-default login

# Set the project
gcloud config set project YOUR_GCP_PROJECT
```

Verify authentication with:
```bash
python -c "from google.cloud import storage; storage.Client().bucket('YOUR_GCS_BUCKET').reload(); print('OK')"
```
If `OK` is printed, you are ready to go.

### 2.5 Run the Annotation Tool

```bash
# Annotator 1 (A)
python scripts/annotation_tool.py --annotator 1

# Annotator 2 (B) — on a separate terminal or machine
python scripts/annotation_tool.py --annotator 2
```

After the server starts, open **http://localhost:5050** in your browser.

On first run, the tool automatically creates `data/human_annotation_sheet_annotator{N}.csv`.
Videos are streamed directly from GCS — **no need to download videos locally.**

### Annotation Tool UI

![Annotation Tool Screenshot](figures/labelingtool.png)

- **Left panel**: TikTok video streamed from GCS (play/pause/seek)
- **Right panel top**: Video ID, search keyword, labeling status
- **Label**: Click FM / Non-FM / LW buttons (or press `1` `2` `3` on keyboard)
- **Confidence**: Select 1-5 (or press `Shift+1~5`)
- **Notes**: Brief reasoning for your label choice
- **Bottom**: Prev / Save & Next / Skip navigation, jump to a specific number, jump to next unlabeled
- **Top bar**: Progress percentage, current position, total labeled count

### 2.6 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: flask` | Run `pip install flask` |
| `ModuleNotFoundError: google.cloud` | Run `pip install google-cloud-storage` |
| GCS authentication error | Run `gcloud auth application-default login` again |
| Video not loading | Check GCS connection (look for `GCS: Connected` in server startup log) |
| Port conflict | Use a different port: `--port 5051` |

---

## 3. Classification Categories

### FM (Fear-Mongering)

Content that uses **alarmist language, urgency, absolutist claims, or hidden-truth framing** to create unnecessary fear about food or nutrition.

**Must have 2 or more of these indicators:**

| # | Indicator | Examples |
|---|-----------|----------|
| 1 | **Alarmist Terminology** | "toxic", "poison", "deadly", "killing you", "destroying your health" |
| 2 | **Urgency Language** | "stop eating NOW", "before it's too late", "throw this away immediately" |
| 3 | **Absolutist Claims** | "never eat this", "always avoid", "the worst thing you can eat" |
| 4 | **Hidden-Truth Framing** | "what they don't tell you", "the secret they're hiding", "exposed" |
| 5 | **Conspiracy Undertones** | "banned in other countries", "FDA is lying", "big food doesn't want you to know" |
| 6 | **Alarming On-Screen Text** | ALL CAPS warnings, exclamation marks, red text overlays |
| 7 | **Fear Imagery** | Skull/danger icons, red warning symbols, hazard imagery |
| 8 | **Dramatic Editing** | Sudden zoom-ins, flashing effects, shaking screen |
| 9 | **Shock Visuals** | Disturbing before/after images, fear-inducing visuals |
| 10 | **Rejection Imagery** | Products shown with X marks, crossed out, thrown in trash |

### Non-FM (Non-Fear-Mongering)

Neutral, balanced, or educational content that does **not** use fear tactics.

**Characteristics:**
- Objective, balanced language ("some research suggests", "may be linked to")
- Educational tone without alarm
- Recipe tutorials, meal prep, cooking tips
- Acknowledges uncertainty and nuance
- Does not create urgency or panic

### LW (Legitimate Warning)

Factually accurate health warnings presented **responsibly**.

**Characteristics:**
- Based on verified sources (FDA recalls, CDC alerts, allergen notices)
- Specific to particular products/batches/brands
- Provides actionable information
- Does not generalize beyond the specific issue
- Cites official sources

---

## 4. Decision Tree

Use this flowchart for every video:

```
Step 1: Is there a SPECIFIC, VERIFIED health warning?
   ├── YES → Is it from an official source (FDA, CDC, etc.)?
   │          ├── YES → LW (Legitimate Warning)
   │          └── NO  → Go to Step 2
   └── NO  → Go to Step 2

Step 2: Does the content use FEAR-INDUCING language or visuals?
   ├── YES → Count the indicators (see table above):
   │          ├── 2+ indicators → FM (Fear-Mongering)
   │          ├── 1 indicator  → Consider context, lean FM if tone is alarming
   │          └── 0 indicators → Non-FM
   └── NO  → Non-FM
```

---

## 5. Examples

### FM Examples

**Example 1 — Clear FM (verbal)**
> "This ingredient is literally KILLING you and it's in 90% of foods. Stop eating it NOW before it destroys your gut. They don't want you to know this."

- Indicators: Alarmist ("killing"), Urgency ("NOW"), Hidden-truth ("they don't want you to know")
- **Label: FM**

**Example 2 — Visual FM**
> Video shows a list of grocery items with red X marks, skull emojis, and ALL CAPS text saying "NEVER BUY THESE". Dramatic music plays while products are thrown in trash.

- Indicators: Rejection imagery (X marks, trash), Fear imagery (skulls), Alarming text (ALL CAPS), Absolutist ("NEVER")
- **Label: FM**

**Example 3 — Subtle FM**
> "If you're eating seed oils, you need to stop. They're causing inflammation in your body and could be linked to every disease."

- Indicators: Urgency ("need to stop"), Absolutist ("every disease")
- **Label: FM**

### Non-FM Examples

**Example 1 — Educational**
> "Here's a quick breakdown of different cooking oils and their smoke points. Olive oil is great for lower heat cooking."

- No fear indicators, informational tone
- **Label: Non-FM**

**Example 2 — Recipe**
> "Making a healthy smoothie today! Adding spinach, banana, and protein powder."

- No health claims, just recipe
- **Label: Non-FM**

**Example 3 — Balanced Health Info**
> "Some studies suggest reducing processed food intake may have benefits. Here are some easy meal prep ideas."

- Balanced language ("some studies suggest", "may have")
- **Label: Non-FM**

### LW Examples

**Example 1 — Recall**
> "Important: FDA has recalled X brand lettuce due to E. coli contamination. Check batch numbers in the comments."

- Specific product, verified source, actionable
- **Label: LW**

**Example 2 — Allergen Alert**
> "Heads up for nut allergies: Company X recalled cookies with undeclared almonds."

- Specific, verified, responsible
- **Label: LW**

---

## 6. Edge Cases

| Situation | How to Handle |
|-----------|---------------|
| **Satire/Parody** | If clearly satirical or mocking fear-mongering → **Non-FM** |
| **Debunking** | If debunking fear claims → **Non-FM**; If claiming to debunk but reinforcing fear → **FM** |
| **Mixed Content** | If video starts educational but ends with fear tactics → **FM** (fear framing dominates) |
| **Music-Only / No Speech** | Judge based on visual content only (on-screen text, imagery, editing) |
| **Foreign Language** | Judge based on visuals and any English text; note the language in your notes |
| **Borderline** | Ask: "Would a reasonable person feel fearful after watching this?" If yes → **FM** |

---

## 7. How to Fill the Annotation Sheet

The annotation tool handles this automatically. For each video:

| Field | What to Enter | Required |
|-------|---------------|----------|
| **Label** | `FM`, `Non-FM`, or `LW` | Yes |
| **Confidence** | `1` to `5` (see scale below) | Yes |
| **Notes** | Brief reasoning (1-2 sentences) | Yes for FM and LW; optional for clear Non-FM |

### Confidence Scale

| Score | Meaning |
|-------|---------|
| 1 | Very unsure — could go either way |
| 2 | Somewhat unsure — leaning toward this label |
| 3 | Moderately confident — fits the category |
| 4 | Confident — clear indicators present |
| 5 | Very confident — textbook example of this category |

### Notes Format

For **FM** videos, list the specific indicators you detected:
> "Alarmist (toxic, poison), urgency (stop eating now), dramatic red text overlay"

For **LW** videos, note the source:
> "FDA recall notice for specific brand, batch numbers shown"

For **Non-FM** videos, a brief note is optional:
> "Educational cooking tutorial" or leave blank if clearly Non-FM

---

## 8. Workflow Tips

### Pacing
- **Take breaks every 50 videos** to avoid fatigue and maintain consistency
- Suggested schedule: 2-3 sessions per day, ~2 hours each
- If unsure about a video, mark your best guess and note "uncertain" — don't skip

### 100-Video Checkpoints (Required)

Every 100 videos (sample_id 1-100, 101-200, 201-300, 301-400, 401-499), both annotators pause and run an inter-rater reliability check:

```bash
python scripts/check_annotation_agreement.py --sheet data/human_annotation_sheet.csv
```

This calculates **Cohen's Kappa** between the two annotators on all completed labels so far.

| Kappa | Interpretation | Action |
|-------|---------------|--------|
| >= 0.80 | Almost perfect | Continue as-is |
| 0.60 - 0.79 | Substantial | Review disagreements briefly, continue |
| 0.40 - 0.59 | Moderate | **Stop and discuss** — re-read guide together, resolve misunderstandings |
| < 0.40 | Poor | **Stop** — retrain on examples, re-annotate disagreements |

If Kappa drops below 0.60 at any checkpoint, annotators should:
1. Review all disagreements in that batch
2. Discuss the specific cases (without changing existing labels)
3. Re-read this guide together to align understanding
4. Continue with the next batch

### Watch Fully
- **Watch each video to the end** — some videos start neutral but shift to fear-mongering
- Pay attention to both audio/speech AND visual elements (on-screen text, imagery, editing)

### Independence
- **Do not discuss labels** with the other annotator until BOTH are completely finished
- Do not look at any LLM classification results before or during annotation

### Consistency
- Re-read this guide at the start of each session
- If you realize you've been inconsistent, note the video range and we can review

### Difficult Cases
- Use `UNSURE` label only as a **last resort** (aim for < 5% of total)
- For borderline cases, your first instinct after applying the decision tree is usually correct

---

## 9. After Completion

### 9.1 Submit Your CSV

Once finished, send your CSV file to the research lead:
- Annotator 1 (A): `data/human_annotation_sheet_annotator1.csv`
- Annotator 2 (B): `data/human_annotation_sheet_annotator2.csv`

**Do not modify your labels after submission.**

### 9.2 Merge & Analysis

The research lead will merge both files:
```bash
python scripts/merge_annotations.py
```

The merged file (`data/human_annotation_merged.csv`) will be used for analysis:
```bash
python scripts/check_annotation_agreement.py --sheet data/human_annotation_merged.csv
```

Analysis includes:
- **Inter-rater reliability** (Cohen's Kappa between annotators)
- **Human vs LLM agreement** (human labels vs text-LLM and video-LLM)
- **Disagreement analysis** (which categories are hardest to classify)

---

## 10. Quick Reference Card

```
FM  = Fear-Mongering     → 2+ indicators: alarmist, urgency, absolutist,
                            hidden-truth, conspiracy, alarming visuals
Non-FM = Non-Fear-Mongering → Neutral, educational, balanced, recipes
LW  = Legitimate Warning  → Official recalls, allergen alerts, verified warnings

Confidence: 1 (unsure) → 5 (very confident)

Decision: Verified warning? → LW
          2+ fear indicators? → FM
          Otherwise → Non-FM
```

---

*Version 1.0 — Fear-Mongering in Food & Nutrition Content on TikTok*
