# Text Annotation Guide (Annotator 2)

**Project**: Fear-Mongering in Food & Nutrition Content on TikTok
**Task**: Read TikTok video descriptions/hashtags/subtitles and classify as **FM** or **Non-FM**
**Total**: 1,000 samples (5 batches × 200)
**Estimated Time**: ~3-4 hours total (~40 min per batch)

---

## 1. Setup

### Install

```bash
git clone <ANONYMIZED_REPO_URL>
cd tiktok-food-fear
pip install flask
```

### Run

```bash
python scripts/text_annotation_tool.py --annotator 2 --batch 1
```

Then open **http://localhost:5050** in your browser.

> Port busy? Add `--port 5051`

### All 5 batches (do them in order)

```bash
python scripts/text_annotation_tool.py --annotator 2 --batch 1
python scripts/text_annotation_tool.py --annotator 2 --batch 2
python scripts/text_annotation_tool.py --annotator 2 --batch 3
python scripts/text_annotation_tool.py --annotator 2 --batch 4
python scripts/text_annotation_tool.py --annotator 2 --batch 5
```

---

## 2. What You'll See

Each item shows three pieces of text (no video):

| Section | Description |
|---------|-------------|
| **Video Description** | The caption/text posted with the TikTok video |
| **Hashtags** | Hashtags used in the post |
| **Voice-to-Text** | Auto-transcribed audio (shown only if available) |

On the right panel you'll choose a **Label**, **Confidence**, and optionally write **Notes**.

---

## 3. Labels (2 categories)

### FM (Fear-Mongering)

Content that uses **fear, alarm, or exaggeration** to discourage eating specific foods.

**Look for 2+ of these indicators:**

| Indicator | Examples |
|-----------|----------|
| Alarmist language | "toxic", "poison", "deadly", "killing you", "destroying your health" |
| Urgency | "stop eating NOW", "before it's too late", "throw this away immediately" |
| Absolutist claims | "never eat this", "always avoid", "the worst thing you can eat" |
| Hidden-truth framing | "what they don't tell you", "the secret they're hiding", "exposed" |
| Conspiracy undertones | "banned in other countries", "FDA is lying", "big food doesn't want you to know" |

### Non-FM (Non-Fear-Mongering)

**Everything else** — neutral info, recipes, educational, positive, or unrelated content.

- Balanced language ("some research suggests", "may be linked to")
- Recipe/cooking/meal prep content
- General health tips without fear framing
- Factual nutritional information (even if negative, as long as it's balanced)

---

## 4. Decision Tree

```
Step 1: Does the text use FEAR-INDUCING language?
   ├── YES → Count indicators from the table above:
   │          ├── 2+ indicators → FM
   │          └── 0-1 indicators → lean Non-FM (unless tone is clearly alarming)
   └── NO  → Non-FM
```

**Quick test**: "Would a reasonable person feel fearful after reading this?" → If yes, **FM**.

---

## 5. Examples

### FM Examples

> "This ingredient is literally KILLING you and it's in 90% of foods. Stop eating it NOW before it destroys your gut."
> → Alarmist + Urgency + Hidden-truth → **FM**

> "If you're eating seed oils, you need to stop. They're causing inflammation and could be linked to every disease."
> → Urgency + Absolutist → **FM**

> "5 foods you should NEVER feed your kids #toxicfood #parenting"
> → Absolutist + Alarmist hashtag → **FM**

### Non-FM Examples

> "Here's a quick breakdown of different cooking oils and their smoke points."
> → Informational, no fear → **Non-FM**

> "Making a healthy smoothie today! Adding spinach, banana, and protein powder."
> → Recipe content → **Non-FM**

> "Some studies suggest reducing processed food intake may have benefits."
> → Balanced language → **Non-FM**

---

## 6. Confidence (1-5)

| Score | Meaning |
|-------|---------|
| 1 | Very uncertain — could go either way |
| 2 | Somewhat uncertain |
| 3 | Moderate confidence |
| 4 | Confident — clear case |
| 5 | Very confident — textbook example |

---

## 7. Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `1` | Select FM |
| `2` | Select Non-FM |
| `Shift + 1~5` | Set confidence |
| `→` or `Enter` | Save & Next |
| `←` | Previous |
| `S` | Skip (no save) |

**Fastest workflow**: `1` or `2` → `Shift+4` → `Enter`

---

## 8. Tips

- **You can stop and resume anytime** — the tool saves to CSV and picks up where you left off
- **Do not look at Annotator 1's labels** — we need independent annotations
- If truly unsure, go with your gut and set low confidence (1 or 2)
- Take breaks every 50-100 items to stay consistent
- Notes are optional but helpful for ambiguous cases

---

## 9. Edge Cases

| Situation | Label |
|-----------|-------|
| Satire/parody of fear-mongering | Non-FM |
| Debunking fear claims | Non-FM |
| Claims to debunk but actually reinforces fear | FM |
| Mixed: starts educational, ends with fear | FM |
| Legitimate FDA recall / allergen alert | Non-FM (not fear-mongering, just factual) |
| Foreign language (can't understand) | Skip or best guess + low confidence + note |

---

## Questions?

Reach out to the lead annotator anytime.
