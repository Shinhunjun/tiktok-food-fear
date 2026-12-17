# Video Annotation Guide: Fear-Appeal Classification

**Project**: Fear-Mongering in Food & Nutrition Content on TikTok
**Task**: Watch TikTok videos and classify each as **Fear** or **Non-Fear**
**Total Videos**: 1,000 (500 fear-keyword + 500 control-keyword)
**Estimated Time**: ~15 hours per annotator (~1 min/video)

### Annotator Assignments

| Annotator | Name | Command |
|-----------|------|---------|
| **Annotator 1** | A | `python scripts/video_annotation_tool.py --annotator 1` |
| **Annotator 2** | B | `python scripts/video_annotation_tool.py --annotator 2` |

---

## 1. Overview

You will watch 1,000 TikTok videos about food and nutrition, and classify each video as either **Fear** or **Non-Fear**. Two annotators will independently label the same set of videos. **Do not discuss your labels with the other annotator until both are completely finished.**

### 1.1 Sample Selection

The 1,000 videos were sampled from 4,043 downloaded TikTok videos using stratified sampling (keyword × year strata, square-root proportional allocation):

| Group | Count | Description |
|-------|-------|-------------|
| Fear keywords | 500 | Videos collected using fear-related search keywords |
| Control keywords | 500 | Videos collected using neutral food/nutrition keywords |

**17 fear keywords** (e.g., `food fear`, `toxic ingredients`, `chemicals in food`) and **22 control keywords** (e.g., `healthy recipes`, `meal prep ideas`, `nutrition facts`) are represented across the sample.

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

### 2.4 Environment Variables

Copy the example file and fill in the GCP project ID:

```bash
cp .env.example .env
```

Edit `.env` and set:
```
GCP_PROJECT_ID=YOUR_GCP_PROJECT
```

### 2.5 Google Cloud Authentication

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
python -c "from google.cloud import storage; storage.Client().bucket('fear-research-new-video').reload(); print('OK')"
```
If `OK` is printed, you are ready to go.

### 2.6 Run the Annotation Tool

```bash
# Annotator 1 (A)
python scripts/video_annotation_tool.py --annotator 1

# Annotator 2 (B) — on a separate terminal or machine
python scripts/video_annotation_tool.py --annotator 2
```

After the server starts, open **http://localhost:5051** in your browser.

On first run, the tool automatically creates `data/multimodal_sample/video_annotation_sheet_annotator{N}.csv`.
Videos are streamed directly from GCS — **no need to download videos locally.**

### Annotation Tool UI

- **Left panel**: TikTok video streamed from GCS (play/pause/seek)
- **Right panel top**: Video ID, search keyword, video description, labeling status
- **Label**: Click **Fear** / **Non-Fear** buttons (or press `1` / `2` on keyboard)
- **Confidence**: Select 1-5 (or press `Shift+1~5`)
- **Notes**: Brief reasoning for your label choice
- **Bottom**: Prev / Save & Next / Skip navigation, jump to a specific number, jump to next unlabeled
- **Top bar**: Progress percentage, current position, total labeled count

### 2.7 Troubleshooting

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: flask` | Run `pip install flask` |
| `ModuleNotFoundError: google.cloud` | Run `pip install google-cloud-storage` |
| `GCS: Not available (Project was not passed)` | Create `.env` file with `GCP_PROJECT_ID=YOUR_GCP_PROJECT` (see step 2.4) |
| GCS authentication error | Run `gcloud auth application-default login` again |
| Video not loading | Check GCS connection (look for `GCS: Connected` in server startup log) |
| Port conflict | Use a different port: `--port 5052` |

---

## 3. Classification Categories

### Fear

Content that uses **fear-inducing language, alarmist claims, urgency, or sensationalized framing** to create unnecessary fear 다운about food or nutrition.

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

### Non-Fear

**Everything else** — neutral, balanced, educational, or recipe content that does not use fear tactics. This also includes:

- **Legitimate warnings** (e.g., FDA recalls, allergen alerts) presented responsibly
- **Educational content** without alarmist framing
- **Recipe tutorials**, meal prep, cooking tips
- **Balanced health information** that acknowledges nuance
- **Satire/parody** clearly mocking fear-mongering

---

## 4. Decision Tree

Use this flowchart for every video:

```
Step 1: Does the content use FEAR-INDUCING language or visuals?
   ├── YES → Count the indicators (see table above):
   │          ├── 2+ indicators → Fear
   │          ├── 1 indicator  → Consider context:
   │          │                   - If overall tone is alarming → Fear
   │          │                   - If tone is educational/balanced → Non-Fear
   │          └── 0 indicators → Non-Fear
   └── NO  → Non-Fear
```

**Key question**: "Would a reasonable person feel unnecessarily fearful about food after watching this video?"
- If **yes** → **Fear**
- If **no** → **Non-Fear**

---

## 5. Examples

### Fear Examples

**Example 1 — Clear Fear (verbal)**
> "This ingredient is literally KILLING you and it's in 90% of foods. Stop eating it NOW before it destroys your gut. They don't want you to know this."

- Indicators: Alarmist ("killing"), Urgency ("NOW"), Hidden-truth ("they don't want you to know")
- **Label: Fear**

**Example 2 — Visual Fear**
> Video shows a list of grocery items with red X marks, skull emojis, and ALL CAPS text saying "NEVER BUY THESE". Dramatic music plays while products are thrown in trash.

- Indicators: Rejection imagery (X marks, trash), Fear imagery (skulls), Alarming text (ALL CAPS), Absolutist ("NEVER")
- **Label: Fear**

**Example 3 — Subtle Fear**
> "If you're eating seed oils, you need to stop. They're causing inflammation in your body and could be linked to every disease."

- Indicators: Urgency ("need to stop"), Absolutist ("every disease")
- **Label: Fear**

### Non-Fear Examples

**Example 1 — Educational**
> "Here's a quick breakdown of different cooking oils and their smoke points. Olive oil is great for lower heat cooking."

- No fear indicators, informational tone
- **Label: Non-Fear**

**Example 2 — Recipe**
> "Making a healthy smoothie today! Adding spinach, banana, and protein powder."

- No health claims, just recipe
- **Label: Non-Fear**

**Example 3 — Balanced Health Info**
> "Some studies suggest reducing processed food intake may have benefits. Here are some easy meal prep ideas."

- Balanced language ("some studies suggest", "may have")
- **Label: Non-Fear**

**Example 4 — Legitimate Warning (still Non-Fear)**
> "Important: FDA has recalled X brand lettuce due to E. coli contamination. Check batch numbers in the comments."

- Specific product, verified source, actionable, no fear-mongering
- **Label: Non-Fear**

---

## 6. Edge Cases

| Situation | How to Handle |
|-----------|---------------|
| **Satire/Parody** | If clearly satirical or mocking fear-mongering → **Non-Fear** |
| **Debunking** | If debunking fear claims → **Non-Fear**; If claiming to debunk but reinforcing fear → **Fear** |
| **Mixed Content** | If video starts educational but ends with fear tactics → **Fear** (fear framing dominates) |
| **Music-Only / No Speech** | Judge based on visual content only (on-screen text, imagery, editing) |
| **Foreign Language** | Judge based on visuals and any English text; note the language in your notes |
| **Legitimate Recall/Alert** | FDA recalls, allergen alerts, verified health warnings → **Non-Fear** |
| **Borderline** | Ask: "Would a reasonable person feel fearful after watching this?" If yes → **Fear** |

---

## 7. How to Fill the Annotation Sheet

The annotation tool handles this automatically. For each video:

| Field | What to Enter | Required |
|-------|---------------|----------|
| **Label** | `Fear` or `Non-Fear` | Yes |
| **Confidence** | `1` to `5` (see scale below) | Yes |
| **Notes** | Brief reasoning (1-2 sentences) | Yes for Fear; optional for clear Non-Fear |

### Confidence Scale

| Score | Meaning |
|-------|---------|
| 1 | Very unsure — could go either way |
| 2 | Somewhat unsure — leaning toward this label |
| 3 | Moderately confident — fits the category |
| 4 | Confident — clear indicators present |
| 5 | Very confident — textbook example of this category |

### Notes Format

For **Fear** videos, list the specific indicators you detected:
> "Alarmist (toxic, poison), urgency (stop eating now), dramatic red text overlay"

For **Non-Fear** videos, a brief note is optional:
> "Educational cooking tutorial" or leave blank if clearly Non-Fear

---

## 8. Workflow Tips

### Pacing
- **Take breaks every 50 videos** to avoid fatigue and maintain consistency
- Suggested schedule: 2-3 sessions per day, ~2 hours each
- If unsure about a video, mark your best guess and note "uncertain" — don't skip

### 100-Video Checkpoints (Required)

Every 100 videos (sample_id 1–100, 101–200, ... 901–1000), both annotators pause and run an inter-rater reliability check:

```bash
python scripts/check_annotation_agreement.py --sheet data/multimodal_sample/video_annotation_sheet.csv
```

| Kappa | Interpretation | Action |
|-------|---------------|--------|
| >= 0.80 | Almost perfect | Continue as-is |
| 0.60 - 0.79 | Substantial | Review disagreements briefly, continue |
| 0.40 - 0.59 | Moderate | **Stop and discuss** — re-read guide together, resolve misunderstandings |
| < 0.40 | Poor | **Stop** — retrain on examples, re-annotate disagreements |

### Watch Fully
- **Watch each video to the end** — some videos start neutral but shift to fear-mongering
- Pay attention to both audio/speech AND visual elements (on-screen text, imagery, editing)

### Independence
- **Do not discuss labels** with the other annotator until BOTH are completely finished
- Do not look at any LLM classification results before or during annotation

### Consistency
- Re-read this guide at the start of each session
- If you realize you've been inconsistent, note the video range and we can review

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `1` | Label as **Fear** |
| `2` | Label as **Non-Fear** |
| `Shift+1` to `Shift+5` | Set confidence level |
| `→` (Right arrow) | Save & Next |
| `←` (Left arrow) | Previous |

---

## 9. After Completion

### 9.1 Submit Your CSV

Once finished, send your CSV file to the research lead:
- Annotator 1 (A): `data/multimodal_sample/video_annotation_sheet_annotator1.csv`
- Annotator 2 (B): `data/multimodal_sample/video_annotation_sheet_annotator2.csv`

**Do not modify your labels after submission.**

### 9.2 Analysis

The research lead will merge and analyze both files:
- **Inter-rater reliability** (Cohen's Kappa between annotators)
- **Human vs LLM agreement** (human labels vs LLM classification)
- **Disagreement analysis** (which cases are hardest to classify)

---

## 10. Quick Reference Card

```
Fear     = Fear-inducing content → 2+ indicators: alarmist, urgency,
           absolutist, hidden-truth, conspiracy, alarming vis
           uals
Non-Fear = Everything else → Neutral, educational, balanced, recipes,
           legitimate warnings

Confidence: 1 (unsure) → 5 (very confident)

Decision: 2+ fear indicators? → Fear
          Otherwise → Non-Fear

Keyboard: 1 = Fear, 2 = Non-Fear, Shift+1~5 = Confidence
```

---

*Version 1.0 — Video Annotation for Fear-Mongering in Food & Nutrition Content on TikTok*
