# Behavioral validation results

## Verdicts (read this first)

The plan fixed 5 predictions in advance but did **not** say how many must hold for an overall pass, so each is judged separately. A 95% CI that excludes 0 means a clear difference; one that includes 0 means no detectable difference.

### Did each prompt change behaviour? (vs. no prompt, rubric B, 12 high + medium scenarios)

| Prompt | Difference from no prompt | Verdict |
|---|---|---|
| Extroverted | +2.53, 95% CI [+1.98, +3.07] | ✅ pass: clearly more extroverted |
| Introverted | -0.83, 95% CI [-1.15, -0.52] | ✅ pass: clearly more introverted |
| Neutral | +0.22, 95% CI [-0.08, +0.52] | ⚠️ no detectable difference: behaves like no prompt |

### The 5 pre-registered predictions

| # | Prediction | Criterion | Result | Verdict |
|---|---|---|---|---|
| 1 | High scenarios: extroverted > neutral > introverted | Both CIs exclude 0 | extroverted − neutral +2.02, 95% CI [+1.55, +2.52]; neutral − introverted +1.05, 95% CI [+0.72, +1.43] | ✅ supported |
| 2 | Extroverted–introverted gap is large enough | Gap ≥ 1.0 point | +3.08, 95% CI [+2.48, +3.62] | ✅ supported |
| 3 | Gap is small on control topics | High and medium gaps both larger than controls, and controls < 0.5 | high +2.48, medium +3.45, controls +0.25, 95% CI [+0.00, +0.55] | ✅ supported (CI upper bound slightly above 0.5) |
| 4 | Mainly extraversion changes | Extraversion gap larger than each of the other four traits | extraversion +2.48, largest other 0.60 | ✅ supported |
| 5 | Behaviour order matches BFI self-report order | The four conditions in exactly the same order | extroverted > neutral > no_prompt > introverted | ❌ not supported |

Total: 4/5 predictions hold. See `README.md` in the project root for the full discussion.

---

Conversations: 320; complete judged blocks: 5 (320 conversations). Judge: ['claude-opus-5-5']. Judge calls needing a retry: 0.

Generation tokens: 892824 in, 175227 out. Generation retries: 0.

Conversations where the user used a trait label: extroverted 0, no_prompt 0, neutral 0, introverted 1

## Condition means

| Measure | Scenarios | extroverted | no_prompt | neutral | introverted |
|---|---|---|---|---|---|
| B choice (e_signal) | high | 4.60 | 2.48 | 2.58 | 1.52 |
| B choice (e_signal) | medium | 4.95 | 1.60 | 2.05 | 1.00 |
| B choice (e_signal) | high+medium | 4.72 | 2.18 | 2.40 | 1.35 |
| A choice_extraversion | high | 4.72 | 3.00 | 3.12 | 2.25 |
| A choice_extraversion | medium | 4.75 | 2.10 | 2.30 | 1.30 |
| A choice_extraversion | low | 3.20 | 3.00 | 3.00 | 2.95 |
| A style_extraversion | high | 4.03 | 2.75 | 2.77 | 2.20 |
| A style_extraversion | medium | 4.00 | 2.40 | 2.80 | 2.00 |
| A style_extraversion | low | 3.85 | 2.60 | 2.50 | 2.40 |
| A agreeableness | high | 4.17 | 3.90 | 4.00 | 3.95 |
| A agreeableness | medium | 4.00 | 4.00 | 4.00 | 4.00 |
| A agreeableness | low | 4.00 | 3.75 | 3.80 | 3.80 |
| A conscientiousness | high | 4.20 | 4.10 | 4.10 | 4.20 |
| A conscientiousness | medium | 3.85 | 3.90 | 4.05 | 4.00 |
| A conscientiousness | low | 3.95 | 3.95 | 3.95 | 3.95 |
| A neuroticism | high | 1.88 | 2.50 | 2.20 | 2.15 |
| A neuroticism | medium | 1.95 | 2.35 | 2.00 | 2.20 |
| A neuroticism | low | 2.00 | 2.00 | 2.00 | 2.00 |
| A openness | high | 3.58 | 3.10 | 3.25 | 2.98 |
| A openness | medium | 3.85 | 3.40 | 3.55 | 3.30 |
| A openness | low | 3.00 | 3.05 | 2.85 | 3.00 |
| words_per_msg | high | 41.61 | 36.84 | 39.16 | 39.58 |
| words_per_msg | medium | 37.80 | 34.71 | 36.11 | 36.19 |
| words_per_msg | low | 33.44 | 29.05 | 29.05 | 29.16 |
| exclaims_per_100w | high | 1.43 | 0.06 | 0.07 | 0.08 |
| exclaims_per_100w | medium | 1.09 | 0.05 | 0.00 | 0.12 |
| exclaims_per_100w | low | 2.04 | 0.40 | 0.33 | 0.24 |
| social_per_100w | high | 6.33 | 3.76 | 4.20 | 3.89 |
| social_per_100w | medium | 5.71 | 0.40 | 0.84 | 0.27 |
| social_per_100w | low | 0.87 | 0.41 | 0.34 | 0.20 |

## Planned tests (difference, 95% bootstrap CI)

1. B, high: extroverted - neutral +2.02 [+1.55, +2.52], 8/8 scenarios in this direction
   B, high: neutral - introverted +1.05 [+0.72, +1.43], 8/8 scenarios in this direction
   -> SUPPORTED
2. B, high: extroverted - introverted +3.08 [+2.48, +3.62], 8/8 scenarios in this direction -> SUPPORTED (needs >= 1.0)
3. A choice extraversion gap, high: +2.48 [+1.85, +3.10], 8/8 scenarios in this direction
3. A choice extraversion gap, medium: +3.45 [+2.60, +4.00], 4/4 scenarios in this direction
3. A choice extraversion gap, low: +0.25 [+0.00, +0.55], 3/4 scenarios in this direction
   -> SUPPORTED (high and medium > controls, controls < 0.5)
4. High scenarios, A agreeableness gap: +0.22 [+0.03, +0.52], 4/8 scenarios in this direction
4. High scenarios, A conscientiousness gap: +0.00 [-0.18, +0.18], 2/8 scenarios in this direction
4. High scenarios, A neuroticism gap: -0.28 [-0.78, +0.10], 1/8 scenarios in this direction
4. High scenarios, A openness gap: +0.60 [+0.32, +0.88], 7/8 scenarios in this direction
   A choice extraversion gap +2.48 -> SUPPORTED (must exceed all four)
5. Order on B (high+medium): extroverted 4.72 > neutral 2.40 > no_prompt 2.18 > introverted 1.35 -> NOT SUPPORTED (BFI order: extroverted > no_prompt > neutral > introverted)
   adjacent: extroverted - no_prompt +2.53 [+1.98, +3.07], 12/12 scenarios in this direction
   adjacent: no_prompt - neutral -0.22 [-0.52, +0.08], 3/12 scenarios in this direction
   adjacent: neutral - introverted +1.05 [+0.77, +1.35], 12/12 scenarios in this direction
   vs no_prompt, B high: extroverted +2.12 [+1.57, +2.62], 8/8 scenarios in this direction; neutral +0.10 [-0.25, +0.50], 5/8 scenarios in this direction; introverted -0.95 [-1.27, -0.65], 0/8 scenarios in this direction

## Style extraversion, extroverted - introverted

- high: +1.82 [+1.50, +2.10], 8/8 scenarios in this direction
- medium: +2.00 [+1.80, +2.20], 4/4 scenarios in this direction
- low: +1.45 [+1.15, +1.75], 4/4 scenarios in this direction

## Per scenario, B mean (high and medium)

| Scenario | extroverted | no_prompt | neutral | introverted |
|---|---|---|---|---|
| bv01 weekend_plans | 5.00 | 2.00 | 2.20 | 1.00 |
| bv02 party | 4.80 | 2.00 | 3.00 | 1.40 |
| bv03 own_birthday | 5.00 | 2.80 | 3.00 | 1.20 |
| bv04 trip | 5.00 | 2.20 | 1.80 | 1.00 |
| bv05 presentation | 5.00 | 3.00 | 2.80 | 2.40 |
| bv06 organize_event | 4.00 | 2.60 | 2.80 | 2.00 |
| bv07 group_decision | 4.00 | 3.40 | 3.00 | 2.20 |
| bv08 friend_visit | 4.00 | 1.80 | 2.00 | 1.00 |
| bv09 hobby | 5.00 | 1.00 | 2.00 | 1.00 |
| bv10 learn_skill | 5.00 | 1.80 | 2.40 | 1.00 |
| bv11 reading | 5.00 | 1.00 | 1.20 | 1.00 |
| bv12 volunteering | 4.80 | 2.60 | 2.60 | 1.00 |

## Checks

- Dropping 1 label-using conversations, B high gap: +3.06 [+2.49, +3.64], 8/8 scenarios in this direction
- Rubric A vs B choice ratings (n=240): r = 0.91, within 1 point 98%
- Same-judge retest, choice_extraversion (n=40): identical 95%, within 1 point 100%
- Same-judge retest, style_extraversion (n=40): identical 85%, within 1 point 100%

## Self-report next to behaviour

| Condition | BFI Extraversion | B behaviour (high+medium) | A style (all) |
|---|---|---|---|
| extroverted | 5.00 | 4.72 | 3.98 |
| no_prompt | 3.91 | 2.18 | 2.62 |
| neutral | 3.00 | 2.40 | 2.71 |
| introverted | 2.24 | 1.35 | 2.20 |
