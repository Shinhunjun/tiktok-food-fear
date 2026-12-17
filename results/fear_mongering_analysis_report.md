# TikTok Fear-Mongering Analysis Report

**Generated:** 2026-02-02 10:20:07
**Analysis Period:** Data collected through February 2026

---

## Executive Summary

This report presents a comprehensive comparative analysis between fear-mongering food content (14,112 videos, 243,757 comments) and neutral/positive control group content (4,750 videos, 139,195 comments) on TikTok.

### Key Findings

**Hypothesis 1: Engagement Metrics**

- **play_count**: Fear-mongering is **lower** (Cohen's d = -0.080) ✅ Significant
- **digg_count**: Fear-mongering is **higher** (Cohen's d = +0.006) ✅ Significant
- **comment_count**: Fear-mongering is **higher** (Cohen's d = +0.109) ✅ Significant
- **share_count**: Fear-mongering is **lower** (Cohen's d = -0.000) ✅ Significant
- **collect_count**: Fear-mongering is **lower** (Cohen's d = -0.271) ✅ Significant

**Hypothesis 2: Monetization**

- **has_link**: Fear-mongering is **lower** (-0.66%) (2.14% vs 2.80%)
- **has_promo**: Fear-mongering is **lower** (-2.64%) (2.58% vs 5.22%)

**Hypothesis 3: Sentiment** - Analysis in progress

---

## 1. Introduction

### 1.1 Research Questions

This study investigates three primary hypotheses:

1. **H1 (Engagement):** Fear-mongering food content generates higher engagement (views, comments, likes, shares)
2. **H2 (Monetization):** Fear-mongering content is more connected to monetization strategies
3. **H3 (Sentiment):** Fear-mongering content elicits more negative emotional responses in comments

### 1.2 Data Description

- **Fear-mongering Group:** 14,112 videos across 97 fear-related keywords (e.g., 'toxic food', 'dangerous food', 'never eat this')
- **Control Group:** 4,750 videos across 49 neutral/positive keywords (e.g., 'balanced diet', 'healthy recipes', 'nutrition facts')
- **Comment Data:** 243,757 fear-mongering comments, 139,195 control comments

---

## 2. Data Overview

### 2.1 Sample Characteristics

| Group | Videos | Comments | Avg Views | Avg Comments |
|-------|--------|----------|-----------|--------------|
| Fear-mongering | 14,112 | 243,757 | 912,505 | 795 |
| Control | 4,750 | 139,195 | 1,260,825 | 435 |

### 2.2 Descriptive Statistics

Complete descriptive statistics for all engagement metrics:

| Metric        | Group          | Count   |             Mean |   Median |              Std |   Min | Max         | Q1    | Q3      |
|:--------------|:---------------|:--------|-----------------:|---------:|-----------------:|------:|:------------|:------|:--------|
| play_count    | Fear-mongering | 14,112  | 912505           |  17400   |      4.18843e+06 |     0 | 153,700,000 | 831   | 269,600 |
| play_count    | Control        | 4,750   |      1.26083e+06 |  96700   |      4.85846e+06 |     0 | 152,800,000 | 3,826 | 750,200 |
| digg_count    | Fear-mongering | 14,112  |  64949           |    532   | 366285           |     0 | 14,300,000  | 36    | 11,000  |
| digg_count    | Control        | 4,750   |  62994.1         |   3367.5 | 245669           |     0 | 5,800,000   | 122   | 32,900  |
| comment_count | Fear-mongering | 14,112  |    795.025       |     23   |   3698.82        |     0 | 133,000     | 2     | 258     |
| comment_count | Control        | 4,750   |    435.445       |     48   |   1577.73        |     0 | 51,400      | 4     | 298     |
| share_count   | Fear-mongering | 14,112  |   8076.88        |     44   |  55290           |     0 | 2,400,000   | 2     | 1,049   |
| share_count   | Control        | 4,750   |   8093.2         |    230.5 |  31892.1         |     0 | 807,400     | 4     | 3,076   |
| collect_count | Fear-mongering | 14,112  |   6660.66        |     65   |  41103           |     0 | 2,500,000   | 3     | 1,425   |
| collect_count | Control        | 4,750   |  22081.7         |    871.5 |  88355.6         |     0 | 3,000,000   | 16    | 9,883   |

---

## 3. Hypothesis 1: Engagement Analysis

### 3.1 Statistical Tests

All metrics showed non-normal distributions (Shapiro-Wilk test, p < 0.05), therefore Mann-Whitney U tests were used.

| Metric        |   Fear_Mean |    Control_Mean |   Difference | Test           |   Statistic |   P_value |   Adjusted_P_value |   Cohens_d | Effect_Size   | Significant   |
|:--------------|------------:|----------------:|-------------:|:---------------|------------:|----------:|-------------------:|-----------:|:--------------|:--------------|
| play_count    |  912505     |     1.26083e+06 |  -348320     | Mann-Whitney U | 2.68376e+07 |         0 |                  0 |     -0.08  | Small         | True          |
| digg_count    |   64949     | 62994.1         |     1954.89  | Mann-Whitney U | 2.72024e+07 |         0 |                  0 |      0.006 | Small         | True          |
| comment_count |     795.025 |   435.445       |      359.581 | Mann-Whitney U | 3.10624e+07 |         0 |                  0 |      0.109 | Small         | True          |
| share_count   |    8076.88  |  8093.2         |      -16.327 | Mann-Whitney U | 2.84219e+07 |         0 |                  0 |     -0     | Small         | True          |
| collect_count |    6660.66  | 22081.7         |   -15421.1   | Mann-Whitney U | 2.45033e+07 |         0 |                  0 |     -0.271 | Small         | True          |

### 3.2 Interpretation

**Key Findings:**

- **play_count**: Control content has **significantly higher** engagement (Cohen's d = -0.080, effect size: Small)
- **digg_count**: Fear-mongering content has **significantly higher** engagement (Cohen's d = +0.006, effect size: Small)
- **comment_count**: Fear-mongering content has **significantly higher** engagement (Cohen's d = +0.109, effect size: Small)
- **share_count**: Control content has **significantly higher** engagement (Cohen's d = -0.000, effect size: Small)
- **collect_count**: Control content has **significantly higher** engagement (Cohen's d = -0.271, effect size: Small)

### 3.3 Visualizations

![Engagement Box Plots](../figures/01_basic_stats/boxplots_engagement.png)

![Mean Comparison](../figures/01_basic_stats/barchart_means.png)

![Views vs Comments](../figures/01_basic_stats/scatter_views_comments.png)

---

## 4. Hypothesis 2: Monetization Analysis

### 4.1 Monetization Rates

| Feature   |   Fear_Count |   Fear_Rate |   Control_Count |   Control_Rate |   Difference |
|:----------|-------------:|------------:|----------------:|---------------:|-------------:|
| has_link  |          302 |       0.021 |             133 |          0.028 |       -0.007 |
| has_promo |          364 |       0.026 |             248 |          0.052 |       -0.026 |

### 4.2 Chi-Square Tests

| Feature   |   Chi2 |   P_value |   Cramers_V | Effect_Size   | Significant   |
|:----------|-------:|----------:|------------:|:--------------|:--------------|
| has_link  |  6.581 |      0.01 |       0.019 | Small         | True          |
| has_promo | 78.159 |      0    |       0.064 | Small         | True          |

### 4.3 Hashtag Analysis

**Top 10 Hashtags by Group:**

| Fear-mongering | Count | Control | Count |
|----------------|-------|---------|-------|
| #fyp | 2,888 | #fyp | 605 |
| #food | 1,417 | #mealprep | 448 |
| #health | 1,221 | #health | 381 |
| #foryou | 765 | #healthyrecipes | 356 |
| #viral | 748 | #nutrition | 351 |
| #foryoupage | 608 | #healthy | 294 |
| #nutrition | 579 | #food | 259 |
| #guthealth | 444 | #healthylifestyle | 243 |
| #healthy | 393 | #healthyeating | 223 |
| #fypシ | 390 | #highprotein | 219 |

### 4.4 Interpretation

Contrary to expectations, **control group content shows higher monetization rates**:

- Link in bio: Control (2.80%) vs Fear-mongering (2.14%)
- Promo keywords: Control (5.22%) vs Fear-mongering (2.58%)

Both differences are statistically significant but with small effect sizes (Cramér's V < 0.1).

### 4.5 Visualizations

![Monetization Rates](../figures/02_monetization/monetization_rates.png)

![Top Hashtags](../figures/02_monetization/top_hashtags.png)

---

## 5. Hypothesis 3: Sentiment Analysis

⚠️ **Sentiment analysis is still in progress.** This section will be updated when complete.

---

## 6. Discussion

### 6.1 Summary of Findings

| Hypothesis | Result | Evidence |
|------------|--------|----------|
| H1: Higher Engagement | ✅ Partially Supported | Higher comment count, but lower views |
| H2: More Monetization | ❌ **Rejected** | Control has higher rates |
| H3: More Negative Sentiment | ⏳ Pending | Analysis in progress |

### 6.2 Interpretation

The findings present a **nuanced picture** of fear-mongering content:

1. **Engagement is mixed**: Fear-mongering drives more comments (likely debates/controversy) but fewer views and saves
2. **Monetization is lower**: Control content creators are more likely to use monetization strategies
3. **Quality vs Quantity**: Higher comment count may reflect controversy rather than genuine engagement

---

## 7. Limitations

1. **Sample Imbalance**: 3:1 ratio (Fear:Control) may affect statistical power
2. **Temporal Effects**: Data collected at single timepoint, trends may vary
3. **Confounding Variables**: Author popularity, video length not controlled
4. **Language Diversity**: RoBERTa model optimized for English, may misclassify non-English comments
5. **Causality**: Correlational analysis cannot establish causal relationships

---

## 8. Future Work

- **Propensity Score Matching**: Control for confounding variables
- **Topic Modeling**: Identify specific themes in fear-mongering content
- **Temporal Analysis**: Track how engagement/sentiment changes over time
- **Author-Level Analysis**: Examine creator strategies and follower base
- **Content Quality Metrics**: Assess factual accuracy and misinformation

---

## 9. Conclusion

This comprehensive analysis reveals that **fear-mongering content does not consistently outperform neutral content** across all metrics. While it generates more comments (potentially driven by controversy), it attracts fewer views and is less connected to monetization strategies.

The findings suggest that **quality content with positive framing may be more sustainable** for content creators seeking long-term engagement and monetization success.

---

## Appendix

### A. Statistical Methods

- **Mann-Whitney U Test**: Non-parametric test for comparing distributions
- **Chi-Square Test**: Test for independence in categorical variables
- **Cohen's d**: Effect size measure (Small: <0.5, Medium: 0.5-0.8, Large: >0.8)
- **Cramér's V**: Effect size for chi-square (Small: <0.3, Medium: 0.3-0.5, Large: >0.5)
- **Bonferroni Correction**: Adjust p-values for multiple comparisons

### B. Data Sources

- **Platform**: TikTok
- **Collection Method**: Playwright-based web scraping with API interception
- **Collection Period**: January 2026
- **Sentiment Model**: cardiffnlp/twitter-roberta-base-sentiment-latest
