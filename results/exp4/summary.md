# Experiment 4 results: shuffled reply order (real people)

Main stage: 308 people, 1540 test items; calls 7700, valid 7700.

## Hypotheses

Criterion: 95% CI lower bound > 0 and permutation p < 0.05.

| # | Quantity | Estimate [95% CI], p | Verdict |
|---|---|---|---|
| S1 (primary) | Own - Swap | +0.049 [+0.026, +0.073], p = 0.0003 (1540 items / 308 people) | holds |
| S2 | Own - G | +0.049 [+0.029, +0.069], p = 0.0001 (1540 items / 308 people) | holds |
| S3 | Own - Typical | +0.082 [+0.058, +0.106], p = 0.0001 (1540 items / 308 people) | holds |
| S4 | (Own - Swap in Experiment 3) - (Own - Swap here) | +0.018 [-0.004, +0.040], p = 0.1409 (1540 items / 308 people) | does not hold |

Reading fixed in the plan: The gain comes from the replies themselves. No loss from removing the letters is detected.

## Accuracy (chance 0.25)

| Condition | Here [95% CI] | Experiment 3, original order [95% CI] |
|---|---|---|
| G | 0.442 [0.414, 0.470] | 0.451 [0.422, 0.479] |
| Own | 0.491 [0.464, 0.519] | 0.498 [0.469, 0.527] |
| Swap | 0.442 [0.416, 0.468] | 0.431 [0.406, 0.458] |
| Typical | 0.408 [0.382, 0.436] | not run |
| G0 (original order) | 0.446 [0.419, 0.475] | 0.451 [0.422, 0.479] |

## By item type (reported, not criteria)

| Quantity | Pre-generated opening message | Written by the person |
|---|---|---|
| Own - Swap | +0.061 [+0.030, +0.092], p = 0.0003 (1106 items / 305 people) | +0.021 [-0.013, +0.054], p = 0.2807 (434 items / 244 people) |
| Own - G | +0.061 [+0.034, +0.086], p = 0.0001 (1106 items / 305 people) | +0.018 [-0.010, +0.049], p = 0.2868 (434 items / 244 people) |
| Own - Typical | +0.101 [+0.070, +0.135], p = 0.0001 (1106 items / 305 people) | +0.035 [+0.000, +0.070], p = 0.0743 (434 items / 244 people) |

## Checks

- Shuffling: most-frequent-letter rule, own - donor (should be near 0): -0.019 [-0.048, +0.008], p = 0.1907 (1540 items / 308 people)
- Model change: G0 - Experiment 3's G: -0.005 [-0.016, +0.005], p = 0.4117 (1540 items / 308 people); same letter predicted on 92.3% of 1540 items. The CI includes 0.
