# Experiment 3: analyses without model calls (exp3_plan.md Section 7)

## F0. Validation of the agents (Twin-2K-500 published GPT-4.1-mini simulations)

Columns used: 126 of 126 mapped wave-4 answer columns (the rest have no spread). Item accuracy = 1 - |answer - truth| / range; truth = wave-4 answer.

| Agent | People | Accuracy (mean over people) [95% CI] | Column-level mean | Normalized: mean of per-person agent/retest [95% CI] | Ratio of means |
|---|---|---|---|---|---|
| Human retest (waves 1-3 vs wave 4) | 2058 | 0.836 [0.834, 0.839] | 0.831 | 1 | 1 |
| Text Persona (Default Temperature) | 2058 | 0.719 [0.716, 0.721] | 0.730 | 0.862 [0.858, 0.865] | 0.859 |
| Text Persona | 2058 | 0.723 [0.720, 0.726] | 0.734 | 0.867 [0.864, 0.870] | 0.864 |
| Demographics Only | 2058 | 0.674 [0.671, 0.677] | 0.690 | 0.810 [0.806, 0.815] | 0.806 |

Demographic baseline gap (Text Persona (Default Temperature) - Demographics Only, paired by person): +0.045 [+0.041, +0.049], p = 0.0001.

Published summary for Text Persona (Default Temperature) (`mad_accuracy_summary.xlsx`, task level): retest 0.817, agent 0.712, random 0.592; column level: 0.827, 0.717, 0.565. Differences from the table above come from the accuracy definition (range and averaging).

## F1. Stability of a personal trait: choosing the longest reply (split-half, odd vs even items)

| People | n | Mean share choosing the longest reply | r between halves | Spearman-Brown | permutation p |
|---|---|---|---|---|---|
| real | 308 | 0.271 | 0.133 | 0.235 | 0.0200 |
| virtual | 308 | 0.274 | 0.245 | 0.393 | 0.0002 |

Virtual r - real r: +0.112 [-0.036, +0.253] (bootstrap over pairs).

## F2. Rule baselines on the test items

| People | Position | Longest | Personal length rule (Own) | Personal length rule (Swap) | Own - Swap of the rule [95% CI], p |
|---|---|---|---|---|---|
| real (most common position D) | 0.335 [0.308, 0.362] | 0.255 [0.233, 0.278] | 0.306 [0.279, 0.333] | 0.294 [0.269, 0.319] | +0.012 [-0.016, +0.039], p = 0.4248 (1540 items / 308 people) |
| virtual (most common position A) | 0.433 [0.406, 0.460] | 0.269 [0.245, 0.292] | 0.382 [0.357, 0.410] | 0.358 [0.331, 0.386] | +0.025 [-0.008, +0.058], p = 0.1538 (1540 items / 308 people) |

## F3. Describing the virtual people's choices

| People | A | B | C | D | Chose the longest reply | SD across people of that share |
|---|---|---|---|---|---|---|
| real | 0.321 | 0.167 | 0.170 | 0.342 | 0.271 | 0.107 |
| virtual | 0.420 | 0.181 | 0.095 | 0.304 | 0.273 | 0.112 |

Item-level agreement between each virtual person and their paired real person, same items: 0.404 [0.390, 0.418] (chance 0.25).

For comparison, agreement between the G prediction and the real person on test items: 0.451 [0.423, 0.481].

