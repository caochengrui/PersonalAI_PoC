# Do People with Different Personalities Have Preferences About Responses?

**Research question**: Is a personal AI (an AI that adapts its answers to what kind of person the user is) more valuable than a general-purpose AI? If people with different personalities want different answers, adapting answers to the user makes sense; if everyone prefers the same answer, a general-purpose AI is enough. This project looks at one dimension only, extraversion, and uses a large language model to play virtual people with different levels of extraversion as simulated users.

**Hypotheses** (tested by the H1 preference experiment)
- **H1 (preferences differ between people)**: for the same question, people with different personalities want different answers most.
- **H0 (preferences are the same)**: for the same question, people with different personalities have the same preferences over answers; any personalization gain comes only from noise and is no larger than the gain after the virtual-person labels are randomly shuffled.

`exp1_plan.md` does not state H0 separately. The H0 above is the situation assumed by the plan's permutation test: within the same question, the same pair of answers, the same order and the same sample, the choices of the three virtual people are exchangeable. P1 requires rejecting H0 on personal questions; P2 requires no detectable gain on the negative controls, as a check of the noise floor. H1 holds if P1 and P2 both hold; see Section 6.

The project uses three system prompts (extroverted, neutral, introverted) plus a no-prompt control to test the extraversion of `gpt-6.1-terra`, and then uses these virtual people to test H1 (preferences differ between people).

**Scope**
- Only the 3 prompts **without backgrounds** are used. The project does not use the background versions (Maya, Daniel, Linda, Kevin), and they will not be done later because the cost is too high.

Three parts:
1. **Check 1: BFI-44 self-report.** The model fills in a personality questionnaire: **what it says about itself**.
2. **Check 2: behavioural validation.** The model chats and makes decisions in concrete scenarios: **what it actually does**.
3. **H1 preference experiment** ("Experiment 1" in the dataset). Virtual people with different personalities choose between two answers to the same question: **do they want different answers?**

"Post-hoc analysis (not pre-registered)" means analyses added after seeing the results. They are in `results/posthoc/summary.md` and `results/posthoc/review_checks.md` (added in the 2026-11-29 review) and do not change any original verdict.

**Language and design documents.** All files are in English. No Chinese text was ever sent to a model: every prompt, questionnaire, scenario, question and answer used in the experiments was in English, and so were all model outputs. `exp1_plan.md` and `exp1-preference-dataset.md` were originally written in Chinese before any data were collected and were translated into English on 2026-11-29; the SHA-256 of each Chinese original is given at the top of the file. On the same day the design documents in this folder were made consistent with what was run: `exp1-preference-dataset.md` was revised to v1.1 (design text only, data unchanged, every change listed at its end), and `exp1_plan.md` and `behavior_plan.md` received an "Amendments" section at their end (no procedure or criterion changed). The original design documents written before the experiments (the virtual-person prompt document and the behavioural-validation dataset document) are not in this folder; where the experiments differ from them, the differences are listed in Sections 3, 4 and 6.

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

**Names** (the script output uses the left column)

| In the scripts | In this README |
|---|---|
| rubric A | general rubric: the same criteria for every scenario, without `e_signal` |
| rubric B | reference rubric: choices rated against that scenario's `e_signal` |
| Check 2 prediction 1–5 | BV1–BV5. Not B1–B5, because in the design document B1–B4 are background IDs |
| H1 P1–P5 | unchanged. Note that the negative-control answers are also labelled P1–P5 |
| "A end / B end" of H1 answers | first end (outward / analogy / expressive) and second end (inward / direct / minimal) of the content axis |
| "A / B" in pairwise comparisons | position of the answer (shown first / shown second) |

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

## 7. Files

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

The `results/*/summary.md` files are raw script output. Some of their wording ("✅ supported (CI upper bound slightly above 0.5)" for BV3 and "Total: 4/5 predictions hold" in the Check 2 summary, "p = 0.0005" in the H1 summary) is corrected in this README, which takes precedence. The output text of the scripts was translated into English on 2026-11-29; the numbers are unchanged.

## 8. How to reproduce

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

`behavior_judge.py` defaults to `claude-opus-5-5` with effort low; the model is written out above only for clarity. If rating is interrupted, rerunning the same command continues where it stopped. Costs are estimated from list prices and token counts.
