# Viral Group Analysis: High vs Low Share Rate
**Date**: 2026-04-13
**High viral**: share_rate ≥ 1%  |  **Low viral**: share_rate = 0

| Group | Videos | Transcripts | Comments |
|-------|-------:|------------:|---------:|
| High_Fear | 1662 | 1579 | 60724 |
| High_NonFear | 2257 | 1906 | 82088 |
| Low_Fear | 4010 | 3550 | 2897 |
| Low_NonFear | 17113 | 13628 | 23554 |

---

## Comparison 1: High Fear vs High Non-Fear

*Viral content — what differs between Fear and Non-Fear videos that spread widely?*

### 1-A. Transcript Topics

**High_Fear** (1575 docs → 4 topics, 25 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1347 | food, like, foods, just, know, don |
| 1 | 86 | epa, drink drink, drink, dia, nti, good human |
| 2 | 78 | google, rahman rahim, rahman, rahim assalamualaikum, rahim, bismillah rahman |
| 3 | 39 | que, les, los, para, qui, est |
| -1 (outlier) | 25 | — |

**High_NonFear** (1860 docs → 4 topics, 37 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1620 | yeah, know, like, safe, safe safe, know know |
| 1 | 117 | okay, okay okay, mmm mmm, mmm, miao, miao miao |
| 2 | 43 | hello, hello hello, mean know, mean, facebook, know |
| 3 | 43 | hello, , , , ,  |
| -1 (outlier) | 37 | — |


### 1-B. Comment Topics

**High_Fear** (40000 docs → 269 topics, 12683 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1747 | god bless, thank, bless, god, thanks, thank thank |
| 1 | 1605 | kelly, madison, paige, smith, victoria, ali |
| 2 | 1341 | poison, eat, eating, fast food, restaurants, don eat |
| 3 | 1287 | hmmmm, facts, teamwork, lawd, awwww, hearts |
| 4 | 982 | mcdonald, meat, fries, mcdonalds, beef, human meat |
| 5 | 892 | yan, hai, yung, kuch, ang, waakye |
| 6 | 537 | saudi, butt, calories, yen, rakhy, don line |
| 7 | 509 | milk, almond, dairy, almond milk, lactose, almonds |
| 8 | 478 | chicken, eat chicken, eating chicken, chickens, real chicken, ate chicken |
| 9 | 448 | dog, pet, dogs, fresh pet, dog food, cat |
| 10 | 425 | oil, palm, palm oil, olive oil, olive, oils |
| 11 | 412 | allah, grant, ameen, allah heal, allah grant, heal |
| 12 | 368 | shrimp, fish, raw fish, shrimps, allergic, pink |
| 13 | 347 | coffee, alcohol, energy, beer, drinks, energy drinks |
| 14 | 343 | doctor, virus, thank doctor, herbal, doctors, effort |
| -1 (outlier) | 12683 | — |

**High_NonFear** (40000 docs → 38 topics, 13677 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 24910 | love, like, good, just, eat, food |
| 1 | 142 | polar, bears, earth, stop using, ocean, using |
| 2 | 118 | sticker sticker, sticker, end, think hates, kicking feet, blushing |
| 3 | 65 | meena, slander, hate, leave, bro, hating |
| 4 | 64 | jeff, teammates, ability, team, dante, rescue |
| 5 | 54 | boost, boosting, commenting boost, commenting, bed, head |
| 6 | 52 | government, trump, freedom, republicans, benefits, america |
| 7 | 51 | peak, holy peak, holy, cinema, ultra, level |
| 8 | 49 | ako, doc, gallbladder, stone, gallstone, ang |
| 9 | 38 | mold, landlord, lived, parents, moved, hot water |
| 10 | 36 | ice, machine, ice machine, love ice, icecream, eating ice |
| 11 | 36 | work, works, does, does work, actually work, does actually |
| 12 | 35 | camp, girls, girls camp, camping, miss, hated |
| 13 | 34 | arby, arbys, bad day, bites, death, food poisoning |
| 14 | 33 | halal, halaal, friendly, korean, amaranth, tasty just |
| -1 (outlier) | 13677 | — |


### 1-C. Comment Sentiment

| Group | N comments | Positive | Neutral | Negative |
|-------|----------:|---------:|--------:|---------:|
| High_Fear | 43671 | 27.0% | 39.4% | 33.7% |
| High_NonFear | 52417 | 39.4% | 35.5% | 25.1% |

Per-video neg rate MWU: p=1.67e-29 (Fear median=0.150, NF median=0.018)


---

## Comparison 2: High Fear vs Low Fear

*Among Fear content — what distinguishes videos that go viral?*

### 2-A. Transcript Topics

**High_Fear** (1575 docs → 4 topics, 25 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1347 | food, like, foods, just, know, don |
| 1 | 86 | epa, drink drink, drink, dia, nti, good human |
| 2 | 78 | google, rahman rahim, rahman, rahim assalamualaikum, rahim, bismillah rahman |
| 3 | 39 | que, les, los, para, qui, est |
| -1 (outlier) | 25 | — |

**Low_Fear** (3486 docs → 5 topics, 1401 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1826 | don, food, foods, like, don don, music |
| 1 | 144 | hai, hain, ang, mein, kar, man |
| 2 | 50 | que, para, und, pas, los, las |
| 3 | 34 | syrup high, syrup, fructose, fructose corn, corn syrup, high fructose |
| 4 | 31 | speech, , , , ,  |
| -1 (outlier) | 1401 | — |


### 2-B. Comment Topics

**High_Fear** (40000 docs → 269 topics, 12683 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1747 | god bless, thank, bless, god, thanks, thank thank |
| 1 | 1605 | kelly, madison, paige, smith, victoria, ali |
| 2 | 1341 | poison, eat, eating, fast food, restaurants, don eat |
| 3 | 1287 | hmmmm, facts, teamwork, lawd, awwww, hearts |
| 4 | 982 | mcdonald, meat, fries, mcdonalds, beef, human meat |
| 5 | 892 | yan, hai, yung, kuch, ang, waakye |
| 6 | 537 | saudi, butt, calories, yen, rakhy, don line |
| 7 | 509 | milk, almond, dairy, almond milk, lactose, almonds |
| 8 | 478 | chicken, eat chicken, eating chicken, chickens, real chicken, ate chicken |
| 9 | 448 | dog, pet, dogs, fresh pet, dog food, cat |
| 10 | 425 | oil, palm, palm oil, olive oil, olive, oils |
| 11 | 412 | allah, grant, ameen, allah heal, allah grant, heal |
| 12 | 368 | shrimp, fish, raw fish, shrimps, allergic, pink |
| 13 | 347 | coffee, alcohol, energy, beer, drinks, energy drinks |
| 14 | 343 | doctor, virus, thank doctor, herbal, doctors, effort |
| -1 (outlier) | 12683 | — |

**Low_Fear** (2164 docs → 3 topics, 7 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 2001 | thank, better, going, meat, god, hard |
| 1 | 123 | rip, onion, ice cream, ice, rip rip, big fan |
| 2 | 33 | papa, aire, sir thank, funny, shadow, rabbit |
| -1 (outlier) | 7 | — |


### 2-C. Comment Sentiment

| Group | N comments | Positive | Neutral | Negative |
|-------|----------:|---------:|--------:|---------:|
| High_Fear | 43671 | 27.0% | 39.4% | 33.7% |
| Low_Fear | 1845 | 33.1% | 37.8% | 29.1% |

Per-video neg rate MWU: p=1.25e-34 (High Fear median=0.150, Low Fear median=0.000)


---

## Comparison 3: Low Fear vs Low Non-Fear

*Non-viral baseline — how do Fear and Non-Fear differ when neither spreads?*

### 3-A. Transcript Topics

**Low_Fear** (3486 docs → 5 topics, 1401 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1826 | don, food, foods, like, don don, music |
| 1 | 144 | hai, hain, ang, mein, kar, man |
| 2 | 50 | que, para, und, pas, los, las |
| 3 | 34 | syrup high, syrup, fructose, fructose corn, corn syrup, high fructose |
| 4 | 31 | speech, , , , ,  |
| -1 (outlier) | 1401 | — |

**Low_NonFear** (13041 docs → 24 topics, 6476 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 4421 | like, just, right, don, okay, food |
| 1 | 632 | makan, hindi, nga, safe safe, safe, ang |
| 2 | 216 | skin, hair, collagen, acne, face, just |
| 3 | 179 | que, com, los, por, las, como |
| 4 | 110 | additives, food additives, food, products, phosphate, used |
| 5 | 107 | ins, bad case, case, diarrhea, ins number, mala |
| 6 | 76 | violent, speech, alleged, cat loyal, lipo, loyal |
| 7 | 76 | like, little, just, going, look, got |
| 8 | 73 | tiktok, sale, cart, tap, tap cart, free |
| 9 | 70 | vlogmas day, vlogmas, day, christmas, bell, year |
| 10 | 69 | pregnancy, raw, baby, foods, avoid, fish |
| 11 | 57 | good, morning, good morning, way way, snow, way |
| 12 | 52 | garlic, compounds, health, blood, body, heart |
| 13 | 49 | did, gonna, thinking gonna, doing, girl just, girl don |
| 14 | 44 | est, pas, les, qui, dans, pour |
| -1 (outlier) | 6476 | — |


### 3-B. Comment Topics

**Low_Fear** (2164 docs → 3 topics, 7 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 2001 | thank, better, going, meat, god, hard |
| 1 | 123 | rip, onion, ice cream, ice, rip rip, big fan |
| 2 | 33 | papa, aire, sir thank, funny, shadow, rabbit |
| -1 (outlier) | 7 | — |

**Low_NonFear** (18158 docs → 128 topics, 7713 outliers)

| Topic | Count | Keywords |
|------:|------:|----------|
| 0 | 1028 | yessss, ayeeeee, yummy, pani, wahala, naye |
| 1 | 800 | beautiful, gorgeous, pretty, cute, congratulations, look |
| 2 | 626 | delicious, cheese, taste, cream, looks delicious, ice cream |
| 3 | 556 | soon, better, better soon, feel better, feel, hope |
| 4 | 370 | orphan, steve, king, join, falope, isaiah |
| 5 | 305 | ang, ako, een, bhai, nya, lang |
| 6 | 252 | poisoning, food poisoning, food, got food, poison, better food |
| 7 | 238 | product, buy, order, store, ordered, price |
| 8 | 183 | dad, dad stop, stop eating, stop, eating, eating food |
| 9 | 172 | looks, delish, looks nice, looks delish, looks good, wrong |
| 10 | 169 | video, videos, vid, love videos, youtube, vids |
| 11 | 158 | prayers, sending, hugs, praying, sending love, sending prayers |
| 12 | 143 | location, california, live, ukraine, north, india |
| 13 | 142 | look good, look, good, good look, theyre, love look |
| 14 | 121 | que, los, pero, spanish, hermosa, para |
| -1 (outlier) | 7713 | — |


### 3-C. Comment Sentiment

| Group | N comments | Positive | Neutral | Negative |
|-------|----------:|---------:|--------:|---------:|
| Low_Fear | 1845 | 33.1% | 37.8% | 29.1% |
| Low_NonFear | 14485 | 50.8% | 30.2% | 19.0% |

Per-video neg rate MWU: p=3.25e-12 (Low Fear median=0.000, Low NF median=0.000)

---
*Generated 2026-04-13*