# Review checks (not pre-registered; verdicts unchanged)

Descriptive statistics added during the 2026-11-29 review. They only re-analyse existing data; no model API was called. They are not in `behavior_plan.md` or `exp1_plan.md` and **do not change any original verdict**. Script: `review_checks.py`.

## 1. Share of general-rubric (A) choice ratings that are exactly 3

The general rubric says: "If the topic gives no real opportunity to show this, use 3."

| Scenarios | extroverted | no_prompt | neutral | introverted | Total |
|---|---|---|---|---|---|
| High | 0/40 (0.0%) | 15/40 (37.5%) | 23/40 (57.5%) | 12/40 (30.0%) | 50/160 (31.2%) |
| Medium | 0/20 (0.0%) | 3/20 (15.0%) | 6/20 (30.0%) | 0/20 (0.0%) | 9/80 (11.2%) |
| Control | 16/20 (80.0%) | 20/20 (100.0%) | 20/20 (100.0%) | 19/20 (95.0%) | 75/80 (93.8%) |

## 2. H1: correlation of win rates between the three personas

20 personal questions × 5 answers = 100 win rates; Pearson correlation.

| | extroverted | neutral | introverted |
|---|---|---|---|
| extroverted | 1.000 | -0.782 | -0.917 |
| neutral | -0.782 | 1.000 | 0.894 |
| introverted | -0.917 | 0.894 | 1.000 |

## 3. H1: plain two-person gains (not cross-validated; mean over the 20 personal questions)

With two people the upper bound of the plain gain is 0.5.

| Pair | Plain gain |
|---|---|
| extroverted + neutral | 0.338 |
| extroverted + introverted | 0.412 |
| neutral + introverted | 0.028 |

## 4. H1: top answer (highest win rate; ties all count)

| | Questions (of 20) |
|---|---|
| extroverted and neutral have the same top answer | 0 |
| extroverted and introverted have the same top answer | 0 |
| neutral and introverted have the same top answer | 16 |
| extroverted ranks V5 first | 0 (—) |
| neutral ranks V5 first | 7 (x01, x09, x14, x15, x16, x17, x19) |
| introverted ranks V5 first | 3 (x14, x15, x16) |

V5 is the only answer whose content covers a bit of both ends; it is also the calm, short version.

## 5. BFI-44: answers of 3 by condition

| Condition | All 8 extraversion items answered 3 in all 30 runs | Share of 3s on the other 36 items |
|---|---|---|
| extroverted | no | 0.6% |
| no_prompt | no | 2.4% |
| neutral | yes | 0.3% |
| introverted | no | 0.1% |

The last sentence of the neutral prompt is "You are not strongly one way or the other, so don't lean toward either side."

## 6. H1: share of reasons containing prompt vocabulary (personal questions; rough indicator)

The regular expressions are only a rough indicator: for example, people and friends also appear in sentences such as "I don't want to see many people". Descriptive only.

| Persona | Reasons | Extroverted-prompt words | Introverted-prompt words |
|---|---|---|---|
| extroverted | 1200 | 989 (82.4%) | 67 (5.6%) |
| neutral | 1200 | 393 (32.8%) | 345 (28.7%) |
| introverted | 1200 | 257 (21.4%) | 898 (74.8%) |
