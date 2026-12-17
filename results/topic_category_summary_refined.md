# Refined Comment Topic Categories (no auto-merge)
**Date**: 2026-10-10

Model: `scripts/recluster_comments_bertopic.py` on the full English comment corpus (649,551 comments; same filtering as the master run), all-MiniLM-L6-v2, `nr_topics=None`, `min_topic_size=50`, HDBSCAN outliers reassigned by embedding similarity. 1,825 topics; largest topic 7,552 comments (1.2%), so there is no catch-all. Fear baseline 18.3%.

Candidates: topics with Fear share ≥ 2× baseline and ≥ 100 comments (173). Each was labeled by reading sampled comments and mapped into the existing category scheme; noisy, off-domain, non-English, and mixed-stance clusters were excluded. Three categories are new (*Microplastics and contaminants*, *Detox, cleanses, and parasites*, *Processed and fast-food avoidance*); GMO is recoverable at full-corpus resolution and is kept.

## Category summary (paper table)

| Mode | Category | Topics | Fear/Total | Videos | Fear % | Lift vs baseline | Core-only Fear % | Old Fear % (auto) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| comments | GMO / bioengineered / industrial ingredients | 2 | 505/598 | 226 | 84.4% | +66.1pp | 87.9% | 87.9% |
| comments | Seed oils and industrial fats | 4 | 640/837 | 350 | 76.5% | +58.2pp | 80.0% | 78.7% |
| comments | Organic / purity skepticism | 1 | 270/387 | 244 | 69.8% | +51.5pp | 69.5% | 66.7% |
| comments | Chemicals, pesticides, and additives | 7 | 1,678/2,885 | 1,242 | 58.2% | +39.9pp | 60.0% | 63.9% |
| comments | Institutional distrust | 7 | 1,434/2,520 | 997 | 56.9% | +38.6pp | 70.0% | 80.6% |
| comments | Microplastics and contaminants | 3 | 236/445 | 167 | 53.0% | +34.7pp | 53.5% | new |
| comments | Processed and fast-food avoidance | 2 | 601/1,156 | 605 | 52.0% | +33.7pp | 57.2% | new |
| comments | Toxicity and food-safety risk | 4 | 893/1,722 | 761 | 51.9% | +33.6pp | 54.2% | 83.8% |
| comments | Metabolic and chronic-health concern | 6 | 1,310/2,689 | 1,000 | 48.7% | +30.4pp | 48.9% | 77.4% |
| comments | Detox, cleanses, and parasites | 3 | 474/1,003 | 428 | 47.3% | +29.0pp | 46.9% | new |
| comments | Body metrics and health anxiety | 1 | 294/631 | 215 | 46.6% | +28.3pp | 60.2% | 67.1% |

Core-only = HDBSCAN core members only (before outlier reassignment). The old table used core members of hand-picked small topics, so old and new shares are not like-for-like: reassigned outliers dilute every topic toward the baseline.

<details><summary>Topic-level mapping</summary>

| Category | Topic | Comments | Videos | Fear % | Note | Top words |
|---|---:|---:|---:|---:|---|---|
| Body metrics and health anxiety | 235 | 631 | 215 | 46.6% | Weight/height adequacy | height, bmi, underweight, weigh, tall |
| Chemicals, pesticides, and additives | 1412 | 120 | 74 | 65.0% | Red 40 / dye lakes | red, red dye, eat red, dye, banned |
| Chemicals, pesticides, and additives | 696 | 182 | 121 | 62.1% | Ingredient-scanner apps (Yuka) | scan, app, scanning, app called, download |
| Chemicals, pesticides, and additives | 122 | 1,618 | 773 | 61.6% | US vs. Europe banned ingredients | american food, europe, countries, banned, america |
| Chemicals, pesticides, and additives | 482 | 243 | 57 | 60.1% | US vs. EU Fanta formulation | fanta, orange, orange juice, american, italian |
| Chemicals, pesticides, and additives | 998 | 274 | 197 | 51.8% | Chemicals in food | chemicals, chemical, chemistry, chemist, chemicals food |
| Chemicals, pesticides, and additives | 554 | 283 | 166 | 48.4% | Ban food dyes | dye, dyes, food dye, dye free, food dyes |
| Chemicals, pesticides, and additives | 923 | 165 | 101 | 39.4% | Red 40 (incl. ironic) | red, love red, red dye, dye, banned |
| Detox, cleanses, and parasites | 615 | 254 | 140 | 61.0% | Parasites and parasite cleanses | parasite, parasites, cleanse, cleanses, diseases |
| Detox, cleanses, and parasites | 462 | 275 | 159 | 43.6% | Detox / heavy-metal binders | detox, detoxing, toxins, metals, heavy metals |
| Detox, cleanses, and parasites | 202 | 474 | 158 | 42.0% | Activated charcoal | charcoal, activated charcoal, activated, charcoal tablets, tablets |
| GMO / bioengineered / industrial ingredients | 345 | 357 | 121 | 89.1% | GMO crops debate | gmo, gmos, modified, genetically modified, genetically |
| GMO / bioengineered / industrial ingredients | 653 | 241 | 120 | 77.6% | 'Bioengineered' label alarm | bioengineered, engineered, bio, ingredients, food ingredients |
| Institutional distrust | 808 | 168 | 77 | 76.2% | Gates / WEF / elites | gates, gatekeeping, gate, wef, population |
| Institutional distrust | 423 | 446 | 230 | 72.2% | FDA approves what others ban | fda, fda approved, approved, pharmaceutical, pharma |
| Institutional distrust | 1345 | 181 | 133 | 70.7% | Big Pharma keeps us sick | pharma, big pharma, pharmaceutical, companies, big |
| Institutional distrust | 1185 | 197 | 114 | 56.3% | Depopulation / population control | population, depopulation, control, agenda, million |
| Institutional distrust | 1341 | 333 | 229 | 56.2% | 'They are trying to kill us' | trying kill, kill, killing, want kill, trying |
| Institutional distrust | 1331 | 439 | 286 | 53.8% | Sickness is profitable | healthcare, health care, health, make money, money |
| Institutional distrust | 444 | 756 | 310 | 42.6% | Never trust the government | government, politicians, corruption, govt, political |
| Metabolic and chronic-health concern | 1293 | 139 | 58 | 71.2% | Autoimmune disease | autoimmune, autoimmune disease, disease, auto immune, auto |
| Metabolic and chronic-health concern | 344 | 333 | 88 | 56.8% | Eczema / psoriasis flares | eczema, psoriasis, flares, flare, flared |
| Metabolic and chronic-health concern | 855 | 201 | 139 | 52.2% | Inflammation | inflammation, inflammatory, anti inflammatory, anti, cause inflammation |
| Metabolic and chronic-health concern | 29 | 1,365 | 472 | 47.4% | Cancer | cancer, chemo, cause cancer, colon cancer, causes cancer |
| Metabolic and chronic-health concern | 370 | 329 | 176 | 44.7% | Fatty liver | liver, fatty liver, fatty, liver disease, beef liver |
| Metabolic and chronic-health concern | 530 | 322 | 186 | 38.2% | Kidney disease / stones | kidney, kidneys, kidney stones, stones, kidney failure |
| Microplastics and contaminants | 854 | 186 | 68 | 63.4% | Microplastics | microplastics, micro, plastics, micro plastics, macro |
| Microplastics and contaminants | 864 | 156 | 46 | 50.0% | Lead in dishes / pills | lead, paint, pyrex, lunchables, vintage |
| Microplastics and contaminants | 1317 | 103 | 61 | 38.8% | Radioactive / nuclear-waste seafood | radioactive, nuclear, radiation, russia, walmart |
| Organic / purity skepticism | 387 | 387 | 244 | 69.8% | Organic vs. pesticides | organic, pesticides, organic food, buy organic, eat organic |
| Processed and fast-food avoidance | 258 | 588 | 371 | 52.2% | Ultra-processed food | processed, processed food, processed foods, ultra processed, ultra |
| Processed and fast-food avoidance | 567 | 568 | 269 | 51.8% | Avoiding fast food | fast food, fast, eat fast, eating fast, food fast |
| Seed oils and industrial fats | 1451 | 106 | 65 | 83.0% | Canola / rapeseed oil | canola, canola oil, oil, oils, rapeseed |
| Seed oils and industrial fats | 426 | 370 | 175 | 78.6% | Seed oils harmful? debate | seed oils, seed, oils, seed oil, oil |
| Seed oils and industrial fats | 706 | 183 | 74 | 74.3% | Palm oil | palm oil, palm, oil, oil good, oil bad |
| Seed oils and industrial fats | 1360 | 178 | 106 | 70.2% | Vegetable oil is bad | vegetable oil, vegetable, oil, sunflower oil, sesame oil |
| Toxicity and food-safety risk | 1076 | 104 | 15 | 87.5% | Raw food / travel hygiene risk | sashimi, india, japan, raw food, suicide |
| Toxicity and food-safety risk | 978 | 116 | 20 | 72.4% | Ceviche / raw shrimp illness | ceviche, lime, lime juice, raw, shrimp |
| Toxicity and food-safety risk | 56 | 1,220 | 618 | 49.9% | Food is poison / food poisoning | poison, poisoned, food poison, poison food, poisonous |
| Toxicity and food-safety risk | 485 | 282 | 134 | 38.7% | Worms found in food | worms, worm, tape, soil, eat soil |

</details>

## Seed stability

Category documents traced into the five `nr_topics=None` fits on the 100K stratified sample (UMAP seeds 0–4; `scripts/topic_stability_seeds.py`). Best = seed topic holding most of the category's non-outlier documents. Mean ± SD across seeds.

| Category | Docs in sample | Outlier % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 all seeds |
|---|---:|---:|---:|---:|---:|---:|:---:|
| Body metrics and health anxiety | 83 | 16.4 ± 2.6 | 54.1 ± 3.7 | 35.8 ± 3.7 | 95.1 ± 1.2 | 94.8 ± 1.5 | yes |
| Chemicals, pesticides, and additives | 454 | 50.9 ± 6.3 | 55.2 ± 3.1 | 36.9 ± 3.1 | 91.8 ± 4.7 | 73.9 ± 6.7 | yes |
| Detox, cleanses, and parasites | 139 | 46.5 ± 1.1 | 31.7 ± 1.5 | 13.4 ± 1.5 | 99.7 ± 0.6 | 0.3 ± 0.6 | yes |
| GMO / bioengineered / industrial ingredients | 93 | 81.1 ± 24.9 | 23.4 ± 39.4 | 5.1 ± 39.4 | 76.8 ± 11.8 | 22.1 ± 38.2 | NO |
| Institutional distrust | 403 | 44.6 ± 0.3 | 39.7 ± 1.1 | 21.3 ± 1.1 | 96.0 ± 0.7 | 89.8 ± 0.7 | yes |
| Metabolic and chronic-health concern | 453 | 25.3 ± 4.4 | 45.9 ± 1.1 | 27.6 ± 1.1 | 97.9 ± 0.6 | 71.8 ± 4.2 | yes |
| Microplastics and contaminants | 69 | 44.3 ± 2.8 | 46.6 ± 6.3 | 28.3 ± 6.3 | 93.3 ± 2.1 | 72.4 ± 4.4 | yes |
| Organic / purity skepticism | 53 | 76.2 ± 12.2 | 41.7 ± 6.1 | 23.4 ± 6.1 | 100.0 ± 0.0 | 72.6 ± 20.5 | yes |
| Processed and fast-food avoidance | 197 | 57.5 ± 4.0 | 47.1 ± 2.2 | 28.8 ± 2.2 | 99.0 ± 1.0 | 85.0 ± 5.1 | yes |
| Seed oils and industrial fats | 129 | 2.5 ± 0.6 | 53.4 ± 1.0 | 35.1 ± 1.0 | 99.4 ± 0.4 | 97.8 ± 0.7 | yes |
| Toxicity and food-safety risk | 261 | 36.5 ± 2.7 | 48.5 ± 1.3 | 30.2 ± 1.3 | 94.9 ± 1.5 | 73.7 ± 1.9 | yes |

### Full-corpus refits

Two extra refits of the full corpus with UMAP seeds 1 and 2, compared with the main run. For each category: share of its documents that land in Fear-overrepresented topics, and the Fear share of the refit topics that hold most of its documents (same number of topics as in the map).

| Seed | ARI vs main | NMI vs main |
|---:|---:|---:|
| 1 | 0.799 | 0.900 |
| 2 | 0.769 | 0.898 |

| Category | In Fear-over topics % | In ≥2× topics % | Fear % of matched refit topics |
|---|---:|---:|---:|
| Body metrics and health anxiety | 65.3 ± 0.2 | 62.5 ± 1.5 | 60.7 ± 3.1 |
| Chemicals, pesticides, and additives | 97.7 ± 0.0 | 94.6 ± 0.7 | 58.5 ± 1.4 |
| Detox, cleanses, and parasites | 99.2 ± 0.3 | 97.4 ± 0.2 | 47.6 ± 0.7 |
| GMO / bioengineered / industrial ingredients | 99.7 ± 0.1 | 98.0 ± 0.0 | 84.0 ± 0.5 |
| Institutional distrust | 96.4 ± 1.5 | 93.0 ± 1.5 | 57.1 ± 1.0 |
| Metabolic and chronic-health concern | 98.9 ± 0.4 | 97.0 ± 0.4 | 48.1 ± 1.2 |
| Microplastics and contaminants | 96.4 ± 1.0 | 83.6 ± 13.7 | 52.7 ± 0.3 |
| Organic / purity skepticism | 99.5 ± 0.4 | 90.7 ± 0.7 | 68.0 ± 0.4 |
| Processed and fast-food avoidance | 98.6 ± 0.4 | 94.9 ± 2.0 | 47.8 ± 5.6 |
| Seed oils and industrial fats | 99.3 ± 0.2 | 96.1 ± 1.3 | 74.5 ± 0.0 |
| Toxicity and food-safety risk | 97.1 ± 0.2 | 95.7 ± 0.0 | 51.8 ± 0.2 |

## Excluded fear-dense topics

| Topic | Reason | Fear/Total | Fear % | Note | Top words |
|---:|---|---:|---:|---|---|
| 1136 | repeated short phrase (3 videos) | 100/100 | 100.0% | fast food lies | lies, fast food, fast, fast foods, food |
| 1074 | repeated short phrase / off-domain | 106/110 | 96.4% | no more burgers / genocide | burgers, inout, hamburger, outs, marathon |
| 558 | brand pun / meme | 203/226 | 89.8% | unlucky charms | charms, unlucky, lucky, evil, harms |
| 597 | off-domain religious support | 190/219 | 86.8% | May Allah grant shifa | allah, heal, ameen, grant, inshallah |
| 1391 | repeated request phrase | 86/101 | 85.1% | offer please | offer, kate, times days, just new, offers |
| 465 | pet food safety, not human food-fear | 218/258 | 84.5% | grapes toxic to dogs | grapes, toxic dogs, dogs, dog, grape |
| 1090 | off-domain religious support | 97/115 | 84.3% | Allah bless | grant, allah, ameen, swt, complete |
| 1521 | taste preference | 115/140 | 82.1% | turkey bacon | turkey, bacon, eat turkey, like turkey, pork |
| 842 | pica / eating disorder, not food-fear | 124/153 | 81.0% | eating clay | clay, binder, soil, addicted, binders |
| 1126 | off-domain event-specific | 105/130 | 80.8% | Sri Lanka | sri, lanka, sri lanka, sri lankan, lankan |
| 1067 | repeated request phrase | 105/136 | 77.2% | offer please | offer, kate, swap, nitro, pls add |
| 1562 | mostly non-English | 73/101 | 72.3% | Ghanaian/Malay food chat | waakye, prophecy, eii, stop eating, watching eating |
| 316 | pet food safety, not human food-fear | 266/369 | 72.1% | chocolate toxic to dogs | dog ate, chocolate, dog, dogs, dog loves |
| 338 | off-domain event-specific | 248/346 | 71.7% | pilot / emergency story | pilot, pilots, vip, priority, hero |
| 1236 | religious dietary law, not food-fear | 97/136 | 71.3% | pork and religion | eat pork, pork, muslim, christians, islam |
| 1199 | repeated request phrase | 138/198 | 69.7% | 'cleanse please' | cleanse, gut, cleansing, purge, cleanser |
| 517 | off-domain | 164/236 | 69.5% | dream meanings | dream, dreams, dreaming, sex, does mean |
| 995 | mostly non-English | 104/162 | 64.2% | Urdu/Hindi greetings | inshallah, mera, mara, march, inshaallah |
| 1023 | woodworking chatter | 110/191 | 57.6% | wood | wood, wooden, use wood, boards, micro |
| 1259 | off-domain religious | 112/198 | 56.6% | prayer | pray, ask god, prayer, spiritual, food god |
| 773 | generic request | 92/165 | 55.8% | remind me | remind, everytime, second, time pls, pls |
| 24 | brand chatter, mixed stance | 822/1545 | 53.2% | McDonald's | mcdonalds, eat mcdonalds, eating mcdonalds, donalds, wendys |
| 1128 | generic thanks | 120/228 | 52.6% | thank you sir | sir thank, thank sir, sir, thank dear, sir thanks |
| 635 | off-domain religious | 120/231 | 51.9% | God bless | bless god, god bless, bless, bless bro, bro god |
| 527 | texture misreadings ('that's not plastic') | 199/414 | 48.1% | plastic | plastic, plastics, casing, use plastic, metal |
| 461 | mixed / non-food | 146/308 | 47.4% | mold | mold, moldy, molds, mould, silicone |
| 60 | mixed / no fear mechanism | 595/1285 | 46.3% | milk | milk, raw milk, drink milk, milk milk, milk drink |
| 1578 | mostly non-English | 57/127 | 44.9% | Nigerian Pidgin | oga, jare, ogs, tell happened, tinubu |
| 682 | mixed / no fear mechanism | 132/297 | 44.4% | almonds | almonds, almond, almond butter, bitter, joy |
| 1150 | mixed stance, mostly pro-vaccine | 99/233 | 42.5% | vaccines | vaccine, vaccines, covid, hep, shot |
| 709 | partisan politics, mixed stance | 94/224 | 42.0% | RFK / Trump | rfk, kennedy, ick, trump, robert |
| 351 | generic | 214/514 | 41.6% | news | news, misinformation, proof, good news, spreading |
| 1701 | mostly non-English | 74/189 | 39.2% | Ghanaian / Malaysian report requests | kuku, kkm, report kkm, kenkey, kwa |
| 1033 | classroom chatter | 104/279 | 37.3% | microbiology | bacteria, kill bacteria, microbiome, germs, organisms |
| 496 | medication talk | 97/262 | 37.0% | ADHD | adhd, dopamine, meds, hyper, red dye |

Remaining candidates not listed were left unmapped (generic eating talk, food-specific questions without a fear frame, e.g. 'what about avocado/coconut/olive oil?').

---
*Generated 2026-10-10 10:46 by `scripts/topic_category_summary_refined.py`*
