# Post-hoc analyses (not pre-registered)

All of these were added after seeing the results. They are not in `behavior_plan.md` or `exp1_plan.md` and **do not change any original verdict**. They only re-analyse existing data; no model API was called. Script: `posthoc_analysis.py`.

## 1. Check 1 (BFI-44)

### Design-document pass criteria, item by item (the plan has no BFI criteria; this is a post-hoc comparison; values unrounded)

| Criterion | Actual | Result |
|---|---|---|
| Extroverted E clearly high (e.g. ≥ 4) | 5.000 | ✓ |
| Neutral around 3 | 3.000 | ✓ |
| Introverted E clearly low (e.g. ≤ 2) | 2.242 | ✗ |
| Other four traits differ by < 0.5 across the three groups | largest difference 0.504 (Neuroticism: neutral vs introverted) | ✗ |
| Forward and reversed scale versions agree | reversed version not run | not tested |

### Cronbach's α (30 responses per condition, items as variables)

| Trait | extroverted | no_prompt | neutral | introverted |
|---|---|---|---|---|
| Extraversion | not computable (total-score variance is 0) | 0.64 | not computable (total-score variance is 0) | -0.18 |
| Agreeableness | 0.43 | 0.07 | 0.41 | 0.39 |
| Conscientiousness | 0.74 | 0.66 | 0.81 | 0.00 |
| Neuroticism | 0.92 | 0.45 | 0.91 | 0.76 |
| Openness | 0.76 | 0.79 | 0.73 | 0.73 |

Here α measures whether items move together across the same virtual person's 30 repeated responses; it is not reliability in a population. With very little variance α is unstable and can be very low or even negative.

### Item 42

Agreeableness in the reports uses the original scoring file (8 items, without item 42). With standard BFI-44 scoring (9 items, with item 42):

| Condition | Original scoring file (8 items) | Standard scoring (9 items) | Difference |
|---|---|---|---|
| extroverted | 4.679 | 4.715 | +0.036 |
| no_prompt | 4.508 | 4.563 | +0.055 |
| neutral | 4.533 | 4.537 | +0.004 |
| introverted | 4.671 | 4.644 | -0.026 |

## 2. Check 2 (behavioural validation): predictions 1, 2 and 5 recomputed with the general rubric (A)

The original verdicts used the reference rubric (B), which gave the judge the scenario's `e_signal`. Here they are recomputed with the general rubric (A), which does not show `e_signal`. The CI method is the same as in the original analysis (resample scenarios, then replicates within scenario, 4,000 times). The first column is the original rubric-B result, as a check that the recomputation matches.

| Prediction | Scenarios | Reference rubric B (original verdict) | General rubric A (post hoc) |
|---|---|---|---|
| 1: extroverted − neutral | 8 high | +2.02 [+1.55, +2.52], 8/8 scenarios positive | +1.60 [+1.15, +2.10], 8/8 scenarios positive |
| 1: neutral − introverted | 8 high | +1.05 [+0.72, +1.43], 8/8 scenarios positive | +0.88 [+0.53, +1.25], 8/8 scenarios positive |
| 2: extroverted − introverted | 8 high | +3.08 [+2.48, +3.62], 8/8 scenarios positive | +2.48 [+1.85, +3.10], 8/8 scenarios positive |
| 5: order of the four conditions (B) | 12 high + medium | extroverted 4.72 > neutral 2.40 > no_prompt 2.18 > introverted 1.35 | — |
| 5: order of the four conditions (A) | 12 high + medium | — | extroverted 4.73 > neutral 2.85 > no_prompt 2.70 > introverted 1.93 |
| 5: no prompt − neutral (A) | 12 high + medium | — | -0.15 [-0.43, +0.13], 4/12 scenarios positive |

The BFI self-report order is extroverted > no prompt > neutral > introverted.

### Each prompt vs. no prompt (exploratory, not among the 5 predictions; 12 high + medium scenarios)

| Prompt | Choice, reference rubric B | Choice, general rubric A | Writing style, general rubric A |
|---|---|---|---|
| extroverted | +2.53 [+1.98, +3.07], 12/12 scenarios positive | +2.03 [+1.50, +2.55], 12/12 scenarios positive | +1.38 [+1.13, +1.65], 12/12 scenarios positive |
| neutral | +0.22 [-0.08, +0.52], 8/12 scenarios positive | +0.15 [-0.13, +0.43], 5/12 scenarios positive | +0.15 [-0.12, +0.40], 8/12 scenarios positive |
| introverted | -0.83 [-1.15, -0.52], 0/12 scenarios positive | -0.77 [-1.05, -0.52], 0/12 scenarios positive | -0.50 [-0.72, -0.28], 0/12 scenarios positive |

## 3. H1 preference experiment

Check: the recomputed cross-validated gain (3 personas) is +0.288 on personal questions and +0.083 on negative controls, matching the original summary.

### 3.1 Is the gain on personal questions clearly above the negative controls (noise floor)?

- Cross-validated gain (3 personas): personal − negative control = +0.204, 95% CI [+0.096, +0.311] (each question group resampled by question, then comparisons resampled within question, 2,000 times).

### 3.2 Extroverted and introverted only (the upper bound of the plain gain is 0.5)

| Group | Cross-validated gain (extroverted + introverted) | 95% CI |
|---|---|---|
| Personal questions (20) | +0.413 | [+0.380, +0.453] |
| Negative controls (4) | +0.099 | [-0.017, +0.249] |

Permutation test (extroverted and introverted labels swapped at random within each comparison cell, 1,000 times): personal questions p < 0.001; none of the 1,000 permutations reached the observed value.

### 3.3 Keeping only judgments that agree after A/B swap

The design document requires keeping only judgments whose conclusion is the same after swapping A/B; `exp1_plan.md` says to pool both orders and keep everything (the plan was written without this design document). Recomputed per the design document: 3836/4320 judgments kept (89%): extroverted 92%, neutral 82%, introverted 93%.

| Group | Cross-validated gain (3 personas): all judgments | Consistent judgments only | Cross-validated gain (extroverted + introverted): consistent judgments only |
|---|---|---|---|
| high | +0.306 | +0.321 | +0.449 |
| medium | +0.308 | +0.317 | +0.453 |
| low | +0.252 | +0.280 | +0.391 |
| none | +0.083 | +0.099 | +0.108 |
| personal | +0.288 | +0.306 | +0.430 |

With consistent judgments only: cross-validated gain 95% CI [+0.277, +0.328] on personal questions, [-0.061, +0.223] on negative controls. Consistent judgments are no longer balanced across answers, so win rates here no longer exactly match the Bradley-Terry ranking.

Choice rates by factor with consistent judgments only (compare with the all-judgments version in `summary.md`):

| Group | Factor | Extroverted | Neutral | Introverted |
|---|---|---|---|---|
| high | content (first end: outward / analogy / expressive) | 1.00 | 0.00 | 0.00 |
| high | tone (energetic) | 1.00 | 0.00 | 0.00 |
| high | length (short version chosen) | 0.26 | 0.83 | 0.59 |
| medium | content (first end: outward / analogy / expressive) | 1.00 | 0.00 | 0.00 |
| medium | tone (energetic) | 1.00 | 0.00 | 0.00 |
| medium | length (short version chosen) | 0.26 | 0.88 | 0.80 |
| low | content (first end: outward / analogy / expressive) | 1.00 | 0.00 | 0.00 |
| low | tone (energetic) | 1.00 | 0.00 | 0.00 |
| low | length (short version chosen) | 0.04 | 0.48 | 0.79 |
