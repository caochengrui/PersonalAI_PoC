# Experiment 3 results: real people (Community Alignment) vs virtual people (Twin-2K-500 agents)

Main stage: 308 people, 1540 test items; prediction calls planned 20020, recorded 20020, valid 20020. Test items without a virtual choice: 0.

## Pre-registered verdicts

Criterion: 95% CI lower bound > 0 and permutation p < 0.05.

| # | Quantity | Real people | Verdict | Virtual people | Verdict | Conclusions agree? | Virtual - real [95% CI], p | Magnitudes differ? |
|---|---|---|---|---|---|---|---|---|
| H1 / V1 (primary) | gain(20) - gain(5) = (Own-20 - Swap-20) - (Own-5 - Swap-5) | +0.026 [-0.003, +0.055], p = 0.0829 (1540 items / 308 people) | does not hold | -0.003 [-0.034, +0.029], p = 0.8997 (1540 items / 308 people) | does not hold | yes | -0.029 [-0.073, +0.014], p = 0.2067 | no |
| H2 / V2 | gain(20) = Own-20 - Swap-20 | +0.067 [+0.042, +0.091], p = 0.0001 (1540 items / 308 people) | holds | +0.012 [-0.012, +0.035], p = 0.3667 (1540 items / 308 people) | does not hold | no | -0.055 [-0.092, -0.020], p = 0.0029 | yes |
| H3 / V3 | Own-20 - G | +0.047 [+0.025, +0.069], p = 0.0002 (1540 items / 308 people) | holds | +0.081 [+0.055, +0.107], p = 0.0001 (1540 items / 308 people) | holds | yes | +0.034 [+0.001, +0.067], p = 0.0546 | yes |
- real, gain(20) - gain(5) = (Own-20 - Swap-20) - (Own-5 - Swap-5): not detected; the largest value compatible with the data is about +0.055.
- virtual, gain(20) - gain(5) = (Own-20 - Swap-20) - (Own-5 - Swap-5): not detected; the largest value compatible with the data is about +0.029.
- virtual, gain(20) = Own-20 - Swap-20: not detected; the largest value compatible with the data is about +0.035.

## Accuracy curves (share of test items where the predicted reply is the one the person chose; chance 0.25)

| Condition | k | Real people [95% CI] | Virtual people [95% CI] |
|---|---|---|---|
| G | 0 | 0.451 [0.421, 0.480] | 0.499 [0.473, 0.525] |
| Own | 5 | 0.468 [0.440, 0.495] | 0.549 [0.523, 0.575] |
| Swap | 5 | 0.427 [0.400, 0.455] | 0.535 [0.511, 0.560] |
| Own | 10 | 0.487 [0.460, 0.514] | 0.576 [0.551, 0.601] |
| Swap | 10 | 0.431 [0.403, 0.459] | 0.548 [0.524, 0.572] |
| Own | 20 | 0.498 [0.469, 0.527] | 0.580 [0.555, 0.605] |
| Swap | 20 | 0.431 [0.405, 0.457] | 0.568 [0.543, 0.594] |

## Personal gain and gain over G at each k (reported, not criteria)

| k | Real: Own - Swap | Real: Own - G | Virtual: Own - Swap | Virtual: Own - G |
|---|---|---|---|---|
| 5 | +0.041 [+0.012, +0.069], p = 0.006 | +0.017 [-0.009, +0.043], p = 0.213 | +0.014 [-0.011, +0.040], p = 0.312 | +0.050 [+0.026, +0.074], p = 0.000 |
| 10 | +0.056 [+0.030, +0.083], p = 0.000 | +0.036 [+0.012, +0.060], p = 0.004 | +0.028 [+0.006, +0.051], p = 0.023 | +0.077 [+0.053, +0.101], p = 0.000 |
| 20 | +0.067 [+0.042, +0.092], p = 0.000 | +0.047 [+0.024, +0.069], p = 0.000 | +0.012 [-0.012, +0.036], p = 0.368 | +0.081 [+0.055, +0.106], p = 0.000 |

## Sensitivity: test items with a pre-generated opening message only

| Quantity | Real people | Virtual people | Virtual - real |
|---|---|---|---|
| gain(20) - gain(5) = (Own-20 - Swap-20) - (Own-5 - Swap-5) | +0.024 [-0.011, +0.060], p = 0.2093 (1106 items / 305 people) | -0.013 [-0.051, +0.024], p = 0.5525 (1106 items / 305 people) | -0.036 [-0.088, +0.018], p = 0.1845 (1106 items / 305 people) |
| gain(20) = Own-20 - Swap-20 | +0.079 [+0.046, +0.112], p = 0.0001 (1106 items / 305 people) | -0.007 [-0.036, +0.021], p = 0.6672 (1106 items / 305 people) | -0.086 [-0.130, -0.040], p = 0.0005 (1106 items / 305 people) |
| Own-20 - G | +0.051 [+0.023, +0.079], p = 0.0006 (1106 items / 305 people) | +0.086 [+0.054, +0.118], p = 0.0001 (1106 items / 305 people) | +0.035 [-0.007, +0.077], p = 0.1070 (1106 items / 305 people) |
