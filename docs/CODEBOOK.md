# Fear-Mongering Classification Codebook v1.0

## Overview

This codebook provides guidelines for classifying TikTok videos about food and nutrition as either **Fear-Mongering (FM)**, **Non-Fear-Mongering (Non-FM)**, or **Legitimate Warning (LW)**.

## Categories

### FM (Fear-Mongering)

Content that uses **alarmist language, urgency, absolutist claims, or hidden-truth framing** to create unnecessary fear about food/nutrition.

**Key Indicators:**
1. **Alarmist Terminology**
   - "toxic", "poison", "deadly", "killing you", "destroying your health"
   - "dangerous", "harmful", "cancer-causing" (without evidence)

2. **Urgency Language**
   - "Stop eating NOW", "Before it's too late"
   - "Throw this away immediately", "Check your pantry"

3. **Absolutist Claims**
   - "Never eat this", "Always avoid", "The worst thing you can eat"
   - "100% toxic", "No one should ever consume"

4. **Hidden-Truth Framing**
   - "What they don't tell you", "The secret they're hiding"
   - "Big food doesn't want you to know", "Exposed"

5. **Conspiracy Undertones**
   - "Banned in other countries but legal here"
   - "The FDA is lying", "Doctors won't tell you"

### Non-FM (Non-Fear-Mongering)

**Neutral, balanced, or educational content** about food/nutrition that does not use fear tactics.

**Characteristics:**
- Presents information objectively
- Uses balanced language ("some research suggests", "may be linked to")
- Provides context and nuance
- Acknowledges uncertainty
- Does not create urgency or panic
- Educational tone without alarm

**Examples:**
- Recipe tutorials
- Nutrition facts explanations
- Balanced comparisons of food options
- General health tips without fear tactics

### LW (Legitimate Warning)

**Factually accurate health warnings** presented responsibly.

**Characteristics:**
- Based on verified information (FDA recalls, CDC alerts)
- Specific to particular batches/brands
- Provides actionable information
- Cites official sources
- Does not generalize beyond the specific issue

**Examples:**
- "FDA has recalled X brand due to contamination"
- "Allergen alert: Product contains undeclared nuts"
- "E. coli outbreak linked to specific farm"

---

## Decision Tree

```
1. Is there a SPECIFIC, VERIFIED health warning?
   ├─ YES → Is it from an official source (FDA, CDC)?
   │         ├─ YES → LW (Legitimate Warning)
   │         └─ NO → Continue to step 2
   └─ NO → Continue to step 2

2. Does the content use FEAR-INDUCING language?
   ├─ YES → Check for indicators:
   │         - Alarmist terms (toxic, poison, deadly)?
   │         - Urgency language (stop now, before it's too late)?
   │         - Absolutist claims (never, always, worst)?
   │         - Hidden-truth framing (they don't want you to know)?
   │         - Conspiracy undertones?
   │
   │         If 2+ indicators present → FM (Fear-Mongering)
   │         If 1 indicator present → Consider context, may be FM
   │
   └─ NO → Non-FM
```

---

## Examples

### FM Examples

**Example 1: Clear FM**
> "This ingredient is literally KILLING you and it's in 90% of foods. Stop eating it NOW before it destroys your gut. They don't want you to know this."

- Indicators: Alarmist ("killing"), Urgency ("NOW"), Hidden-truth framing ("they don't want you to know")
- Label: **FM**

**Example 2: Moderate FM**
> "Never buy bread with this ingredient. It's banned in Europe but the FDA still allows it. Throw away anything with this in your pantry."

- Indicators: Absolutist ("never"), Conspiracy ("banned in Europe"), Urgency ("throw away")
- Label: **FM**

**Example 3: Subtle FM**
> "If you're eating seed oils, you need to stop. They're causing inflammation in your body and could be linked to every disease."

- Indicators: Urgency ("need to stop"), Absolutist ("every disease")
- Label: **FM**

### Non-FM Examples

**Example 1: Educational**
> "Here's a quick breakdown of different cooking oils and their smoke points. Olive oil is great for lower heat cooking, while avocado oil can handle higher temperatures."

- No fear indicators, educational tone
- Label: **Non-FM**

**Example 2: Balanced Health Info**
> "Some studies suggest that reducing processed food intake may have health benefits. Here are some easy meal prep ideas using whole ingredients."

- Balanced language ("some studies suggest", "may have")
- Label: **Non-FM**

**Example 3: Recipe Content**
> "Making a healthy smoothie today! Adding spinach, banana, and protein powder. Great for post-workout recovery."

- No health claims, just recipe
- Label: **Non-FM**

### LW Examples

**Example 1: Recall Warning**
> "Important: If you bought X brand lettuce, check the batch number. FDA recalled it due to E. coli contamination. Specific batches listed in comments."

- Specific, verified, actionable
- Label: **LW**

**Example 2: Allergy Alert**
> "Heads up for those with nut allergies: Company X recalled their cookies because they may contain undeclared almonds."

- Specific product, verified allergen issue
- Label: **LW**

---

## Edge Cases

### Satire/Parody
- If clearly satirical or making fun of fear-mongering → **Non-FM**
- Look for "/s", "jk", or comedic tone

### Borderline Cases
- When uncertain, consider: "Would a reasonable person feel fearful after watching this?"
- If primarily educational with ONE fear word → likely **Non-FM**
- If multiple fear indicators even with some facts → likely **FM**

### "Debunking" Content
- If video debunks fear-mongering claims → **Non-FM**
- If video claims to debunk but reinforces fear → **FM**

---

## Rating Instructions

1. **Read/watch the transcript carefully**
2. **Identify any fear indicators** (list them)
3. **Apply the decision tree**
4. **Assign label**: FM, Non-FM, or LW
5. **Note any uncertainty** in the notes field

### Labels to Use
- `FM` - Fear-Mongering
- `Non-FM` - Non-Fear-Mongering
- `LW` - Legitimate Warning
- `UNSURE` - If genuinely cannot decide (use sparingly)

### Rating Quality Tips
- Take breaks every 50 videos to avoid fatigue
- Rate independently (do not discuss with other rater until complete)
- When unsure, note the specific reason in the notes field
- Trust your first instinct after applying the decision tree

---

## Questions?

Contact: [Add researcher contact]

---

*Version 1.0 - Created for TikTok Fear-Mongering Research Project*
