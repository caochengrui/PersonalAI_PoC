# Proof of Concept: Personal AI

This repository is a **proof of concept (PoC)** for personal AI. A proof of concept is a small, early study that tests whether an idea works and is worth developing further, before anyone builds the full system. A **personal AI** is an AI that adapts its answers to the person using it. That idea only makes sense if different people actually want different answers, and if a model can learn what a particular person wants from that person's own data.

**Research question**: Is a personal AI more valuable than a general-purpose AI? Concretely: given a person's earlier choices among AI replies, can a model predict which reply this person will prefer better than (a) with no information about them and (b) with another person's earlier choices? And can virtual people, built from rich self-reports the way Park et al. (2024, arXiv 2411.10109) build them, stand in for real people when testing this?

**What this version contains.** Only **Experiment 3** (Section 4): the same prediction experiment run on real people's choices among four AI replies (Community Alignment) and on virtual people built from Twin-2K-500 participants' 500-question self-reports, who make the same choices. Two earlier experiments led to it; they are summarized in Section 2. **Their code, plans and results were removed from this version and are in commit [`34a504b`](https://github.com/caochengrui/PersonalAI_PoC/tree/34a504bf321e82ad6f1561c35596121af98195ae)**, the last version that contains them; the README of that version describes them in full. The numbering "Experiment 3" is kept because the plan, scripts and result folder use it.

![Workflow of Experiment 3](docs/exp3_workflow.svg)

*Figure 1. Workflow of Experiment 3. Left (purple): virtual people, built from Twin-2K-500 participants' survey answers, first validated against those participants' own held-out answers (Step 1) and then choosing among AI replies on exactly the same items as their paired real person (Step 2). Right (green): real people's own choices from Community Alignment. Grey: the predicting model, identical for both sides (Steps 3 and 4). Bottom: the real and virtual conclusions are compared. Details in Section 4.*

**Plan and language.** `exp3_plan.md` was written in English before any model call and before any outcome analysis and has not been changed; its SHA-256 is recorded in `results/exp3/meta.json`. All files are in English. The prompts also contain text from Community Alignment (US annotators, all English) and Twin-2K-500 (US survey, English).

---

## 1. Summary of conclusions

By the pre-registered criteria: in real people the primary hypothesis **H1 (the personal gain grows with more history) is not detected**, and **H2 and H3 hold**; in virtual people **V2 does not hold**, so **real and virtual people reach different conclusions** about individual preferences. See Section 4.

| # | Claim | Real people | Virtual people |
|---|---|---|---|
| Step 1 (F0) | Virtual people answer survey questions like the person they are built from | — | 0.862 of the person's own retest consistency; 4.5 points above a demographics-only agent ✅ |
| H1 / V1 (primary) | The personal gain grows from 5 to 20 earlier choices | +2.6 points [−0.3, +5.5], p = 0.08 ❌ not detected | −0.3 points ❌ |
| H2 / V2 | With 20 earlier choices, the person's own history predicts their choice better than another person's | **+6.7 points [+4.2, +9.1], p = 0.0001 ✅** | +1.2 points [−1.2, +3.5], p = 0.37 ❌ |
| H3 / V3 | With 20 earlier choices, the model predicts better than with no information | **+4.7 points [+2.5, +6.9], p = 0.0002 ✅** | +8.1 points ✅ |
| C | Virtual − real for H2 | | −5.5 points [−9.2, −2.0], p = 0.003: conclusions disagree |

In short: real people have individual preferences over AI replies that a model can learn from about 20 of their earlier choices, a gain several times larger than the person-specific gain in Experiment 2 (a different dataset and task). Virtual people that pass Park et al.'s validation on survey questions do not show this: another virtual person's history predicts them as well as their own. Evidence for personal AI therefore has to come from real people.

---

## 2. Earlier experiments (removed from this version)

Both are in commit [`34a504b`](https://github.com/caochengrui/PersonalAI_PoC/tree/34a504bf321e82ad6f1561c35596121af98195ae) with their pre-registered plans, code and results.

- **Experiment 1: virtual people from persona prompts** (with Checks 1 and 2). Three system prompts (extroverted, neutral, introverted) made `gpt-6.1-terra` play virtual people. Check 1 (BFI-44 questionnaire) and Check 2 (behaviour in 16 scenarios) showed that the extroverted and introverted prompts shifted the model's extraversion (the neutral prompt did not differ from no prompt in behaviour, and the BFI results did not meet all of the design document's criteria). In the "H1 preference experiment" H1 held by its pre-registered criteria: on personal questions the virtual people chose "their" kind of answer up to 100% of the time. **Why it is not evidence**: the preferences were written into the prompts by the researcher, so the experiment can only show that a model follows its persona, not that real people want different answers. Files there: `run_bfi.py`, `analyze_bfi.py`, `behavior_*`, `exp1_*`, `*_system_prompt.txt`, `scenarios.jsonl`, `posthoc_analysis.py`, `review_checks.py`, and `results/gpt-6.1-terra/`, `results/behavior-gpt-6.1-terra/`, `results/exp1-*`, `results/posthoc/`.
- **Experiment 2: real people in PRISM.** For 702 people (2,001 test pairs), `gpt-6.1-terra` predicted which of two AI replies a person had rated higher, given the person's own short survey and 3 earlier ratings (Own), another person's (Swap), or nothing (G). Own beat G by 1.8 percentage points [0.2, 3.5] (p = 0.03); Own beat Swap by only 1.2 points [−0.5, 2.9] (p = 0.20, not detected); a model-free split-half test showed that people's preference for longer or shorter replies is stable (r = 0.20, 1,296 people). **What it left open**: with so little information per person, the gain was small and could not be shown to be specific to the person. Files there: `exp2_*` and `results/exp2-gpt-6.1-terra/`; the PRISM download commands are in that README's Section 10.

Experiment 3 addresses both: it gives the model up to 20 earlier choices per person, and it tests the Park et al. approach to virtual people against real people instead of relying on virtual people alone.

---

## 3. How to read the results

1. **Look at the sign of the difference.** `Own-20 − Swap-20 = +0.067` means the model picks the reply the person chose 6.7 percentage points more often with the person's own history than with another person's.
2. **Check whether the 95% CI includes 0.** Excludes 0: a clear difference. Includes 0: no detectable difference, which is not proof that there is none.
3. **Compare with the pre-registered criteria.** A criterion holds if the CI lower bound is above 0 and the permutation p is below 0.05.

**How the intervals are computed.** Percentile bootstrap with 5,000 resamples of people, keeping all of a person's test items together; permutation tests flip the sign of each person's difference at random, 10,000 times. For real vs virtual, a real person and their virtual counterpart are resampled (and sign-flipped) together.

**Names**

| Name | Meaning |
|---|---|
| G, Own-k, Swap-k | no information about the person / the person's own first k earlier choices / another person's k earlier choices |
| gain(k) | personal gain, Own-k − Swap-k |
| H1–H3 | hypotheses for real people (H1, the primary one: the personal gain grows from k = 5 to k = 20) |
| V1–V3 | the same three quantities for virtual people |
| C | the real-vs-virtual comparison (virtual − real) |
| F0–F3 | analyses without model calls: F0 validates the virtual people on Twin-2K-500's own questions |

---

## 4. Experiment 3 (Community Alignment + Twin-2K-500): real people vs virtual people

**Why this experiment.** Experiment 2 (Section 2) found a small personal gain with very little information per person (a short survey and 3 earlier ratings). Two questions were left: does the gain grow when more of a person's history is available, and can virtual people built the way Park et al. build them (from rich self-reports) be used to test personal AI? A result from virtual people alone could come from the model's reading of the profiles rather than from people, the same problem as Experiment 1 (Section 2). So Experiment 3 runs the same experiment on real people and on virtual people and compares the conclusions. The real-people result is the evidence; the virtual-people result is checked against it.

**Plan.** `exp3_plan.md` was written before any model call and before any outcome analysis; only descriptive statistics (`exp3_describe.py`: counts, conversations per person, text lengths, share of choices at each reply position) were computed before it, and the format of Twin-2K-500's published accuracy summary was looked at. Its SHA-256 (`bcddfb9121a4793f22758075492be9802a887849539685c6ba371f06c38e75e7`) was recorded in `results/exp3/meta.json` when the first sample was built, and the file has not been changed since. Everything below was done as the plan says; there are no deviations and no amendments.

### Design
Figure 1 (top of this README) shows the workflow.

- **Real people**: Community Alignment (Meta; `facebook/community-alignment-dataset`, commit `97343c7f6399fcbea430ed0f37c1768281a78d56`). An annotator sends or receives an opening message, sees four replies (A–D) from a language model and picks the one they prefer. Only first turns are used. People: US annotators (all English) with at least 25 valid conversations, **323 people**; 15 are the pilot, **308** the main sample. Each person's conversations are shuffled once: 5 are **test** items, 20 are the **history** pool; history of size k is the first k of the pool.
- **Virtual people**: Twin-2K-500 (Toubia et al. 2025; `LLM-Digital-Twin/Twin-2K-500`, commit `f883165a3026fde855dfd448e0cd16443ab257b6`): 2,058 US participants who answered about 500 survey questions over four waves. Each real person is paired with one Twin participant of the same sex and coarse age group (317 of 323 matched; the rest had missing or other gender or age). The virtual person is `gpt-4.1-mini-2025-04-14` (default temperature) given that participant's full waves 1–3 survey text (about 95,000 characters, about 24,000 tokens) and asked to choose, as that person, among the four replies of **exactly the same 25 items** as the real person it is paired with (5 items per call).
- **Step 1, validation of the agents (no model calls)**: Twin-2K-500's authors published, for all 2,058 participants, the wave-4 answers predicted by GPT-4.1-mini agents from the waves 1–3 text, with the same model and persona text as the virtual people here. These are re-analysed the way Park et al. validate their agents (F0 below).
- **Steps 3–4, prediction**: `gpt-6.1-terra` (as in Experiment 2), reasoning `none`, structured output A–D. It predicts which reply the person chose in a test item, given:

| Code | About this person |
|---|---|
| G | "No information about this person is available." |
| Own-k (k = 5, 10, 20) | this person's first k history items: opening message, the four replies (cut to 50 words, with full word counts) and which one they chose |
| Swap-k | the same from another person in the sample (each person is another person's donor exactly once) |

  The prompts are identical for real and virtual people; only whose choices appear in the history and are scored differs. A virtual person's donor is the virtual counterpart of the real person's donor. The predicting model is a different model from the one that plays the virtual people and never sees a Twin profile. Test replies are cut to 150 words.
- **Statistics**: accuracy = share of test items where the predicted reply is the one the person chose (chance 0.25). **Personal gain gain(k) = Own-k − Swap-k.** CIs from 5,000 bootstrap resamples of people; two-sided sign-flip permutation p (10,000 flips). A criterion holds if the CI lower bound is above 0 and p < 0.05. Real vs virtual: the paired difference virtual − real, resampling a real person and their virtual counterpart together.

| Stage | People | Calls | Valid | Cost at list prices | Cost at the plan's cap prices |
|---|---|---|---|---|---|
| Pilot: virtual people choose | 15 | 75 | 100% | $0.83 | $1.78 |
| Pilot: prediction | 15 | 975 | 100% | $4.80 | $4.80 |
| Main: virtual people choose | 308 | 1,540 | 100% | $17.01 | $36.56 |
| Main: prediction | 308 | 20,020 | 100% | $97.72 | $97.72 |
| Total | | 22,610 | | **about $120** | $140.86 (cap $180) |

The cap prices count `gpt-4.1-mini` at twice its published list price ($0.40 / $1.60 per million input / output tokens, $0.10 for cached input) because this account's price was not verified, and count all input at full price. The API reported 9% of `gpt-4.1-mini` input and 0.3% of `gpt-6.1-terra` input as cached. The costs are estimates; the charge on the OpenAI account is authoritative. The pilot and the first 434 calls of the main "virtual people choose" stage ran under an API key whose account then ran out of credit; the run was resumed with another key, with the same models and settings, and finished calls were not repeated. The main sample size followed the plan's rule (`min(308, floor((180 − pilot spend − 5) / pilot cost per person))` = 308).

### Step 1: are the virtual people like the people they are built from? (F0)

Item accuracy = 1 − |answer − truth| / range over the 126 wave-4 answer columns; truth is the person's wave-4 answer; normalized accuracy divides by the person's own consistency between waves 1–3 and wave 4 (2–4 weeks apart), as in Park et al.

| Answers | Accuracy [95% CI] | Normalized by retest |
|---|---|---|
| The person's own earlier answers (retest) | 0.836 [0.834, 0.839] | 1 |
| GPT-4.1-mini with the full survey text, default temperature (the setting used for the virtual people) | 0.719 [0.716, 0.721] | **0.862** [0.858, 0.865] |
| GPT-4.1-mini with the full survey text, Twin's default setting | 0.723 [0.720, 0.726] | 0.867 [0.864, 0.870] |
| GPT-4.1-mini with demographics only | 0.674 [0.671, 0.677] | 0.810 [0.806, 0.815] |

The full-text agents beat the demographic baseline by 4.5 points [4.1, 4.9] (p = 0.0001). Twin-2K-500's own summary for the same setting gives 0.712 vs a retest of 0.817 (ratio 0.87); Park et al. v1 report 0.85 on the GSS. **By Park et al.'s standard, these virtual people are good simulations of the individuals they are built from — on survey questions.**

### Verdicts

| # | Quantity | Real people | Virtual people | Conclusions agree? | Virtual − real |
|---|---|---|---|---|---|
| H1 / V1 (primary) | growth of the personal gain, gain(20) − gain(5) | +0.026 [−0.003, +0.055], p = 0.083 ❌ not detected | −0.003 [−0.034, +0.029], p = 0.90 ❌ | yes | −0.029 [−0.073, +0.014], p = 0.21 |
| H2 / V2 | personal gain with 20 earlier choices, Own-20 − Swap-20 | **+0.067 [+0.042, +0.091], p = 0.0001 ✅** | +0.012 [−0.012, +0.035], p = 0.37 ❌ | **no** | **−0.055 [−0.092, −0.020], p = 0.003** |
| H3 / V3 | gain over a general model, Own-20 − G | **+0.047 [+0.025, +0.069], p = 0.0002 ✅** | +0.081 [+0.055, +0.107], p = 0.0001 ✅ | yes | +0.034 [+0.001, +0.067], p = 0.055 |

1,540 test items from 308 people on each side. By the plan's definitions, the magnitudes differ for H2 and H3 (the CI of virtual − real excludes 0), not for H1. The plan fixed in advance how to read "H2 holds, conclusions disagree": **real people have individual preferences, but virtual people misstate them** (here they understate them), **so virtual people should not be used to test personal AI.**

### Accuracy (chance 0.25)

| Condition | Real people | Virtual people |
|---|---|---|
| G (no information) | 0.451 [0.421, 0.480] | 0.499 [0.473, 0.525] |
| Own-5 / Swap-5 | 0.468 / 0.427 | 0.549 / 0.535 |
| Own-10 / Swap-10 | 0.487 / 0.431 | 0.576 / 0.548 |
| Own-20 / Swap-20 | 0.498 [0.469, 0.527] / 0.431 [0.405, 0.457] | 0.580 [0.555, 0.605] / 0.568 [0.543, 0.594] |

| k | Real: Own − Swap | Real: Own − G | Virtual: Own − Swap | Virtual: Own − G |
|---|---|---|---|---|
| 5 | +0.041 [+0.012, +0.069] | +0.017 [−0.009, +0.043] | +0.014 [−0.011, +0.040] | +0.050 [+0.026, +0.074] |
| 10 | +0.056 [+0.030, +0.083] | +0.036 [+0.012, +0.060] | +0.028 [+0.006, +0.051] | +0.077 [+0.053, +0.101] |
| 20 | +0.067 [+0.042, +0.092] | +0.047 [+0.024, +0.069] | +0.012 [−0.012, +0.036] | +0.081 [+0.055, +0.106] |

Swap-20 − G (does another person's history help?): real −0.020 [−0.044, +0.004], virtual **+0.069 [+0.045, +0.093]**. Own-20 and Swap-20 predict different replies on 36% of items for real people and 25% for virtual people.

**Sensitivity: only test items with a pre-generated opening message** (the person did not choose the topic; 1,106 items): real Own-20 − Swap-20 = +0.079 [+0.046, +0.112], virtual −0.007 [−0.036, +0.021], virtual − real −0.086 [−0.130, −0.040]. The real-people gain is not a topic effect.

### Model-free analyses (pre-registered, no model calls)
- **F1: is a person's preference for the longest reply stable?** Share of items in which the person chose the longest of the four replies, odd vs even items: real people r = 0.133 (Spearman–Brown 0.235), p = 0.020; virtual people r = 0.245 (0.393), p = 0.0002; virtual − real +0.112 [−0.036, +0.253]. On this one trait, virtual people are at least as stable as real people.
- **F2: rule baselines on the test items.** Always picking the most common position: 0.335 (real, D) and 0.433 (virtual, A). Always picking the longest reply: 0.255 and 0.269. A personal length rule with the person's own vs the donor's history: Own − Swap +0.012 [−0.016, +0.039] (real) and +0.025 [−0.008, +0.058] (virtual).
- **F3: how virtual people choose.** Real people choose A 32%, B 17%, C 17%, D 34%; virtual people A 42%, B 18%, C 10%, D 30%. Both choose the longest reply about 27% of the time, with a similar spread across people (SD 0.107 vs 0.112). A virtual person and their paired real person choose the same reply on 40.4% [39.0, 41.8] of the same items (chance 25%), less often than the general model's guess G matches the real person (45.1%).

### Interpretation
1. **Real people have individual preferences over AI replies that a model can learn from their history.** With 20 earlier choices the model predicts a person's choice among four replies 6.7 points better than with another person's 20 choices (H2) and 4.7 points better than with no information (H3). With 3 earlier ratings in Experiment 2 the person-specific gain was 1.2 points and not significant. The gain also holds when the person did not choose the topic.
2. **More history probably helps, but this is not established.** The personal gain rises from 4.1 to 5.6 to 6.7 points at 5, 10 and 20 earlier choices, but the pre-registered growth test (H1) does not reach the criterion (+2.6 [−0.3, +5.5], p = 0.08).
3. **Virtual people that pass Park et al.'s validation still get the main conclusion wrong.** For virtual people, their own history predicts their choices no better than another virtual person's (V2, +1.2 points, not significant), while any virtual person's history helps a lot (Swap − G +6.9 points). Virtual people share a model-specific taste (for example, they pick reply A 42% of the time and reply C 10%), which the predicting model learns from anyone's history; the differences between virtual people are small next to it. An experiment on virtual people alone would have concluded that history helps but is not personal, the opposite of what real people show.
4. **Validation on survey questions did not carry over to preferences over AI replies.** The agents reach 0.86 of human retest consistency on survey questions (Step 1), yet on this task their person-specific signal is about a fifth of the real one (1.2 vs 6.7 points). This is the concrete reason the evidence for personal AI has to come from real people's choices.

### Limitations
- **Virtual people's preferences over AI replies cannot be checked against the same person.** Twin-2K-500 participants never rated AI replies, so the Park et al. step "check the agent against the person's own real answers, normalized by retest" could only be done on survey, economic, heuristics-and-biases and pricing questions (Step 1). This is where the experiment falls short of Park et al., and the results show that this validation does not guarantee faithful preferences over AI replies.
- **Real and virtual people are different people.** "The same experiment on real and virtual people" is done at the level of the sample: identical items, splits and donors, but the virtual person playing a real person's items is someone else (paired only by sex and coarse age). Person-by-person agreement cannot be tested.
- **No retest for the AI-reply task.** Community Alignment has no repeated choices, so accuracy on it cannot be normalized by people's own consistency, as Park et al. do.
- **One way of building virtual people**: one model (`gpt-4.1-mini`, default temperature), one prompt, survey text rather than interviews. Other models, prompts or interview-based agents might differ. In Park et al. v4, survey- and interview-based agents were about equally accurate on the GSS.
- **Populations differ.** Twin-2K-500 is a US Prolific sample; Community Alignment's US annotators are a younger crowd-work sample.
- **Position.** Real people pick A and D about twice as often as B and C; the model learns this, which lifts all accuracies above 0.25. Conditions are compared on the same items, so it does not bias the differences.
- **One predicting model, one call per item, no reasons, reply texts cut** (50 words in history, 150 words in tasks), chosen to fit the budget.
- **Unused data.** US annotators with 20–24 conversations (66 people) and conversations beyond each person's first 25 were not used.

---

## 5. Files

| File | Content |
|---|---|
| `README.md` | this file |
| `docs/exp3_workflow.svg` | Figure 1, the workflow of Experiment 3 |
| `exp3_plan.md` | plan and criteria, written before any model call; unchanged since (SHA-256 in `results/exp3/meta.json`) |
| `exp3_prepare.py`, `exp3_describe.py` | convert the downloaded parquet files to JSONL (needs pyarrow); descriptive statistics run before the plan |
| `exp3_build.py`, `exp3_run.py` | samples, splits, real–virtual pairing, donors and prompts (no model calls); model calls of one stage and phase under the spend cap. On 2026-12-12, when the earlier experiments were removed, the API key reader and `post()` were moved unchanged from `run_bfi.py` into `exp3_run.py`; nothing else changed |
| `exp3_free.py`, `exp3_analyze.py` | F0 (validation of the virtual people) and F1–F3; verdicts H1–H3, V1–V3, C and the reported quantities |
| `data/twin/`, `data/ca/` | downloads (Twin-2K-500 `wave_split` and published simulation results, about 190 MB; Community Alignment parquet, about 970 MB) and the JSONL files made from them. Not in the Git repository; Section 6 has the download commands |
| `results/exp3/` | `summary.md` (verdicts), `free_summary.md` (F0–F3), `run_report_*.md` (validity, tokens and cost of each stage), `sim_judgments_*.jsonl` (virtual people's choices), `pred_judgments_*.jsonl` (predictions with token counts), `meta.json` (settings, pairings, donors, SHA-256 of the plan, data and items), `run_main_*.log`. The item files `sim_items_*.jsonl` and `pred_items_*.jsonl` (exact prompts, about 590 MB) are not in the Git repository; `exp3_build.py` rebuilds them identically and their SHA-256 are in `meta.json` |

`results/exp3/summary.md` and `free_summary.md` are raw script output; this README rounds some of their numbers.

## 6. How to reproduce

Run in the project folder. The run scripts read the OpenAI API key from a file named `ChatGPT_API_Key` in the project folder; create this file yourself. It is listed in `.gitignore` and is not part of the repository. The whole experiment costs about $120 at list prices. The scripts write to `results/exp3/`; to rerun from scratch, first move that folder away. The downloads are about 1.2 GB. Samples, splits, pairings and donors are fixed by the seed, so the items are identical on a rerun; the models' choices are random and will differ slightly.

```bash
# Data (Hugging Face, pinned commits; SHA-256 of every file in results/exp3/meta.json)
mkdir -p data/twin/sim data/ca
T=https://huggingface.co/datasets/LLM-Digital-Twin/Twin-2K-500/resolve/f883165a3026fde855dfd448e0cd16443ab257b6
for i in 1 2 3 4 5 6 7; do curl -sSL --fail -o data/twin/wave_persona_chunk_00$i.parquet $T/wave_split/chunks/wave_persona_chunk_00$i.parquet; done
curl -sSL --fail -o data/twin/sim/wave4_formatted_to_catalog_mapping.json $T/LLM_simulation_results/wave4_formatted_to_catalog_mapping.json
for s in "Text Persona (Default Temperature) - GPT4.1-mini" "Text Persona - GPT4.1-mini" "Demographics Only - GPT4.1-mini"; do
  d="data/twin/sim/$(echo "$s" | tr ' ()' '___')"; mkdir -p "$d"; e=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$s")
  for f in responses_llm_imputed_formatted.csv responses_wave1_3_formatted.csv responses_wave4_formatted.csv; do
    curl -sSL --fail -o "$d/$f" "$T/LLM_simulation_results/llm_simulations_all_specifications/$e/csv_comparison/csv_formatted/$f"; done; done
for i in 0 1 2; do curl -sSL --fail -o data/ca/000$i.parquet "https://huggingface.co/datasets/facebook/community-alignment-dataset/resolve/refs%2Fconvert%2Fparquet/default/train/000$i.parquet"; done

# Convert to JSONL (needs pyarrow; here through uv), then descriptive statistics (no API calls)
uv run --no-project --with pyarrow python -I exp3_prepare.py
python3 -I exp3_describe.py

# Pilot (about $6): virtual people choose, then prediction; the run reports never show accuracy
python3 -I exp3_build.py --stage pilot --phase sim
python3 -I exp3_run.py --stage pilot --phase sim --workers 8
python3 -I exp3_build.py --stage pilot --phase pred
python3 -I exp3_run.py --stage pilot --phase pred

# Main (about $115); --n follows the rule in the plan
python3 -I exp3_build.py --stage main --phase sim --n 308
python3 -I exp3_run.py --stage main --phase sim --workers 8
python3 -I exp3_build.py --stage main --phase pred --n 308
python3 -I exp3_run.py --stage main --phase pred --workers 16

# Model-free analyses (F0 needs only the Twin files) and verdicts (no API calls)
python3 -I exp3_free.py
python3 -I exp3_analyze.py
```

`exp3_run.py` stops submitting calls once the estimated spend over all Experiment 3 stages reaches $180.00 at the plan's cap prices, and a rerun of the same command continues where it stopped.
