# Experiment 1 (H1: preferences differ between people): plan, written before any judgment data

> This plan was written in Chinese and finalized on 2026-11-28 at 10:47:15 UTC, before any judgment data were produced. On 2026-11-29 the file was replaced by this faithful English translation, and an "Amendments" section was added at the end; everything above that section is the translated original. SHA-256 of the Chinese original: `854912d51a5e1816e771fcc318bca9e80e03dd284b40dd22489dd1e099608075`.

## Question
Do people with different levels of extraversion want different answers to the same question? If everyone prefers the same answer, a general-purpose AI is enough.

## Materials (none of them changed)
- Questions: `exp1_questions.jsonl`, 24 questions (8 high, 5 medium, 7 low, 4 negative controls).
- Answers: `exp1_responses.jsonl`, 5 per question. V1–V4 are a 2×2 of "tone × content", V5 is a short version; the negative controls are P1–P5, which differ only in wording.
- All 120 answers were read before the run: no factual errors, no clearly worse answers; the negative-control answers are all correct (22.2°C, 4 tablespoons, Canberra, 5,280 feet).

## Virtual people
- The 3 system prompts that have passed the BFI-44 and behavioural validation: extroverted, neutral, introverted (the original files are not changed). The 12 virtual people with backgrounds are not used, because their files are not in the project and they have not been validated.
- Model: `gpt-6.1-terra`, reasoning `none`, default temperature. Not the same family as the Claude model that wrote the answers.

## Comparisons
- The 5 answers to each question are paired, giving 10 pairs; each pair is run once in each A/B order; each judgment is sampled independently 3 times.
- The virtual person sees only the question and the text of the two answers, not vid, tone, content, length or hypothesis.
- It must choose one, first writing a reason of one or two sentences (thoughts), then choosing A or B.
- Size: 3 virtual people × 24 questions × 10 pairs × 2 orders × 3 samples = 4,320 calls.

## Scoring
- Win rate w_p(r): the share of judgments in which virtual person p chooses answer r on a given question. Each answer has 4 opponents × 2 orders × 3 samples = 24 judgments; the two orders are pooled to cancel position bias. In a complete, balanced round robin the ranking by win rate equals the Bradley-Terry ranking, so win rates are used directly.
- Personalization gain G = mean win rate when everyone gets their own highest-win-rate answer − mean win rate when everyone shares the one answer with the highest mean win rate. The main analysis uses the three virtual people (extroverted, neutral, introverted); the result for extroverted and introverted only is also reported.
- Taking a maximum lets noise inflate the gain, so two further things are done:
  1. **Cross-validated gain**: choose the "favourite answer" on 2 of the 3 samples, score it on the remaining sample, rotate 3 times and average.
  2. **Permutation test**: within the same question, pair, order and sample, shuffle the choices of the 3 virtual people at random, 2,000 times, to obtain the distribution of the gain when "everyone's preferences are actually the same".
- Confidence intervals: bootstrap over questions (then resample judgments within question). Each group has only 4–8 questions, so the intervals are approximate.

## Pre-registered criteria
**H1 holds if P1 and P2 both hold.**

| # | Prediction | Criterion |
|---|---|---|
| P1 | The 20 personal questions show a personalization gain | Cross-validated gain > 0 and its 95% CI excludes 0, and permutation p < 0.05 |
| P2 | The negative controls show no gain | The 95% CI of the cross-validated gain includes 0, or permutation p ≥ 0.05 |
| P3 | The gain decreases with relevance | Cross-validated gain: high > medium > low > negative controls |
| P4 | The direction is as expected | On high questions, the extroverted persona chooses answers with "extroverted content" (V1, V3) more often than the introverted persona; the 95% CI of the difference excludes 0 |
| P5 | Content matters more than tone | On high questions, the extroverted–introverted gap in "content" is larger than the gap in "tone"; the 95% CI of the difference excludes 0 |

P3–P5 are secondary conclusions and do not affect the H1 verdict.

## Also reported (not criteria)
- Each person's top answer per question, and whether it matches the question's hypothesis.
- Tone effect (share choosing the energetic version in V1 vs V3 and V2 vs V4), content effect (share choosing the A end in V1 vs V2 and V3 vs V4), length effect (share choosing V5 when V5 is compared with a long answer), by person and relevance.
- Position bias (share choosing A), and whether the choice for the same pair stays the same after swapping A/B.

## Pilot
Following the dataset document: the extroverted and introverted virtual people, questions x01, x10 and x05, 1 sample per combination, 120 calls in total. Used only to check the pipeline and whether the reasons in thoughts relate to personality; not part of the main analysis.

## Rules
After the run, no questions are dropped or changed and no criteria are changed on the basis of the results.

## Amendments (2026-11-29, after the run)
These amendments make the plan consistent with what was run. They do not change any procedure or criterion above; the procedures and criteria were carried out as written.
1. **Backgrounds.** The project does not use backgrounds, because the cost is too high. The reason given under "Virtual people" (the files are not in the project and have not been validated) is out of date.
2. **"Passed the BFI-44 and behavioural validation."** This was written before the post-hoc review. Compared post hoc with the design document's criteria, the BFI-44 check does not pass, and in behaviour the neutral prompt cannot be distinguished from no prompt (README, Sections 1, 3 and 4).
3. **Resampling unit of the confidence intervals.** Within a question, the unit resampled was the comparison cell (pair × order × sample), which keeps the three virtual people's judgments in that cell together.
4. **Statistic of the permutation test.** The permutation p-values use the plain (not cross-validated) gain as the test statistic.
5. **Dataset document.** `exp1-preference-dataset.md` is now v1.1; its design text was revised to match this plan as run. The questions and answers are unchanged.
