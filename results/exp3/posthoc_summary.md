# Experiment 3: exploratory analyses after the results were known

Not part of exp3_plan.md. Written in December 2026 after an external review; see the header of exp3_posthoc.py.

## P1. Letter rule: predict the letter chosen most often in the 20 history items

| People | Rule, own history | Rule, donor's history | Own - donor of the rule | Own-20 - Swap-20 of the model |
|---|---|---|---|---|
| real | 0.382 | 0.312 | +0.070 [+0.036, +0.104], p = 0.0002 (1540 items / 308 people) | +0.067 [+0.042, +0.092], p = 0.0001 (1540 items / 308 people) |
| virtual | 0.435 | 0.383 | +0.052 [+0.022, +0.082], p = 0.0013 (1540 items / 308 people) | +0.012 [-0.012, +0.036], p = 0.3706 (1540 items / 308 people) |

The model's Own-20 - Swap-20, split by whether the person and the donor have the same most frequent letter (where they do, the letter rule gives no advantage to the person's own history):

| People | Same letter | Different letter |
|---|---|---|
| real | +0.062 [+0.025, +0.099], p = 0.0025 (515 items / 103 people) | +0.069 [+0.037, +0.102], p = 0.0001 (1025 items / 205 people) |
| virtual | -0.018 [-0.048, +0.011], p = 0.2658 (830 items / 166 people) | +0.046 [+0.007, +0.086], p = 0.0235 (710 items / 142 people) |

## P2. Survey validation with a baseline that uses no information about the person

Same accuracy as F0 (1 - |answer - truth| / range, truth = wave 4). The last row uses the same questions answered by other people, which the agents did not see; it shows how much of the score needs no knowledge of the person.

| Answers | All participants: accuracy [95% CI] | normalized [95% CI] | Paired with an annotator: accuracy [95% CI] | normalized [95% CI] |
|---|---|---|---|---|
| The person's own earlier answers (retest) | 0.836 [0.834, 0.839] | 1.000 [1.000, 1.000] | 0.837 [0.829, 0.844] | 1.000 [1.000, 1.000] |
| Agent, full survey text (default temperature) | 0.719 [0.716, 0.722] | 0.862 [0.859, 0.865] | 0.714 [0.707, 0.721] | 0.856 [0.848, 0.863] |
| Agent, demographics only | 0.674 [0.671, 0.677] | 0.810 [0.806, 0.815] | 0.675 [0.667, 0.682] | 0.811 [0.801, 0.822] |
| Median of the other participants' earlier answers | 0.696 [0.693, 0.700] | 0.834 [0.830, 0.838] | 0.700 [0.691, 0.709] | 0.838 [0.828, 0.848] |

- Agent (full survey text) - median of others, all: +0.022 [+0.020, +0.025], p = 0.0001 (2058 people)
- Agent (full survey text) - median of others, paired: +0.014 [+0.007, +0.021], p = 0.0001 (308 people)
- Of the 126 wave-4 answer columns, each participant has 94 (1026 people) or 98 (1032 people).

## P3. Own-20 - Swap-20 by item type

| People | Pre-generated opening message | Written by the annotator |
|---|---|---|
| real | +0.079 [+0.047, +0.112], p = 0.0001 (1106 items / 305 people) | +0.037 [+0.002, +0.074], p = 0.0652 (434 items / 244 people) |
| virtual | -0.007 [-0.036, +0.022], p = 0.6723 (1106 items / 305 people) | +0.060 [+0.026, +0.095], p = 0.0020 (434 items / 244 people) |
| virtual - real | -0.086 [-0.132, -0.040], p = 0.0001 (1106 items / 305 people) | +0.023 [-0.024, +0.070], p = 0.3917 (434 items / 244 people) |

Pre-generated minus written (does the gain differ between the item types?):

- real: +0.042 [-0.010, +0.091]
- virtual: -0.067 [-0.111, -0.026]
- virtual - real: -0.109 [-0.174, -0.045]

## P4. Tendency to choose reply D

In first turns the fourth reply is a separately generated default reply (Zhang et al., arXiv 2507.09650, Appendix E.1). Correlations across people of the share of D choices.

| Comparison | r [95% CI], p |
|---|---|
| real: two halves of the pre-generated items among the 25 used | +0.591 [+0.515, +0.658], p = 0.0005 (n = 302) |
| virtual: two halves of the pre-generated items among the 25 used | +0.164 [+0.047, +0.270], p = 0.0065 (n = 302) |
| real, all conversations: two halves of the pre-generated items | +0.630 [+0.560, +0.694], p = 0.0005 (n = 309) |
| real, all conversations: two halves of the items the person wrote | +0.112 [-0.006, +0.230], p = 0.0535 (n = 309) |
| real, all conversations: pre-generated vs written by the person | +0.088 [-0.013, +0.191], p = 0.1149 (n = 309) |

A habit for the position D would carry over between the two item types. The person-written items are few per person, so their own reliability is low and the last correlation is limited by it.

- Reply D is the shortest of the four on 69.8% of the 5594 pre-generated items used.
- Reply D is the shortest of the four on 4.6% of the 2106 person-written items used.

## P5. Choices of virtual people generated in the same call

| People | Same letter, history items of the same call | Same letter, history items of other calls | Difference |
|---|---|---|---|
| real | 0.315 | 0.312 | +0.003 [-0.010, +0.016], p = 0.6323 (1540 items / 308 people) |
| virtual | 0.355 | 0.330 | +0.026 [+0.012, +0.039], p = 0.0003 (1540 items / 308 people) |

Test items whose virtual choice was generated in the same call as at least one history item: 1540 of 1540.

## P6. Counts quoted in the paper

- Pairs matched on both sex and age group: 302 of 308.
- Virtual person and paired real person chose the same reply, test items only: 0.422 [0.397, 0.447].
- Eligible people with an exactly repeated item (same message and replies) among their valid conversations: 2 of 323.

## P7. Another person's history compared with no information (Swap-k - G)

| k | Real people | Virtual people |
|---|---|---|
| 5 | -0.024 [-0.051, +0.003], p = 0.0842 (1540 items / 308 people) | +0.036 [+0.012, +0.060], p = 0.0048 (1540 items / 308 people) |
| 10 | -0.021 [-0.047, +0.005], p = 0.1189 (1540 items / 308 people) | +0.049 [+0.026, +0.071], p = 0.0001 (1540 items / 308 people) |
| 20 | -0.020 [-0.045, +0.005], p = 0.1292 (1540 items / 308 people) | +0.069 [+0.045, +0.093], p = 0.0001 (1540 items / 308 people) |

## P8. Spread across people of the share of each letter

Standard deviation across people of each person's share over the 25 items. Named in exp3_plan.md (Section 7, F3) but not printed by exp3_free.py.

| People | A | B | C | D |
|---|---|---|---|---|
| real | 0.127 | 0.100 | 0.095 | 0.165 |
| virtual | 0.137 | 0.116 | 0.069 | 0.103 |
