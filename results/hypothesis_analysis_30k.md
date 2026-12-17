# TikTok Fear-Mongering: Hypothesis Analysis Report
**Date:** 2026-03-23

## Data Loading & Preprocessing

- LLM classifications raw rows: 28,648
- After error exclusion and deduplication: 28,446
- Fear: 5,150  |  Non-Fear: 23,296
- keyword_group distribution:
  - fear: 24,283
  - control: 3,764
  - unknown: 399

- Research API rows: 249,453
- Comment sentiments rows: 365,697

- Merged (LLM + API): 24,307 videos
  - Fear: 5,034  |  Non-Fear: 19,273

---

## H1: Engagement Analysis — Fear vs Non-Fear

**Hypothesis:** Fear-mongering videos have higher engagement than non-fear videos.

### Overall: Fear vs Non-Fear

| Metric | Fear N | Fear Median | NonFear N | NonFear Median | Mann-Whitney U | p-value | Cohen's d | Effect |
|--------|--------|-------------|-----------|----------------|----------------|---------|-----------|--------|
| Views (raw) | 5,034 | 2884.0 | 19,273 | 3310.0 | 47235548 | p = 0.0040 | 0.005 | negligible |
| Likes (raw) | 5,034 | 80.0 | 19,273 | 118.0 | 45267071 | p < 0.001 | -0.012 | negligible |
| Comments (raw) | 5,034 | 4.0 | 19,273 | 4.0 | 48997496 | p = 0.2671 | 0.047 | negligible |
| Shares (raw) | 5,034 | 6.5 | 19,273 | 3.0 | 55425712 | p < 0.001 | 0.083 | negligible |
| Saves (raw) | 5,034 | 6.0 | 19,273 | 5.0 | 50852210 | p < 0.001 | 0.019 | negligible |
| Like Rate (per view) | 5,005 | 0.0 | 19,164 | 0.0 | 40819197 | p < 0.001 | -0.153 | negligible |
| Comment Rate (per view) | 5,005 | 0.0 | 19,164 | 0.0 | 47517222 | p = 0.3120 | -0.019 | negligible |
| Share Rate (per view) | 5,005 | 0.0 | 19,164 | 0.0 | 59892914 | p < 0.001 | 0.035 | negligible |
| Save Rate (per view) | 5,005 | 0.0 | 19,164 | 0.0 | 53588010 | p < 0.001 | 0.106 | negligible |

### By Keyword Group

#### keyword_group = `fear` (Fear n=5,027, Non-Fear n=19,256)

| Metric | Fear Median | NonFear Median | p-value | Cohen's d | Effect |
|--------|-------------|----------------|---------|-----------|--------|
| Views (raw) | 2871.0 | 3304.0 | p = 0.0038 | 0.005 | negligible |
| Likes (raw) | 80.0 | 118.0 | p < 0.001 | -0.012 | negligible |
| Comments (raw) | 4.0 | 4.0 | p = 0.2874 | 0.047 | negligible |
| Shares (raw) | 6.0 | 3.0 | p < 0.001 | 0.083 | negligible |
| Saves (raw) | 6.0 | 5.0 | p < 0.001 | 0.019 | negligible |
| Like Rate (per view) | 0.0 | 0.0 | p < 0.001 | -0.153 | negligible |
| Comment Rate (per view) | 0.0 | 0.0 | p = 0.2882 | -0.019 | negligible |
| Share Rate (per view) | 0.0 | 0.0 | p < 0.001 | 0.035 | negligible |
| Save Rate (per view) | 0.0 | 0.0 | p < 0.001 | 0.106 | negligible |

#### keyword_group = `control` (Fear n=3, Non-Fear n=14)

| Metric | Fear Median | NonFear Median | p-value | Cohen's d | Effect |
|--------|-------------|----------------|---------|-----------|--------|

---

## H3: Comment Sentiment Analysis — Fear vs Non-Fear

**Hypothesis:** Fear videos attract more negative comments than non-fear videos.

### Overall Sentiment Distribution

- **Fear** (n=65,175 comments): Negative=24.0%, Neutral=47.9%, Positive=28.1%
- **Non-Fear** (n=300,522 comments): Negative=15.0%, Neutral=45.0%, Positive=40.0%

**Chi-square test (overall):** chi2=4690.79, df=2, p < 0.001

Contingency table:

| Label | negative | neutral | positive | Total |
|-------|----------|---------|----------|-------|
| Fear | 15,611 (24.0%) | 31,231 (47.9%) | 18,333 (28.1%) | 65,175 |
| Non-Fear | 45,028 (15.0%) | 135,277 (45.0%) | 120,217 (40.0%) | 300,522 |

### By Keyword Group

#### keyword_group = `fear`

Chi-square: chi2=2423.92, df=2, p < 0.001

| Label | negative | neutral | positive | Total |
|-------|----------|---------|----------|-------|
| Fear | 14,835 (24.3%) | 29,145 (47.8%) | 17,033 (27.9%) | 61,013 |
| Non-Fear | 32,313 (17.9%) | 79,243 (44.0%) | 68,637 (38.1%) | 180,193 |

#### keyword_group = `control`

Chi-square: chi2=308.83, df=2, p < 0.001

| Label | negative | neutral | positive | Total |
|-------|----------|---------|----------|-------|
| Fear | 648 (17.8%) | 1,865 (51.3%) | 1,126 (30.9%) | 3,639 |
| Non-Fear | 11,775 (10.5%) | 52,281 (46.6%) | 48,037 (42.9%) | 112,093 |

#### keyword_group = `unknown`

Chi-square: chi2=81.00, df=2, p < 0.001

| Label | negative | neutral | positive | Total |
|-------|----------|---------|----------|-------|
| Fear | 128 (24.5%) | 221 (42.3%) | 174 (33.3%) | 523 |
| Non-Fear | 940 (11.4%) | 3,753 (45.6%) | 3,543 (43.0%) | 8,236 |

### Negative Comment Rate per Video (Fear vs Non-Fear)

- **Fear** (n=2,737 videos): mean neg rate=0.229, median=0.182
- **Non-Fear** (n=12,873 videos): mean neg rate=0.140, median=0.053
- Mann-Whitney U=21605594, p < 0.001, Cohen's d=0.420 (small)

---

## H4: Temporal Trends — Fear Prevalence by Year

**Hypothesis:** Fear-mongering prevalence has increased over time (2020–2026).

| Year | Fear | Non-Fear | Total | Fear % |
|------|------|----------|-------|--------|
| 2020 | 119.0 | 1,440.0 | 1,559.0 | 7.6% |
| 2021 | 242.0 | 1,761.0 | 2,003.0 | 12.1% |
| 2022 | 549.0 | 3,352.0 | 3,901.0 | 14.1% |
| 2023 | 1,074.0 | 3,995.0 | 5,069.0 | 21.2% |
| 2024 | 1,635.0 | 4,894.0 | 6,529.0 | 25.0% |
| 2025 | 1,193.0 | 3,339.0 | 4,532.0 | 26.3% |
| 2026 | 218.0 | 489.0 | 707.0 | 30.8% |

**Spearman correlation:** rho=1.000, p < 0.001

**Chi-square test (year x label):** chi2=564.44, df=6, p < 0.001

### Fear Prevalence by Year and Keyword Group

#### keyword_group = `fear`

| Year | Fear | Non-Fear | Total | Fear % |
|------|------|----------|-------|--------|
| 2020 | 119.0 | 1,440.0 | 1,559.0 | 7.6% |
| 2021 | 242.0 | 1,760.0 | 2,002.0 | 12.1% |
| 2022 | 549.0 | 3,352.0 | 3,901.0 | 14.1% |
| 2023 | 1,074.0 | 3,992.0 | 5,066.0 | 21.2% |
| 2024 | 1,634.0 | 4,890.0 | 6,524.0 | 25.0% |
| 2025 | 1,191.0 | 3,333.0 | 4,524.0 | 26.3% |
| 2026 | 218.0 | 489.0 | 707.0 | 30.8% |
Spearman rho=1.000, p < 0.001

#### keyword_group = `control`

| Year | Fear | Non-Fear | Total | Fear % |
|------|------|----------|-------|--------|
| 2021 | 0.0 | 1.0 | 1.0 | 0.0% |
| 2023 | 0.0 | 3.0 | 3.0 | 0.0% |
| 2024 | 1.0 | 4.0 | 5.0 | 20.0% |
| 2025 | 2.0 | 6.0 | 8.0 | 25.0% |
Spearman rho=0.949, p = 0.0513

---

## Additional: Top Indicators for Fear vs Non-Fear Videos

Frequency count of `indicators` field from LLM classifications (pipe-delimited tags).

### Fear (n=5,034 videos, 13,508 total indicator mentions)

| Rank | Indicator | Count | % of Videos |
|------|-----------|-------|-------------|
| 1 | Alarmist terminology | 2,685 | 53.3% |
| 2 | Absolutist claims | 2,385 | 47.4% |
| 3 | Alarming on-screen text | 2,206 | 43.8% |
| 4 | Hidden-truth framing | 1,456 | 28.9% |
| 5 | Shock visuals | 1,237 | 24.6% |
| 6 | Urgency language | 834 | 16.6% |
| 7 | Fear imagery | 831 | 16.5% |
| 8 | Conspiracy undertones | 785 | 15.6% |
| 9 | Rejection imagery | 527 | 10.5% |
| 10 | Dramatic editing | 431 | 8.6% |
| 11 | alarmist terminology | 19 | 0.4% |
| 12 | alarming on-screen text | 18 | 0.4% |
| 13 | absolutist claims | 18 | 0.4% |
| 14 | hidden-truth framing | 15 | 0.3% |
| 15 | conspiracy undertones | 11 | 0.2% |
| 16 | shock visuals | 9 | 0.2% |
| 17 | Sensationalized framing | 8 | 0.2% |
| 18 | fear imagery | 4 | 0.1% |
| 19 | urgency language | 4 | 0.1% |
| 20 | Shock visuals/descriptions | 3 | 0.1% |

### Non-Fear (n=19,273 videos, 51 total indicator mentions)

| Rank | Indicator | Count | % of Videos |
|------|-----------|-------|-------------|
| 1 | rejection imagery | 17 | 0.1% |
| 2 | Alarming on-screen text | 11 | 0.1% |
| 3 | Dramatic editing | 6 | 0.0% |
| 4 | hidden-truth framing | 3 | 0.0% |
| 5 | Alarmist terminology | 2 | 0.0% |
| 6 | absolutist claims | 2 | 0.0% |
| 7 | Rejection imagery | 2 | 0.0% |
| 8 | educational | 1 | 0.0% |
| 9 | balanced | 1 | 0.0% |
| 10 | scientific evidence | 1 | 0.0% |
| 11 | debunking alarmist claims | 1 | 0.0% |
| 12 | alarming on-screen text | 1 | 0.0% |
| 13 | Absolutist claims | 1 | 0.0% |
| 14 | fear imagery | 1 | 0.0% |
| 15 | Hidden-truth framing | 1 | 0.0% |

### Indicator Overlap: Fear vs Non-Fear

Top 15 indicators disproportionately appearing in **Fear** videos (highest Fear/NonFear ratio):

| Indicator | Fear Count | Fear Rate | NonFear Count | NonFear Rate | Ratio |
|-----------|------------|-----------|---------------|--------------|-------|
| Fear imagery | 831 | 0.165 | 0 | 0.000 | inf |
| alarmist terminology | 19 | 0.004 | 0 | 0.000 | inf |
| Urgency language | 834 | 0.166 | 0 | 0.000 | inf |
| conspiracy undertones | 11 | 0.002 | 0 | 0.000 | inf |
| Conspiracy undertones | 785 | 0.156 | 0 | 0.000 | inf |
| Sensationalized framing | 8 | 0.002 | 0 | 0.000 | inf |
| Shock visuals | 1,237 | 0.246 | 0 | 0.000 | inf |
| shock visuals | 9 | 0.002 | 0 | 0.000 | inf |
| Absolutist claims | 2,385 | 0.474 | 1 | 0.000 | 9131.1x |
| Hidden-truth framing | 1,456 | 0.289 | 1 | 0.000 | 5574.4x |
| Alarmist terminology | 2,685 | 0.533 | 2 | 0.000 | 5139.8x |
| Rejection imagery | 527 | 0.105 | 2 | 0.000 | 1008.8x |
| Alarming on-screen text | 2,206 | 0.438 | 11 | 0.001 | 767.8x |
| Dramatic editing | 431 | 0.086 | 6 | 0.000 | 275.0x |
| alarming on-screen text | 18 | 0.004 | 1 | 0.000 | 68.9x |

Top 15 indicators disproportionately appearing in **Non-Fear** videos (lowest finite Fear/NonFear ratio, excluding indicators absent from Non-Fear):

| Indicator | Fear Count | Fear Rate | NonFear Count | NonFear Rate | Ratio |
|-----------|------------|-----------|---------------|--------------|-------|
| rejection imagery | 2 | 0.000 | 17 | 0.001 | 0.4504x |
| fear imagery | 4 | 0.001 | 1 | 0.000 | 15.3143x |
| hidden-truth framing | 15 | 0.003 | 3 | 0.000 | 19.1428x |
| absolutist claims | 18 | 0.004 | 2 | 0.000 | 34.4571x |
| alarming on-screen text | 18 | 0.004 | 1 | 0.000 | 68.9142x |
| Dramatic editing | 431 | 0.086 | 6 | 0.000 | 275.0186x |
| Alarming on-screen text | 2,206 | 0.438 | 11 | 0.001 | 767.8015x |
| Rejection imagery | 527 | 0.105 | 2 | 0.000 | 1008.8271x |
| Alarmist terminology | 2,685 | 0.533 | 2 | 0.000 | 5139.8495x |
| Hidden-truth framing | 1,456 | 0.289 | 1 | 0.000 | 5574.3917x |
| Absolutist claims | 2,385 | 0.474 | 1 | 0.000 | 9131.1293x |

---

## Additional: Author-Level Analysis

**Note:** `author_follower_count` is all zeros in the Research API export (likely a data collection limitation). Follower stats are omitted.

- **Fear**: 5,034 videos from 4,598 unique authors (1.09 videos/author)
- **Non-Fear**: 19,273 videos from 18,256 unique authors (1.06 videos/author)

### Repeat Fear-Mongers (authors with multiple Fear-labeled videos)

| Fear video count range | # Authors | # Fear Videos |
|------------------------|-----------|----------------|
| 1–1 | 4,208 | 4,208 |
| 2–4 | 390 | 826 |
| 5–9 | 0 | 0 |
| 10–19 | 0 | 0 |
| 20–+ | 0 | 0 |

Top 20 most prolific Fear video authors:

| Rank | author_unique_id | Fear Video Count |
|------|-----------------|------------------|
| 1 | drmindypelz | 4 |
| 2 | organic_tarzan | 4 |
| 3 | jigsaw_health | 4 |
| 4 | yourguide2healthyliving | 3 |
| 5 | timburmaster | 3 |
| 6 | healthcrib_ | 3 |
| 7 | healthwithhunter | 3 |
| 8 | gopurehealth1 | 3 |
| 9 | stevehochman | 3 |
| 10 | 404aska | 3 |
| 11 | iamseanchristopher | 3 |
| 12 | purehealthfit | 3 |
| 13 | foods_insight | 3 |
| 14 | moredrpompa | 3 |
| 15 | nontoxicdad | 3 |
| 16 | doctor_james_smith | 3 |
| 17 | daveaspreyofficial | 3 |
| 18 | autoimmune_aware_for_all | 3 |
| 19 | yoyonomore | 3 |
| 20 | timelessherb | 3 |

### Author Overlap

- Authors posting ONLY Fear videos: 4,218
- Authors posting ONLY Non-Fear videos: 17,876
- Authors posting BOTH Fear and Non-Fear: 380

**Videos per author — Fear:** mean=1.09, median=1.0, max=4
**Videos per author — Non-Fear:** mean=1.06, median=1.0, max=4
Mann-Whitney U=43304030, p < 0.001, Cohen's d=0.151 (negligible)

---

## Summary of Key Findings

| Hypothesis | Finding | Statistical Support |
|------------|---------|---------------------|
| H1: Engagement | Fear videos median 2884 views vs Non-Fear 3310 | U-test p = 0.0040, d=0.005 (negligible) |
| H1: Like Rate | Fear like rate median 0.0289 vs Non-Fear 0.0379 | U-test p < 0.001, d=-0.153 (negligible) |
| H3: Sentiment | Fear videos have higher negative comment rates (0.229 vs 0.140) | U-test p < 0.001, d=0.420 (small) |
| H4: Temporal | Spearman rho=1.000 for Fear% ~ year | p < 0.001 |
| Topics | Distinct indicator patterns separate Fear from Non-Fear | Indicator frequency analysis |
| Authors | Fear videos concentrated among repeat creators | Author-level frequency analysis |
