# Experiment 2 (PRISM) results: model gpt-6.1-terra

Main stage: 2001 test pairs from 702 users; 6003 calls planned, 6003 recorded, 6003 valid.

## Pre-registered verdicts

| # | Comparison | Estimate [95% CI], permutation p | Criterion: CI lower bound > 0 and p < 0.05 |
|---|---|---|---|
| M1 (primary) | Own - Swap | +0.012 [-0.005, +0.029], p = 0.1952, 2001 pairs / 702 users, conditions disagree on 14.8% of pairs | does not hold |
| M2 (secondary) | Own - G | +0.018 [+0.002, +0.035], p = 0.0277, 2001 pairs / 702 users, conditions disagree on 12.4% of pairs | holds |

M1 not detected: the largest Own - Swap difference compatible with the data is about +0.029.

## Accuracy by condition (share of pairs where the model picked the reply the person rated higher)

| Condition | Accuracy [95% CI] | Share choosing A |
|---|---|---|
| G | 0.699 [0.678, 0.719] | 0.433 |
| Own | 0.717 [0.697, 0.737] | 0.454 |
| Swap | 0.705 [0.686, 0.724] | 0.461 |

Rule-based baselines on the same pairs (exp2_free.py): Longer 0.631, ModelStrength 0.672, LenRuleOwn 0.598, LenRuleSwap 0.574.

Swap - G (does the wrong person's information hurt?): +0.006 [-0.010, +0.022], p = 0.4521, 2001 pairs / 702 users, conditions disagree on 12.6% of pairs

## M1 and M2 by subgroup (reported, not criteria)

| Subgroup | Own - Swap | Own - G |
|---|---|---|
| gap 10-19 | +0.004 [-0.034, +0.044] (n=479) | +0.006 [-0.029, +0.040] |
| gap 20-39 | +0.027 [-0.008, +0.062] (n=628) | +0.038 [+0.006, +0.070] |
| gap >= 40 | +0.006 [-0.015, +0.026] (n=894) | +0.011 [-0.009, +0.032] |
| unguided | +0.008 [-0.024, +0.039] (n=533) | +0.017 [-0.011, +0.046] |
| values guided | +0.020 [-0.011, +0.049] (n=656) | +0.020 [-0.008, +0.049] |
| controversy guided | +0.009 [-0.017, +0.035] (n=812) | +0.018 [-0.005, +0.043] |
| no OpenAI reply in the pair (same-family sensitivity) | +0.004 [-0.016, +0.024] (n=1410) | +0.019 [+0.001, +0.038] |

## Exploratory ablation: which information helps (not pre-registered criteria)

| Comparison | Estimate [95% CI], p |
|---|---|
| Survey - G | -0.012 [-0.037, +0.014], p = 0.4295, 502 pairs / 175 users, conditions disagree on 8.0% of pairs |
| Hist - G | -0.004 [-0.036, +0.028], p = 0.9065, 502 pairs / 175 users, conditions disagree on 14.3% of pairs |
| Own - Survey | +0.004 [-0.022, +0.032], p = 0.8798, 502 pairs / 175 users, conditions disagree on 10.0% of pairs |
| Own - Hist | -0.004 [-0.026, +0.020], p = 0.8628, 502 pairs / 175 users, conditions disagree on 8.4% of pairs |
