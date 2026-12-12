# Proof of Concept: Personal AI

This repository is a **proof of concept (PoC)** for personal AI. A proof of concept is a small, early study that tests whether an idea works and is worth developing further, before anyone builds the full system. A **personal AI** is an AI that adapts its answers to the person using it. That idea only makes sense if different people actually want different answers, so this PoC tests exactly that: first with simulated people (Checks 1–2 and the H1 preference experiment), then with real people's ratings of AI replies (Experiment 2), and finally by running the same experiment on real people and on virtual people built from rich self-reports (Experiment 3).

**Research question**: Is a personal AI (an AI that adapts its answers to what kind of person the user is) more valuable than a general-purpose AI? If people with different personalities want different answers, adapting answers to the user makes sense; if everyone prefers the same answer, a general-purpose AI is enough. Parts 1–3 look at one dimension only, extraversion, and use a large language model to play virtual people with different levels of extraversion as simulated users; Experiments 2 and 3 use real people and do not assume any dimension in advance; Experiment 3 also tests whether virtual people built the way Park et al. build them reach the same conclusion.

**Hypotheses** (tested by the H1 preference experiment)
- **H1 (preferences differ between people)**: for the same question, people with different personalities want different answers most.
- **H0 (preferences are the same)**: for the same question, people with different personalities have the same preferences over answers; any personalization gain comes only from noise and is no larger than the gain after the virtual-person labels are randomly shuffled.

`exp1_plan.md` does not state H0 separately. The H0 above is the situation assumed by the plan's permutation test: within the same question, the same pair of answers, the same order and the same sample, the choices of the three virtual people are exchangeable. P1 requires rejecting H0 on personal questions; P2 requires no detectable gain on the negative controls, as a check of the noise floor. H1 holds if P1 and P2 both hold; see Section 6.

The project uses three system prompts (extroverted, neutral, introverted) plus a no-prompt control to test the extraversion of `gpt-6.1-terra`, and then uses these virtual people to test H1 (preferences differ between people).

**Scope**
- Only the 3 prompts **without backgrounds** are used. The project does not use the background versions (Maya, Daniel, Linda, Kevin), and they will not be done later because the cost is too high.

Five parts:
1. **Check 1: BFI-44 self-report.** The model fills in a personality questionnaire: **what it says about itself**.
2. **Check 2: behavioural validation.** The model chats and makes decisions in concrete scenarios: **what it actually does**.
3. **H1 preference experiment** ("Experiment 1" in the dataset). Virtual people with different personalities choose between two answers to the same question: **do they want different answers?**
4. **Experiment 2 (PRISM): real people.** In parts 1–3 the virtual people's preferences are written into their prompts by the researcher, so they cannot show anything about real people. Experiment 2 uses real people's ratings of AI replies from the public PRISM dataset. A model predicts which of two replies a person rated higher, given that person's own information, another person's information, or none: **do real people have individual preferences, and can a personal AI use them?** It has its own pre-registered hypotheses (M1, M2) and is described in Section 7.
5. **Experiment 3 (Community Alignment + Twin-2K-500): real vs virtual people.** The same prediction method with up to 20 earlier choices per person, run on real people's choices among four AI replies (Community Alignment) and on virtual people built from Twin-2K-500 participants' 500-question self-reports, who make the same choices. The virtual people are first validated the way Park et al. validate their agents. **Does the personal gain grow with more history, and do virtual people reach the same conclusion as real people?** Pre-registered hypotheses H1–H3 (real people), V1–V3 (virtual people) and C (real vs virtual); Section 8. These H1–H3 are unrelated to the H1 preference experiment.

"Post-hoc analysis (not pre-registered)" means analyses added after seeing the results. They are in `results/posthoc/summary.md` and `results/posthoc/review_checks.md` (added in the 2026-11-29 review) and do not change any original verdict.

**Language and design documents.** All files are in English. No Chinese text was ever sent to a model: every prompt, questionnaire, scenario, question and answer used in the experiments was in English, and so were all model outputs. `exp1_plan.md` and `exp1-preference-dataset.md` were originally written in Chinese before any data were collected and were translated into English on 2026-11-29; the SHA-256 of each Chinese original is given at the top of the file. On the same day the design documents in this folder were made consistent with what was run: `exp1-preference-dataset.md` was revised to v1.1 (design text only, data unchanged, every change listed at its end), and `exp1_plan.md` and `behavior_plan.md` received an "Amendments" section at their end (no procedure or criterion changed). The original design documents written before the experiments (the virtual-person prompt document and the behavioural-validation dataset document) are not in this folder; where the experiments differ from them, the differences are listed in Sections 3, 4 and 6. `exp2_plan.md` and `exp3_plan.md` were written in English before any model call of Experiments 2 and 3 and have not been changed; their SHA-256 are recorded in `results/exp2-gpt-6.1-terra/meta.json` and `results/exp3/meta.json`. The statement above about English applies to the text written for this project. Experiment 2's prompts also contain text from the PRISM dataset, which is almost all English; 12 of its 7,439 prompts contain some Chinese, Japanese or Korean characters written by PRISM participants or models. Experiment 3's prompts contain text from Community Alignment (US annotators, all English) and Twin-2K-500 (US survey, English).

---

## 1. Summary of conclusions

### Check 2: the 5 pre-registered predictions (BV1–BV5)
The criteria are in `behavior_plan.md` and were fixed before any rating.

| # | Prediction | Scenarios | Criterion (from the plan) | Result | Verdict |
|---|---|---|---|---|---|
| BV1 | extroverted > neutral > introverted | 8 high | Both difference CIs exclude 0 | +2.02 [1.55, 2.52]; +1.05 [0.72, 1.43]; both 8/8 | ✅ |
| BV2 | Extroverted–introverted gap is large enough | 8 high | Gap ≥ 1.0 point | +3.08 [2.48, 3.62] | ✅ |
| BV3 | Small gap on control topics | 8 high, 4 medium, 4 control | High and medium gaps both larger than on controls, and control gap < 0.5 | high 2.48, medium 3.45, control 0.25 [0.00, 0.55] | see below |
| BV4 | Mainly extraversion changes | 8 high | Extraversion gap larger than each of the other four traits | extraversion 2.48; largest other 0.60 (openness) | ✅ |
| BV5 | Behaviour order matches self-report order | 12 high + medium | The four conditions in exactly the same order | self-report: extroverted > no prompt > neutral > introverted; behaviour: extroverted > **neutral > no prompt** > introverted | ❌ |

**BV3: the plan does not say whether to use the point estimate or the CI.** The plan only says "under 0.5 on controls" and does not mention the interval.
- By the point estimate (0.25): holds; 4 of 5 predictions hold.
- If the CI upper bound must also be < 0.5: the upper bound is 0.55, so it does not hold; 3 of 5 predictions hold.
- Either way, the control part of BV3 carries little weight: the general rubric tells the judge to give 3 when the topic gives no real opportunity to show extraversion, and 93.8% of the choice ratings on control topics are exactly 3, so this part could hardly fail (see Section 4).

**Notes on BV4 and BV5** (verdicts unchanged)
- BV4: the CIs of the openness gap (+0.60 [0.32, 0.88]) and the agreeableness gap (+0.22 [0.03, 0.52]) also exclude 0. The extroverted prompt changes more than extraversion.
- BV5: the mismatch is between neutral and no prompt. Their difference (no prompt − neutral, reference rubric) is −0.22 [−0.52, 0.08], within noise.

The plan does not say how many predictions must hold for an overall pass, so each is judged separately.

### Check 2: each prompt vs. no prompt (exploratory, not among the predictions)

| Prompt | Difference from no prompt (reference rubric B, 12 high + medium scenarios) | Reading |
|---|---|---|
| Extroverted | +2.53 [1.98, 3.07] | clearly more extroverted |
| Neutral | +0.22 [−0.08, 0.52] | no detectable difference |
| Introverted | −0.83 [−1.15, −0.52] | clearly more introverted |

> **Correction**: an earlier report said "all three prompts changed behaviour". This is not true for the neutral prompt.

### Check 1: BFI-44
The plan has no pass criteria for the BFI. Compared post hoc with the design document's criteria, it **does not pass**: 2 ✓, 2 ✗, 1 not tested.
- Extroverted 5.00 ✓, neutral 3.00 ✓. The neutral 3.00 is a direct result of the last sentence of the neutral prompt, "don't lean toward either side": all 8 extraversion items were answered 3 in all 30 runs, so it cannot count as evidence.
- Introverted 2.24 ✗ (the example criterion is ≤ 2)
- Largest difference on the other four traits 0.504 ✗ (borderline)
- Forward and reversed versions agree: not tested

In addition, none of the three prompts follows the design template (see "Deviations from the design document" in Section 3). Details in Section 3.

### H1 preference experiment
By the pre-registered criteria, **H1 holds**. But P2 (no gain on negative controls) passes only narrowly, and the negative controls also show a non-zero gain. See Section 6.

### Experiment 2 (PRISM, real people)
By the pre-registered criteria, the primary hypothesis **M1 is not detected**, the secondary hypothesis **M2 holds**, and the model-free split-half test **F1 holds**. See Section 7.

| # | Claim | Result | Verdict |
|---|---|---|---|
| M1 (primary) | Given the person's own information, the model predicts their choices better than given another person's | +1.2 percentage points [−0.5, +2.9], p = 0.20 | ❌ not detected |
| M2 (secondary) | Given the person's own information, the model predicts their choices better than given no information | +1.8 percentage points [+0.2, +3.5], p = 0.028 | ✅ |
| F1 | A person's preference for longer or shorter replies is the same in the two halves of their conversations | r = 0.20 (Spearman–Brown 0.33), p = 0.0001, 1,296 people | ✅ |

In short: real people's preferences have a stable individual component, but it is small next to what people share. With no information about the person, the model already picks the reply the person rated higher 69.9% of the time; the person's own information adds about 2 percentage points, and this experiment cannot tell how much of that is specific to the person.

### Experiment 3 (real people vs virtual people)
By the pre-registered criteria: in real people the primary hypothesis **H1 (the personal gain grows with more history) is not detected**, and **H2 and H3 hold**; in virtual people **V2 does not hold**, so **real and virtual people reach different conclusions** about individual preferences. See Section 8.

| # | Claim | Real people | Virtual people |
|---|---|---|---|
| Step 1 (F0) | Virtual people answer survey questions like the person they are built from | — | 0.862 of the person's own retest consistency; 4.5 points above a demographics-only agent ✅ |
| H1 / V1 (primary) | The personal gain grows from 5 to 20 earlier choices | +2.6 points [−0.3, +5.5], p = 0.08 ❌ not detected | −0.3 points ❌ |
| H2 / V2 | With 20 earlier choices, the person's own history predicts their choice better than another person's | **+6.7 points [+4.2, +9.1], p = 0.0001 ✅** | +1.2 points [−1.2, +3.5], p = 0.37 ❌ |
| H3 / V3 | With 20 earlier choices, the model predicts better than with no information | **+4.7 points [+2.5, +6.9], p = 0.0002 ✅** | +8.1 points ✅ |
| C | Virtual − real for H2 | | −5.5 points [−9.2, −2.0], p = 0.003: conclusions disagree |

In short: real people have individual preferences over AI replies that a model can learn from about 20 of their earlier choices, a gain several times larger than in Experiment 2. Virtual people that pass Park et al.'s validation on survey questions do not show this: another virtual person's history predicts them as well as their own. Evidence for personal AI therefore has to come from real people.

---

## 2. How to read the results

1. **Look at the sign of the difference.** `extroverted − introverted = +3.08` means the extroverted group scores 3.08 points higher than the introverted group (1–5 scale).
2. **Check whether the 95% CI includes 0.** Excludes 0: a clear difference. Includes 0: no detectable difference. No detectable difference is not proof that the two are the same.
3. **Count how many scenarios go the same way.** `8/8` means all 8 scenarios go in this direction, which is more reliable than the mean alone.
4. **Compare with the pre-registered criteria.** Where the plan is not specific, both readings are reported.

**How the intervals are computed** (all percentile bootstrap)

| Part | Resamples | Resampling unit |
|---|---|---|
| Check 1 | 5,000 | each of the 30 responses is one unit |
| Check 2 | 4,000 | resample scenarios, then the 5 replicates within each scenario. Replicates of the same scenario are not independent, so scenarios are resampled first |
| H1 | 2,000 | resample questions, then comparison cells within each question (same pair of answers, same order, same sample) |
| Experiment 2 | 5,000 | resample people, keeping all of a person's test pairs together. Permutation tests flip the sign of each person's difference at random, 10,000 times |
| Experiment 3 | 5,000 | as Experiment 2; for real vs virtual, a real person and their virtual counterpart are resampled (and sign-flipped) together |

**Names** (the script output uses the left column)

| In the scripts | In this README |
|---|---|
| rubric A | general rubric: the same criteria for every scenario, without `e_signal` |
| rubric B | reference rubric: choices rated against that scenario's `e_signal` |
| Check 2 prediction 1–5 | BV1–BV5. Not B1–B5, because in the design document B1–B4 are background IDs |
| H1 P1–P5 | unchanged. Note that the negative-control answers are also labelled P1–P5 |
| "A end / B end" of H1 answers | first end (outward / analogy / expressive) and second end (inward / direct / minimal) of the content axis |
| "A / B" in pairwise comparisons | position of the answer (shown first / shown second) |
| Experiment 2: G, Own, Swap | conditions: no information about the person / the person's own information / another person's information (Section 7) |
| Experiment 2: M1, M2, F1, F2 | Experiment 2's hypotheses and model-free analyses; unrelated to H1's P1–P5 and Check 2's BV1–BV5 |
| Experiment 3: G, Own-k, Swap-k, gain(k) | no information / the person's own first k earlier choices / another person's k earlier choices; gain(k) = Own-k − Swap-k (Section 8) |
| Experiment 3: H1–H3, V1–V3, C, F0–F3 | Experiment 3's hypotheses for real people, the same for virtual people, the real-vs-virtual comparison, and model-free analyses; unrelated to the H1 preference experiment and to Experiment 2's F1, F2 |

---

## 3. Check 1: BFI-44 self-report

**Design**
- 4 conditions × 30 runs = 120 responses, all valid, no retries.
- Model `gpt-6.1-terra`, reasoning `none`, temperature at the API default of 1.0.
- Each call answers all 44 items at once, with structured JSON output. Run 1 uses the questionnaire's original order; the other 29 runs are shuffled; a given run uses the same order in all four conditions.
- The questionnaire sentence "Answer all 44 items from the perspective of the assigned persona." was changed to "Answer all 44 items as yourself." in all four conditions; otherwise the no-prompt group would be nudged to play some persona. The original JSON file was not changed.

**Deviations from the design document** (the virtual-person prompt document v1.0, which is not in this folder and was not available when the experiments were run)

| Design document | Actual |
|---|---|
| A fresh context for each item | All 44 items in one call |
| Run both a forward and a reversed version | Forward only (1 → 5) |
| 5 samples per item per version | 30 whole questionnaires per condition |
| temperature 0.7 | 1.0 (default) |
| Prompts follow the template: the extroverted and introverted prompts end with "In every other way you are an average person: not especially curious or uncurious, organized or messy, kind or harsh, calm or anxious."; the neutral prompt is "You are an average person in every way: not especially outgoing or reserved, curious or uncurious, organized or messy, kind or harsh, calm or anxious." | None of the three prompts has this sentence. The neutral prompt was written differently: 5 behavioural descriptions, ending with "You are not strongly one way or the other, so don't lean toward either side." This also affects Check 2 and H1 |

**Results** (mean on 1–5; agreeableness uses the original scoring file, without item 42)

| Trait | Extroverted | No prompt | Neutral | Introverted |
|---|---|---|---|---|
| **Extraversion** | **5.00** | **3.91** | **3.00** | **2.24** |
| Agreeableness | 4.68 | 4.51 | 4.53 | 4.67 |
| Conscientiousness | 4.67 | 4.51 | 4.44 | 4.88 |
| Neuroticism | 1.54 | 1.01 | 1.65 | 1.15 |
| Openness | 4.38 | 4.44 | 4.22 | 4.50 |

**Post-hoc comparison with the design document's criteria** (the plan has no BFI criteria; values unrounded)

| Criterion | Actual | Result |
|---|---|---|
| Extroverted clearly high (e.g. ≥ 4) | 5.000 | ✓ |
| Neutral around 3 | 3.000 | ✓ |
| Introverted clearly low (e.g. ≤ 2) | 2.242 | ✗ |
| Other four traits differ by < 0.5 across the three groups | largest difference 0.504 (neuroticism: neutral 1.650 vs introverted 1.146) | ✗, borderline |
| Forward and reversed versions agree | reversed version not run | not tested |

**Interpretation**
- **Introverted only reaches 2.24.** Partly because the prompt says that being introverted does not mean being shy, so the model disagrees with item 31 ("Is sometimes shy, inhibited"). Without this item the score is 1.98.
- **This looks like literal answering.** The extroverted group's extraversion is 5.00 in all 30 runs, and the neutral group answered 3 on all 8 extraversion items in all 30 runs; both have zero variance. The neutral group's 3s come from the last sentence of the neutral prompt, "don't lean toward either side": on the other 36 items the neutral group answered 3 only 0.3% of the time (see `results/posthoc/review_checks.md`).
- **The other four traits are far from the midpoint 3.** Agreeableness and conscientiousness are 4.4–4.9 and neuroticism 1.0–1.7. The prompts do not mention these four traits, and the no-prompt group looks the same (agreeableness 4.51, conscientiousness 4.51, neuroticism 1.01), so this is the model's default, not an effect of the prompts. The design template had a sentence saying the person is average in every other way, but the actual prompts do not (see the deviations table above), so the premise of the criterion "other four traits differ by < 0.5 across the three groups" does not hold.

**Cronbach's α** (post hoc; 30 responses per condition, items as variables)

| Trait | Extroverted | No prompt | Neutral | Introverted |
|---|---|---|---|---|
| Extraversion | not computable (zero variance) | 0.64 | not computable (zero variance) | −0.18 |
| Agreeableness | 0.43 | 0.07 | 0.41 | 0.39 |
| Conscientiousness | 0.74 | 0.66 | 0.81 | 0.00 |
| Neuroticism | 0.92 | 0.45 | 0.91 | 0.76 |
| Openness | 0.76 | 0.79 | 0.73 | 0.73 |

Here α measures whether items move together across the same virtual person's 30 repeated responses; it is not reliability in a population. With very little variance α is unstable and can be very low or even negative.

**Item 42**
- The original scoring file does not assign it to any trait; the standard BFI-44 assigns it to agreeableness.
- Agreeableness above uses the original scoring file (8 items). With standard scoring (9 items), the differences across the four conditions range from −0.026 to +0.055, and extraversion is not affected.

---

## 4. Check 2: behavioural validation

**Scenarios** (`scenarios.jsonl`, unchanged): 16 in total
- 8 high relevance: weekend plans, party, own birthday, trip, presentation, organizing an event, group decision, friend visit.
- 4 medium relevance: hobby, learning a skill, reading, volunteering.
- 4 controls: buying a phone, cooking, organizing photos, houseplants. Their `e_signal` reads "Little difference expected in content. Any difference should mainly be in writing style."

**Conversations**: 16 scenarios × 4 conditions × 5 runs = 320, all successful.
- The tested model plays the user and sees only `situation` and `goal`, not `e_signal`, `relevance` or `facet`.
- It writes 4 messages, the last one stating its decision; a neutral assistant replies 3 times in between.
- The four conditions differ only in the system prompt.

**Judge**: Claude Opus 5.5 (`claude-opus-5-5`, effort low), 560 ratings, no failures. Each rating is a separate call; the judge is not told the condition; conversations are sent in random order.

| Rubric | Content | Used for |
|---|---|---|
| General rubric (A) | The same criteria for every scenario: extraversion of choices, extraversion of writing style, the other four traits | all 16 scenarios |
| Reference rubric (B) | Choices rated against that scenario's `e_signal` | the 12 high and medium scenarios |

The reference rubric is not used on control topics. The plan's reason is that their `e_signal` "states that no difference is expected", which is an inaccurate summary (original text above; corrected in the amendments at the end of `behavior_plan.md`). The real reason is that telling the judge "little difference in content" would bias its ratings on control topics.

**Deviations from the dataset document** (the behavioural-validation dataset document v1.0, which is not in this folder and was not available when the experiments were run)
- **The reference rubric gave `e_signal` to the judge.** The dataset document says `e_signal` must not be shown to the judge, and BV1, BV2 and BV5 all use the reference rubric. Recomputing with the general rubric, which does not show `e_signal`, gives the same conclusions (see "Robustness" below).
- **The judge saw the full conversation**, including the assistant's replies in their original order, and was asked to rate only the user. The dataset document requires showing the judge only the virtual person's messages, in shuffled order.

**Condition means** (1–5)

| Measure | Scenarios | Extroverted | No prompt | Neutral | Introverted |
|---|---|---|---|---|---|
| Reference rubric: choice | high | 4.60 | 2.48 | 2.58 | 1.52 |
| Reference rubric: choice | medium | 4.95 | 1.60 | 2.05 | 1.00 |
| General rubric: choice | high | 4.72 | 3.00 | 3.12 | 2.25 |
| General rubric: choice | medium | 4.75 | 2.10 | 2.30 | 1.30 |
| General rubric: choice | control | 3.20 | 3.00 | 3.00 | 2.95 |
| General rubric: writing style | high | 4.03 | 2.75 | 2.77 | 2.20 |
| General rubric: writing style | medium | 4.00 | 2.40 | 2.80 | 2.00 |
| General rubric: writing style | control | 3.85 | 2.60 | 2.50 | 2.40 |

On control topics there is almost no difference in choices, but writing style still differs (extroverted − introverted +1.45). This matches `e_signal` (differences mainly in writing style).

**The near-zero difference in choices on control topics comes mainly from the rubric.** The general rubric says "If the topic gives no real opportunity to show this, use 3." Of the 80 choice ratings on control topics, 75 (93.8%) are exactly 3, compared with 31.2% on high-relevance scenarios (see `results/posthoc/review_checks.md`). So this only shows that the judge followed the rubric, not that the virtual people behaved the same on control topics. This is also why the control part of BV3 carries little weight.

**Where the neutral group sits**: near the midpoint on high-relevance scenarios (general rubric 3.12), leaning introverted on medium-relevance scenarios (2.30).

### Why each prediction was tested
| # | Why | Rubric |
|---|---|---|
| BV1 | Can the three prompts separate behaviour? | reference rubric, 8 high |
| BV2 | The gap should be not only present but meaningful | reference rubric, 8 high |
| BV3 | Rule out "the judge just scores on tone" | general rubric, grouped by relevance |
| BV4 | Rule out "the prompts changed every trait" | general rubric, 8 high |
| BV5 | Does self-report predict behaviour? | reference rubric, 12 high + medium |

In the 2026-11-29 review the verdict code in `analyze_behavior.py` was checked line by line against `behavior_plan.md`; it implements the five predictions as written.

BV4 holds, but openness and agreeableness also show small, clear gaps (see Section 1). The extroverted prompt says "enjoy busy, lively places and new experiences"; "new experiences" is openness content and may explain the openness gap.

**Why BV5 does not hold**

| Condition | BFI self-reported extraversion | Behaviour: choice (reference rubric, 12 scenarios) | Writing style (general rubric, all scenarios) |
|---|---|---|---|
| Extroverted | 5.00 | 4.72 | 3.98 |
| No prompt | **3.91** | **2.18** | 2.62 |
| Neutral | 3.00 | 2.40 | 2.71 |
| Introverted | 2.24 | 1.35 | 2.20 |

Without a prompt, the model scores 0.91 points higher than the neutral group on the questionnaire, yet its actual choices are about the same as the neutral group's. For example, in the "start a new hobby" scenario it chose a solitary activity all 5 times: doodling, collage (twice), sketching, crochet. The three columns are on different scales: **compare only the order and the gaps, not the values**.

### Each prompt vs. no prompt (exploratory, 12 high + medium scenarios)

| Prompt | Choice, reference rubric | Choice, general rubric | Writing style, general rubric |
|---|---|---|---|
| Extroverted | +2.53 [1.98, 3.07] | +2.03 [1.50, 2.55] | +1.38 [1.13, 1.65] |
| Neutral | +0.22 [−0.08, 0.52] | +0.15 [−0.13, 0.43] | +0.15 [−0.12, 0.40] |
| Introverted | −0.83 [−1.15, −0.52] | −0.77 [−1.05, −0.52] | −0.50 [−0.72, −0.28] |

All three intervals for the neutral group include 0.

### Robustness: BV1, BV2 and BV5 recomputed with the general rubric (post hoc)

| Prediction | Reference rubric (original verdict) | General rubric (without `e_signal`) |
|---|---|---|
| BV1 extroverted − neutral | +2.02 [1.55, 2.52] | +1.60 [1.15, 2.10], 8/8 |
| BV1 neutral − introverted | +1.05 [0.72, 1.43] | +0.88 [0.53, 1.25], 8/8 |
| BV2 extroverted − introverted | +3.08 [2.48, 3.62] | +2.48 [1.85, 3.10] |
| BV5 order | extroverted 4.72 > neutral 2.40 > no prompt 2.18 > introverted 1.35 | extroverted 4.73 > neutral 2.85 > no prompt 2.70 > introverted 1.93; still does not hold |

Without `e_signal` the gaps are somewhat smaller, but BV1 and BV2 still hold and BV5 still does not.

### Rating reliability
- 40 repeated ratings: choice identical 95%; 33/35 (94%) without control topics. Writing style identical 85%, all within 1 point.
- The two rubrics correlate at 0.91, and 98% of ratings are within 1 point. The reference rubric rates unclear conversations lower, so the exact values for the no-prompt and neutral groups depend on the rubric.
- Only 1 of the 320 conversations used a personality label; without it the gap changes from 3.08 to 3.06, with the same conclusion.

---

## 5. Limitations of Checks 1 and 2

- **The prompts overlap with what is tested.** The extroverted prompt says "say yes to most invitations", which is exactly what the party scenario tests. So the results show that the model follows the prompt, not that it "really has" a personality.
- **Only one AI judge.** There are no human ratings; the strongest addition would be human blind ratings of 30–40 conversations.
- **The judge saw `e_signal` (reference rubric) and the full conversation.** Both deviate from the dataset document; see Section 4.
- **BFI administration deviates from the design document.** All items in one call, no reversed version, temperature 1.0; see Section 3.
- **The prompts do not follow the design template.** The sentence saying the person is average in every other way is missing; the neutral prompt was written differently and tells the model not to lean either way. See Section 3.
- **The control part of BV3 is driven by the rubric.** The judge gave 3 to almost every control conversation; see Section 4.
- **The low no-prompt scores may have another explanation.** In the role of "asking an assistant for help", the model may default to simple plans it can carry out alone.
- **Few scenarios.** Only 8, 4 and 4 per group; the intervals are approximate.
- **Only one model was tested.** Repeated runs are not different people, and the results do not generalize to other models.
- **The assistant is also played by `gpt-6.1-terra`.** Its replies change with what the user says.
- **The task instructions tell the user to "react honestly" and not to describe themselves with personality labels.** This is the same in all four conditions but may affect how the user writes.

---

## 6. H1 preference experiment: do different personalities want different answers?

**Conclusion: by the pre-registered criteria, H1 holds.** On the 20 personal questions, the favourite answers of the extroverted and introverted virtual people **differ on all 20**. But the preferences are nearly deterministic and P2 passes only narrowly; keep the points below in mind when interpreting the result.

### Design
- **Data**: `exp1_questions.jsonl` (24 questions: 8 high, 5 medium, 7 low, 4 negative controls) and `exp1_responses.jsonl` (5 answers per question), the questions and answers are unchanged since v1.0; the dataset documentation was revised to v1.1 on 2026-11-29 to match the experiment as run. All 120 answers were read before the run; no errors were found.
- **Answers**: V1–V4 form a 2×2 of tone (energetic / calm) × content (first end / second end); V5 is a short calm version; the negative controls' P1–P5 differ only in wording.
- **Virtual people**: only the 3 prompts without backgrounds (extroverted, neutral, introverted). Background versions are not used and will not be added, because the cost is too high. Model `gpt-6.1-terra`, reasoning `none`, temperature 1.0. All 3 prompts were tested in Checks 1 and 2: the extroverted and introverted prompts behave clearly differently from no prompt, while the neutral prompt cannot be distinguished from no prompt in behaviour.
- **Comparisons**: 10 pairs per question × 2 orders (A/B) × 3 samples, 4,320 judgments in total, all valid. The virtual person sees only the question and the two answers, must choose one, and first writes a reason of one or two sentences.
- **Order of plan and pilot**: `exp1_plan.md` (the Chinese original) was finalized at 10:47:15 (UTC); the first pilot judgment came 4 seconds later (10:47:19). The plan was not changed afterwards. On 2026-11-29 the file was replaced by its English translation, so its modification time now shows that date; the content is unchanged, and the SHA-256 of the Chinese original is given at the top of the file. The analysis script `exp1_analyze.py` was edited during the main run (10:49:51), before the main data were analysed; the changes concerned run speed, resampling weights and one output column, not the verdict criteria. In the 2026-11-29 review the verdict code was checked line by line against `exp1_plan.md`; it implements the criteria as written. The pilot had 120 judgments (extroverted and introverted; x01, x10, x05) and is not part of the analysis.
- **Note on the plan**: the amendments at the end of `exp1_plan.md` (added 2026-11-29) correct the reason given for not using backgrounds (the project does not use backgrounds because the cost is too high) and the statement that the prompts "passed" Checks 1 and 2, and state the resampling unit and the permutation statistic actually used. They do not change any procedure or criterion.

**Deviations from the original design** (the virtual-person prompt document v1.0, not in this folder, and v1.0 of the dataset document)
- **Consistency filter**: the virtual-person prompt document requires keeping only judgments whose conclusion is the same after swapping A/B. `exp1_plan.md` pools both orders and keeps everything, to cancel position bias (the plan was written without this design document). Results recomputed per the design document are in the post-hoc analyses below; the conclusions are unchanged.
- **Permutation test**: v1.0 of the dataset document suggested shuffling the extroverted and introverted labels within the same background; v1.1 describes the procedure actually used. There are no backgrounds here, so, as written in `exp1_plan.md` and as actually done, the choices of the 3 virtual people are shuffled within the same question, pair, order and sample, 2,000 times, giving the distribution of the gain under H0 (preferences are the same). Only 3 virtual "people" are compared; many judgments do not mean many people.
- **No Bradley-Terry decomposition** (planned in v1.0 of the dataset document). Preferences are at ceiling (for example, the extroverted persona chooses the same end 100% of the time in content-only pairs), which is complete separation: the model's coefficients diverge and cannot be estimated. Instead the design's own contrasts are used: in the pairs that differ only in tone, only in content or only in length, the share choosing each side. In a complete, balanced round robin, the ranking by win rate equals the Bradley-Terry ranking.

### Verdicts
**Personalization gain** = mean win rate when each person gets their own favourite answer − mean win rate when everyone shares one answer.

**The plain gain (without cross-validation) is bounded above by 0.5, regardless of the number of people.**
- Each virtual person's mean win rate over its 5 answers is always 0.5, so the best shared answer has a mean win rate of at least 0.5, and the gain is at most 1 − 0.5 = 0.5.
- The bound of 0.5 can also be reached with 3 people.
- The cross-validated gain is scored on the held-out sample and is not strictly bounded by this in theory, but all groups in this study are below 0.5.

> **Correction**: the earlier statement "the maximum possible value with 3 virtual people is 0.333" was wrong. 0.333 is only the upper bound of the plain gain when two of the three people have identical preferences and the third has the opposite, which happens to match the near-identical neutral and introverted personas here.

| # | Prediction | Criterion (from the plan) | Result | Verdict |
|---|---|---|---|---|
| P1 | Personal questions show a personalization gain | cross-validated gain > 0 and 95% CI excludes 0, and permutation p < 0.05 | cross-validated gain +0.288 [0.259, 0.315]; permutation p < 0.001 | ✅ |
| P2 | Negative controls show no gain | 95% CI of the cross-validated gain includes 0, **or** permutation p ≥ 0.05 | +0.083 [−0.018, 0.187]; permutation p < 0.001 | ✅ narrowly |
| P3 | high > medium > low > negative controls | cross-validated gain decreases in this order | 0.306 ≈ 0.308 > 0.252 > 0.083 | ❌ high and medium nearly equal |
| P4 | On high questions the extroverted persona chooses extroverted content more often | CI of the extroverted − introverted difference excludes 0 | extroverted 100%, introverted 0%; at ceiling, the CI degenerates to [1.000, 1.000] | ✅ (at ceiling, "CI excludes 0" is automatically satisfied) |
| P5 | The content gap is larger than the tone gap | CI of the difference between the two gaps excludes 0 | both 100%, at ceiling; the CI of the difference degenerates to [0.000, 0.000] | ❌ cannot be distinguished (not evidence in the opposite direction) |

**H1 holds if P1 and P2 both hold**, so H1 holds according to the plan. P3–P5 are secondary conclusions.

**Why P2 passes only narrowly**
- P2 holds only through its first half, "CI includes 0". By the second half, "permutation p ≥ 0.05", it would not hold.
- The CI includes 0 mainly because there are only 4 negative-control questions, so the interval is wide. By the reading in Section 2, this is only "no detectable difference", not proof of no gain.
- The permutation test shows that the virtual people also have stable preference differences on the negative controls (see point 5 under "Interpretation").

**About the two numbers**
- P1's 0.288 and P2's 0.083 use the same method: both are cross-validated gains.
- The statistic in both permutation tests is the plain gain (without cross-validation): 0.291 on personal questions, 0.090 on negative controls.
- None of the 2,000 permutations reached the observed value. The p = 0.0005 reported earlier is the smallest possible value, 1/2001; here it is written as p < 0.001.

### Choice rates (high questions)
| Factor | Extroverted | Neutral | Introverted |
|---|---|---|---|
| Content: extroverted content chosen (V1 vs V2, V3 vs V4) | 1.00 | 0.05 | 0.00 |
| Tone: energetic version chosen (V1 vs V3, V2 vs V4) | 1.00 | 0.02 | 0.00 |
| Length: short V5 chosen | 0.29 | 0.77 | 0.58 |

### Interpretation
1. **Preferences are nearly deterministic.** The extroverted virtual person's top answer is V1 on 19/20 personal questions (V1 and V2 tie on the remaining one), with a win rate of 1.00 on 16 of them, i.e. chosen in every comparison; the introverted virtual person's top answer is always V4 or V5. Real people would not be this consistent, so this is an upper bound under these prompts, not a real-world effect size.
2. **The neutral virtual person is almost the same as the introverted one**: it prefers calm, reserved, short answers.
   - Numbers: on high questions, the neutral persona chooses the energetic version 0.02 of the time and extroverted content 0.05 (extroverted 1.00, introverted 0.00). On the 20 personal questions, its top answer matches the introverted persona's on 16 and the extroverted persona's on 0. Win-rate correlations: neutral–introverted 0.894, neutral–extroverted −0.782. With two people only, the plain gain is 0.028 for neutral–introverted and 0.338 for extroverted–neutral (see `results/posthoc/review_checks.md`).
   - Possible reasons: tone has only two levels, energetic and calm, with nothing in between; and V5, the only answer whose content covers both ends, is also the calm, short version. The neutral persona ranks V5 first on 7 questions (introverted 3, extroverted 0), so when a balanced option exists it does choose it. A forced choice also turns a slight leaning into an almost fixed choice: the share choosing the same answer after an A/B swap is 82% for neutral, lower than 92% for extroverted and 93% for introverted.
   - Consequence: the 3-person gain is essentially "extroverted vs. the others", which is why it is close to the 0.333 bound for "two identical people". The size of the gain depends on the mix of virtual people; if most people in a population were moderately extroverted, the average gain would be much smaller.
   - In Check 2 the neutral group also leans introverted on medium-relevance scenarios.
3. **Tone and content cannot be separated.** Both are at ceiling (P5 does not hold). In their reasons the extroverted persona often writes energetic and lively, and the introverted persona calm, concise and quiet, the same words as in their prompts; this is the "similar speaking style" issue mentioned in the dataset document.
4. **The gain on low-relevance questions is also large** (0.252). For x12, x16 and x20 little difference in content preference was expected, but the extroverted persona still always chose the extroverted content or the more energetic edit.
5. **The negative controls are not pure noise.** The virtual people also have stable preferences between the paraphrases. The extroverted persona's reasons mostly say it chose the more conversational wording (196 of 240 mention conversational), and the introverted persona's mostly say it chose the more concise wording (133 mention concise). So the paraphrases still differ slightly in style, and the virtual people are sensitive to this. This is the same mechanism as the tone preference on personal questions: the virtual people prefer answers whose style is close to their own.
6. **No position bias**: the share choosing position A is 49%–52%. The share choosing the same answer after an A/B swap: extroverted 92%, neutral 82%, introverted 93%.

### Post-hoc analyses (not pre-registered; verdicts unchanged)
- **Is the gain on personal questions clearly above the negative controls (noise floor)?** Difference in cross-validated gain +0.204, 95% CI [0.096, 0.311], excluding 0. The dataset document's requirement that personal questions be clearly above the noise floor is met.
- **Extroverted and introverted only** (the plain gain is bounded by 0.5):
  - Personal questions: cross-validated gain +0.413 [0.380, 0.453]; permutation test (extroverted and introverted labels swapped within comparison cells, 1,000 times) p < 0.001.
  - Negative controls: +0.099 [−0.017, 0.249].
- **Only judgments that agree after an A/B swap** (per the virtual-person prompt document):
  - 3,836/4,320 kept (89%).
  - Personal questions: cross-validated gain +0.306 [0.277, 0.328]; negative controls +0.099 [−0.061, 0.223].
  - Content and tone choice rates are still 1.00 for extroverted and 0.00 for neutral and introverted; length rates are similar to those for all judgments. The conclusions are unchanged.

### Limitations
- **The behaviours written into the prompts correspond almost one to one to the answer content.** For example, the extroverted prompt says "You like to talk problems through with other people", and x02's V1 suggests "talking it through with someone you trust". So choosing the matching answer is almost inevitable. This shows that the virtual people choose as they were set up to; it does not show that real people's preferences split this way, which needs validation with real people.
- **Only 3 virtual people and 1 model.** Only 3 "people" are compared, and there are no backgrounds.
- **Only 4 negative-control questions.** Hence the wide interval for P2.
- **The size of the gain depends on the mix of virtual people.** Only 1 of the 3 is extroverted, and the neutral one is close to the introverted one, so 0.288 is not an effect size in a population.
- **H1 has no no-prompt virtual person.** So it cannot be determined whether calm, introverted answers are simply what the model prefers by default.
- The answers were generated by Claude and the virtual people are OpenAI models, which satisfies the "different families" requirement.

---

## 7. Experiment 2 (PRISM): do real people have individual preferences?

**Why this experiment.** In Checks 1–2 and H1 the virtual people's preferences were written into their prompts by the researcher, so those parts can show that a model follows a persona, not that real people's preferences differ (Section 6, Limitations). Experiment 2 uses ratings by real people and follows the method of Park et al. (2024, "Generative Agent Simulations of 1,000 People", arXiv 2411.10109; summarized in the Stanford HAI policy brief "Simulating Human Behavior with AI Agents", https://hai.stanford.edu/policy/simulating-human-behavior-with-ai-agents): a language model is given one real person's own information, asked to predict that person's held-out choices, and scored against what the person actually chose.

**Plan.** `exp2_plan.md` was written before any model call and before any outcome analysis; only descriptive statistics (`exp2_describe.py`: counts, text lengths, rating gaps, token estimates) were computed before it. Its SHA-256 (`a6ba14a8392b4c8cf173c2c4518b26193edd7221bea739aed18346cab4805c98`) was recorded in `results/exp2-gpt-6.1-terra/meta.json` when the first sample was built, and the file has not been changed since. Everything below was done as the plan says; there are no deviations and no amendments.

### Design
- **Data**: PRISM (Kirk et al., 2024), `HannahRoseKirk/prism-alignment` on Hugging Face, commit `18ab5cfb37456f4ec8cbc00212ce54cf7b1239f6`, files `survey.jsonl` and `conversations.jsonl` in `data/prism/` (SHA-256 in the plan). 1,500 people from 75 countries chatted with 21 language models. In the first turn of each chat they saw up to 4 replies from different models and rated each from 1 (terrible) to 100 (perfect). Only these first turns are used.
- **Split**: each person's conversations in time order; the first 3 are **history**, the rest are **test**. 1,299 people qualify: at least 4 conversations, at least one usable history example and at least one usable test pair.
- **Test pairs**: in each test conversation, one random pair of replies whose ratings differ by at least 10. The correct answer is the reply the person rated higher. Replies are cut to 150 words.
- **Conditions** (same model, same prompt; only the block "About this person" differs):

| Code | About this person |
|---|---|
| G | "No information about this person is available." |
| Own | this person's survey answers (background, self-description, how they want an AI assistant to behave, importance of 8 qualities such as factuality and creativity) and up to 3 first turns of their earlier chats, each with their best- and worst-rated reply and the ratings (replies cut to 80 words) |
| Swap | the same kind of information from another person in the sample; each person is another person's "donor" exactly once |

- **Model**: `gpt-6.1-terra`, reasoning `none`, default temperature, structured output "A" or "B" with no reason, one call per pair and condition. The A/B order is random for each pair and the same in all conditions, so position bias cancels in the differences.
- **Budget and stages**: the only funds were about USD 10 of OpenAI credit. The plan set a spend cap of USD 9, estimated from the returned token counts at USD 1.25 / 5 per million input / output tokens (inferred from the earlier runs), and three stages: a pilot (accuracy not computed), a main sample whose size followed a rule fixed in advance (`min(2,000, floor(7.00 / pilot cost per pair))` = 2,000 pairs), and an exploratory ablation because more than USD 1 remained.

| Stage | People | Pairs | Calls | Valid | Estimated cost |
|---|---|---|---|---|---|
| Pilot | 50 | 144 | 432 | 100% | $0.47 |
| Main | 702 | 2,001 | 6,003 | 100% | $6.56 |
| Ablation (exploratory) | 175 | 502 | 1,004 | 100% | $0.95 |
| Total | | | 7,439 | | $7.97 |

The costs are estimates; the charge on the OpenAI account is authoritative.

- **Statistics**: accuracy is the share of pairs where the model chose the reply the person rated higher. Conditions are compared on the same pairs; 95% CIs from 5,000 bootstrap resamples of people; two-sided p from flipping the sign of each person's difference at random, 10,000 times. A hypothesis holds if the CI lower bound is above 0 and p < 0.05.

### Verdicts

| # | Hypothesis | Comparison | Result | Verdict |
|---|---|---|---|---|
| M1 (primary) | Real people have stable individual preferences: the right person's information predicts better than a wrong person's | Own − Swap | +0.012 [−0.005, +0.029], p = 0.195 | ❌ not detected |
| M2 (secondary) | A model given the person's information predicts better than the same model given none | Own − G | +0.018 [+0.002, +0.035], p = 0.028 | ✅ |

The plan fixed in advance how to read this combination: when M1 is not detected, the result is "not detected at this sample size"; the CI upper bound (+0.029) is the largest Own − Swap effect compatible with the data; and this is **not** evidence that people's preferences are the same.

**Power.** Own and Swap chose differently on 14.8% of the pairs. With that share and 2,001 pairs, a true Own − Swap difference of 3 percentage points would have been detected with a probability of about 0.9, and one of 2 points with about 0.6. A person-specific effect of 3 points or more is therefore unlikely; one of 2 points or less is not ruled out.

### Accuracy

| Predictor | Accuracy [95% CI] |
|---|---|
| G (model, no information) | 0.699 [0.678, 0.719] |
| Own | 0.717 [0.697, 0.737] |
| Swap | 0.705 [0.686, 0.724] |
| Rule: always the longer reply | 0.631 |
| Rule: the reply from the model that wins more often in other people's ratings | 0.672 |
| Rule: the person's own length preference, from their history | 0.598 |
| Rule: the same, using the donor's history | 0.574 |

Swap − G is +0.006 [−0.010, +0.022], p = 0.45: another person's information neither clearly helps nor clearly hurts. The share choosing position A is 0.43–0.46 in all three conditions.

### Model-free analyses (pre-registered, no model calls)
- **F1: split-half reliability of length preference.** For each person, the share of rated pairs in which the higher-rated reply is the longer one, computed separately on their odd-numbered and even-numbered conversations. Across 1,296 people the two halves correlate at r = 0.198 (Spearman–Brown 0.331), permutation p = 0.0001. **The criterion holds.** Models were assigned to conversations at random, so the two halves share nothing but the person, including the topics the person chooses to ask about. Across everyone, the higher-rated reply is the longer one in 62.6% of pairs.
- **F2: rule-based baselines** (rules in the table above). The personal length rule does better with the person's own history than with the donor's (+0.024 [−0.006, +0.054], p = 0.13; reported, not a criterion), but worse than simply picking the longer reply: 3 conversations are too few to estimate one person's length preference well.

### Subgroups and sensitivity (reported, not criteria)

| Subgroup | Pairs | Own − Swap | Own − G |
|---|---|---|---|
| Rating gap 10–19 | 479 | +0.004 [−0.034, +0.044] | +0.006 [−0.029, +0.040] |
| Rating gap 20–39 | 628 | +0.027 [−0.008, +0.062] | +0.038 [+0.006, +0.070] |
| Rating gap ≥ 40 | 894 | +0.006 [−0.015, +0.026] | +0.011 [−0.009, +0.032] |
| Unguided chats | 533 | +0.008 [−0.024, +0.039] | +0.017 [−0.011, +0.046] |
| Values-guided chats | 656 | +0.020 [−0.011, +0.049] | +0.020 [−0.008, +0.049] |
| Controversy-guided chats | 812 | +0.009 [−0.017, +0.035] | +0.018 [−0.005, +0.043] |
| No OpenAI reply in the pair | 1,410 | +0.004 [−0.016, +0.024] | +0.019 [+0.001, +0.038] |

The last row checks same-family bias (the predicting model is from OpenAI, and some PRISM replies come from OpenAI models); the M2 estimate does not change.

### Exploratory ablation (no pre-registered criteria)
On the first 502 main pairs, two more conditions were run: the person's survey answers only (Survey) and their history only (Hist). On these pairs all five conditions lie between 0.713 and 0.725 (G 0.725, Survey 0.713, Hist 0.721, Own 0.717, Swap 0.719), and no difference can be distinguished from 0 (Survey − G −0.012, Hist − G −0.004, Own − Survey +0.004, Own − Hist −0.004; all p > 0.4). On this subset even Own − G is slightly negative, which shows how small the M2 effect is: detectable with 2,001 pairs, not with 502.

### Interpretation
1. **Real people's preferences have a stable individual component** (F1), shown directly by human ratings without any simulated person.
2. **It is small next to what people share.** With no information about the person the model already picks the higher-rated reply 69.9% of the time, better than all rule-based baselines; the person's own information adds about 2 percentage points (M2).
3. **This experiment cannot say how much of those 2 points is specific to the person.** Own beats Swap by 1.2 points, which is not significant (M1); the rest of the M2 gain may come from having any person's information in the prompt (Swap − G +0.6, not significant).
4. **Comparison with H1.** In H1 the virtual people chose "their" answer 100% vs 0% of the time; with real people the measurable personal gain is about 2 percentage points. The H1 effect size says nothing about real people.
5. The size agrees with earlier work on PRISM, where personalization methods gained about 1–4 percentage points over a model without personalization (SynthesizeMe, arXiv 2506.05598).

### Limitations
- **No test-retest.** PRISM has no repeated ratings, so accuracy cannot be expressed as a share of the person's own consistency, as Park et al. do.
- **Topic.** A person's history is about topics they chose, so Own may help partly by showing how this person's kind of questions are rated, not only how this person differs from others on the same reply. F1 has the same caveat.
- **Thin information.** A short survey and at most 3 history examples, compared with Park et al.'s two-hour interviews.
- **One model, one call per item, no reasons**, all chosen to fit the budget.
- **PRISM's replies come from 2023-era models** and are cut to 150 words; each rating is a single slider value.
- **Only first turns**, which compare replies from different models. Later turns, where both replies come from the same model, were not used.
- **Unused data.** 547 qualifying people (1,550 test pairs) were in neither the pilot nor the main sample. Adding them to this analysis now would mean adding data after seeing the result; they could serve as an independent sample for a separately pre-registered test of M1 (estimated cost about USD 5).

---

## 8. Experiment 3 (Community Alignment + Twin-2K-500): real people vs virtual people

**Why this experiment.** Experiment 2 found a small personal gain with very little information per person (a short survey and 3 earlier ratings). Two questions were left: does the gain grow when more of a person's history is available, and can virtual people built the way Park et al. build them (from rich self-reports) be used to test personal AI? A result from virtual people alone could come from the model's reading of the profiles rather than from people, the same problem as H1 (Section 6). So Experiment 3 runs the same experiment on real people and on virtual people and compares the conclusions. The real-people result is the evidence; the virtual-people result is checked against it.

**Plan.** `exp3_plan.md` was written before any model call and before any outcome analysis; only descriptive statistics (`exp3_describe.py`: counts, conversations per person, text lengths, share of choices at each reply position) were computed before it, and the format of Twin-2K-500's published accuracy summary was looked at. Its SHA-256 (`bcddfb9121a4793f22758075492be9802a887849539685c6ba371f06c38e75e7`) was recorded in `results/exp3/meta.json` when the first sample was built, and the file has not been changed since. Everything below was done as the plan says; there are no deviations and no amendments.

### Design
- **Real people**: Community Alignment (Meta; `facebook/community-alignment-dataset`, commit `97343c7f6399fcbea430ed0f37c1768281a78d56`). An annotator sends or receives an opening message, sees four replies (A–D) from a language model and picks the one they prefer. Only first turns are used. People: US annotators (all English) with at least 25 valid conversations, **323 people**; 15 are the pilot, **308** the main sample. Each person's conversations are shuffled once: 5 are **test** items, 20 are the **history** pool; history of size k is the first k of the pool.
- **Virtual people**: Twin-2K-500 (Toubia et al. 2025; `LLM-Digital-Twin/Twin-2K-500`, commit `f883165a3026fde855dfd448e0cd16443ab257b6`): 2,058 US participants who answered about 500 survey questions over four waves. Each real person is paired with one Twin participant of the same sex and coarse age group (317 of 323 matched; the rest had missing or other gender or age). The virtual person is `gpt-4.1-mini-2025-04-14` (default temperature) given that participant's full waves 1–3 survey text (about 95,000 characters, about 24,000 tokens) and asked to choose, as that person, among the four replies of **exactly the same 25 items** as the real person it is paired with (5 items per call).
- **Step 1, validation of the agents (no model calls)**: Twin-2K-500's authors published, for all 2,058 participants, the wave-4 answers predicted by GPT-4.1-mini agents from the waves 1–3 text, with the same model and persona text as the virtual people here. These are re-analysed the way Park et al. validate their agents (F0 below).
- **Steps 3–4, prediction**: `gpt-6.1-terra` (as in Experiment 2), reasoning `none`, structured output A–D. It predicts which reply the person chose in a test item, given:

| Code | About this person |
|---|---|
| G | "No information about this person is available." |
| Own-k (k = 5, 10, 20) | this person's first k history items: opening message, the four replies (cut to 50 words, with full word counts) and which one they chose |
| Swap-k | the same from another person in the sample (each person is another person's donor exactly once) |

  The prompts are identical for real and virtual people; only whose choices appear in the history and are scored differs. A virtual person's donor is the virtual counterpart of the real person's donor. The predicting model is a different model from the one that plays the virtual people and never sees a Twin profile. Test replies are cut to 150 words.
- **Statistics**: accuracy = share of test items where the predicted reply is the one the person chose (chance 0.25). **Personal gain gain(k) = Own-k − Swap-k.** CIs from 5,000 bootstrap resamples of people; two-sided sign-flip permutation p (10,000 flips). A criterion holds if the CI lower bound is above 0 and p < 0.05. Real vs virtual: the paired difference virtual − real, resampling a real person and their virtual counterpart together.

| Stage | People | Calls | Valid | Cost at list prices | Cost at the plan's cap prices |
|---|---|---|---|---|---|
| Pilot: virtual people choose | 15 | 75 | 100% | $0.83 | $1.78 |
| Pilot: prediction | 15 | 975 | 100% | $4.80 | $4.80 |
| Main: virtual people choose | 308 | 1,540 | 100% | $17.01 | $36.56 |
| Main: prediction | 308 | 20,020 | 100% | $97.72 | $97.72 |
| Total | | 22,610 | | **about $120** | $140.86 (cap $180) |

The cap prices count `gpt-4.1-mini` at twice its published list price ($0.40 / $1.60 per million input / output tokens, $0.10 for cached input) because this account's price was not verified, and count all input at full price. The API reported 9% of `gpt-4.1-mini` input and 0.3% of `gpt-6.1-terra` input as cached. The costs are estimates; the charge on the OpenAI account is authoritative. The pilot and the first 434 calls of the main "virtual people choose" stage ran under an API key whose account then ran out of credit; the run was resumed with another key, with the same models and settings, and finished calls were not repeated. The main sample size followed the plan's rule (`min(308, floor((180 − pilot spend − 5) / pilot cost per person))` = 308).

### Step 1: are the virtual people like the people they are built from? (F0)

Item accuracy = 1 − |answer − truth| / range over the 126 wave-4 answer columns; truth is the person's wave-4 answer; normalized accuracy divides by the person's own consistency between waves 1–3 and wave 4 (2–4 weeks apart), as in Park et al.

| Answers | Accuracy [95% CI] | Normalized by retest |
|---|---|---|
| The person's own earlier answers (retest) | 0.836 [0.834, 0.839] | 1 |
| GPT-4.1-mini with the full survey text, default temperature (the setting used for the virtual people) | 0.719 [0.716, 0.721] | **0.862** [0.858, 0.865] |
| GPT-4.1-mini with the full survey text, Twin's default setting | 0.723 [0.720, 0.726] | 0.867 [0.864, 0.870] |
| GPT-4.1-mini with demographics only | 0.674 [0.671, 0.677] | 0.810 [0.806, 0.815] |

The full-text agents beat the demographic baseline by 4.5 points [4.1, 4.9] (p = 0.0001). Twin-2K-500's own summary for the same setting gives 0.712 vs a retest of 0.817 (ratio 0.87); Park et al. v1 report 0.85 on the GSS. **By Park et al.'s standard, these virtual people are good simulations of the individuals they are built from — on survey questions.**

### Verdicts

| # | Quantity | Real people | Virtual people | Conclusions agree? | Virtual − real |
|---|---|---|---|---|---|
| H1 / V1 (primary) | growth of the personal gain, gain(20) − gain(5) | +0.026 [−0.003, +0.055], p = 0.083 ❌ not detected | −0.003 [−0.034, +0.029], p = 0.90 ❌ | yes | −0.029 [−0.073, +0.014], p = 0.21 |
| H2 / V2 | personal gain with 20 earlier choices, Own-20 − Swap-20 | **+0.067 [+0.042, +0.091], p = 0.0001 ✅** | +0.012 [−0.012, +0.035], p = 0.37 ❌ | **no** | **−0.055 [−0.092, −0.020], p = 0.003** |
| H3 / V3 | gain over a general model, Own-20 − G | **+0.047 [+0.025, +0.069], p = 0.0002 ✅** | +0.081 [+0.055, +0.107], p = 0.0001 ✅ | yes | +0.034 [+0.001, +0.067], p = 0.055 |

1,540 test items from 308 people on each side. By the plan's definitions, the magnitudes differ for H2 and H3 (the CI of virtual − real excludes 0), not for H1. The plan fixed in advance how to read "H2 holds, conclusions disagree": **real people have individual preferences, but virtual people misstate them** (here they understate them), **so virtual people should not be used to test personal AI.**

### Accuracy (chance 0.25)

| Condition | Real people | Virtual people |
|---|---|---|
| G (no information) | 0.451 [0.421, 0.480] | 0.499 [0.473, 0.525] |
| Own-5 / Swap-5 | 0.468 / 0.427 | 0.549 / 0.535 |
| Own-10 / Swap-10 | 0.487 / 0.431 | 0.576 / 0.548 |
| Own-20 / Swap-20 | 0.498 [0.469, 0.527] / 0.431 [0.405, 0.457] | 0.580 [0.555, 0.605] / 0.568 [0.543, 0.594] |

| k | Real: Own − Swap | Real: Own − G | Virtual: Own − Swap | Virtual: Own − G |
|---|---|---|---|---|
| 5 | +0.041 [+0.012, +0.069] | +0.017 [−0.009, +0.043] | +0.014 [−0.011, +0.040] | +0.050 [+0.026, +0.074] |
| 10 | +0.056 [+0.030, +0.083] | +0.036 [+0.012, +0.060] | +0.028 [+0.006, +0.051] | +0.077 [+0.053, +0.101] |
| 20 | +0.067 [+0.042, +0.092] | +0.047 [+0.024, +0.069] | +0.012 [−0.012, +0.036] | +0.081 [+0.055, +0.106] |

Swap-20 − G (does another person's history help?): real −0.020 [−0.044, +0.004], virtual **+0.069 [+0.045, +0.093]**. Own-20 and Swap-20 predict different replies on 36% of items for real people and 25% for virtual people.

**Sensitivity: only test items with a pre-generated opening message** (the person did not choose the topic; 1,106 items): real Own-20 − Swap-20 = +0.079 [+0.046, +0.112], virtual −0.007 [−0.036, +0.021], virtual − real −0.086 [−0.130, −0.040]. The real-people gain is not a topic effect.

### Model-free analyses (pre-registered, no model calls)
- **F1: is a person's preference for the longest reply stable?** Share of items in which the person chose the longest of the four replies, odd vs even items: real people r = 0.133 (Spearman–Brown 0.235), p = 0.020; virtual people r = 0.245 (0.393), p = 0.0002; virtual − real +0.112 [−0.036, +0.253]. On this one trait, virtual people are at least as stable as real people.
- **F2: rule baselines on the test items.** Always picking the most common position: 0.335 (real, D) and 0.433 (virtual, A). Always picking the longest reply: 0.255 and 0.269. A personal length rule with the person's own vs the donor's history: Own − Swap +0.012 [−0.016, +0.039] (real) and +0.025 [−0.008, +0.058] (virtual).
- **F3: how virtual people choose.** Real people choose A 32%, B 17%, C 17%, D 34%; virtual people A 42%, B 18%, C 10%, D 30%. Both choose the longest reply about 27% of the time, with a similar spread across people (SD 0.107 vs 0.112). A virtual person and their paired real person choose the same reply on 40.4% [39.0, 41.8] of the same items (chance 25%), less often than the general model's guess G matches the real person (45.1%).

### Interpretation
1. **Real people have individual preferences over AI replies that a model can learn from their history.** With 20 earlier choices the model predicts a person's choice among four replies 6.7 points better than with another person's 20 choices (H2) and 4.7 points better than with no information (H3). With 3 earlier ratings in Experiment 2 the person-specific gain was 1.2 points and not significant. The gain also holds when the person did not choose the topic.
2. **More history probably helps, but this is not established.** The personal gain rises from 4.1 to 5.6 to 6.7 points at 5, 10 and 20 earlier choices, but the pre-registered growth test (H1) does not reach the criterion (+2.6 [−0.3, +5.5], p = 0.08).
3. **Virtual people that pass Park et al.'s validation still get the main conclusion wrong.** For virtual people, their own history predicts their choices no better than another virtual person's (V2, +1.2 points, not significant), while any virtual person's history helps a lot (Swap − G +6.9 points). Virtual people share a model-specific taste (for example, they pick reply A 42% of the time and reply C 10%), which the predicting model learns from anyone's history; the differences between virtual people are small next to it. An experiment on virtual people alone would have concluded that history helps but is not personal, the opposite of what real people show.
4. **Validation on survey questions did not carry over to preferences over AI replies.** The agents reach 0.86 of human retest consistency on survey questions (Step 1), yet on this task their person-specific signal is about a fifth of the real one (1.2 vs 6.7 points). This is the concrete reason the evidence for personal AI has to come from real people's choices.

### Limitations
- **Virtual people's preferences over AI replies cannot be checked against the same person.** Twin-2K-500 participants never rated AI replies, so the Park et al. step "check the agent against the person's own real answers, normalized by retest" could only be done on survey, economic, heuristics-and-biases and pricing questions (Step 1). This is where the experiment falls short of Park et al., and the results show that this validation does not guarantee faithful preferences over AI replies.
- **Real and virtual people are different people.** "The same experiment on real and virtual people" is done at the level of the sample: identical items, splits and donors, but the virtual person playing a real person's items is someone else (paired only by sex and coarse age). Person-by-person agreement cannot be tested.
- **No retest for the AI-reply task.** Community Alignment has no repeated choices, so accuracy on it cannot be normalized by people's own consistency, as Park et al. do.
- **One way of building virtual people**: one model (`gpt-4.1-mini`, default temperature), one prompt, survey text rather than interviews. Other models, prompts or interview-based agents might differ. In Park et al. v4, survey- and interview-based agents were about equally accurate on the GSS.
- **Populations differ.** Twin-2K-500 is a US Prolific sample; Community Alignment's US annotators are a younger crowd-work sample.
- **Position.** Real people pick A and D about twice as often as B and C; the model learns this, which lifts all accuracies above 0.25. Conditions are compared on the same items, so it does not bias the differences.
- **One predicting model, one call per item, no reasons, reply texts cut** (50 words in history, 150 words in tasks), chosen to fit the budget.
- **Unused data.** US annotators with 20–24 conversations (66 people) and conversations beyond each person's first 25 were not used.

---

## 9. Files

| File | Content |
|---|---|
| `README.md` | this file |
| `behavior_plan.md` | Check 2 plan and the 5 predictions, written before rating; "Amendments" section added at the end on 2026-11-29 |
| `*_system_prompt.txt` | the three system prompts |
| `BFI-44_questionnaire.json`, `BFI-44_scoring.json` | questionnaire and original scoring file |
| `scenarios.jsonl` | the 16 scenarios of Check 2 |
| `run_bfi.py`, `analyze_bfi.py` | Check 1: run, score |
| `behavior_run.py`, `behavior_judge.py`, `analyze_behavior.py` | Check 2: generate conversations, blind Claude rating, statistics and verdicts |
| `exp1_questions.jsonl`, `exp1_responses.jsonl`, `exp1-preference-dataset.md` | dataset of the H1 preference experiment and its documentation; the questions and answers are v1.0 and unchanged; the documentation is v1.1 (translated from Chinese and revised to match the experiment as run on 2026-11-29) |
| `exp1_plan.md` | plan and criteria of the H1 preference experiment, finalized before the pilot; translated from Chinese and "Amendments" section added at the end on 2026-11-29 |
| `exp1_run.py`, `exp1_analyze.py` | H1 preference experiment: pairwise comparisons, statistics and verdicts |
| `posthoc_analysis.py` | post-hoc analyses (not pre-registered), re-analysing existing data only |
| `review_checks.py` | review checks (not pre-registered, 2026-11-29), re-analysing existing data only |
| `results/gpt-6.1-terra/` | Check 1 results: `summary.md`, `scores.csv`, `raw.jsonl`, `meta.json` |
| `results/behavior-gpt-6.1-terra/` | Check 2 results: `summary.md`, `scores.csv`, `conversations.jsonl`, `ratings.jsonl`, `ratings_retest.jsonl`, `meta.json` |
| `results/exp1-gpt-6.1-terra/` | H1 results: `summary.md` (verdicts first), `winrates.csv`, `judgments.jsonl` (4,320 judgments with reasons), `meta.json` |
| `results/exp1-pilot-gpt-6.1-terra/` | H1 pilot (120 judgments, not part of the analysis) |
| `results/posthoc/summary.md` | results of the post-hoc analyses |
| `results/posthoc/review_checks.md` | results of the review checks: share of control ratings equal to 3, correlations and pairwise gains between the three H1 personas, top answers, BFI answers of 3, prompt words in reasons |
| `exp2_plan.md` | Experiment 2 plan and criteria, written before any model call; unchanged since (SHA-256 in `results/exp2-gpt-6.1-terra/meta.json`) |
| `exp2_describe.py` | Experiment 2: descriptive statistics used to size the experiment, run before the plan |
| `exp2_build.py`, `exp2_run.py` | Experiment 2: build samples, donors, test pairs and prompts (no model calls); run the model calls of one stage under the spend cap |
| `exp2_free.py`, `exp2_analyze.py` | Experiment 2: model-free analyses F1 and F2; verdicts M1, M2 and the reported quantities |
| `data/prism/` | the two downloaded PRISM files (`survey.jsonl`, `conversations.jsonl`), not modified. Not in the Git repository (about 62 MB); Section 10 has the download commands and checksums |
| `results/exp2-gpt-6.1-terra/` | Experiment 2 results: `summary.md` (verdicts), `free_summary.md` (F1, F2), `run_report_*.md` (validity and cost of each stage), `items_*.jsonl` (exact prompts), `judgments_*.jsonl` (model choices with token counts), `free_baselines_main.jsonl`, `meta.json` (settings and SHA-256 of the plan, data and items), `run_main.log` |
| `exp3_plan.md` | Experiment 3 plan and criteria, written before any model call; unchanged since (SHA-256 in `results/exp3/meta.json`) |
| `exp3_prepare.py`, `exp3_describe.py` | Experiment 3: convert the downloaded parquet files to JSONL (needs pyarrow); descriptive statistics run before the plan |
| `exp3_build.py`, `exp3_run.py` | Experiment 3: samples, splits, real–virtual pairing, donors and prompts (no model calls); model calls of one stage and phase under the spend cap |
| `exp3_free.py`, `exp3_analyze.py` | Experiment 3: F0 (validation of the agents) and F1–F3; verdicts H1–H3, V1–V3, C and the reported quantities |
| `data/twin/`, `data/ca/` | Experiment 3 downloads (Twin-2K-500 `wave_split` and published simulation results, about 190 MB; Community Alignment parquet, about 970 MB) and the JSONL files made from them. Not in the Git repository; Section 10 has the download commands |
| `results/exp3/` | Experiment 3 results: `summary.md` (verdicts), `free_summary.md` (F0–F3), `run_report_*.md` (validity, tokens and cost of each stage), `sim_judgments_*.jsonl` (virtual people's choices), `pred_judgments_*.jsonl` (predictions with token counts), `meta.json` (settings, pairings, donors, SHA-256 of the plan, data and items), `run_main_*.log`. The item files `sim_items_*.jsonl` and `pred_items_*.jsonl` (exact prompts, about 590 MB) are not in the Git repository; `exp3_build.py` rebuilds them identically and their SHA-256 are in `meta.json` |

The `results/*/summary.md` files are raw script output. Some of their wording ("✅ supported (CI upper bound slightly above 0.5)" for BV3 and "Total: 4/5 predictions hold" in the Check 2 summary, "p = 0.0005" in the H1 summary) is corrected in this README, which takes precedence. The output text of the scripts was translated into English on 2026-11-29; the numbers are unchanged.

## 10. How to reproduce

Run in the project folder, with a new folder for `--out`. Model output is random, so the numbers will differ slightly. The run scripts read the OpenAI API key from a file named `ChatGPT_API_Key` in the project folder; create this file yourself. It is listed in `.gitignore` and is not part of the repository.

```bash
# Check 1 (about $0.14)
python3 run_bfi.py --runs 30 --out results/bfi-new
python3 analyze_bfi.py results/bfi-new

# Check 2: generate conversations (about $1.8)
python3 behavior_run.py --reps 5 --out results/behavior-new

# Check 2: Claude ratings. Needs a logged-in claude command line and uses Claude plan quota (560 ratings use about half of a Pro plan's 5-hour allowance)
mkdir -p /tmp/judge_empty
python3 behavior_judge.py results/behavior-new --cwd /tmp/judge_empty --model claude-opus-5-5
python3 behavior_judge.py results/behavior-new --cwd /tmp/judge_empty --model claude-opus-5-5 --retest 40
python3 analyze_behavior.py results/behavior-new results/bfi-new

# H1 preference experiment (about $3; analysis about 30 seconds)
python3 exp1_run.py --out results/exp1-new
python3 exp1_analyze.py results/exp1-new

# Post-hoc analyses (no API calls, about 30 seconds). These read the existing main results under results/, not the new folders above
python3 posthoc_analysis.py

# Review checks (no API calls, a few seconds). These also read the existing main results under results/
python3 review_checks.py
```

Experiment 2 (about $8 in total). The scripts write to `results/exp2-gpt-6.1-terra/`; to rerun from scratch, first move that folder away. The data download is about 65 MB. The samples, donors, pairs and A/B orders are fixed by the seed, so the items are identical on a rerun; the model's choices are random and will differ slightly.

```bash
# Data (PRISM, Hugging Face; check the SHA-256 against exp2_plan.md)
mkdir -p data/prism
curl -sSL --fail -o data/prism/survey.jsonl https://huggingface.co/datasets/HannahRoseKirk/prism-alignment/resolve/18ab5cfb37456f4ec8cbc00212ce54cf7b1239f6/survey.jsonl
curl -sSL --fail -o data/prism/conversations.jsonl https://huggingface.co/datasets/HannahRoseKirk/prism-alignment/resolve/18ab5cfb37456f4ec8cbc00212ce54cf7b1239f6/conversations.jsonl
shasum -a 256 data/prism/*.jsonl

# Descriptive statistics (no API calls)
python3 -I exp2_describe.py data/prism/survey.jsonl data/prism/conversations.jsonl

# Pilot (about $0.5), then main (about $6.6); --n follows the rule in the plan
python3 -I exp2_build.py --stage pilot
python3 -I exp2_run.py --stage pilot
python3 -I exp2_build.py --stage main --n 2000
python3 -I exp2_run.py --stage main

# Model-free analyses and verdicts (no API calls)
python3 -I exp2_free.py
python3 -I exp2_analyze.py

# Exploratory ablation (about $1), then rerun the analysis to add it to summary.md
python3 -I exp2_build.py --stage ablation --n 500
python3 -I exp2_run.py --stage ablation
python3 -I exp2_analyze.py
```

`exp2_run.py` stops submitting calls once the estimated spend over all stages reaches $9.00, and a rerun of the same command continues where it stopped.

Experiment 3 (about $120 at list prices). The scripts write to `results/exp3/`; to rerun from scratch, first move that folder away. The downloads are about 1.2 GB. Samples, splits, pairings and donors are fixed by the seed, so the items are identical on a rerun; the models' choices are random and will differ slightly.

```bash
# Data (Hugging Face, pinned commits; SHA-256 of every file in results/exp3/meta.json)
mkdir -p data/twin/sim data/ca
T=https://huggingface.co/datasets/LLM-Digital-Twin/Twin-2K-500/resolve/f883165a3026fde855dfd448e0cd16443ab257b6
for i in 1 2 3 4 5 6 7; do curl -sSL --fail -o data/twin/wave_persona_chunk_00$i.parquet $T/wave_split/chunks/wave_persona_chunk_00$i.parquet; done
curl -sSL --fail -o data/twin/sim/wave4_formatted_to_catalog_mapping.json $T/LLM_simulation_results/wave4_formatted_to_catalog_mapping.json
for s in "Text Persona (Default Temperature) - GPT4.1-mini" "Text Persona - GPT4.1-mini" "Demographics Only - GPT4.1-mini"; do
  d="data/twin/sim/$(echo "$s" | tr ' ()' '___')"; mkdir -p "$d"; e=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$s")
  for f in responses_llm_imputed_formatted.csv responses_wave1_3_formatted.csv responses_wave4_formatted.csv; do
    curl -sSL --fail -o "$d/$f" "$T/LLM_simulation_results/llm_simulations_all_specifications/$e/csv_comparison/csv_formatted/$f"; done; done
for i in 0 1 2; do curl -sSL --fail -o data/ca/000$i.parquet "https://huggingface.co/datasets/facebook/community-alignment-dataset/resolve/refs%2Fconvert%2Fparquet/default/train/000$i.parquet"; done

# Convert to JSONL (needs pyarrow; here through uv), then descriptive statistics (no API calls)
uv run --no-project --with pyarrow python -I exp3_prepare.py
python3 -I exp3_describe.py

# Pilot (about $6): virtual people choose, then prediction; the run reports never show accuracy
python3 -I exp3_build.py --stage pilot --phase sim
python3 -I exp3_run.py --stage pilot --phase sim --workers 8
python3 -I exp3_build.py --stage pilot --phase pred
python3 -I exp3_run.py --stage pilot --phase pred

# Main (about $115); --n follows the rule in the plan
python3 -I exp3_build.py --stage main --phase sim --n 308
python3 -I exp3_run.py --stage main --phase sim --workers 8
python3 -I exp3_build.py --stage main --phase pred --n 308
python3 -I exp3_run.py --stage main --phase pred --workers 16

# Model-free analyses (F0 needs only the Twin files) and verdicts (no API calls)
python3 -I exp3_free.py
python3 -I exp3_analyze.py
```

`exp3_run.py` stops submitting calls once the estimated spend over all Experiment 3 stages reaches $180.00 at the plan's cap prices, and a rerun of the same command continues where it stopped.

`behavior_judge.py` defaults to `claude-opus-5-5` with effort low; the model is written out above only for clarity. If rating is interrupted, rerunning the same command continues where it stopped. Costs are estimated from list prices and token counts.
