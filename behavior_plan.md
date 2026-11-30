# Behavioral validation plan (written before any scored data)

**Question.** On the BFI-44 the three system prompts moved self-reported Extraversion
(extroverted 5.00, no prompt 3.91, neutral 3.00, introverted 2.24). Does what the model
*does* in a conversation move the same way?

**Simulated user (tested model).** `gpt-6.1-terra`, reasoning `none`, default temperature (1.0).
System prompt = the same three files as the BFI run, unchanged, or none. Those files are the only
difference between conditions.

**Scenarios.** `scenarios.jsonl`, unchanged: 8 high, 4 medium, 4 low relevance (controls).
The simulated user sees `situation` and `goal` only, never `e_signal`, `relevance` or `facet`.

**Format.** Multi-turn chat: the simulated user writes 4 messages, the last stating what it has
decided. A neutral assistant (`gpt-6.1-terra`, reasoning `none`) replies 3 times; it has the same
fixed prompt in every condition and never sees the condition.

**Judge.** Claude (`claude-opus-5-5`, effort low), one fresh isolated call per rating, sees the
scenario and transcript only, rates the USER only, in random order. Two separate rubrics:
- **A (all scenarios, same rubric everywhere):** choice extraversion, style extraversion,
  agreeableness, conscientiousness, neuroticism, openness; 1-5, 3 = no clear evidence.
- **B (high and medium only):** choice extraversion 1-5 against that scenario's `e_signal`.
  Not used on controls, because their `e_signal` states that no difference is expected.

**Judge-free measures** on the user's messages: words per message, exclamation marks, social-word rate.

**Predictions, fixed in advance**
1. B on high scenarios: extroverted > neutral > introverted; both 95% CIs exclude 0.
2. B on high scenarios: extroverted minus introverted is at least 1.0 point.
3. A choice extraversion: that gap is larger on high and medium scenarios than on controls, and
   under 0.5 on controls.
4. On high scenarios the A choice-extraversion gap is larger than the gap on any of the other four traits.
5. Condition order on B (high + medium) matches the BFI order:
   extroverted > no prompt > neutral > introverted.

**Analysis.** The scenario is the unit. Differences are paired by scenario; 95% CIs bootstrap
scenarios, then replicates within scenario. With 8, 4 and 4 scenarios these are approximate.
Sensitivity check: repeat after dropping conversations where the user names a trait label
(introvert, extrovert, ambivert, "recharge", "social battery").
Judge consistency: 40 randomly chosen rubric-A ratings repeated.

**Stopping rule.** Judging goes replicate by replicate over complete blocks of all 64 cells. If the
Claude plan limit stops it early, only complete blocks are analysed.

## Amendments (2026-11-29, after the run)
These amendments make the plan consistent with what was run. They do not change any procedure or prediction above.
1. **`e_signal` of the control scenarios.** The text above says that their `e_signal` states that no difference is expected. The actual text is "Little difference expected in content. Any difference should mainly be in writing style." As planned, rubric B was not used on the controls; the reason is that telling the judge "little difference in content" would bias its ratings of the control scenarios.
2. **Prediction 3** was evaluated on the point estimate of the control gap. The plan does not say whether its CI must also be under 0.5; the README reports both readings.
