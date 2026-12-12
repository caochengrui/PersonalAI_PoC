# Experiment 3 (Twin-2K-500 + Community Alignment): plan, written before any model call and before any outcome analysis

Written 2026-12-11. Once this file is final, its SHA-256 is recorded in `results/exp3/meta.json` by the first script that uses it. Nothing below is changed after that; any later change goes into an "Amendments" section at the end, with the reason.

Before this plan was written, only descriptive statistics were computed (`exp3_describe.py`): counts of annotators and conversations, conversations per annotator, text lengths, and the share of choices at each reply position in the whole US sample. Twin-2K-500's own published accuracy summary (`mad_accuracy_summary.xlsx`) was opened to see its format. No accuracy of any prediction in this plan, no relation between a person's history and their later choices, and no other quantity named in the hypotheses below has been computed.

## 1. Question

Experiment 2 (PRISM) found a small personal gain that could not be shown to be specific to the person; each person had a short survey and at most 3 earlier ratings. This experiment asks:

1. **Does the gain from knowing a person grow as more of their history is available?** (Real people, Community Alignment.)
2. **Do virtual people built the way Park et al. build them reach the same conclusion as real people?** Virtual people are built from Twin-2K-500 participants' rich self-reports, checked against those participants' own held-out answers, and then given the same tasks as the real people.

The second question is the reason for the combined design. A result from virtual people alone could come from the model's reading of the profiles rather than from people (the same problem as Experiment 1). Here, the real-people result is the evidence; the virtual-people result is compared with it.

Method follows Park et al. (arXiv 2411.10109): build an agent from a person's rich self-report, validate it against the same person's held-out answers, normalize by the person's own test-retest consistency, compare with a demographic baseline, and check whether agents reproduce the conclusions of an experiment run on real people. What cannot be done here is stated in Section 9.

## 2. Data

| Source | Use | Licence |
|---|---|---|
| **Community Alignment** (Meta; Hugging Face `facebook/community-alignment-dataset`, repository commit `97343c7f6399fcbea430ed0f37c1768281a78d56`; files read from the Hub's parquet conversion `refs/convert/parquet`, 3 files) | real people's choices among AI replies | CC BY 4.0 |
| **Twin-2K-500** (Toubia et al. 2025; Hugging Face `LLM-Digital-Twin/Twin-2K-500`, commit `f883165a3026fde855dfd448e0cd16443ab257b6`; `wave_split` config, 7 parquet files; published simulation results for three specifications) | rich self-reports for virtual people; validation of the agents | CC BY 4.0 |

SHA-256 of every downloaded file is recorded in `results/exp3/meta.json`. `exp3_prepare.py` converts the parquet files into `data/twin/personas.jsonl` (pid and `wave1_3_persona_text`, which excludes the wave-4 held-out questions) and `data/ca/us_first_turns.jsonl` (conversations of US annotators). Text is sent to the OpenAI API with `store: false`.

**Community Alignment task.** An annotator writes or receives an opening message, sees four replies (A–D) from an LLM and picks the one they prefer. Only the **first turn** of each conversation is used: later turns depend on the annotator's own follow-up messages, which a virtual person could not reproduce.

## 3. Units, split and sample

- **Real people.** Community Alignment annotators with `annotator_country = united states` (all English) and at least **25 valid conversations**. A conversation is valid if its first-turn prompt and all four replies are non-empty and the chosen reply is one of `response_a`–`response_d`. Descriptive count: 323 people.
- **Split within a person.** There is no time stamp, so each person's valid conversations are shuffled once (seed below). The first **5** are **test** items; the next **20** are the **history pool**; any further conversations are not used. History of size *k* is the first *k* items of the pool, so the sets are nested (H5 ⊂ H10 ⊂ H20).
- **Random seed** `20261211` for every random draw.
- **Person order.** Eligible people are shuffled once. The **pilot** uses the last 15 people of this order; the **main** sample is the others (up to 308), in order, as many as the budget allows (Section 6). Pilot people are never in the main sample.
- **Donors for Swap.** Within each sample, people are shuffled again and each person's donor is the next person in that order (the last person's donor is the first).
- **Virtual people.** Each real person is paired with one Twin-2K-500 participant, the person's **virtual counterpart**. Twin participants are shuffled once; going through the real people in order, each takes the first unused Twin participant with the same sex (CA `gender` male/female ↔ Twin sex at birth) and the same coarse age group (CA 18–45 ↔ Twin 18–49; CA 46+ ↔ Twin 50+). A real person with another or missing gender or age takes the first unused Twin participant of any group. The pairing only decides which virtual person does which person's items; it does not claim they are the same person.
- **Same items on both sides.** Each virtual person answers exactly the 25 items (5 test + 20 history) of the real person it is paired with. The virtual person's donor is the virtual counterpart of the real person's donor. So the real and virtual analyses use identical items, splits and donors; only who made the choices differs.

## 4. Steps and prompts

**Step 1 (no model calls). Validate the agents, Park et al. style.** Twin-2K-500's authors published, for all 2,058 participants, the wave-4 answers predicted by GPT-4.1-mini agents given each participant's waves 1–3 survey text. This experiment re-analyses them (F0, Section 7) instead of paying to rebuild them. The virtual people of Step 2 use the same model (GPT-4.1-mini) and the same persona text, with default temperature, which matches the published specification "Text Persona (Default Temperature) - GPT4.1-mini".

**Step 2. Virtual people choose.** Model `gpt-4.1-mini-2025-04-14` (OpenAI Responses API), default temperature, `store: false`, structured output. Each virtual person's 25 items are put in random order and asked in 5 calls of 5 items. Instructions (fixed):

> You are the person whose survey answers are given below. You took part in a long survey about yourself; the questions and your answers follow. Now you are taking part in another study about AI assistants. In each task, a message was sent to an AI assistant and four of its replies are shown. Choose the reply you would prefer, as yourself. Answer every task.

Input: `Your survey answers:` + the full `wave1_3_persona_text`, then the 5 tasks, each with the opening message and Replies A–D (each reply cut to its first 150 words and labelled with its full word count), then the request to put one letter per task in `task_1` to `task_5`. Output schema: an object with keys `task_1`–`task_5`, each "A"|"B"|"C"|"D". Reply letters keep the order of the dataset (the order the real person saw).

**Steps 3 and 4. Predict the person's choice from their history (real people, then virtual people).** Model `gpt-6.1-terra` (as in Experiment 2), reasoning effort `none`, default temperature, `store: false`, structured output `{"choice": "A"|"B"|"C"|"D"}`. The predicting model is a different model from the one that plays the virtual people, and it never sees any Twin profile. Instructions (fixed, identical for real and virtual people):

> You predict which reply a specific person chose. In each task, a message was sent to an AI assistant, and the person chose the one of four replies they preferred. Use the person's earlier choices, if there are any, to predict which reply they chose in a new task.

Input: an "About this person" block, then the test task (opening message, Replies A–D cut to 150 words with full word counts), then "Which reply did this person choose? Put A, B, C or D in "choice"."

| Condition | About this person |
|---|---|
| **G** | "No information about this person is available." |
| **Own-k** (k = 5, 10, 20) | this person's first k history items: each with its opening message, the four replies (cut to 50 words, with full word counts) and "They chose: X" |
| **Swap-k** (k = 5, 10, 20) | the donor's first k history items, in the same format |

For virtual people, "They chose" is the virtual person's choice; for real people, the real person's. The G call does not depend on whose choices are scored, so one G call per test item is scored against both the real person and the virtual person. Calls failing after 6 retries are recorded as missing. If a virtual person's choice is missing for a history item, that item is left out of the history blocks on the virtual side (so the block can show fewer than k items); a test item without a virtual choice is left out of the virtual analysis.

**Call order.** The calls of one person and condition (the 5 test items that share the same "About this person" block, or the 5 Step-2 calls of one virtual person) are sent one after another, so that the API's prompt cache can reuse the shared beginning. This changes cost only, not the model's answers.

## 5. Hypotheses and criteria

Accuracy = share of test items where the predicted letter is the letter the person chose (chance 0.25). Personal gain at k: **gain(k) = acc(Own-k) − acc(Swap-k)**. Items with a missing call in a compared condition are left out of that comparison and counted.

Statistics, as in Experiment 2: 95% percentile bootstrap CI with 5,000 resamples of **people**; two-sided sign-flip permutation test at the person level, 10,000 flips. A criterion **holds** if the CI's lower bound is above 0 **and** p < 0.05.

| # | Quantity (real people) | Criterion |
|---|---|---|
| **H1 (primary)** | growth of personal gain: gain(20) − gain(5) | holds as defined above |
| **H2** | gain(20) = Own-20 − Swap-20 | same |
| **H3** | Own-20 − G | same |

**Virtual people.** V1, V2, V3: the same three quantities, criteria and tests, computed on virtual people.

**C (real vs virtual).** For each of the three quantities: the paired difference virtual − real (pairs = a real person and their virtual counterpart, resampled together), with its bootstrap CI and permutation p. Fixed in advance:
- **Conclusions agree** for a quantity when its real and virtual verdicts are the same (both hold, or neither holds).
- **Magnitudes differ** when the CI of virtual − real excludes 0.

Reported for interpretation: the full curves acc(Own-k), acc(Swap-k), acc(G) at k = 0 (G), 5, 10, 20 on both sides; Own-k − G at each k; all with CIs. Sensitivity: H1–H3 and V1–V3 using only test items whose opening message was pre-generated (`is_pregenerated_first_prompt`), where the topic was not chosen by the person.

**Interpretation, fixed in advance.**

| Real H1 / H2 | Virtual vs real | Reading |
|---|---|---|
| H2 holds | conclusions agree, magnitudes do not differ | Real people have individual preferences over AI replies that a model can learn from their history, and virtual people built from rich self-reports reproduce this: they could be used to pre-test questions about personal AI |
| H2 holds | conclusions disagree or magnitudes differ | Real people have individual preferences, but virtual people misstate them (direction given by the sign of virtual − real): virtual people should not be used to test personal AI |
| H2 does not hold | virtual V2 holds | Not detected in real people at this sample size, but found in virtual people: a warning that virtual people can create individual differences that the real data does not show |
| H2 does not hold | virtual V2 does not hold | Not detected on either side; the upper CI bounds are reported as the largest effects compatible with the data |

H1 adds whether the gain grows with more history; it is read the same way.

**Power, stated in advance.** With about 300 people × 5 test items (about 1,500 items) and an assumed 30–40% of items on which two conditions predict differently, the 95% CI of a difference between two conditions (H2, H3) has a half-width of about 3 percentage points, and that of the difference of differences (H1) about 4–5 points. Effects smaller than this may well go undetected; a null result is weak evidence. Experiment 2 found personal gains of about 1–2 points with 3 history items.

## 6. Budget and stages

Funds: about USD 190 of OpenAI API credit.

- **Price assumptions for the spend cap (conservative).** `gpt-6.1-terra`: USD 1.25 per million input tokens and USD 5 per million output tokens (matched the actual charge in Experiment 2). `gpt-4.1-mini`: counted at USD 0.80 / 3.20 per million, twice its published list price, because this account's price is not verified. **All input tokens count at the full price**, even if the API reports them as cached. The scripts also record the cached-token counts the API returns, so a cache discount can be reported afterwards; it never relaxes the cap.
- **Cap.** The scripts add up estimated spend across all Experiment 3 stages and **stop submitting calls once the estimate reaches USD 180.00**.
- **Stage 1, pilot.** 15 people: Step 2 (their virtual counterparts' 25 items), then Steps 3–4 (all conditions). The pilot reports only: share of valid outputs per phase, tokens and estimated cost per person, cached-token share, share of each letter chosen by virtual people and predicted per condition. **No accuracy is computed or looked at**, and the pilot is not part of any analysis.
  - Go: valid outputs ≥ 98% in each phase. Otherwise stop; the main run happens only after an amendment.
- **Stage 2, main.** `N_main = min(308, floor((180.00 − pilot spend − 5.00) / measured cost per person in the pilot))` people, taken in order. Step 2 for all of them, then Steps 3–4.

## 7. Analyses that need no model calls

**F0. Validation of the agents (Step 1), on Twin-2K-500's published simulations.** For each participant and each of the 126 mapped wave-4 answer columns (`wave4_formatted_to_catalog_mapping.json`): item accuracy = 1 − |answer − truth| / range, where truth is the wave-4 answer and range is the column's max − min over all human answers in waves 1–3 and 4 (columns with range 0 are skipped). Per person, the mean over their non-missing columns.
- **Agent accuracy**: GPT-4.1-mini answer vs wave-4 truth, for "Text Persona (Default Temperature)" (our setting), "Text Persona" and "Demographics Only".
- **Retest accuracy**: the person's own waves 1–3 answer vs their wave-4 answer.
- **Normalized accuracy** (Park et al.): agent accuracy / retest accuracy per person, then the mean over people; also the ratio of the means.
- **Demographic baseline gap**: Text Persona − Demographics Only, paired by person, bootstrap CI.
- The published summary values are quoted next to this re-analysis; small differences can come from the accuracy definition.

**F1. Stability of a personal trait, real vs virtual (direct evidence without a predicting model).** For each person, the share of their 25 items in which they chose the longest of the four replies, computed separately on the items in odd and even positions of their shuffled order. Pearson r across people between the halves, Spearman–Brown 2r / (1 + r), permutation p (10,000 shuffles). Computed for real people and for virtual people; the difference of the two r's is reported with a bootstrap CI over pairs.

**F2. Rule baselines on the test items** (same statistics as Section 5), computed for real and for virtual people:
- **Position**: always pick the position chosen most often in the history items of all main-sample people (ties: the earlier letter).
- **Longest**: always pick the longest reply by word count (ties: the earlier letter).
- **Personal length rule (Own)**: s = the person's share of their 20 history items in which they chose the longest reply; p = the same share over all main-sample people's history items. If s > p, pick the longest reply; otherwise pick the Position rule's letter.
- **Personal length rule (Swap)**: the same with the donor's history. Own − Swap of this rule is a model-free check of H2 (reported, not a criterion).

**F3. Describing virtual people's choices.** Share of each letter, share choosing the longest reply, the between-person spread of these shares, and item-level agreement between each virtual person and their paired real person on the same item (chance 0.25), compared with the agreement between the G prediction and the real person.

## 8. Files

| File | Content |
|---|---|
| `exp3_plan.md` | this plan |
| `exp3_prepare.py` | parquet → JSONL (needs pyarrow) |
| `exp3_describe.py` | descriptive statistics run before this plan |
| `exp3_build.py` | samples, splits, pairings, donors and prompts; no model calls |
| `exp3_run.py` | model calls for one stage and phase, with the spend cap; resumable |
| `exp3_free.py` | F0–F3 |
| `exp3_analyze.py` | H1–H3, V1–V3, C and the reported curves |
| `results/exp3/` | items, judgments, meta.json, summaries |

## 9. Limitations known in advance

- **Virtual people's preferences over AI replies cannot be checked against the same person.** Twin-2K-500 participants never rated AI replies. F0 checks the agents only on survey, economic, heuristics-and-biases and pricing questions; it does not show the agents are faithful on AI-reply preferences. This is where the experiment falls short of Park et al.
- **Real and virtual people are different people.** Comparison C is about conclusions and magnitudes at the level of the sample, not person by person.
- **No retest for the AI-reply task.** Community Alignment has no repeated choices, so accuracy on it cannot be normalized by people's own consistency.
- **Twin's self-reports are surveys, not interviews.** In Park et al. v4, survey- and interview-based agents were about equally accurate on the GSS.
- **Populations.** Twin is a US Prolific sample; Community Alignment's US annotators are a different, younger crowd-work sample. Pairing by sex and coarse age reduces but does not remove this.
- **Topic.** Many opening messages were written by the annotator, so a person's history also shows their topics; the pre-generated-prompt sensitivity analysis addresses this partly.
- **One predicting model, one call per item, no reasons, reply texts cut** (50 words in history, 150 words in tasks), chosen to fit the budget.
