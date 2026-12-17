# Topic Category Summary: Manually Audited BERTopic Topics
**Date**: 2026-05-30

This report collapses manually checked BERTopic topics into higher-level categories for paper presentation. It is a presentation/robustness layer on top of the full BERTopic outputs, not a new topic model.

## Category Summary

| Mode | Direction | Category | Topic IDs | Fear/Total | Fear % | Lift vs baseline | Notes |
|---|---|---|---|---:|---:|---:|---|
| comments | Fear-overrepresented | GMO / bioengineered / industrial ingredients | 336, 546 | 415/472 | 87.9% | +69.6pp | GMO and genetically modified crop debate; Bioengineered ingredients |
| comments | Fear-overrepresented | Toxicity and food-safety risk | 421, 938, 874, 787 | 462/551 | 83.8% | +65.5pp | Grapes toxic to dogs; Cyanide/arsenic and toxic substances; Raw food and travel-related food risk; Raw shrimp / lime / raw seafood |
| comments | Fear-overrepresented | Institutional distrust | 404, 775, 1006 | 365/453 | 80.6% | +62.3pp | FDA, pharma, government, corporations; Gates/WEF/population-control framing; Population agenda/control framing |
| comments | Fear-overrepresented | Seed oils and industrial fats | 218, 588, 1455 | 506/643 | 78.7% | +60.4pp | Seed oils, canola oil; Palm oil; Seed oil good/bad debate |
| comments | Fear-overrepresented | Metabolic and chronic-health concern | 1045 | 65/84 | 77.4% | +59.1pp | Blood sugar, thyroid, healthcare |
| comments | Fear-overrepresented | Body metrics and health anxiety | 295 | 226/337 | 67.1% | +48.8pp | Weight/height adequacy discussion |
| comments | Fear-overrepresented | Organic / purity skepticism | 430 | 154/231 | 66.7% | +48.4pp | Organic, USDA, certified food skepticism |
| comments | Fear-overrepresented | Chemicals, pesticides, and additives | 443, 466 | 276/432 | 63.9% | +45.6pp | Chemicals and pesticides; US-vs-Europe ingredient comparison |
| transcripts | Fear-overrepresented | Hormone-risk food lists | 15 | 60/91 | 65.9% | +51.2pp | Testosterone-lowering food lists |
| transcripts | Fear-overrepresented | Zoonotic disease and outbreak risk | 55 | 18/33 | 54.5% | +39.8pp | Animal-to-human virus spread |
| transcripts | Fear-overrepresented | Foodborne illness and raw-food risk | 47 | 17/39 | 43.6% | +28.9pp | Raw sprouts/oysters/food poisoning |
| transcripts | Fear-overrepresented | Institutional distrust | 16 | 31/85 | 36.5% | +21.8pp | Poisoned food/water and system distrust |
| transcripts | Fear-overrepresented | Kitchen plastics and microplastics | 4 | 48/159 | 30.2% | +15.5pp | Plastic cutting boards, PFAS, dishwasher pods |
| transcripts | Fear-overrepresented | Natural-medicine and health-risk claims | 9, 18 | 35/192 | 18.2% | +3.5pp | Garlic, blood pressure, heavy metals; Honey authenticity and natural-health discourse |
| comments | Non-Fear-overrepresented | Kitchen tools and storage | 352 | 4/284 | 1.4% | -16.9pp | Containers and food storage |
| comments | Non-Fear-overrepresented | Taste reactions and compliments | 292, 752 | 5/459 | 1.1% | -17.2pp | Looks delish / positive food reaction; Yum / looks good |
| comments | Non-Fear-overrepresented | Supportive social feedback | 300, 473 | 5/541 | 0.9% | -17.4pp | Proud / doing amazing; Talent compliments |
| comments | Non-Fear-overrepresented | Recipes and cooking practice | 636, 659, 363 | 4/568 | 0.7% | -17.6pp | Batch cooking; Zucchini cooking; Cookbook and recipe requests |
| transcripts | Non-Fear-overrepresented | Kitchen cleaning and maintenance | 17 | 2/84 | 2.4% | -12.3pp | Cleaning kitchen tools |
| transcripts | Non-Fear-overrepresented | Kitchen hacks and home improvement | 8 | 2/116 | 1.7% | -13.0pp | Kitchen hacks and space |
| transcripts | Non-Fear-overrepresented | Kitchen skills and tools | 22 | 0/73 | 0.0% | -14.7pp | Cutting/chopping/knife skills |
| transcripts | Non-Fear-overrepresented | Gratitude / celebratory affect | 45, 49 | 0/77 | 0.0% | -14.7pp | Beautiful day / gratitude; Happy birthday / celebration |

## Excluded or Appendix-Only Topics

These topics were manually checked and should not be used as headline evidence because they are repetitive, off-domain, event-specific, mostly non-English, or otherwise weak for the paper claim.

| Mode | Topic | Reason | Fear/Total | Fear % | Representation | Manual note |
|---|---:|---|---:|---:|---|---|
| comments | 327 | animal-health support but not food-fear mechanism | 1/303 | 0.3% | puppy, survived, puppies, vet, pup, litter | puppy/parvo support |
| comments | 493 | brand pun / meme-like cluster | 184/198 | 92.9% | unlucky, lucky, evil, virtual, charm, bad luck | unlucky/lucky charms |
| comments | 323 | off-domain event-specific cluster | 234/309 | 75.7% | pilot, vip, priority, hero, landing, emergency | pilot/emergency story |
| comments | 348 | off-domain recovery/religious support | 247/286 | 86.4% | allah, grant, ameen, heal, recover, cure | May Allah grant shifa |
| comments | 330 | off-domain relationship/life story | 0/300 | 0.0% | married, fell love, intense, years later, fell, met | first love/marriage |
| comments | 335 | repeated code phrase | 0/296 | 0.0% | just post, intrigued, offended, damage, clearly, moment | Manuscript67 |
| comments | 383 | repeated code phrase | 0/259 | 0.0% | shoe, need read, downfall, maria, joyful, gratitude | Manuscript 67 |
| comments | 877 | repeated request phrase | 100/102 | 98.0% | offer, darling, available, lovely, plz, thank | offer please |
| comments | 873 | repeated short phrase | 100/103 | 97.1% | burgers, burger, genocide, land, sea, gross | no more burgers |
| comments | 921 | repeated short phrase | 96/96 | 100.0% | lies, fast food, fast, fast foods, food, bad fast | fast food lies |
| transcripts | 28 | comedy/off-domain | 0/61 | 0.0% | fuck, like look, likely, honest, cover, asked | coworker food poisoning joke |
| transcripts | 7 | mostly non-English / mixed relevance | 19/126 | 15.1% | china, head, nutrition, chinese, shut, scared | Chinese food/health clips |
| transcripts | 23 | mostly non-English / mixed relevance | 14/70 | 20.0% | die, cold, mother, mindful, filter, healthy | multi-language harmful foods |
| transcripts | 42 | off-domain day-of-week audio | 0/41 | 0.0% | friday, wear, allowed, ass, alright, days | Monday-Friday audio |
| transcripts | 35 | scripted comedy/off-domain | 0/49 | 0.0% | baby, god, fine, die, times, yes | poisoned food joke |

## Recommended Paper Use

- Use the category summary rather than raw BERTopic word labels.
- Present topic modeling as mechanism/qualitative evidence, not primary causal identification.
- Report Fear-overrepresentation relative to the corpus baseline rather than implying all selected topics are Fear-majority.
- Move excluded/noisy topics to appendix or omit them from paper figures.

---
*Generated 2026-05-30 22:54*