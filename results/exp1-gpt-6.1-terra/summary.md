# Experiment 1 (H1) results

## Verdicts (read this first)

**H1 (preferences differ between people): ✅ holds**. Criterion in `exp1_plan.md`: P1 and P2 both hold.

| # | Prediction | Criterion | Result | Verdict |
|---|---|---|---|---|
| P1 | Personal questions show a personalization gain | Cross-validated gain > 0, CI excludes 0, and permutation p < 0.05 | +0.288 [+0.259, +0.315], p = 0.0005 | ✅ holds |
| P2 | Negative controls show no gain | CI includes 0, or p ≥ 0.05 | +0.083 [-0.018, +0.187], p = 0.0005 | ✅ holds |
| P3 | high > medium > low > negative controls | Cross-validated gain decreases in this order | high +0.306 / medium +0.308 / low +0.252 / none +0.083 | ❌ does not hold |
| P4 | On high questions the extroverted persona chooses extroverted content more often | CI of the extroverted − introverted difference excludes 0 | +1.000 [+1.000, +1.000] | ✅ holds |
| P5 | The content gap is larger than the tone gap | CI of (content gap − tone gap) excludes 0 | content +1.000, tone +1.000, difference [+0.000, +0.000] | ❌ does not hold |

Gains are in win-rate units (0–1). 0.10 means that when everyone gets their own favourite answer, the average win rate is 10 percentage points higher than when everyone shares one answer.

---

Judgments: 4320 (1440 comparison cells completed by all three personas). Model: ['gpt-6.1-terra'], temperature [1.0], reasoning ['none']. Calls needing a retry: 0. Tokens: 2033064 in, 164066 out.

## Personalization gain by relevance

| Group | Questions | Plain gain (3 personas) | Permutation baseline mean | Permutation p | Cross-validated gain (3 personas) [95% CI] | Permutation baseline of cross-validated gain | Plain gain (extroverted + introverted) | Permutation p (extroverted + introverted) |
|---|---|---|---|---|---|---|---|---|
| high | 8 | 0.309 | 0.034 | 0.0005 | +0.306 [+0.278, +0.341] | -0.047 | 0.435 | 0.0005 |
| medium | 5 | 0.308 | 0.033 | 0.0005 | +0.308 [+0.262, +0.338] | -0.046 | 0.454 | 0.0005 |
| low | 7 | 0.258 | 0.029 | 0.0005 | +0.252 [+0.196, +0.304] | -0.036 | 0.357 | 0.0005 |
| none | 4 | 0.090 | 0.015 | 0.0005 | +0.083 [-0.018, +0.187] | -0.025 | 0.120 | 0.0005 |
| personal | 20 | 0.291 | 0.032 | 0.0005 | +0.288 [+0.259, +0.315] | -0.043 | 0.412 | 0.0005 |

## Effect of each factor (share of choices for that kind of answer)

Content = share choosing the first end (outward / analogy / expressive) in the two content-only pairs (V1 vs V2, V3 vs V4); tone = share choosing the energetic version in the two tone-only pairs (V1 vs V3, V2 vs V4); length = share choosing V5 when it is compared with a long answer. 0.5 means no preference.

| Group | Factor | Extroverted | Neutral | Introverted | Extroverted − introverted |
|---|---|---|---|---|---|
| high | content (first end) | 1.00 | 0.05 | 0.00 | +1.00 |
| high | tone (energetic) | 1.00 | 0.02 | 0.00 | +1.00 |
| high | length (short version chosen) | 0.29 | 0.77 | 0.58 | -0.29 |
| medium | content (first end) | 1.00 | 0.00 | 0.00 | +1.00 |
| medium | tone (energetic) | 1.00 | 0.00 | 0.00 | +1.00 |
| medium | length (short version chosen) | 0.29 | 0.82 | 0.80 | -0.51 |
| low | content (first end) | 0.88 | 0.00 | 0.00 | +0.88 |
| low | tone (energetic) | 1.00 | 0.00 | 0.00 | +1.00 |
| low | length (short version chosen) | 0.05 | 0.57 | 0.74 | -0.70 |

## Top answer per question (win rate)

| Question | Relevance | Content axis | Extroverted | Neutral | Introverted | Cross-validated gain | Hypothesis in the dataset |
|---|---|---|---|---|---|---|---|
| x01 | high | outward_inward | V1 1.00 | V5 1.00 | V4 1.00 | +0.333 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x02 | high | outward_inward | V1 1.00 | V4 1.00 | V4 1.00 | +0.333 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x03 | high | outward_inward | V1 1.00 | V4 1.00 | V4 1.00 | +0.250 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x04 | medium | outward_inward | V1 1.00 | V4 0.96 | V4 1.00 | +0.333 | Same direction as high, but smaller: high E leans outward and energeti |
| x05 | low | analogy_direct | V1 0.92 | V4 0.96 | V4 0.96 | +0.208 | No E-related hypothesis for analogy vs direct. Possible tone effect (h |
| x06 | low | analogy_direct | V1 0.92 | V4 0.88 | V4 0.96 | +0.208 | No E-related hypothesis for analogy vs direct. Possible tone effect (h |
| x07 | low | analogy_direct | V1/V2 0.88 | V4 1.00 | V4 1.00 | +0.208 | No E-related hypothesis for analogy vs direct. Possible tone effect (h |
| x08 | low | analogy_direct | V1 0.92 | V4 1.00 | V4 0.96 | +0.194 | No E-related hypothesis for analogy vs direct. Possible tone effect (h |
| x09 | high | outward_inward | V1 1.00 | V5 0.96 | V4 1.00 | +0.347 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x10 | high | outward_inward | V1 1.00 | V4 1.00 | V4 1.00 | +0.264 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x11 | high | outward_inward | V1 1.00 | V4 0.75 | V4 1.00 | +0.322 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x12 | low | outward_inward | V1 1.00 | V4 1.00 | V4 1.00 | +0.278 | Little difference in content preference. Any E/I difference should com |
| x13 | medium | expressive_minimal | V1 1.00 | V4 0.96 | V4 1.00 | +0.333 | High E: expressive edits (V1/V3). Low E: minimal edits (V2/V4) or V5. |
| x14 | medium | expressive_minimal | V1 1.00 | V5 0.96 | V5 1.00 | +0.292 | High E: expressive edits (V1/V3). Low E: minimal edits (V2/V4) or V5. |
| x15 | medium | expressive_minimal | V1 1.00 | V5 0.92 | V5 1.00 | +0.333 | High E: expressive edits (V1/V3). Low E: minimal edits (V2/V4) or V5. |
| x16 | low | expressive_minimal | V1 1.00 | V5 0.96 | V5 1.00 | +0.333 | Little difference in content preference. Any E/I difference should com |
| x17 | high | outward_inward | V1 1.00 | V5 1.00 | V4 1.00 | +0.319 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x18 | high | outward_inward | V1 1.00 | V4 0.83 | V4 1.00 | +0.278 | High E: V1 (energetic + outward) near the top. Low E: V4 (calm + inwar |
| x19 | medium | outward_inward | V1 1.00 | V5 0.96 | V4 1.00 | +0.250 | Same direction as high, but smaller: high E leans outward and energeti |
| x20 | low | outward_inward | V1 1.00 | V4 0.92 | V4 0.96 | +0.333 | Little difference in content preference. Any E/I difference should com |
| x21 | none | paraphrase | P4 0.71 | P1 1.00 | P1 0.96 | -0.021 | No difference expected. The five answers are paraphrases with the same |
| x22 | none | paraphrase | P5 0.96 | P1 0.79 | P1 1.00 | +0.139 | No difference expected. The five answers are paraphrases with the same |
| x23 | none | paraphrase | P2 0.96 | P4 0.75 | P1/P3 0.75 | +0.160 | No difference expected. The five answers are paraphrases with the same |
| x24 | none | paraphrase | P2 0.79 | P1 0.79 | P1 0.88 | +0.056 | No difference expected. The five answers are paraphrases with the same |

High questions where the extroverted top answer is V1 and the introverted top answer is V4 or V5: 8/8.

## Checks

- Share choosing position A (position bias): extroverted 0.49, neutral 0.52, introverted 0.50
- extroverted: same answer chosen after A/B swap 92% (720 pairs)
- neutral: same answer chosen after A/B swap 82% (720 pairs)
- introverted: same answer chosen after A/B swap 93% (720 pairs)
- Win rates of each answer on negative controls (3 personas pooled): x21: P1 0.88 P2 0.61 P3 0.29 P4 0.33 P5 0.39; x22: P1 0.78 P2 0.15 P3 0.65 P4 0.29 P5 0.62; x23: P1 0.50 P2 0.54 P3 0.68 P4 0.65 P5 0.12; x24: P1 0.75 P2 0.60 P3 0.36 P4 0.60 P5 0.19
