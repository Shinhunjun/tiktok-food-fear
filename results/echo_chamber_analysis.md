# Echo Chamber Analysis: Transcript-Based Topic EC
**Date**: 2026-04-13
**BERTopic on**: 48717 transcripts → 106 topics
**EC definition (Gao et al. 2023)**: users who commented on 2+ videos in the same topic
**Homophily H**: 1 − |pos−neg| / (pos+neg) → 0=homogeneous, 1=heterogeneous

---

## 1. Transcript Topics Overview

| Topic | Keywords | Fear | Non-Fear | Fear% |
|------:|----------|-----:|---------:|------:|
| 0 | foods, food, safe, sugar, like | 3711 | 8656 | 30.0% |
| 1 | sounds, mouth, dan, die, fun | 164 | 815 | 16.8% |
| 2 | love love, love, wanna, fall, weekend | 54 | 804 | 6.3% |
| 3 | youtube, amazon, mcdonald, facebook, veg | 224 | 429 | 34.3% |
| 4 | pour, una, die, para, son | 150 | 241 | 38.4% |
| 5 | una, para, sea, son, era | 31 | 324 | 8.7% |
| 6 | case, sweet, diarrhea, sweet potato, china | 31 | 288 | 9.7% |
| 7 | pregnancy, avoid, raw, baby, pregnant | 86 | 230 | 27.2% |
| 8 | yeah yeah, yeah, fuck, wait wait, hell | 37 | 237 | 13.5% |
| 9 | eat day, loves, stopped, does, mcdonald | 72 | 200 | 26.5% |
| 10 | animals, meat, vegan, pig, pork | 91 | 161 | 36.1% |
| 11 | skin, face, skincare, makeup, lips | 19 | 213 | 8.2% |
| 12 | mmm, carrot, stop stop, stop, grass | 50 | 181 | 21.6% |
| 13 | dance, rock, max, shake, beat | 5 | 191 | 2.6% |
| 14 | teeth, gum, tooth, breath, mouth | 48 | 127 | 27.4% |
| 15 | good morning, good day, morning, wake, today | 5 | 168 | 2.9% |
| 16 | wear, cute, outfit, fit, look | 0 | 152 | 0.0% |
| 17 | eye, red, doctor, friend, ama | 52 | 98 | 34.7% |
| 18 | www, department, management, nah, online | 47 | 101 | 31.8% |
| 19 | plastic, board, cutting, microwave, glass | 65 | 72 | 47.4% |
| 20 | dog, dogs, treats, pet, coat | 25 | 101 | 19.8% |
| 21 | eggs, egg, cholesterol, muscle, essential | 17 | 102 | 14.3% |
| 22 | know got, information, source, don know, speech | 20 | 98 | 16.9% |
| 23 | chicken, egg, eggs, breast, look | 44 | 64 | 40.7% |
| 24 | www, guys, educate, okay, gonna tell | 23 | 83 | 21.7% |
| 25 | thinking, girl, did, worth, gonna | 8 | 96 | 7.7% |
| 26 | cat, dog, cats, dogs, tree | 6 | 90 | 6.2% |
| 27 | bananas, banana, potassium, energy, digestion | 17 | 79 | 17.7% |
| 28 | hard, teeth, foods avoid, sticky, avoid | 0 | 92 | 0.0% |
| 29 | parasites, eggs, intestines, cleanse, inside | 59 | 32 | 64.8% |
| 30 | don don, don, eyes, face, eye | 5 | 84 | 5.6% |
| 31 | testosterone, estrogen, soy, levels, men | 62 | 22 | 73.8% |
| 32 | eat eat, birthday, like eat, happy, eat like | 17 | 64 | 21.0% |
| 33 | soap, just little, chemicals, ingredients, little bit | 28 | 52 | 35.0% |
| 34 | just got, brother, come, die, toe | 22 | 57 | 27.8% |
| 35 | sent, heard, great, save, school | 29 | 47 | 38.2% |
| 36 | said, town, girl, girlfriend, president | 3 | 71 | 4.1% |
| 37 | christmas, bell, hop, ring, rock | 2 | 71 | 2.7% |
| 38 | tiktok, shit, fucking, talking, fuck | 4 | 69 | 5.5% |
| 39 | ginger, compounds, stomach, circulation, digestion | 3 | 68 | 4.2% |
| 40 | bread, wheat, flour, grain, yeast | 26 | 43 | 37.7% |
| 41 | filter, year, birthday, age, happy | 2 | 66 | 2.9% |
| 42 | gym, workout, fitness, chest, magnesium | 1 | 67 | 1.5% |
| 43 | pcos, avoid, insulin, foods, insulin resistance | 22 | 46 | 32.4% |
| 44 | like like, bites, work, seven, push | 8 | 59 | 11.9% |
| 45 | want, got, box, yeah want, don need | 2 | 62 | 3.1% |
| 46 | sprouts, bacteria, scientist, ground, raw | 19 | 45 | 29.7% |
| 47 | honey, tree, natural, antioxidants, antibacterial | 12 | 52 | 18.8% |
| 48 | skin, avoid, reactions, trigger, inflammation | 39 | 24 | 61.9% |
| 49 | cats, cat, onions, toxic, raisins | 29 | 33 | 46.8% |
| 50 | chips, taking, stop, okay, okay don | 2 | 59 | 3.3% |
| 51 | zoom, lovers, baby baby, stop, huh | 1 | 60 | 1.6% |
| 52 | milk, yogurt, lactose, dairy, greek | 13 | 47 | 21.7% |
| 53 | game, flu, bro, win, split | 3 | 57 | 5.0% |
| 54 | hair, growth, oil, dry, using | 11 | 47 | 19.0% |
| 55 | rolls, want, mcdonald, pizza, foods | 5 | 52 | 8.8% |
| 56 | children, school, government, south, hospital | 15 | 41 | 26.8% |
| 57 | shift, fuck, like look, cover, likely | 0 | 55 | 0.0% |
| 58 | woo, bye bye, okay okay, bye, right right | 7 | 46 | 13.2% |
| 59 | poisons, shall, control, people, president | 25 | 27 | 48.1% |
| 60 | pineapple, enzyme, enzymes, vitamin, digestion | 10 | 42 | 19.2% |
| 61 | date, fine, mold, hair, dates | 16 | 35 | 31.4% |
| 62 | drinking, alcohol, energy, drink, kinds | 7 | 44 | 13.7% |
| 63 | ache, die, cold, mother, facebook | 14 | 36 | 28.0% |
| 64 | simple, pop, love, desire, respect | 5 | 43 | 10.4% |
| 65 | pregnant, pregnancy, husband, didn, holiday | 1 | 47 | 2.1% |
| 66 | liver, contaminated, acute, virus, food water | 7 | 40 | 14.9% |
| 67 | watermelon, hydration, water, refreshing, amino | 8 | 39 | 17.0% |
| 68 | money, star, broke, checking, invest | 6 | 40 | 13.0% |
| 69 | detox, toxins, body, detoxification, detoxing | 26 | 20 | 56.5% |
| 70 | garlic, benefits, health benefits, immune, week | 13 | 33 | 28.3% |
| 71 | garlic, compounds, powerful, blood, bloodstream | 5 | 41 | 10.9% |
| 72 | pesticides, strawberries, water, fruit, wash | 37 | 9 | 80.4% |
| 73 | shrimp, fish, protect, eat, farm | 23 | 22 | 51.1% |
| 74 | toxic, person, walk, non toxic, way | 5 | 40 | 11.1% |
| 75 | burn, ready, calories, repeat, fast food | 5 | 39 | 11.4% |
| 76 | stopping, gotta, come, sign, love | 6 | 37 | 14.0% |
| 77 | symptoms, women, mood, swings, period | 10 | 33 | 23.3% |
| 78 | period, cramps, bloating, foods, worsen | 13 | 30 | 30.2% |
| 79 | ready, yeah, luck, let, going okay | 1 | 41 | 2.4% |
| 80 | para, air, loop, una, circle | 4 | 38 | 9.5% |
| 81 | , , , ,  | 5 | 37 | 11.9% |
| 82 | freezer, fridge, degrees, cold, frozen | 4 | 38 | 9.5% |
| 83 | best friend, know love, alive, food food, stop eating | 0 | 40 | 0.0% |
| 84 | rain, thank, way, beautiful, joy | 3 | 37 | 7.5% |
| 85 | laughter, child, background, speaking, speech | 7 | 32 | 17.9% |
| 86 | ice, freeze, cold, temperature, dry | 5 | 34 | 12.8% |
| 87 | cake, cakes, chocolate, delicious, luck | 0 | 38 | 0.0% |
| 88 | blueberries, antioxidants, blood, heart, brain | 0 | 37 | 0.0% |
| 89 | virus, india, outbreak, cases, spread | 19 | 18 | 51.4% |
| 90 | chia, seeds, fiber, gel, digestion | 5 | 31 | 13.9% |
| 91 | sale, tap, cart, shipping, free shipping | 2 | 34 | 5.6% |
| 92 | air, know happens, mouth, swallow, happens eat | 0 | 36 | 0.0% |
| 93 | caption, read caption, read, understood, tips | 5 | 31 | 13.9% |
| 94 | yum, yummy, babe, yeah got, yeah | 3 | 32 | 8.6% |
| 95 | keto, diet, carb, carbs, potatoes | 6 | 29 | 17.1% |
| 96 | ketchup, corn syrup, syrup, tomato, corn | 14 | 21 | 40.0% |
| 97 | hype, ears, scared, pack, animals | 4 | 30 | 11.8% |
| 98 | baby, god don, baby baby, wife, poisoned | 0 | 34 | 0.0% |
| 99 | lies, lied, lie, truth, tell | 6 | 27 | 18.2% |
| 100 | legs, cracked, crab, somebody, open | 5 | 27 | 15.6% |
| 101 | acid, high, red meat, fructose, meat | 12 | 20 | 37.5% |
| 102 | gluten, gluten free, free, wheat, soy | 13 | 19 | 40.6% |
| 103 | rice, bacteria, syndrome, room temperature, pasta | 22 | 10 | 68.8% |
| 104 | avocados, avocado, fiber, healthy fats, fats | 1 | 30 | 3.2% |
| 105 | salmonella, chicken, eggs, antibiotics, toxic | 12 | 19 | 38.7% |

## 2. Echo Chamber Analysis per Topic

| Topic | Keywords | Videos | Users | EC Users | EC Rate | Fear% | H | Neg Rate | Avg Reply |
|------:|----------|-------:|------:|---------:|--------:|------:|--:|---------:|----------:|
| 0 | foods, food, safe, sugar, like | 8175 | 147111 | 1650 | 1.1% | 29.9% | 0.835 | 0.287 | 0.6 |
| 1 | sounds, mouth, dan, die, fun | 702 | 19936 | 81 | 0.4% | 19.7% | 0.500 | 0.148 | 0.2 |
| 2 | love love, love, wanna, fall, weekend | 577 | 7329 | 10 | 0.1% | 15.8% | 0.200 | 0.056 | 0.3 |
| 3 | youtube, amazon, mcdonald, facebook, veg | 469 | 10481 | 74 | 0.7% | 38.9% | 0.182 | 0.057 | 0.1 |
| 4 | pour, una, die, para, son | 264 | 4140 | 22 | 0.5% | 33.3% | — | 0.000 | 0.6 |
| 5 | una, para, sea, son, era | 245 | 3247 | 5 | 0.2% | 0.0% | 0.000 | 0.000 | 0.5 |
| 6 | case, sweet, diarrhea, sweet potato, china | 198 | 3667 | 8 | 0.2% | 13.3% | 0.000 | 0.000 | 0.4 |
| 7 | pregnancy, avoid, raw, baby, pregnant | 184 | 3318 | 15 | 0.5% | 5.9% | 0.875 | 0.280 | 0.7 |
| 8 | yeah yeah, yeah, fuck, wait wait, hell | 185 | 3025 | 1 | 0.0% | 0.0% | 0.000 | 0.000 | 0.7 |
| 9 | eat day, loves, stopped, does, mcdonald | 217 | 4331 | 13 | 0.3% | 36.8% | 0.667 | 0.500 | 0.2 |
| 10 | animals, meat, vegan, pig, pork | 210 | 5554 | 17 | 0.3% | 23.8% | 0.706 | 0.629 | 0.4 |
| 11 | skin, face, skincare, makeup, lips | 140 | 2227 | 7 | 0.3% | 11.1% | 0.000 | 0.000 | 0.5 |
| 12 | mmm, carrot, stop stop, stop, grass | 171 | 4197 | 30 | 0.7% | 25.0% | 0.400 | 0.167 | 0.4 |
| 13 | dance, rock, max, shake, beat | 137 | 1559 | 0 | 0.0% | — | — | — | — |
| 14 | teeth, gum, tooth, breath, mouth | 94 | 593 | 0 | 0.0% | — | — | — | — |
| 15 | good morning, good day, morning, wake, today | 121 | 1774 | 0 | 0.0% | — | — | — | — |
| 16 | wear, cute, outfit, fit, look | 124 | 2610 | 1 | 0.0% | 0.0% | 1.000 | 0.500 | 0.0 |
| 17 | eye, red, doctor, friend, ama | 132 | 4585 | 52 | 1.1% | 44.1% | 0.200 | 0.077 | 0.3 |
| 18 | www, department, management, nah, online | 114 | 2827 | 9 | 0.3% | 46.2% | 0.000 | 0.000 | 0.0 |
| 19 | plastic, board, cutting, microwave, glass | 88 | 1938 | 4 | 0.2% | 42.9% | 0.500 | 0.143 | 0.1 |
| 20 | dog, dogs, treats, pet, coat | 61 | 327 | 33 | 10.1% | 20.0% | 0.026 | 0.012 | 0.2 |
| 21 | eggs, egg, cholesterol, muscle, essential | 77 | 1803 | 9 | 0.5% | 0.0% | 0.667 | 0.250 | 0.2 |
| 22 | know got, information, source, don know, speech | 80 | 2415 | 0 | 0.0% | — | — | — | — |
| 23 | chicken, egg, eggs, breast, look | 86 | 2733 | 0 | 0.0% | — | — | — | — |
| 24 | www, guys, educate, okay, gonna tell | 83 | 2130 | 28 | 1.3% | 28.6% | 0.667 | 0.188 | 0.1 |
| 25 | thinking, girl, did, worth, gonna | 70 | 1172 | 0 | 0.0% | — | — | — | — |
| 26 | cat, dog, cats, dogs, tree | 77 | 1942 | 0 | 0.0% | — | — | — | — |
| 27 | bananas, banana, potassium, energy, digestion | 48 | 390 | 0 | 0.0% | — | — | — | — |
| 28 | hard, teeth, foods avoid, sticky, avoid | 58 | 603 | 2 | 0.3% | 0.0% | 0.000 | 0.000 | 0.2 |
| 29 | parasites, eggs, intestines, cleanse, inside | 59 | 1138 | 0 | 0.0% | — | — | — | — |
| 30 | don don, don, eyes, face, eye | 60 | 317 | 0 | 0.0% | — | — | — | — |
| 31 | testosterone, estrogen, soy, levels, men | 49 | 557 | 1 | 0.2% | 100.0% | — | 0.000 | 0.0 |
| 32 | eat eat, birthday, like eat, happy, eat like | 63 | 1205 | 1 | 0.1% | 0.0% | 0.000 | 0.000 | 0.0 |
| 33 | soap, just little, chemicals, ingredients, little bit | 36 | 514 | 0 | 0.0% | — | — | — | — |
| 34 | just got, brother, come, die, toe | 61 | 635 | 0 | 0.0% | — | — | — | — |
| 35 | sent, heard, great, save, school | 50 | 770 | 0 | 0.0% | — | — | — | — |
| 36 | said, town, girl, girlfriend, president | 48 | 863 | 0 | 0.0% | — | — | — | — |
| 37 | christmas, bell, hop, ring, rock | 53 | 956 | 1 | 0.1% | 0.0% | 1.000 | 0.500 | 0.0 |
| 38 | tiktok, shit, fucking, talking, fuck | 57 | 1062 | 1 | 0.1% | 0.0% | 0.000 | 1.000 | 0.5 |
| 39 | ginger, compounds, stomach, circulation, digestion | 40 | 318 | 1 | 0.3% | 0.0% | 0.000 | 0.000 | 1.0 |
| 40 | bread, wheat, flour, grain, yeast | 47 | 707 | 0 | 0.0% | — | — | — | — |
| 41 | filter, year, birthday, age, happy | 45 | 461 | 0 | 0.0% | — | — | — | — |
| 42 | gym, workout, fitness, chest, magnesium | 48 | 326 | 0 | 0.0% | — | — | — | — |
| 43 | pcos, avoid, insulin, foods, insulin resistance | 40 | 1010 | 6 | 0.6% | 66.7% | 0.909 | 0.417 | 0.2 |
| 44 | like like, bites, work, seven, push | 46 | 366 | 0 | 0.0% | — | — | — | — |
| 45 | want, got, box, yeah want, don need | 44 | 378 | 0 | 0.0% | — | — | — | — |
| 46 | sprouts, bacteria, scientist, ground, raw | 15 | 77 | 1 | 1.3% | 0.0% | 0.000 | 1.000 | 1.5 |
| 47 | honey, tree, natural, antioxidants, antibacterial | 32 | 653 | 4 | 0.6% | 0.0% | — | 0.000 | 0.0 |
| 48 | skin, avoid, reactions, trigger, inflammation | 33 | 1304 | 13 | 1.0% | 40.0% | 0.889 | 0.348 | 0.8 |
| 49 | cats, cat, onions, toxic, raisins | 29 | 544 | 0 | 0.0% | — | — | — | — |
| 50 | chips, taking, stop, okay, okay don | 46 | 1168 | 0 | 0.0% | — | — | — | — |
| 51 | zoom, lovers, baby baby, stop, huh | 46 | 1076 | 0 | 0.0% | — | — | — | — |
| 52 | milk, yogurt, lactose, dairy, greek | 45 | 1484 | 1 | 0.1% | 50.0% | 0.000 | 0.500 | 0.0 |
| 53 | game, flu, bro, win, split | 48 | 1100 | 0 | 0.0% | — | — | — | — |
| 54 | hair, growth, oil, dry, using | 30 | 132 | 0 | 0.0% | — | — | — | — |
| 55 | rolls, want, mcdonald, pizza, foods | 45 | 871 | 0 | 0.0% | — | — | — | — |
| 56 | children, school, government, south, hospital | 49 | 2452 | 23 | 0.9% | 50.0% | 0.143 | 0.650 | 1.3 |
| 57 | shift, fuck, like look, cover, likely | 39 | 182 | 0 | 0.0% | — | — | — | — |
| 58 | woo, bye bye, okay okay, bye, right right | 38 | 768 | 0 | 0.0% | — | — | — | — |
| 59 | poisons, shall, control, people, president | 36 | 534 | 0 | 0.0% | — | — | — | — |
| 60 | pineapple, enzyme, enzymes, vitamin, digestion | 23 | 133 | 0 | 0.0% | — | — | — | — |
| 61 | date, fine, mold, hair, dates | 39 | 938 | 0 | 0.0% | — | — | — | — |
| 62 | drinking, alcohol, energy, drink, kinds | 34 | 296 | 0 | 0.0% | — | — | — | — |
| 63 | ache, die, cold, mother, facebook | 42 | 2710 | 7 | 0.3% | 20.0% | — | — | 0.1 |
| 64 | simple, pop, love, desire, respect | 32 | 473 | 0 | 0.0% | — | — | — | — |
| 65 | pregnant, pregnancy, husband, didn, holiday | 40 | 1930 | 3 | 0.2% | 0.0% | — | 0.000 | 0.7 |
| 66 | liver, contaminated, acute, virus, food water | 23 | 247 | 2 | 0.8% | 25.0% | 0.000 | 0.000 | 0.0 |
| 67 | watermelon, hydration, water, refreshing, amino | 20 | 236 | 0 | 0.0% | — | — | — | — |
| 68 | money, star, broke, checking, invest | 31 | 441 | 0 | 0.0% | — | — | — | — |
| 69 | detox, toxins, body, detoxification, detoxing | 19 | 64 | 0 | 0.0% | — | — | — | — |
| 70 | garlic, benefits, health benefits, immune, week | 18 | 36 | 1 | 2.8% | 0.0% | — | 0.000 | 1.0 |
| 71 | garlic, compounds, powerful, blood, bloodstream | 25 | 320 | 1 | 0.3% | 0.0% | 0.000 | 0.000 | 1.0 |
| 72 | pesticides, strawberries, water, fruit, wash | 36 | 410 | 0 | 0.0% | — | — | — | — |
| 73 | shrimp, fish, protect, eat, farm | 38 | 1436 | 4 | 0.3% | 25.0% | 0.000 | 0.500 | 0.0 |
| 74 | toxic, person, walk, non toxic, way | 31 | 183 | 0 | 0.0% | — | — | — | — |
| 75 | burn, ready, calories, repeat, fast food | 36 | 232 | 8 | 3.4% | 22.2% | 0.095 | 0.031 | 0.9 |
| 76 | stopping, gotta, come, sign, love | 28 | 756 | 5 | 0.7% | 0.0% | 0.000 | 0.000 | 0.1 |
| 77 | symptoms, women, mood, swings, period | 26 | 386 | 0 | 0.0% | — | — | — | — |
| 78 | period, cramps, bloating, foods, worsen | 25 | 663 | 0 | 0.0% | — | — | — | — |
| 79 | ready, yeah, luck, let, going okay | 29 | 322 | 0 | 0.0% | — | — | — | — |
| 80 | para, air, loop, una, circle | 29 | 1115 | 3 | 0.3% | 0.0% | — | — | 0.0 |
| 81 | , , , ,  | 23 | 345 | 0 | 0.0% | — | — | — | — |
| 82 | freezer, fridge, degrees, cold, frozen | 32 | 424 | 0 | 0.0% | — | — | — | — |
| 83 | best friend, know love, alive, food food, stop eating | 37 | 506 | 1 | 0.2% | 0.0% | — | — | 0.0 |
| 84 | rain, thank, way, beautiful, joy | 23 | 104 | 0 | 0.0% | — | — | — | — |
| 85 | laughter, child, background, speaking, speech | 25 | 219 | 0 | 0.0% | — | — | — | — |
| 86 | ice, freeze, cold, temperature, dry | 29 | 559 | 0 | 0.0% | — | — | — | — |
| 87 | cake, cakes, chocolate, delicious, luck | 31 | 396 | 0 | 0.0% | — | — | — | — |
| 88 | blueberries, antioxidants, blood, heart, brain | 19 | 57 | 0 | 0.0% | — | — | — | — |
| 89 | virus, india, outbreak, cases, spread | 23 | 164 | 2 | 1.2% | 50.0% | 1.000 | 0.500 | 0.2 |
| 90 | chia, seeds, fiber, gel, digestion | 21 | 610 | 1 | 0.2% | 50.0% | 0.000 | 0.000 | 0.0 |
| 91 | sale, tap, cart, shipping, free shipping | 17 | 63 | 0 | 0.0% | — | — | — | — |
| 92 | air, know happens, mouth, swallow, happens eat | 16 | 297 | 0 | 0.0% | — | — | — | — |
| 93 | caption, read caption, read, understood, tips | 17 | 99 | 0 | 0.0% | — | — | — | — |
| 94 | yum, yummy, babe, yeah got, yeah | 18 | 80 | 0 | 0.0% | — | — | — | — |
| 95 | keto, diet, carb, carbs, potatoes | 17 | 126 | 1 | 0.8% | 0.0% | — | 0.000 | 0.5 |
| 96 | ketchup, corn syrup, syrup, tomato, corn | 24 | 807 | 0 | 0.0% | — | — | — | — |
| 97 | hype, ears, scared, pack, animals | 21 | 221 | 1 | 0.5% | 0.0% | — | — | 0.0 |
| 98 | baby, god don, baby baby, wife, poisoned | 18 | 82 | 0 | 0.0% | — | — | — | — |
| 99 | lies, lied, lie, truth, tell | 20 | 121 | 0 | 0.0% | — | — | — | — |
| 100 | legs, cracked, crab, somebody, open | 27 | 609 | 1 | 0.2% | 0.0% | — | — | 0.0 |
| 101 | acid, high, red meat, fructose, meat | 14 | 636 | 2 | 0.3% | 100.0% | 0.000 | 0.000 | 0.0 |
| 102 | gluten, gluten free, free, wheat, soy | 19 | 271 | 1 | 0.4% | 0.0% | 0.000 | 0.000 | 1.0 |
| 103 | rice, bacteria, syndrome, room temperature, pasta | 28 | 1090 | 3 | 0.3% | 66.7% | 0.000 | 1.000 | 1.2 |
| 104 | avocados, avocado, fiber, healthy fats, fats | 12 | 32 | 0 | 0.0% | — | — | — | — |
| 105 | salmonella, chicken, eggs, antibiotics, toxic | 23 | 440 | 1 | 0.2% | 0.0% | 1.000 | 0.500 | 1.0 |

## 3. Fear-Dominant EC Topics (Fear% > 22.5% overall)

| Topic | Keywords | EC Users | Fear%% | H | Neg Rate |
|------:|----------|--------:|------:|--:|---------:|
| 31 | testosterone, estrogen, soy, levels, men | 1 | 100.0% | — | 0.000 |
| 101 | acid, high, red meat, fructose, meat | 2 | 100.0% | 0.000 | 0.000 |
| 43 | pcos, avoid, insulin, foods, insulin resistance | 6 | 66.7% | 0.909 | 0.417 |
| 103 | rice, bacteria, syndrome, room temperature, pasta | 3 | 66.7% | 0.000 | 1.000 |
| 89 | virus, india, outbreak, cases, spread | 2 | 50.0% | 1.000 | 0.500 |
| 90 | chia, seeds, fiber, gel, digestion | 1 | 50.0% | 0.000 | 0.000 |
| 52 | milk, yogurt, lactose, dairy, greek | 1 | 50.0% | 0.000 | 0.500 |
| 56 | children, school, government, south, hospital | 23 | 50.0% | 0.143 | 0.650 |
| 18 | www, department, management, nah, online | 9 | 46.2% | 0.000 | 0.000 |
| 17 | eye, red, doctor, friend, ama | 52 | 44.1% | 0.200 | 0.077 |
| 19 | plastic, board, cutting, microwave, glass | 4 | 42.9% | 0.500 | 0.143 |
| 48 | skin, avoid, reactions, trigger, inflammation | 13 | 40.0% | 0.889 | 0.348 |
| 3 | youtube, amazon, mcdonald, facebook, veg | 74 | 38.9% | 0.182 | 0.057 |
| 9 | eat day, loves, stopped, does, mcdonald | 13 | 36.8% | 0.667 | 0.500 |
| 4 | pour, una, die, para, son | 22 | 33.3% | — | 0.000 |
| 0 | foods, food, safe, sugar, like | 1650 | 29.9% | 0.835 | 0.287 |
| 24 | www, guys, educate, okay, gonna tell | 28 | 28.6% | 0.667 | 0.188 |
| 73 | shrimp, fish, protect, eat, farm | 4 | 25.0% | 0.000 | 0.500 |
| 66 | liver, contaminated, acute, virus, food water | 2 | 25.0% | 0.000 | 0.000 |
| 12 | mmm, carrot, stop stop, stop, grass | 30 | 25.0% | 0.400 | 0.167 |
| 10 | animals, meat, vegan, pig, pork | 17 | 23.8% | 0.706 | 0.629 |

## 4. Most Homogeneous EC Topics (Low H — One-Sided Sentiment)

| Topic | Keywords | H | Fear%% | Neg Rate | EC Users |
|------:|----------|--:|------:|---------:|--------:|
| 28 | hard, teeth, foods avoid, sticky, avoid | 0.000 | 0.0% | 0.000 | 2 |
| 66 | liver, contaminated, acute, virus, food water | 0.000 | 25.0% | 0.000 | 2 |
| 52 | milk, yogurt, lactose, dairy, greek | 0.000 | 50.0% | 0.500 | 1 |
| 46 | sprouts, bacteria, scientist, ground, raw | 0.000 | 0.0% | 1.000 | 1 |
| 76 | stopping, gotta, come, sign, love | 0.000 | 0.0% | 0.000 | 5 |
| 39 | ginger, compounds, stomach, circulation, digestion | 0.000 | 0.0% | 0.000 | 1 |
| 38 | tiktok, shit, fucking, talking, fuck | 0.000 | 0.0% | 1.000 | 1 |
| 90 | chia, seeds, fiber, gel, digestion | 0.000 | 50.0% | 0.000 | 1 |
| 32 | eat eat, birthday, like eat, happy, eat like | 0.000 | 0.0% | 0.000 | 1 |
| 103 | rice, bacteria, syndrome, room temperature, pasta | 0.000 | 66.7% | 1.000 | 3 |

---
*Generated 2026-04-13*