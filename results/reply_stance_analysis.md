# N2: Reply Stance and Counter-Speech (Gemini-labeled sample)

Sample: 3,000 English replies (1,500 Fear-video, 1,500 Non-Fear-video), stratified 500 per parent RoBERTa sentiment per group (seed 0). Labels: `gemini-3-flash-preview`, temperature 0.1, 20 replies per request, thinking level low, codebook in `scripts/reply_stance_gemini.py`.

Because the sample is stratified by parent sentiment, the `all` rows weight positive/neutral/negative parents equally; they are not corpus prevalence estimates.

> **Validation pending:** these are zero-shot LLM labels. Jun should spot-check about 100 labels (stratified by group and label) before any number goes into the paper.

## 1. Rates by group (two-proportion z-test, Cohen's h, Holm-adjusted)

| Outcome | Parent sentiment | Fear | Non-Fear | h | p (Holm) |
|---|---|---:|---:|---:|---:|
| disagree | all | 18.9% | 12.7% | +0.171 | 1.3e-05 |
| disagree | positive | 17.8% | 6.8% | +0.343 | 7.3e-07 |
| disagree | neutral | 14.6% | 13.6% | +0.029 | 0.65 |
| disagree | negative | 24.2% | 17.6% | +0.163 | 0.021 |
| corrective | all | 13.9% | 4.4% | +0.340 | 2.5e-18 |
| corrective | positive | 9.6% | 1.8% | +0.361 | 7.3e-07 |
| corrective | neutral | 14.2% | 5.0% | +0.322 | 3.9e-06 |
| corrective | negative | 17.8% | 6.4% | +0.360 | 2.6e-07 |
| amplifying | all | 9.1% | 1.0% | +0.414 | 3.7e-23 |
| amplifying | positive | 6.6% | 0.2% | +0.430 | 2.1e-07 |
| amplifying | neutral | 8.6% | 2.0% | +0.311 | 1.3e-05 |
| amplifying | negative | 12.2% | 0.8% | +0.534 | 2.6e-12 |

## 2. Video-clustered logistic regression

`outcome ~ fear * parent_sentiment` (reference: neutral parent), Binomial GLM, SEs clustered by video. Coefficients are log-odds.

**corrective**

| Term | Coef | SE | p |
|---|---:|---:|---:|
| `Intercept` | -2.944 | 0.222 | 4.6e-40 |
| `C(parent_sentiment, Treatment('neutral'))[T.negative]` | +0.262 | 0.290 | 0.37 |
| `C(parent_sentiment, Treatment('neutral'))[T.positive]` | -1.055 | 0.404 | 0.0091 |
| `fear` | +1.146 | 0.266 | 1.7e-05 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.negative]` | +0.007 | 0.344 | 0.98 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.positive]` | +0.611 | 0.458 | 0.18 |

**amplifying**

| Term | Coef | SE | p |
|---|---:|---:|---:|
| `Intercept` | -3.892 | 0.319 | 3.3e-34 |
| `C(parent_sentiment, Treatment('neutral'))[T.negative]` | -0.928 | 0.595 | 0.12 |
| `C(parent_sentiment, Treatment('neutral'))[T.positive]` | -2.321 | 1.054 | 0.028 |
| `fear` | +1.528 | 0.363 | 2.6e-05 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.negative]` | +1.318 | 0.644 | 0.041 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.positive]` | +2.034 | 1.089 | 0.062 |

**disagree**

| Term | Coef | SE | p |
|---|---:|---:|---:|
| `Intercept` | -1.849 | 0.150 | 5.6e-35 |
| `C(parent_sentiment, Treatment('neutral'))[T.negative]` | +0.305 | 0.185 | 0.1 |
| `C(parent_sentiment, Treatment('neutral'))[T.positive]` | -0.769 | 0.217 | 0.00039 |
| `fear` | +0.083 | 0.207 | 0.69 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.negative]` | +0.319 | 0.256 | 0.21 |
| `fear:C(parent_sentiment, Treatment('neutral'))[T.positive]` | +1.005 | 0.290 | 0.00053 |

## 3. Do corrective replies get traction? (reply likes)

Cliff's delta > 0 means corrective replies get more likes than non-corrective replies in the same group (Mann-Whitney U).

| Group | Corrective n | Median likes | Mean likes | Non-corrective n | Median likes | Mean likes | Cliff's δ | p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Fear | 208 | 1 | 4.2 | 1292 | 0 | 7.8 | +0.065 | 0.097 |
| Non-Fear | 66 | 1 | 2.7 | 1434 | 0 | 6.9 | +0.099 | 0.14 |

Corrective replies, Fear vs. Non-Fear threads: Cliff's δ = -0.047, p = 0.54 (n = 208 vs 66).

## 4. Example labels (for eyeballing)

| Group | Parent | Reply | Stance | Corr. | Ampl. |
|---|---|---|---|---|---|
| Fear | people who blame health administrations for Americans health when you ask what percentage of people follow their advice (for example what pe | Holy common sense 😭 | agree | False | False |
| Fear | never wash any fruit and it's never been a problem- pleeease | Just Bcs you didn’t die doesn’t mean that isn’t disgusting | disagree | False | True |
| Fear | 50kg is healthy depending on your height btw ✌️❤️ | No not for me | disagree | False | False |
| Fear | Foods | Great. Please check your messages. | neutral | False | False |
| Fear | I've never eaten octopus because wtf... why eat that??!!!! | I don’t eat it but it’s very popular in Mexican cuisine. My dad would gobble up the lil ones. All slimy 🤮 (this memory is from when I was a  | agree | False | False |
| Non-Fear | Where do I buy these cups? | I have them available on my page | neutral | False | False |
| Non-Fear | i wish it could stop:/ | I hope it goes well :) | agree | False | False |
| Non-Fear | Not sure what I did wrong but all my pistachio white chocolate clumped together by itself.. you can see in the corners those white ball look | You might need to thin it out a little depending on how thick your pistachio cream is and then if it’s clumping add more powdered sugar and  | agree | False | False |
| Non-Fear | you're part of the problem. | I also don't think be "demonizes" other methods what he does absolutely demonize is fear mongering toward foods when all foods are pretty mu | agree | True | False |
| Non-Fear | This looks unreal!! Been looking for harissa recipes and this ateeee (no pun intended) | Omic hurraiya | neutral | False | False |

## Caveats

- Zero-shot LLM labels without human validation yet; `corrective` and `amplifying` are subjective constructs.
- Video labels are themselves LLM-assigned (Fear precision 0.72 vs. human consensus).
- Reply likes are a weak traction proxy: they depend on reply age and parent visibility.
- Stratified sample; `all` rates are not corpus prevalence.
