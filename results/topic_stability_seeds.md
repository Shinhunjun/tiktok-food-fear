# N4: BERTopic Seed Stability for RQ3 Topic Categories
**Date**: 2026-10-05

The master BERTopic pipeline (all-MiniLM-L6-v2, numeric-filtered CountVectorizer, `nr_topics="auto"`, default UMAP/HDBSCAN settings) is re-fit with fixed UMAP seeds. The original runs had no fixed seed. Each paper category is defined by its documents in the original run; in each seed we locate those documents and ask whether they again fall into Fear-overrepresented topics.

Metrics: **coverage** = share of the category's documents in the single best-matching seed topic; **best fear %** = Fear share of that topic; **in Fear-over topics** = share of the category's non-outlier documents assigned to any topic whose Fear share exceeds the corpus baseline (**≥2×** = at least twice the baseline). Mean ± SD across seeds.

## Transcripts · `nr_topics="auto"` (original setting)

- Documents: 76,713; Fear baseline: 14.7%; seeds: [0, 1, 2, 3, 4]
- Topics per seed: 49.0 ± 10.8 (range 35–59); outliers: 51.4 ± 0.3%
- Seed vs. seed (n=10 pairs): ARI 0.843 ± 0.057, NMI 0.836 ± 0.056
- Seed vs. original unseeded run (n=5): ARI 0.773 ± 0.091, NMI 0.784 ± 0.082

| Direction | Category | Cat. docs | Coverage % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 in all seeds |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| Fear-over | **Zoonotic disease and outbreak risk** | 33 | 100.0 ± 0.0 | 52.7 ± 2.8 | 38.0 ± 2.8 | 100.0 ± 0.0 | 100.0 ± 0.0 | yes |
| Fear-over | **Institutional distrust** | 85 | 54.1 ± 11.1 | 37.9 ± 5.2 | 23.2 ± 5.2 | 95.2 ± 2.2 | 94.4 ± 2.1 | yes |
| Fear-over | **Hormone-risk food lists** | 91 | 94.7 ± 2.8 | 37.7 ± 27.0 | 23.0 ± 27.0 | 100.0 ± 0.0 | 39.8 ± 54.5 | yes |
| Fear-over | Foodborne illness and raw-food risk | 39 | 94.4 ± 1.1 | 20.5 ± 5.4 | 5.8 ± 5.4 | 100.0 ± 0.0 | 20.0 ± 44.7 | yes |
| Fear-over | Natural-medicine and health-risk claims | 192 | 58.0 ± 0.3 | 20.5 ± 4.1 | 5.8 ± 4.1 | 100.0 ± 0.0 | 0.1 ± 0.2 | yes |
| Fear-over | Kitchen plastics and microplastics | 159 | 54.5 ± 22.7 | 13.9 ± 3.8 | -0.8 ± 3.8 | 66.1 ± 30.9 | 0.0 ± 0.0 | NO |
| Non-Fear-over | Gratitude / celebratory affect | 77 | 48.6 ± 2.4 | 10.8 ± 9.9 | -3.9 ± 9.9 | 50.5 ± 3.6 | 0.0 ± 0.0 | NO |
| Non-Fear-over | Kitchen skills and tools | 73 | 85.2 ± 7.1 | 10.8 ± 9.9 | -3.9 ± 9.9 | 60.0 ± 54.8 | 0.0 ± 0.0 | NO |
| Non-Fear-over | Kitchen cleaning and maintenance | 84 | 88.6 ± 2.2 | 9.6 ± 7.7 | -5.1 ± 7.7 | 40.0 ± 54.8 | 0.0 ± 0.0 | NO |
| Non-Fear-over | Kitchen hacks and home improvement | 116 | 91.4 ± 4.4 | 8.2 ± 8.9 | -6.5 ± 8.9 | 40.0 ± 54.8 | 0.0 ± 0.0 | NO |

Last column: for Non-Fear categories it checks lift < 0 instead.

<details><summary>Best-matching topic per seed (paper categories)</summary>

| Category | Seed | Best topic words | Size | Fear % | Coverage % |
|---|---:|---|---:|---:|---:|
| Hormone-risk food lists | 0 | safe, okay, foods, food, like, know | 33093 | 18.1 | 97.8 |
| Hormone-risk food lists | 1 | levels, men, foods, fats, lower, number | 89 | 66.3 | 95.6 |
| Hormone-risk food lists | 2 | men, foods, lower, number, low, milk | 85 | 68.2 | 92.3 |
| Hormone-risk food lists | 3 | safe, okay, food, foods, like, know | 34671 | 18.1 | 96.7 |
| Hormone-risk food lists | 4 | safe, okay, foods, food, like, know | 33919 | 17.8 | 91.2 |
| Institutional distrust | 0 | people, money, country, pay, war, million | 53 | 39.6 | 56.5 |
| Institutional distrust | 1 | people, money, pay, country, human, million | 70 | 38.6 | 65.9 |
| Institutional distrust | 2 | people, money, pay, country, states, million | 38 | 31.6 | 36.5 |
| Institutional distrust | 3 | people, money, world, just, years, million | 81 | 34.6 | 60.0 |
| Institutional distrust | 4 | people, money, pay, country, control, world | 53 | 45.3 | 51.8 |
| Zoonotic disease and outbreak risk | 0 | cases, contact, human, spread, rare, health | 37 | 51.4 | 100.0 |
| Zoonotic disease and outbreak risk | 1 | human, contact, humans, spread, symptoms, rare | 34 | 55.9 | 100.0 |
| Zoonotic disease and outbreak risk | 2 | contact, humans, human, spread, symptoms, health | 33 | 54.5 | 100.0 |
| Zoonotic disease and outbreak risk | 3 | human, health, world, people, early, brain | 34 | 52.9 | 100.0 |
| Zoonotic disease and outbreak risk | 4 | spread, human, health, world, state, viral | 37 | 48.6 | 100.0 |

</details>

<details><summary>Top-8 most Fear-dense topics per seed (size ≥ min_topic_size)</summary>

| Seed | Topic | Size | Fear % | Words |
|---:|---:|---:|---:|---|
| 0 | 41 | 37 | 51.4 | cases, contact, human, spread, rare, health |
| 0 | 27 | 53 | 39.6 | people, money, country, pay, war, million |
| 0 | 20 | 63 | 30.2 | raw, ground, risk, environment, wet, imagine |
| 0 | 37 | 39 | 25.6 | want say, dont want, say, want, cancer, dont |
| 0 | 31 | 49 | 22.4 | facebook, youtube, tiktok, god, eating, spray |
| 0 | 23 | 60 | 20.0 | natural, body, raw, energy, real, happens |
| 0 | 16 | 72 | 19.4 | die, cold, mother, facebook, filter, healthy |
| 0 | 5 | 115 | 19.1 | blood, heart, health, body, benefits, natural |
| 1 | 14 | 89 | 66.3 | levels, men, foods, fats, lower, number |
| 1 | 50 | 34 | 55.9 | human, contact, humans, spread, symptoms, rare |
| 1 | 23 | 70 | 38.6 | people, money, pay, country, human, million |
| 1 | 54 | 31 | 29.0 | free, really, sauce, ingredients, labels, mean |
| 1 | 41 | 41 | 26.8 | moderation, youtube, traditional, tiktok, god, direct |
| 1 | 51 | 33 | 21.2 | yep, wondering, situation, ended, probably, thats |
| 1 | 29 | 56 | 19.6 | toxic, toxins, wash, life, bitch, person |
| 1 | 18 | 76 | 18.4 | friday, monday, cold, mindful, healthy, land |
| 2 | 16 | 85 | 68.2 | men, foods, lower, number, low, milk |
| 2 | 50 | 33 | 54.5 | contact, humans, human, spread, symptoms, health |
| 2 | 40 | 38 | 31.6 | people, money, pay, country, states, million |
| 2 | 31 | 46 | 23.9 | moderation, youtube, traditional, tiktok, eating, subscribe |
| 2 | 10 | 111 | 19.8 | blood, heart, health, body, pressure, powerful |
| 2 | 19 | 72 | 19.4 | cold, mother, mindful, healthy, friday, line |
| 2 | 0 | 32599 | 18.2 | safe, okay, okay okay, foods, food, like |
| 2 | 20 | 70 | 15.7 | honey, natural, tree, wife, body, raw |
| 3 | 27 | 34 | 52.9 | human, health, world, people, early, brain |
| 3 | 9 | 81 | 34.6 | people, money, world, just, years, million |
| 3 | 4 | 124 | 27.4 | blood, heart, health, body, happens, heavy |
| 3 | 19 | 49 | 22.4 | god, tiktok, eating, process, hello, speech |
| 3 | 12 | 71 | 19.7 | die, cold, healthy, friday, caption, fall |
| 3 | 0 | 34671 | 18.1 | safe, okay, food, foods, like, know |
| 3 | 10 | 72 | 18.1 | body, energy, real, skin, happens, finally |
| 3 | 32 | 31 | 16.1 | somebody, open, ate, stop eating, feel, stop |
| 4 | 32 | 37 | 48.6 | spread, human, health, world, state, viral |
| 4 | 22 | 53 | 45.3 | people, money, pay, country, control, world |
| 4 | 24 | 49 | 22.4 | somebody, open, ate, stop eating, feel, stop |
| 4 | 23 | 49 | 22.4 | god, tiktok, eating, subscribe, process, hello |
| 4 | 15 | 71 | 19.7 | die, cold, mother, mindful, healthy, friday |
| 4 | 7 | 112 | 19.6 | blood, heart, health, body, benefits, natural |
| 4 | 0 | 33919 | 17.8 | safe, okay, foods, food, like, know |
| 4 | 11 | 78 | 15.4 | natural, tree, body, raw, energy, real |

</details>

## Transcripts · `nr_topics=None` (no auto-merge)

- Documents: 76,713; Fear baseline: 14.7%; seeds: [0, 1, 2, 3, 4]
- Topics per seed: 291.6 ± 6.7 (range 280–297); outliers: 51.4 ± 0.3%
- Seed vs. seed (n=10 pairs): ARI 0.960 ± 0.011, NMI 0.983 ± 0.002
- Seed vs. original unseeded run (n=5): ARI 0.006 ± 0.000, NMI 0.262 ± 0.003

| Direction | Category | Cat. docs | Coverage % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 in all seeds |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| Fear-over | **Hormone-risk food lists** | 91 | 94.5 ± 3.2 | 64.7 ± 2.5 | 50.0 ± 2.5 | 99.8 ± 0.5 | 99.5 ± 0.6 | yes |
| Fear-over | **Zoonotic disease and outbreak risk** | 33 | 100.0 ± 0.0 | 52.7 ± 2.8 | 38.0 ± 2.8 | 100.0 ± 0.0 | 100.0 ± 0.0 | yes |
| Fear-over | **Institutional distrust** | 85 | 54.1 ± 11.1 | 37.9 ± 5.2 | 23.2 ± 5.2 | 94.4 ± 2.1 | 94.4 ± 2.1 | yes |
| Fear-over | Foodborne illness and raw-food risk | 39 | 94.4 ± 1.1 | 30.4 ± 0.3 | 15.6 ± 0.3 | 100.0 ± 0.0 | 100.0 ± 0.0 | yes |
| Fear-over | Natural-medicine and health-risk claims | 192 | 58.0 ± 0.3 | 20.5 ± 4.1 | 5.8 ± 4.1 | 99.6 ± 0.2 | 0.2 ± 0.3 | yes |
| Fear-over | Kitchen plastics and microplastics | 159 | 48.6 ± 21.4 | 15.5 ± 9.9 | 0.8 ± 9.9 | 54.0 ± 25.3 | 54.0 ± 25.3 | NO |
| Non-Fear-over | Kitchen cleaning and maintenance | 84 | 88.6 ± 2.2 | 4.3 ± 0.8 | -10.4 ± 0.8 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Kitchen hacks and home improvement | 116 | 91.2 ± 4.5 | 1.5 ± 0.4 | -13.2 ± 0.4 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Gratitude / celebratory affect | 77 | 48.6 ± 2.4 | 0.7 ± 1.7 | -14.0 ± 1.7 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Kitchen skills and tools | 73 | 85.2 ± 7.1 | 0.0 ± 0.0 | -14.7 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |

Last column: for Non-Fear categories it checks lift < 0 instead.

<details><summary>Best-matching topic per seed (paper categories)</summary>

| Category | Seed | Best topic words | Size | Fear % | Coverage % |
|---|---:|---|---:|---:|---:|
| Hormone-risk food lists | 0 | testosterone, estrogen, soy, levels, hormone, men | 96 | 62.5 | 97.8 |
| Hormone-risk food lists | 1 | testosterone, estrogen, soy, levels, men, hormone | 89 | 66.3 | 95.6 |
| Hormone-risk food lists | 2 | testosterone, estrogen, soy, levels, men, hormone | 85 | 68.2 | 92.3 |
| Hormone-risk food lists | 3 | testosterone, estrogen, soy, levels, men, hormone | 95 | 63.2 | 96.7 |
| Hormone-risk food lists | 4 | testosterone, testosterone levels, estrogen, soy, levels, men | 87 | 63.2 | 90.1 |
| Institutional distrust | 0 | tax, government, money, people, military, country | 53 | 39.6 | 56.5 |
| Institutional distrust | 1 | border, government, tax, people, america, money | 70 | 38.6 | 65.9 |
| Institutional distrust | 2 | border, tax, money, government, pay, people | 38 | 31.6 | 36.5 |
| Institutional distrust | 3 | border, government, people, america, tax, money | 81 | 34.6 | 60.0 |
| Institutional distrust | 4 | government, tax, money, pay, people, country | 53 | 45.3 | 51.8 |
| Zoonotic disease and outbreak risk | 0 | virus, india, outbreak, cases, contact, humans | 37 | 51.4 | 100.0 |
| Zoonotic disease and outbreak risk | 1 | virus, india, outbreak, cases, contact, humans | 34 | 55.9 | 100.0 |
| Zoonotic disease and outbreak risk | 2 | virus, india, outbreak, cases, contact, humans | 33 | 54.5 | 100.0 |
| Zoonotic disease and outbreak risk | 3 | virus, india, outbreak, cases, contact, humans | 34 | 52.9 | 100.0 |
| Zoonotic disease and outbreak risk | 4 | virus, india, outbreak, cases, contact, spread | 37 | 48.6 | 100.0 |

</details>

<details><summary>Top-8 most Fear-dense topics per seed (size ≥ min_topic_size)</summary>

| Seed | Topic | Size | Fear % | Words |
|---:|---:|---:|---:|---|
| 0 | 249 | 38 | 100.0 | seed oils, oils, seed, liver, rust, oxidized |
| 0 | 67 | 145 | 89.7 | oils, oil, unstable, seed, seed oils, vegetable |
| 0 | 201 | 50 | 86.0 | breakfast, morning, sugar, contain sugar, spike, kombucha |
| 0 | 189 | 53 | 83.0 | worst food, worst, best food, best, food best, food |
| 0 | 10 | 527 | 80.3 | banned, dyes, europe, dye, countries, chemicals |
| 0 | 22 | 274 | 79.9 | processed, fats, number, heart disease, foods, sodium |
| 0 | 66 | 150 | 78.7 | liver, fatty liver, fatty, liver disease, seed, oils |
| 0 | 31 | 237 | 76.4 | dangerous, cyanide, delicacy, deadly, octopus, death |
| 1 | 233 | 41 | 100.0 | seed oils, oils, seed, liver, rust, oxidized |
| 1 | 251 | 37 | 94.6 | liver, seed, fatty liver, fatty, seed oils, oils |
| 1 | 63 | 154 | 90.9 | oils, oil, seed, unstable, seed oils, vegetable |
| 1 | 220 | 45 | 88.9 | breakfast, morning, sugar, contain sugar, spike, kombucha |
| 1 | 125 | 79 | 88.6 | worst food, worst, best food, best, food, food best |
| 1 | 30 | 226 | 84.1 | fats, processed, heart disease, sodium, number, heart |
| 1 | 6 | 628 | 81.2 | banned, dyes, europe, dye, countries, chemicals |
| 1 | 34 | 216 | 78.7 | dangerous, delicacy, octopus, deadly, death, poisonous |
| 2 | 232 | 44 | 100.0 | dangerous food, tissues, oil, oils, acts, rust |
| 2 | 225 | 45 | 100.0 | seed oils, oils, seed, liver, unsaturated, rust |
| 2 | 233 | 43 | 90.7 | breakfast, morning, sugar, contain sugar, kombucha, spike |
| 2 | 64 | 155 | 89.0 | oils, oil, unstable, seed, seed oils, vegetable |
| 2 | 130 | 78 | 88.5 | worst food, worst, best food, best, food, food best |
| 2 | 12 | 496 | 80.2 | banned, dyes, europe, dye, countries, chemicals |
| 2 | 17 | 353 | 79.9 | processed, fats, number, foods, heart disease, sodium |
| 2 | 66 | 147 | 78.9 | liver, fatty liver, fatty, liver disease, seed, alcohol |
| 3 | 230 | 44 | 100.0 | seed oils, oils, seed, liver, unsaturated, rust |
| 3 | 225 | 45 | 100.0 | hexane, tissues, dangerous food, oil, acts, rancid |
| 3 | 277 | 34 | 97.1 | breakfast, morning, contain sugar, sugar, spike, juices |
| 3 | 233 | 43 | 93.0 | liver, seed, fatty liver, fatty, oils, seed oils |
| 3 | 65 | 160 | 90.6 | oils, oil, unstable, seed, seed oils, vegetable |
| 3 | 127 | 82 | 87.8 | worst food, worst, best food, best, food, food best |
| 3 | 30 | 254 | 85.0 | processed, fats, heart disease, sodium, number, heart |
| 3 | 6 | 652 | 80.1 | banned, dyes, europe, countries, dye, chemicals |
| 4 | 197 | 50 | 100.0 | dangerous food, tissues, rancid, acts, oil, oils |
| 4 | 216 | 46 | 100.0 | seed oils, oils, seed, liver, unsaturated, rust |
| 4 | 275 | 31 | 93.5 | liver, seed, fatty liver, fatty, seed oils, oils |
| 4 | 62 | 150 | 90.0 | oils, oil, unstable, seed, seed oils, vegetable |
| 4 | 271 | 33 | 87.9 | chart, states, america, countries, obese, diet thats |
| 4 | 210 | 47 | 87.2 | breakfast, morning, sugar, contain sugar, spike, kombucha |
| 4 | 29 | 235 | 84.3 | processed, fats, heart disease, sodium, number, heart |
| 4 | 221 | 44 | 81.8 | worst, worst food, best food, best, food best, food |

</details>

## Comments (100K stratified sample) · `nr_topics="auto"` (original setting)

- Documents: 100,000; Fear baseline: 18.3%; seeds: [0, 1, 2, 3, 4]
- Topics per seed: 123.6 ± 32.2 (range 82–154); outliers: 40.4 ± 0.3%
- Seed vs. seed (n=10 pairs): ARI 0.577 ± 0.126, NMI 0.722 ± 0.085
- Seed vs. original unseeded run (n=5): ARI 0.644 ± 0.071, NMI 0.764 ± 0.055
- Category documents come from the full-corpus (649K) comment run, intersected with this sample, so categories are smaller here and the 100K model is coarser.

| Direction | Category | Cat. docs | Coverage % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 in all seeds |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| Fear-over | **Institutional distrust** | 72 | 57.2 ± 0.6 | 82.0 ± 2.5 | 63.7 ± 2.5 | 97.0 ± 1.2 | 92.6 ± 1.2 | yes |
| Fear-over | **GMO / bioengineered / industrial ingredients** | 68 | 12.6 ± 25.0 | 34.7 ± 33.2 | 16.4 ± 33.2 | 48.1 ± 47.8 | 18.1 ± 40.6 | NO |
| Fear-over | Metabolic and chronic-health concern | 15 | 13.3 ± 0.0 | 24.9 ± 6.4 | 6.6 ± 6.4 | 60.0 ± 54.8 | 0.0 ± 0.0 | NO |
| Fear-over | **Seed oils and industrial fats** | 101 | 96.6 ± 0.5 | 17.8 ± 0.2 | -0.5 ± 0.2 | 0.2 ± 0.5 | 0.0 ± 0.0 | NO |
| Fear-over | **Toxicity and food-safety risk** | 90 | 54.7 ± 1.2 | 17.8 ± 0.2 | -0.5 ± 0.2 | 0.4 ± 0.9 | 0.0 ± 0.0 | NO |
| Fear-over | Chemicals, pesticides, and additives | 55 | 20.4 ± 3.5 | 17.8 ± 0.2 | -0.5 ± 0.2 | 12.7 ± 7.8 | 2.0 ± 4.5 | NO |
| Fear-over | Organic / purity skepticism | 32 | 14.4 ± 16.8 | 17.8 ± 0.2 | -0.5 ± 0.2 | 0.0 ± 0.0 | 0.0 ± 0.0 | NO |
| Fear-over | Body metrics and health anxiety | 55 | 92.7 ± 3.4 | 17.8 ± 0.2 | -0.5 ± 0.2 | 0.0 ± 0.0 | 0.0 ± 0.0 | NO |
| Non-Fear-over | Recipes and cooking practice | 83 | 41.4 ± 21.8 | 17.8 ± 0.2 | -0.5 ± 0.2 | 1.1 ± 2.5 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Supportive social feedback | 75 | 65.3 ± 1.6 | 14.3 ± 8.0 | -4.0 ± 8.0 | 3.0 ± 1.2 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Taste reactions and compliments | 70 | 62.9 ± 20.9 | 6.9 ± 6.4 | -11.4 ± 6.4 | 1.1 ± 2.4 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Kitchen tools and storage | 47 | 94.5 ± 1.9 | 2.9 ± 0.6 | -15.4 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |

Last column: for Non-Fear categories it checks lift < 0 instead.

<details><summary>Best-matching topic per seed (paper categories)</summary>

| Category | Seed | Best topic words | Size | Fear % | Coverage % |
|---|---:|---|---:|---:|---:|
| GMO / bioengineered / industrial ingredients | 0 | cut, cutting, use, plastic, using, towel | 281 | 21.7 | 1.5 |
| GMO / bioengineered / industrial ingredients | 1 | love, good, eat, like, looks, thank | 47560 | 18.0 | 1.5 |
| GMO / bioengineered / industrial ingredients | 2 | eat, chicken, love, eating, try, better | 37388 | 17.9 | 1.5 |
| GMO / bioengineered / industrial ingredients | 3 | corn, grown, survive, non, target, isnt | 50 | 94.0 | 57.4 |
| GMO / bioengineered / industrial ingredients | 4 | cut, cutting, use, plastic, using, easier | 299 | 21.7 | 1.5 |
| Institutional distrust | 0 | companies, government, poison, chemicals, harmful, allow | 73 | 79.5 | 58.3 |
| Institutional distrust | 1 | poison, allow, money, trust, big, let know | 61 | 83.6 | 56.9 |
| Institutional distrust | 2 | chemicals, banned, government, chemical, poison, allow | 88 | 85.2 | 56.9 |
| Institutional distrust | 3 | government, approved, poison, allow, companies, needs | 59 | 79.7 | 56.9 |
| Institutional distrust | 4 | poison, allow, trust, money, products, change | 62 | 82.3 | 56.9 |
| Seed oils and industrial fats | 0 | chicken, love, looks, good, eat, like | 40314 | 17.5 | 96.0 |
| Seed oils and industrial fats | 1 | love, good, eat, like, looks, thank | 47560 | 18.0 | 96.0 |
| Seed oils and industrial fats | 2 | eat, chicken, love, eating, try, better | 37388 | 17.9 | 97.0 |
| Seed oils and industrial fats | 3 | chicken, love, eat, recipe, cheese, good | 35867 | 17.9 | 97.0 |
| Seed oils and industrial fats | 4 | good, love, eat, looks, chicken, try | 48264 | 17.9 | 97.0 |
| Toxicity and food-safety risk | 0 | chicken, love, looks, good, eat, like | 40314 | 17.5 | 55.6 |
| Toxicity and food-safety risk | 1 | love, good, eat, like, looks, thank | 47560 | 18.0 | 55.6 |
| Toxicity and food-safety risk | 2 | eat, chicken, love, eating, try, better | 37388 | 17.9 | 53.3 |
| Toxicity and food-safety risk | 3 | chicken, love, eat, recipe, cheese, good | 35867 | 17.9 | 55.6 |
| Toxicity and food-safety risk | 4 | good, love, eat, looks, chicken, try | 48264 | 17.9 | 53.3 |

</details>

<details><summary>Top-8 most Fear-dense topics per seed (size ≥ min_topic_size)</summary>

| Seed | Topic | Size | Fear % | Words |
|---:|---:|---:|---:|---|
| 0 | 86 | 73 | 79.5 | companies, government, poison, chemicals, harmful, allow |
| 0 | 77 | 78 | 60.3 | lucky, evil, luck, boy, magic, ass |
| 0 | 80 | 75 | 54.7 | red, rid, europe, kids, cut, color |
| 0 | 73 | 83 | 51.8 | blue, eating, bag, brown, ate, really bad |
| 0 | 36 | 131 | 48.9 | poison, food, aint, stop eating, dem, drink |
| 0 | 99 | 67 | 47.8 | dream, does mean, door, told, night, eating |
| 0 | 23 | 192 | 46.4 | cancer, work, causes, worked, cause, risk |
| 0 | 119 | 59 | 45.8 | addicted, drugs, bar, soo, kid, lets |
| 1 | 66 | 61 | 83.6 | poison, allow, money, trust, big, let know |
| 1 | 46 | 79 | 59.5 | lucky, luck, boy, ass, ones, guy |
| 1 | 44 | 80 | 53.8 | red, rid, kids, food, free, children |
| 1 | 67 | 61 | 52.5 | told, eating, night, pregnant, house, mean |
| 1 | 40 | 86 | 51.2 | blue, eating, bag, ate, brown, ima |
| 1 | 31 | 107 | 49.5 | plastic, metal, glass, buying, use, level |
| 1 | 14 | 198 | 45.5 | cancer, work, worked, cause, people, working |
| 1 | 45 | 79 | 43.0 | explain, research, true, fact, understand, speaking |
| 2 | 74 | 88 | 85.2 | chemicals, banned, government, chemical, poison, allow |
| 2 | 100 | 70 | 64.3 | lucky, evil, luck, boy, ass, purchase |
| 2 | 79 | 83 | 53.0 | blue, eating, bag, really bad, ate, ima |
| 2 | 96 | 73 | 52.1 | red, rid, banned, europe, free, children |
| 2 | 51 | 107 | 51.4 | plastic, metal, waste, glass, yeah, buying |
| 2 | 33 | 145 | 50.3 | poison, poisoned, food, aint, stop eating, toxic |
| 2 | 99 | 71 | 47.9 | dream, does mean, meaning, door, told, night |
| 2 | 25 | 194 | 46.9 | cancer, worked, work, causes, risk, stage |
| 3 | 153 | 50 | 94.0 | corn, grown, survive, non, target, isnt |
| 3 | 124 | 59 | 79.7 | government, approved, poison, allow, companies, needs |
| 3 | 94 | 77 | 61.0 | lucky, evil, luck, ass, boy, cus |
| 3 | 79 | 86 | 52.3 | blue, eating, bag, idc, really bad, ate |
| 3 | 102 | 69 | 47.8 | dream, door, told, guy, night, eating |
| 3 | 36 | 150 | 47.3 | poison, poisoned, toxic, food, harm, ate |
| 3 | 27 | 197 | 44.2 | cancer, worked, work, cause, risk, causes |
| 3 | 32 | 167 | 43.1 | coffee, black, drink, milk, morning, sugar |
| 4 | 75 | 62 | 82.3 | poison, allow, trust, money, products, change |
| 4 | 60 | 74 | 63.5 | boy, ass, guy, easily, thoughts, youd |
| 4 | 72 | 65 | 58.5 | understand, explain, information, learn, easily, believe |
| 4 | 56 | 80 | 53.8 | red, color, rid, free, cut, kids |
| 4 | 55 | 83 | 51.8 | blue, eating, ate, bag, red, dangerous |
| 4 | 32 | 114 | 51.8 | plastic, glass, waste, use, buying, flavor |
| 4 | 87 | 55 | 47.3 | problem, example, issues, diet, ooo, used |
| 4 | 11 | 196 | 46.4 | cancer, worked, work, cause, people, working |

</details>

## Comments (100K stratified sample) · `nr_topics=None` (no auto-merge)

- Documents: 100,000; Fear baseline: 18.3%; seeds: [0, 1, 2, 3, 4]
- Topics per seed: 330.6 ± 5.9 (range 325–337); outliers: 40.4 ± 0.3%
- Seed vs. seed (n=10 pairs): ARI 0.938 ± 0.009, NMI 0.972 ± 0.002
- Seed vs. original unseeded run (n=5): ARI 0.014 ± 0.001, NMI 0.508 ± 0.002
- Category documents come from the full-corpus (649K) comment run, intersected with this sample, so categories are smaller here and the 100K model is coarser.

| Direction | Category | Cat. docs | Coverage % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 in all seeds |
|---|---|---:|---:|---:|---:|---:|---:|:---:|
| Fear-over | **Institutional distrust** | 72 | 57.2 ± 0.6 | 82.0 ± 2.5 | 63.7 ± 2.5 | 97.4 ± 1.0 | 93.0 ± 1.0 | yes |
| Fear-over | Body metrics and health anxiety | 55 | 92.4 ± 2.7 | 54.1 ± 3.7 | 35.8 ± 3.7 | 99.6 ± 0.8 | 99.6 ± 0.8 | yes |
| Fear-over | **Seed oils and industrial fats** | 101 | 92.7 ± 1.3 | 53.4 ± 1.0 | 35.1 ± 1.0 | 98.2 ± 0.5 | 95.9 ± 1.0 | yes |
| Fear-over | Organic / purity skepticism | 32 | 13.8 ± 16.9 | 47.1 ± 2.2 | 28.8 ± 2.2 | 100.0 ± 0.0 | 100.0 ± 0.0 | yes |
| Fear-over | **Toxicity and food-safety risk** | 90 | 50.0 ± 0.0 | 36.4 ± 0.5 | 18.1 ± 0.5 | 98.0 ± 2.4 | 18.0 ± 39.2 | yes |
| Fear-over | Chemicals, pesticides, and additives | 55 | 9.8 ± 1.0 | 36.2 ± 1.3 | 17.9 ± 1.3 | 66.3 ± 10.6 | 22.3 ± 29.0 | yes |
| Fear-over | **GMO / bioengineered / industrial ingredients** | 68 | 12.6 ± 25.0 | 35.9 ± 32.5 | 17.6 ± 32.5 | 100.0 ± 0.0 | 19.1 ± 42.6 | yes |
| Fear-over | Metabolic and chronic-health concern | 15 | 13.3 ± 0.0 | 28.6 ± 1.0 | 10.3 ± 1.0 | 100.0 ± 0.0 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Recipes and cooking practice | 83 | 25.3 ± 11.9 | 5.8 ± 2.8 | -12.5 ± 2.8 | 1.1 ± 2.5 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Taste reactions and compliments | 70 | 61.4 ± 24.1 | 3.6 ± 1.9 | -14.7 ± 1.9 | 1.1 ± 2.4 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Kitchen tools and storage | 47 | 94.5 ± 1.9 | 2.9 ± 0.6 | -15.4 ± 0.6 | 0.0 ± 0.0 | 0.0 ± 0.0 | yes |
| Non-Fear-over | Supportive social feedback | 75 | 63.7 ± 2.2 | 0.0 ± 0.0 | -18.3 ± 0.0 | 3.8 ± 1.7 | 0.4 ± 0.9 | yes |

Last column: for Non-Fear categories it checks lift < 0 instead.

<details><summary>Best-matching topic per seed (paper categories)</summary>

| Category | Seed | Best topic words | Size | Fear % | Coverage % |
|---|---:|---|---:|---:|---:|
| GMO / bioengineered / industrial ingredients | 0 | knife, board, cut, cutting, wood, tree | 281 | 21.7 | 1.5 |
| GMO / bioengineered / industrial ingredients | 1 | seeds, chia, seed, smash, soak, working | 112 | 21.4 | 1.5 |
| GMO / bioengineered / industrial ingredients | 2 | seeds, seed, smash, soak, flower, hot water | 111 | 20.7 | 1.5 |
| GMO / bioengineered / industrial ingredients | 3 | agenda, corn, grown, survive, non, target | 50 | 94.0 | 57.4 |
| GMO / bioengineered / industrial ingredients | 4 | board, cut, cutting, wood, tree, just cut | 299 | 21.7 | 1.5 |
| Institutional distrust | 0 | approved, companies, government, poison, chemicals, harmful | 73 | 79.5 | 58.3 |
| Institutional distrust | 1 | approved, government, chemicals, allow, banned, companies | 61 | 83.6 | 56.9 |
| Institutional distrust | 2 | chemicals, approved, banned, companies, government, chemical | 88 | 85.2 | 56.9 |
| Institutional distrust | 3 | government, approved, allow, companies, trump, poison | 59 | 79.7 | 56.9 |
| Institutional distrust | 4 | government, approved, poison, causing, allow, companies | 62 | 82.3 | 56.9 |
| Seed oils and industrial fats | 0 | oil, olive oil, olive, oils, seed, palm | 386 | 52.6 | 91.1 |
| Seed oils and industrial fats | 1 | oil, olive, olive oil, oils, seed, palm | 384 | 52.3 | 92.1 |
| Seed oils and industrial fats | 2 | oil, olive, olive oil, oils, seed, palm | 352 | 53.7 | 94.1 |
| Seed oils and industrial fats | 3 | oil, olive oil, olive, oils, seed, seed oils | 356 | 53.7 | 92.1 |
| Seed oils and industrial fats | 4 | oil, olive, olive oil, oils, seed, palm | 360 | 54.7 | 94.1 |
| Toxicity and food-safety risk | 0 | grapes, grape, dogs, dog, toxic, frozen | 167 | 37.1 | 50.0 |
| Toxicity and food-safety risk | 1 | grapes, grape, dogs, dog, toxic, frozen | 170 | 35.9 | 50.0 |
| Toxicity and food-safety risk | 2 | grapes, grape, dogs, dog, toxic, frozen | 166 | 36.1 | 50.0 |
| Toxicity and food-safety risk | 3 | grapes, grape, dogs, dog, toxic, frozen | 167 | 36.5 | 50.0 |
| Toxicity and food-safety risk | 4 | grapes, grape, dogs, dog, toxic, frozen | 165 | 36.4 | 50.0 |

</details>

<details><summary>Top-8 most Fear-dense topics per seed (size ≥ min_topic_size)</summary>

| Seed | Topic | Size | Fear % | Words |
|---:|---:|---:|---:|---|
| 0 | 250 | 73 | 79.5 | approved, companies, government, poison, chemicals, harmful |
| 0 | 231 | 78 | 60.3 | lucky, evil, luck, demon, boy, magic |
| 0 | 78 | 219 | 59.8 | eat eat, supposed eat, eat, supposed, tell eat, going eat |
| 0 | 93 | 189 | 55.6 | mcdonalds, burger, king, eating, stopped eating, years |
| 0 | 212 | 87 | 55.2 | normal, goal, like thats, depending, weight, bones |
| 0 | 236 | 75 | 54.7 | dye, red, artificial, rid, simply, europe |
| 0 | 107 | 159 | 53.5 | american, food, america, usa, government, foods |
| 0 | 140 | 131 | 52.7 | fries, french, mcdonalds, nuggets, birds, fry |
| 1 | 288 | 61 | 83.6 | approved, government, chemicals, allow, banned, companies |
| 1 | 82 | 207 | 61.8 | eat eat, supposed eat, eat, supposed, food eat, going eat |
| 1 | 239 | 79 | 59.5 | lucky, evil, luck, magic, lifetime, boy |
| 1 | 93 | 189 | 57.1 | mcdonalds, burger, eating, stopped eating, years, havent eaten |
| 1 | 157 | 116 | 56.9 | american, america, usa, food, chain, garbage |
| 1 | 205 | 90 | 54.4 | normal, weight, goal, depending, like thats, bones |
| 1 | 142 | 130 | 53.8 | fries, french, mcdonalds, fry, nuggets, burger |
| 1 | 232 | 80 | 53.8 | red, banned, artificial, rid, europe, impact |
| 2 | 211 | 88 | 85.2 | chemicals, approved, banned, companies, government, chemical |
| 2 | 258 | 70 | 64.3 | lucky, evil, luck, boy, ass, lasts |
| 2 | 82 | 197 | 56.9 | mcdonalds, burger, king, eating, stopped eating, years |
| 2 | 33 | 352 | 53.7 | oil, olive, olive oil, oils, seed, palm |
| 2 | 226 | 83 | 53.0 | takis, blue, toddlers, eating, start eating, idc |
| 2 | 137 | 137 | 52.6 | fries, french, mcdonalds, burger, fry, nuggets |
| 2 | 140 | 134 | 52.2 | american, food, america, usa, americans, chain |
| 2 | 189 | 96 | 52.1 | lbs, goal, pounds, weight, normal, like thats |
| 3 | 336 | 50 | 94.0 | agenda, corn, grown, survive, non, target |
| 3 | 289 | 59 | 79.7 | government, approved, allow, companies, trump, poison |
| 3 | 89 | 194 | 62.4 | eat eat, eat, supposed, going eat, food eat, eat food |
| 3 | 243 | 77 | 61.0 | lucky, evil, luck, ass, chaos, locked |
| 3 | 133 | 134 | 59.7 | american, food, america, usa, canada, chain |
| 3 | 222 | 84 | 59.5 | normal, weight, unhealthy, depending, like thats, bones |
| 3 | 92 | 190 | 54.7 | mcdonalds, burger, king, stopped eating, havent eaten, years |
| 3 | 35 | 356 | 53.7 | oil, olive oil, olive, oils, seed, seed oils |
| 4 | 280 | 62 | 82.3 | government, approved, poison, causing, allow, companies |
| 4 | 246 | 74 | 63.5 | lucky, evil, luck, magic, boy, ass |
| 4 | 81 | 210 | 62.4 | eat eat, supposed eat, eat, supposed, tell eat, going eat |
| 4 | 268 | 65 | 58.5 | science, evidence, research, study, explanation, source |
| 4 | 96 | 184 | 57.1 | mcdonalds, burger, eating, stopped eating, years, stopped |
| 4 | 37 | 360 | 54.7 | oil, olive, olive oil, oils, seed, palm |
| 4 | 142 | 131 | 54.2 | fries, french, mcdonalds, nuggets, fry, burger |
| 4 | 236 | 80 | 53.8 | red, artificial, banned, color, rid, simply |

</details>

## Verdict (paper categories)

- `auto`: positive best-match lift in every seed for 4/7 categories (fail: GMO / bioengineered / industrial ingredients, Seed oils and industrial fats, Toxicity and food-safety risk)
  - caveat: *GMO / bioengineered / industrial ingredients* is >80% HDBSCAN outliers in 4/5 seeds, so its lift in those seeds rests on a handful of documents (not recovered as a topic)
- `fine`: positive best-match lift in every seed for 7/7 categories
  - caveat: *GMO / bioengineered / industrial ingredients* is >80% HDBSCAN outliers in 4/5 seeds, so its lift in those seeds rests on a handful of documents (not recovered as a topic)

Notes: ARI vs. the original run is near zero for `fine` because it has ~6x more topics than the original `auto` model, not because it disagrees; seed-vs-seed ARI is the stability measure. Under `auto`, the comment model merges 36-48K comments (40-80% of non-outliers) into one generic catch-all topic whose Fear share sits at the baseline; the original unseeded 100K run shows the same catch-all, so categories that fail under `auto` are absorbed at this resolution rather than re-assigned to Non-Fear topics. Comment categories were defined on the full 649K-comment run, which has finer resolution than any 100K fit.

---
*Generated 2026-10-05 14:30 by `scripts/topic_stability_seeds.py`*
