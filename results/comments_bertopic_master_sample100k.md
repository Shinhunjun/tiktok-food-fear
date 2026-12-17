# BERTopic Analysis: Master Comment Topics
**Date**: 2026-05-28
**Input**: `data/master/comments_master.csv`
**Documents analyzed**: 100,000
**Max docs cap**: 100,000 (stratified by `llm_label`)
**Fear documents**: 18,305
**Non-Fear documents**: 81,695
**Overall Fear %**: 18.3%
**Topics found**: 125

## Top Topics

| Topic | Count | Representation |
|---:|---:|---|
| 0 | 42,447 | eat, chicken, love, eating, good, looks |
| 1 | 1,638 | order, buy, money, store, sell, ordered |
| 2 | 1,344 | sign, look, omg, bro, version, reminds |
| 3 | 944 | color, black, blue, red, pink, brown |
| 4 | 655 | try, need try, tried, trying, definitely, want try |
| 5 | 531 | fish, raw, cooked, eat, hate, skin |
| 6 | 486 | skin, cream, face, use, clear, light |
| 7 | 476 | trump, safe, dangerous, killing, law, kill |
| 8 | 373 | working, work, home, need, day, body |
| 9 | 371 | water, drink, drinking, cold, bottle, glass |
| 10 | 336 | hair, natural, beautiful, grow, use, cut |
| 11 | 292 | hours, days, long, minutes, weeks, months |
| 12 | 278 | cat, plastic, eats, food, dry, years |
| 13 | 253 | background, choice, playing, sound, drop, favorite |
| 14 | 252 | saw, guide, love, sister, nice, help |
| 15 | 247 | information, info, thanks, thank, knowledge, sharing |
| 16 | 246 | fridge, long, store, does, room, kept |
| 17 | 239 | tiktok, commenting, seen, shop, video, stay |
| 18 | 236 | cut, cutting, plastic, use, properly, using |
| 19 | 190 | fast, hours, respect, holy, days, right |
| 20 | 189 | salt, table, high, anti, pressure, blood |
| 21 | 185 | old, age, grade, look, years, late |
| 22 | 161 | does work, adult, eggs, works, salt, work |
| 23 | 149 | cancer, risk, cause, causes, foods, died |
| 24 | 148 | air, basically, just eat, supposed, eat, point |

## Fear-Dominant Topics

| Topic | Representation | Fear/Total | Fear % | Lift vs Overall |
|---:|---|---:|---:|---:|
| 77 | approved, poison, money, allow, chemicals, needs | 53/71 | **74.6%** | +56.3pp |
| 81 | lucky, evil, luck, boy, ass, super | 44/68 | **64.7%** | +46.4pp |
| 23 | cancer, risk, cause, causes, foods, died | 82/149 | **55.0%** | +36.7pp |
| 68 | red, banned, color, rid, simply, children | 45/82 | **54.9%** | +36.6pp |
| 69 | blue, eating, bag, ate, ima, nope | 41/80 | **51.2%** | +32.9pp |
| 107 | basically, pretty, shit, yup, everybody, stuff | 27/55 | **49.1%** | +30.8pp |
| 117 | death, supposed, point, basically, telling, wants | 23/52 | **44.2%** | +25.9pp |
| 7 | trump, safe, dangerous, killing, law, kill | 190/476 | **39.9%** | +21.6pp |
| 37 | child, hours, takes, hour, air, job | 50/126 | **39.7%** | +21.4pp |
| 50 | true, point, absolutely, yes, heard, sir | 40/101 | **39.6%** | +21.3pp |
| 26 | plastic, use, waste, buying, yeah, flavor | 55/145 | **37.9%** | +19.6pp |
| 27 | free, bread, disease, issues, reaction, helps | 54/144 | **37.5%** | +19.2pp |
| 83 | using, social, media, google, half, fake | 25/68 | **36.8%** | +18.5pp |
| 9 | water, drink, drinking, cold, bottle, glass | 135/371 | **36.4%** | +18.1pp |
| 39 | diabetes, type, blood, sugar, friendly, children | 45/124 | **36.3%** | +18.0pp |
| 15 | information, info, thanks, thank, knowledge, sharing | 89/247 | **36.0%** | +17.7pp |
| 123 | water, drink, tree, leave, milk, room | 18/50 | **36.0%** | +17.7pp |
| 14 | saw, guide, love, sister, nice, help | 89/252 | **35.3%** | +17.0pp |
| 111 | high, eggs, lower, disease, diet, levels | 18/54 | **33.3%** | +15.0pp |
| 38 | dream, body, bodies, told, night, guy | 40/125 | **32.0%** | +13.7pp |

## Non-Fear-Dominant Topics

| Topic | Representation | Fear/Total | Fear % | Lift vs Overall |
|---:|---|---:|---:|---:|
| 29 | idea, great, thank, thank great, love, brilliant | 2/140 | 1.4% | -16.9pp |
| 97 | cancer, house, woman, makes, gang, having | 1/58 | 1.7% | -16.6pp |
| 120 | recipe, pretty, , , ,  | 1/51 | 2.0% | -16.3pp |
| 60 | glass, did, plastic, buy, small, clear | 2/90 | 2.2% | -16.1pp |
| 44 | wife, husband, woman, love, sorry, guys | 3/112 | 2.7% | -15.6pp |
| 75 | plate, club, plz, bring, clean, broke | 2/72 | 2.8% | -15.5pp |
| 89 | art, eats, style, bite, head, standing | 2/62 | 3.2% | -15.1pp |
| 42 | christmas, happy, new, year, tree, hope | 4/117 | 3.4% | -14.9pp |
| 30 | hands, rice, time, outside, kids, hit | 5/140 | 3.6% | -14.7pp |
| 104 | room, wife, ruined, did just, easily, personal | 2/56 | 3.6% | -14.7pp |
| 121 | congrats, love love, seriously, omg, happens, talk | 2/51 | 3.9% | -14.4pp |
| 78 | date, butter, update, apple, type, struggle | 3/71 | 4.2% | -14.1pp |
| 56 | sir, shut, ahh, gotta, laugh, yeah | 4/92 | 4.3% | -14.0pp |
| 45 | fyp, local, bestie, seen, seeing, showed | 5/106 | 4.7% | -13.6pp |
| 67 | grandma, passed, born, gone, said, lived | 4/84 | 4.8% | -13.5pp |
| 28 | tips, tip, great, thanks, thank, helpful | 7/144 | 4.9% | -13.4pp |
| 100 | looks, room, sounds, consuming, yellow, meant | 3/58 | 5.2% | -13.1pp |
| 106 | smart, kid, need start, good job, brilliant, absolute | 3/55 | 5.5% | -12.9pp |
| 109 | watched, interesting, approved, girly, notice, say | 3/55 | 5.5% | -12.9pp |
| 79 | color, grow, doing, love love, love, hands | 4/69 | 5.8% | -12.5pp |

## Notes

Comment BERTopic is run on English comments only and capped by `--max-docs` when specified.
Use these topics as discourse-mechanism support, not as the primary causal evidence.

---
*Generated 2026-05-28 09:31*