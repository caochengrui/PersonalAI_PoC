# Experiment 2: analyses without model calls (exp2_plan.md Section 7)

## F1. Split-half reliability of length preference

- users with >= 3 qualifying pairs in each half: 1296
- mean share of pairs where the higher-scored reply is the longer one: 0.626
- split-half Pearson r = 0.198; Spearman-Brown corrected = 0.331
- permutation p (two-sided, 10,000 shuffles) = 0.0001
- **criterion (r > 0 and p < 0.05): holds**

## F2. Rule-based baselines on the main test pairs

- test pairs: 2001; users: 702
- population share where the higher-scored reply is longer (non-test data): 0.619

| baseline | accuracy |
|---|---|
| Longer | 0.631 |
| ModelStrength | 0.672 |
| LenRuleOwn | 0.598 |
| LenRuleSwap | 0.574 |

- personal length rule, Own - Swap: +0.024 [-0.006, +0.054], sign-flip p = 0.1323 (reported, not a criterion)
