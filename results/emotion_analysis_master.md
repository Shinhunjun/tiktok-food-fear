# N1: Comment Emotions on Fear vs. Non-Fear Videos

Model: `cardiffnlp/twitter-roberta-base-emotion-multilabel-latest` (multi-label, sigmoid >= 0.5). Stratified random sample of English comments: Fear n=75,000, Non-Fear n=75,000 (seed 0). Comments with no label above threshold: Fear 23.5%, Non-Fear 18.8%.

## 1. Comment-level prevalence

Two-proportion z-test; Cohen's h (|h| 0.2 small, 0.5 medium); p Holm-corrected over 11 labels.

| Emotion | Fear % | Non-Fear % | Diff (pp) | Ratio | Cohen's h | p (Holm) |
|---|---:|---:|---:|---:|---:|---:|
| disgust | 26.0 | 16.9 | +9.1 | 1.54 | +0.223 | 0.0e+00 |
| anger | 21.9 | 14.0 | +8.0 | 1.57 | +0.210 | 0.0e+00 |
| sadness | 23.2 | 17.5 | +5.7 | 1.33 | +0.142 | 1.2e-164 |
| fear | 4.6 | 3.4 | +1.3 | 1.37 | +0.064 | 1.2e-34 |
| pessimism | 3.4 | 2.4 | +1.0 | 1.43 | +0.061 | 1.9e-31 |
| trust | 0.1 | 0.0 | +0.0 | 1.97 | +0.017 | 2.0e-03 |
| surprise | 1.1 | 1.3 | -0.2 | 0.86 | -0.016 | 2.0e-03 |
| anticipation | 8.2 | 10.4 | -2.3 | 0.78 | -0.078 | 2.4e-50 |
| optimism | 25.3 | 35.2 | -9.9 | 0.72 | -0.217 | 0.0e+00 |
| love | 6.5 | 17.1 | -10.6 | 0.38 | -0.335 | 0.0e+00 |
| joy | 31.7 | 49.6 | -17.9 | 0.64 | -0.367 | 0.0e+00 |

## 2. Per-video prevalence (videos with >= 5 sampled comments)

Mann-Whitney U; Cliff's delta (|d| 0.147 small, 0.33 medium); p Holm-corrected over 7 labels.

| Emotion | Fear mean | Non-Fear mean | Cliff's delta | p (Holm) | n videos (F / NF) |
|---|---:|---:|---:|---:|---|
| fear | 0.045 | 0.036 | +0.161 | 1.9e-30 | 1,918 / 3,700 |
| anger | 0.212 | 0.147 | +0.240 | 3.5e-50 | 1,918 / 3,700 |
| disgust | 0.249 | 0.178 | +0.240 | 1.8e-49 | 1,918 / 3,700 |
| trust | 0.001 | 0.000 | +0.020 | 2.1e-10 | 1,918 / 3,700 |
| joy | 0.335 | 0.486 | -0.350 | 3.1e-102 | 1,918 / 3,700 |
| optimism | 0.270 | 0.342 | -0.166 | 3.2e-24 | 1,918 / 3,700 |
| pessimism | 0.032 | 0.026 | +0.142 | 2.6e-28 | 1,918 / 3,700 |

## 3. Controlled logistic regression

Comment-level Binomial GLM; controls: log views, upload-year FE, keyword-group FE; SEs clustered by creator. Odds ratio for Fear vs. Non-Fear video.

| Emotion | Spec | OR | 95% CI | p | n |
|---|---|---:|---|---:|---:|
| fear | unadjusted | 1.39 | [1.27, 1.52] | 2.3e-12 | 149,909 |
| fear | controls | 1.21 | [1.09, 1.34] | 2.5e-04 | 149,909 |
| anger | unadjusted | 1.73 | [1.60, 1.88] | 4.2e-42 | 149,909 |
| anger | controls | 1.49 | [1.37, 1.61] | 1.2e-22 | 149,909 |
| disgust | unadjusted | 1.73 | [1.61, 1.86] | 1.8e-47 | 149,909 |
| disgust | controls | 1.49 | [1.38, 1.60] | 4.4e-25 | 149,909 |
| trust | unadjusted | 1.97 | [1.27, 3.05] | 2.3e-03 | 149,909 |
| trust | controls | 2.24 | [1.45, 3.45] | 2.7e-04 | 149,909 |

## 4. Interpretation

Comments on fear videos carry more fear (4.6% vs 3.4%), anger (21.9% vs 14.0%) and disgust (26.0% vs 16.9%), and less joy, love, and optimism; see the tables for effect sizes. The largest shifts are not in fear itself (small effect) but in disgust and anger (up) and joy, love, and optimism (down). Read through the Extended Parallel Process Model, a large anger/disgust share alongside reduced optimism, with little added fear, is consistent with a fear-control (reactance, rejection) response rather than danger control. Trust is near zero in both groups (the classifier almost never assigns it) and is not interpretable. These are descriptive associations from an automatic classifier and do not identify individual-level psychological processes.

**Caveats.** The model is trained on tweets (SemEval-2018 E-c), not TikTok comments; labels are thresholded at 0.5 without TikTok-specific calibration; `trust` and `anticipation` are known to be the weakest classes for this model family. Sarcasm and emoji-only comments are a likely error source. No human validation of emotion labels yet.

## 5. Examples for eyeballing (5 random per key label x group)

### fear
- **Fear**
  - (0.87) I been eating dangerous foods since I was young and still here!😂
  - (0.87) thank god they were criticizing ai ads i was worried for a sec.
  - (0.89) Okay but fasting makes me feel like I’m going crazy
  - (0.55) Got food poisoning once at 8 months pregnant. Literally thought I was going to die. Couldn’t eat for 3 days 😅
  - (0.60) I would not even.
- **Non-Fear**
  - (0.96) I love shrimp and sushi, but anything else makes me paranoid. I have no safe foods rn.. I am in hell!!!
  - (0.52) Ooo how can I do this?
  - (0.65) Try having Crohn's Disease!! It's like having food poisoning and/or the stomach flu EVERY DAY!!
  - (0.50) Aww I love raw oysters. Now you got me scared to eat them. Glad you feel better
  - (0.53) I woke up with the flu on Christmas 😥

### anger
- **Fear**
  - (0.92) So. Meaning south Africa killing people there????
  - (0.85) That stuff oook bussin🤤
  - (0.53) Unfortunately a lot of western countries dump public waste in third world countries because they don’t have laws and regulations that protect them and the envir
  - (0.97) Periodt- so hypocratic to go insane about one part of a body being in a sandwich that“ doesn‘t belong there“ while eating other parts that „should“
  - (0.91) They have turn TikTok to something else making everything scary for people ….wetin happen self 😡even people that they can not think for themselves will come her
- **Non-Fear**
  - (0.81) legit poison after 6 bites 💔
  - (0.93) someone the wrong way
  - (0.97) Y r u in Columbia 😳😳😳😡
  - (0.98) me wondering why discord support won't reply to me refund offer meanwhile them:
  - (0.79) Who hurt you

### disgust
- **Fear**
  - (0.55) I haven’t had Cheesecake Factory in years because I also got food poisoning… stay away from chopped salads😂
  - (0.71) why you no throw away
  - (0.94) u got it wrong bigtime hear eggs are not going to do anything to you u have so much nutrition in eggs dear u should not say this
  - (0.78) These foods are definitely not suitable for 19 months old child. What’s the parent thinking??
  - (0.83) Well that’s why I stopped buying Krafts Mac & cheese I noticed years ago all the boxes had little ALIVE ants/bugs in the bottom of the box
- **Non-Fear**
  - (0.88) now see I'm a petty bitch what I would have done anything I finished eating would have gotten the Carolina reaper sauce board into, #assburner
  - (0.76) shred 🔥
  - (0.91) WALLAH i get food poisoned every. single. time. i boycotted men zamen
  - (0.97) If the Mexican restaurants adobada is least ordered…. They lying or they just bad.
  - (0.61) never usually a fan of those bol cups they just taste quite bland xx

### trust
- **Fear**
  - (0.54) I believe you, no matter what you say. You are the best doctor on the Internet. 😁
  - (0.51) Look it’s everything there no escaping just put your trust in GOD and live life to your fullest
  - (0.52) i connect my wife in Jesus name
  - (0.51) Guys we need God! Please seek God & develop a relationship with God!God will never do you wrong 💖!
  - (0.51) God is bigger
- **Non-Fear**
  - (0.56) I believe you.
  - (0.50) just trust me
  - (0.52) Your hard work and dedication are paying off - keep pushing yourself
  - (0.51) Hello!✨ I'm from VIONSUN, we are searching for new Ambassadors to join our team! I think you are perfect for our brand! DM us to learn more 📩
  - (0.58) stand up for yourself ❤❤

### joy
- **Fear**
  - (0.99) yes! amen sis! your bread made me 🤤😁
  - (0.78) That’s why it’s called pray for your food the Bible says it for a reason
  - (0.78) lies we want to see that in the news not social media. lies spread like wild fire😂😂😂😂
  - (0.92) thanks
  - (0.60) Guys real talk, hit back in the gym and use rhat as a cutting board, itll be big enough for the juiciest stakes, and strong r
- **Non-Fear**
  - (0.98) My women will love these fries
  - (0.84) The drink is honey lemon!! All foodcourt have it
  - (0.99) These are so good
  - (0.98) those glasses 😍
  - (0.51) Was craving soup dumplings like I was obsessed with them. Never had them before

### optimism
- **Fear**
  - (0.55) omg makes since my husband loves chicken wings & I tell him all the time he acts like his mother
  - (0.55) Beef messed me up so bad I’ve since stopped all red meat and have way less side effects
  - (0.60) My dog ate my chocolate cake and was fine
  - (0.65) I have water fountains and my cats drink a lot of water from them.
  - (0.91) I could find the guide to a sugar free diet
- **Non-Fear**
  - (0.85) Looks divine x
  - (0.57) I adore these
  - (0.97) Hope you get better soon, you are doing a fantastic job on your page.
  - (0.72) Tell me your favorite Jamaican food!! I wanna try Jamaican food as much as I can! So far every single food is soooo good!😁
  - (0.97) 🙏🏼. God bless.

### pessimism
- **Fear**
  - (0.53) i have eczema on my back. i dont know whst causes it.i dont use alcohol and sugar.
  - (0.50) i don't eat with friends
  - (0.53) myself n my driver suffered food poisoning after eating waakye from the roadside. it took the grace of God to save us. till date I keep experiencing stomach dis
  - (0.59) very sad
  - (0.51) I’m currently having food poisoning since Sunday, I have fever, stomach cramps and diarrhoea. I went to a restaurant on Saturday and asked for a +
- **Non-Fear**
  - (0.62) My Son is 12 and early greying we have been to the doctors tested all vitamine minerale couldnt find anything we dont smoke either 😔 I feel helpless
  - (0.50) i think tate would be disappointed in me
  - (0.61) i cant keep doing this everyday it gets harder to get out of bed
  - (0.64) am realy suffering i need adviced
  - (0.50) 2 and half years post op and still can’t tolerate steak 😩

