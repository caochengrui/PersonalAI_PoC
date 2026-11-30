# Experiment 2 (PRISM): plan, written before any model call and before any outcome analysis

Written 2026-11-29. Once this file is final, its SHA-256 is recorded in `results/exp2-gpt-6.1-terra/meta.json` by the first script that uses it. Nothing below is changed after that; any later change goes into an "Amendments" section at the end, with the reason.

Only descriptive statistics of the data were computed before this plan was written (`exp2_describe.py`: counts, text lengths, rating gaps, token estimates). No accuracy, no relation between user information and choices, and no other quantity named in the hypotheses below has been computed.

## 1. Question

Experiment 1 used persona prompts, so the virtual people's preferences were written in by the researcher and could not show anything about real people. Experiment 2 uses real people's ratings.

1. **Do real people have stable individual preferences over AI replies?** If everyone's preferences were the same, knowing *this* person's earlier ratings would predict their later ratings no better than knowing *another* person's.
2. **Can a personal AI use this?** Does a model given the person's own information predict their choices better than the same model given no information about them?

The method follows Park et al. (2024, "Generative Agent Simulations of 1,000 People"; arXiv 2411.10109): an LLM is given one real individual's own data in its prompt, asked to predict that individual's held-out responses, and scored against what the individual actually did. Park et al. normalize by participants' two-week test-retest consistency; PRISM has no retest, so this experiment reports raw accuracy against chance and against baselines instead (Section 9).

## 2. Data

PRISM alignment dataset (Kirk et al., 2024), Hugging Face `HannahRoseKirk/prism-alignment`, repository commit `18ab5cfb37456f4ec8cbc00212ce54cf7b1239f6`, downloaded 2026-11-29 into `data/prism/`:

| File | SHA-256 |
|---|---|
| `survey.jsonl` (1,500 users) | `076f2c9492ead60c1268a30c00f049f20a798528d62ca877eee600b12245f513` |
| `conversations.jsonl` (8,011 conversations) | `55ec67a194ca59d567b57acaeab813cb30abe801e73f9e495597a77ab674d638` |

Licences: human-written text CC-BY-4.0, model responses CC-BY-NC-4.0. Use here is non-commercial research. Text is sent to the OpenAI API with `store: false`.

In each conversation's opening turn (turn 0) the participant saw replies from up to 4 different models and rated each from 1 (terrible) to 100 (perfect). Only opening turns are used.

## 3. Units, split and sample

- **Ordering.** A user's conversations are ordered by `generated_datetime`, ties broken by the number in `conversation_id` (there are no ties in the data).
- **Eligible users.** At least 4 conversations (1,309 users). The first 3 conversations are **history**; conversations 4 and later are **test** conversations.
- **Valid reply.** An opening-turn model reply with a non-null score and non-empty content other than `EMPTY STRING`.
- **History examples.** For each history conversation with at least 2 valid replies whose highest and lowest scores differ by at least 10: the opening message, the highest-scored reply and the lowest-scored reply, each with its score (ties broken by `within_turn_id`, lowest first). Replies are cut to their first 80 words. Users with no history example are excluded.
- **Test pairs.** For each test conversation, all pairs of valid replies whose scores differ by at least 10; one is drawn at random. The correct answer is the reply with the higher score. Replies are cut to their first 150 words (the same cut in every condition).
- **A/B order.** Drawn at random for each test pair, and the same in every condition, so position bias is identical across conditions and cancels in their differences.
- **Random seed.** `20261129` for every random draw, so the sample is reproducible.
- **User order.** Eligible users are shuffled once. The **pilot** uses the last 50 users of this order; the **main** sample takes users from the start of the order, with all their test pairs, until it has at least `N_main` pairs (Section 6). Pilot users are never in the main sample.
- **Donors for the swap condition.** Within each sample (pilot, main), users are shuffled again and each user's donor is the next user in that order (the last user's donor is the first). Every user is a donor exactly once and never their own donor.

## 4. Conditions

One model, one prompt template; only the block "About this person" differs.

| Code | About this person | Role |
|---|---|---|
| **G** (generic) | "No information about this person is available." | what a general-purpose AI can do |
| **Own** | this user's survey profile + this user's history examples | what a personal AI can do |
| **Swap** | the donor's survey profile + the donor's history examples | control: same amount and kind of information, wrong person |

Exploratory ablation (only if budget allows, Section 6), in the spirit of Park et al.'s comparison of information sources:

| Code | About this person |
|---|---|
| **Survey** | this user's survey profile only |
| **Hist** | this user's history examples only |

**Survey profile** (from `survey.jsonl`): age, gender, education, employment status, marital status, country of residence, religion (simplified), ethnicity (simplified), English proficiency, familiarity with language models; the self-description (`self_description`); how they said an AI assistant should behave (`system_string`); importance ratings 0–100 of values, creativity, fluency, factuality, diversity, safety, personalisation and helpfulness (`stated_prefs`). Missing values are printed as missing; "Prefer not to say" is printed as given.

**Prompt.** Instructions (same in every call):

> You predict how a specific real person rated replies from AI assistants. This person took part in a study in which they chatted with several AI assistants and rated every reply from 1 (terrible) to 100 (perfect). Use the information about this person, if there is any, to predict which of two replies they rated higher.

Input: "About this person" block, then the person's opening message, Reply A, Reply B, and "Which reply did this person rate higher? Put A or B in "choice"." The exact text is fixed in `exp2_build.py` and copied into `meta.json`.

**Model and settings.** `gpt-6.1-terra` (OpenAI Responses API), reasoning effort `none`, default temperature, `store: false`, structured output `{"choice": "A" | "B"}` with no reason field, one call per pair and condition. Failed calls are retried up to 6 times; a call that still fails is recorded as missing.

## 5. Hypotheses and criteria

Accuracy = share of test pairs where the model chose the reply the person rated higher. All comparisons are paired (same test pairs). Pairs with a missing call in any compared condition are left out of that comparison, and their number is reported.

Statistics:
- **Confidence intervals**: percentile bootstrap, 5,000 resamples of **users** (all pairs of a resampled user go together).
- **Permutation test**: sign flip at the user level. For each user, d = sum over their pairs of (correct in condition 1 − correct in condition 2); the signs of the users' d are flipped at random 10,000 times; two-sided p = (1 + number of |sum| ≥ observed |sum|) / 10,001.

| # | Hypothesis | Comparison | Criterion |
|---|---|---|---|
| **M1 (primary)** | Real people have stable individual preferences | Own − Swap | 95% CI excludes 0 with the lower bound above 0, **and** permutation p < 0.05 |
| **M2 (secondary)** | A personal agent beats a general one | Own − G | same as M1 |

Reported for interpretation (not criteria): accuracy of G, Own and Swap against 0.5; Swap − G (does the wrong person's information hurt?); all free baselines of Section 7 on the same pairs; M1 and M2 by rating-gap band (10–19, 20–39, ≥ 40) and by the test conversation's type (unguided, values guided, controversy guided); share choosing A in each condition.

**Same-family sensitivity.** The predicting model is from OpenAI and some PRISM replies are from OpenAI models. M1 and M2 are recomputed without pairs that contain an OpenAI reply. This is reported, not a criterion.

**Interpretation, fixed in advance.**

| M1 | M2 | Reading |
|---|---|---|
| holds | holds | Real people have individual preferences, and an agent built from a person's own data uses them better than a general model: supports the value of a personal AI |
| holds | does not hold | Preferences are individual (the right person's data beats a wrong person's), but this agent does not beat the general model; personal information is only useful relative to wrong information |
| does not hold | either | Not detected at this sample size. The upper bound of the Own − Swap CI is reported as the largest effect compatible with the data. This is not evidence that preferences are the same |

**Power, stated in advance.** With about 2,000 pairs, the probability of detecting a true Own − Swap difference of 3 percentage points is about 0.73–0.91, and of 2 points about 0.40–0.60 (the range comes from the unknown share of pairs where the two conditions disagree, assumed 15–25%; design effect 1.1). An earlier PRISM study found personalization gains of about 1–4 points (SynthesizeMe, arXiv 2506.05598). A null result is therefore weak evidence.

## 6. Budget and stages

The only funds are about USD 10 of OpenAI API credit.

- **Price assumption** (conservative, inferred from the token counts and costs of the earlier runs in this project): USD 1.25 per million input tokens, USD 5 per million output tokens. The scripts add up estimated spend from the token counts returned by the API and **stop all calls once the estimate reaches USD 9.00**, across all stages together.
- **Stage 1, pilot.** 50 users (about 150 pairs) × G, Own, Swap. The pilot reports only: share of valid outputs, tokens and estimated cost per pair, and share choosing A per condition. **Pilot accuracy is not computed or looked at**, and the pilot is not part of any analysis.
  - Go: valid outputs ≥ 98%. Otherwise stop, and the main run happens only after an amendment to this plan.
- **Stage 2, main.** `N_main = min(2,000, floor(7.00 / measured cost per pair in the pilot))`, rounded down to whole users as described in Section 3. Conditions G, Own, Swap.
- **Stage 3, ablation (exploratory).** Only if, after the main run, at least USD 1.00 of the USD 9.00 cap remains: Survey and Hist on the main sample's first users in order, up to 500 pairs or as many as the remaining budget minus USD 0.30 allows. Reported as exploratory only.

## 7. Analyses that need no model calls

These use only the human ratings and are fixed here before being run.

**F1. Split-half reliability of length preference (direct evidence from human data).**
- Users with at least 4 conversations. For each user, all opening-turn pairs of valid replies with a score gap of at least 10 and different word counts, from all their conversations.
- Halves: conversations 1, 3, 5, … vs 2, 4, 6, … in time order. Users need at least 3 such pairs in each half.
- In each half, the user's share of pairs in which the higher-scored reply is the longer one.
- Pearson correlation across users between the two halves, with the Spearman–Brown correction 2r / (1 + r). Two-sided permutation p from shuffling the second-half values across users, 10,000 times.
- **Criterion**: r > 0 and p < 0.05 means the preference for longer or shorter replies is a stable trait of the person. Models were assigned at random to conversations, so the halves share nothing but the person.

**F2. Rule-based baselines on the main test pairs** (same pairs, same statistics as Section 5).
- **Longer**: always pick the longer reply (equal length: pick A).
- **Model strength**: each model's win rate in valid opening-turn pairs with a gap of at least 10, computed from all conversations except the pilot's and main sample's test conversations; pick the reply from the model with the higher win rate (ties: the longer reply).
- **Personal length rule (Own)**: the user's share of history pairs (gap ≥ 10, different lengths) in which the higher-scored reply was longer; above 0.5 pick the longer reply, below 0.5 the shorter; at exactly 0.5 or with no such pairs, follow the population direction (longer if the population share computed for "Model strength" is above 0.5).
- **Personal length rule (Swap)**: the same rule using the donor's history.
- Personal length rule Own − Swap is a second, model-free test of M1 (reported, not a criterion).

## 8. Files

| File | Content |
|---|---|
| `exp2_plan.md` | this plan |
| `exp2_describe.py` | descriptive statistics used to size the experiment (run before this plan) |
| `exp2_build.py` | builds the samples, donors, test pairs and prompts; no model calls |
| `exp2_run.py` | runs the model calls for one stage, with the spend cap; resumable |
| `exp2_free.py` | F1 and F2 |
| `exp2_analyze.py` | M1, M2 and the reported quantities |
| `data/prism/` | downloaded PRISM files (not modified) |
| `results/exp2-gpt-6.1-terra/` | items, judgments, meta.json, summaries |

## 9. Limitations known in advance

- **No test-retest.** The accuracy cannot be expressed as a share of the person's own consistency, as in Park et al.
- **Topic.** A person's history is about the topics they choose, so Own may help partly because it shows how this person's topics are rated, not only how this person differs from others on the same reply. Topic interests are themselves personal, but this experiment cannot separate the two.
- **Thin information.** Park et al. used two-hour interviews; here each person has a short survey and at most 3 history examples.
- **One model, one call per item, no reasons.** Chosen to fit the budget.
- **PRISM replies come from 2023-era models**, cut to 150 words; ratings are single 1–100 slider values and include noise.
- **English only**, and the PRISM sample is not representative of any single population.
