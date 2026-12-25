# Experiment 4 (shuffled reply order): plan, written before any model call of this experiment

Written 2026-12-26. This file is pushed to GitHub before the first model call, and its SHA-256 is recorded in `results/exp4/meta.json` by the first script that uses it. Nothing below is changed after that; any later change goes into an "Amendments" section at the end, with the reason.

## 1. Question

Experiment 3 found that a real person's own 20 earlier choices predict their choice among four AI replies better than another person's 20 choices (Own-20 − Swap-20 = +6.7 percentage points). The replies were always shown to the predicting model in the dataset's order, labelled A to D, and the history showed which letter the person chose. The gain could therefore have two sources:

1. **Letter habits.** Some people often choose the same letter. A model can copy that letter without reading any reply.
2. **Reply content.** The person prefers a certain kind of reply (what it says, its length, its format), and the model learns this from the replies they chose.

This experiment repeats the prediction with the four replies of every task in a new random order. A letter habit is then of no use to the model, so any gain that remains must come from the replies themselves.

A second problem is that Own and Swap histories differ in their tasks, not only in the choices: the person wrote some of the opening messages, and people differ in the mix of task types. One added condition keeps the person's own tasks and replaces only the choices.

## 2. What was already known when this plan was written

This is a controlled follow-up on the same people and the same test items as Experiment 3, not a replication on new data. The results of Experiment 3 were known. So were the following exploratory results, computed on 2026-12-25 from the stored outputs of Experiment 3 (real people, percentage points, 95% bootstrap CI over people; the script is not in the repository yet):

- A rule that always predicts the letter chosen most often in the history gains +7.0 [+3.7, +10.5] from the person's own history over the donor's, about as much as the model does.
- Where the person and the donor have the same most frequent letter, the model's gain is still +6.2 [+2.5, +10.1] (515 items, 103 people).
- The model's gain is +7.9 on items with a pre-generated opening message and +3.7 on items whose opening message the person wrote.
- In first turns, the fourth reply is a separately generated default reply (Zhang et al., arXiv 2507.09650, footnote 10 and Appendix E.1). In the data this seems to fit letter D on pre-generated items but not on items written by the person. A preference for D can thus be a preference for a kind of reply and not for a position.

These results suggest that letter habits explain part of the gain but not all of it. No result of the shuffled conditions below existed when this plan was written.

## 3. Data, people and items

Everything is taken unchanged from Experiment 3 (`exp3_plan.md` Sections 2 and 3; same code, seed and files): the 308 people of the main sample, each person's 5 test items and 20 history items, and each person's donor. The pilot uses the 15 pilot people of Experiment 3. Only real people are studied; virtual people are not part of this experiment.

**Shuffling.** Each conversation gets one random order of its four replies, drawn uniformly and independently of everything else (seed `20261226` and the conversation's id). The replies are relabelled A to D in the new order, and the letter of the chosen reply changes with it. A conversation has the same new order wherever it appears: as a test item in every condition, in the person's own history, and in the history shown for the person whose donor they are. A prediction is correct if it names the reply the person actually chose, wherever that reply is now shown.

## 4. Conditions

One call per test item and condition. Model `gpt-6.1-terra`, reasoning effort `none`, default temperature, `store: false`, structured output "A"|"B"|"C"|"D", instructions, templates and text cuts (50 words in history, 150 words in the test item, full word counts shown): all exactly as in Experiment 3.

| Condition | Reply order | About this person |
|---|---|---|
| **G** | shuffled | "No information about this person is available." |
| **Own** | shuffled | the person's 20 history items with the replies they chose |
| **Swap** | shuffled | the donor's 20 history items with the replies the donor chose |
| **Typical** | shuffled | the person's 20 history items, but each shown choice is replaced by a draw from how other people choose |
| **G0** | original | as G. This repeats Experiment 3's G calls and is used only to check whether the model has changed since then |

**Typical in detail.** For each history item, the shown choice is drawn at random (same seed) with the probabilities with which all *other* people in the sample chose the dataset's first, second, third and fourth reply in their history items of the same type (opening message pre-generated or written by the annotator). The person's real choice is never used in the draw. The tasks, texts and format are identical to Own; only the "They chose" letters differ. This keeps what people have in common (for example, how often the default reply is chosen) and removes what is specific to this person. A uniform draw was not used because it would remove the common part as well.

## 5. Hypotheses and criteria

Accuracy = share of test items for which the predicted reply is the one the person chose (chance 0.25). Statistics as in Experiment 3: 95% percentile bootstrap CI with 5,000 resamples of people; two-sided sign-flip permutation test at the person level with 10,000 flips. A hypothesis **holds** if the CI's lower bound is above 0 **and** p < 0.05. Items with a missing call in a compared condition are left out of that comparison and counted.

| # | Quantity | What it tests |
|---|---|---|
| **S1 (primary)** | Own − Swap | the person's own history helps when letter habits are useless |
| **S2** | Own − G | the same, compared with no information |
| **S3** | Own − Typical | the person's own choices help, beyond their tasks and beyond how people usually choose |
| **S4** | (Own − Swap in Experiment 3) − (Own − Swap here) | how much of the original gain depended on the original order and its letters |

S1 is the only primary hypothesis. S2 to S4 are secondary, and no correction for multiple tests is applied to them. S4 uses the stored predictions of Experiment 3 for the same items.

**Interpretation, fixed in advance.**

| S1 | S4 | Reading |
|---|---|---|
| holds | CI includes 0 | The gain comes from the replies themselves. No loss from removing the letters is detected |
| holds | CI above 0 | Both sources contribute: part of the original gain depended on the order and letters, and part comes from the replies |
| does not hold | CI above 0 | The original gain depended largely on the order and letters. The claim that a model learns a person's preferences over replies must be withdrawn or limited to letter habits |
| does not hold | CI includes 0 | Inconclusive. The upper CI bound of S1 is reported as the largest gain compatible with the data |

If the CI of S4 lies below 0, the gain is larger without the original letters; this is reported as unexpected and is not explained afterwards by a new hypothesis.

S3 holds: the choices themselves carry information about the person, not only the tasks. S3 does not hold: this experiment cannot tell the person's choices apart from their tasks as the source of the gain.

**Power, stated in advance.** Own − Swap in Experiment 3 had a CI half-width of about 2.5 points with the same people and items. If this holds here, S1 to S3 have about 80% power for a true difference of about 3.5 points. A smaller gain may well go undetected.

## 6. Also reported (not criteria)

- Accuracy in every condition, next to the accuracy of the same condition in Experiment 3.
- S1 to S3 separately for items with a pre-generated opening message and items written by the person.
- **Check of the shuffling**: the most-frequent-letter rule of Section 2, applied to the shuffled items. Its own-minus-donor gain should be near 0. This value depends only on the random orders and the recorded choices, so it was already computed while the code was tested: −1.9 [−4.8, +0.8]. The CI includes 0, and the seed was not changed because of it. A model that only copied letters would therefore show no gain on these items.
- **Check for model change**: accuracy of G0 and of Experiment 3's G on the same items, their difference with CI, and how often the two predictions agree. If the CI of the difference excludes 0, S4 is reported as unreliable and only S1 is interpreted. S1 to S3 do not depend on this check.

## 7. Budget and stages

- **Prices for the cap**, as in Experiment 3: `gpt-6.1-terra` at USD 1.25 per million input tokens and USD 5 per million output tokens, all input at full price even if reported as cached.
- **Expected cost**, from the tokens measured in Experiment 3: about USD 13 for each of Own, Swap and Typical and about USD 1.20 for each of G and G0, so about USD 41 for the main stage and USD 2 for the pilot.
- **Cap.** The script stops submitting calls once the estimated spend on Experiment 4 reaches **USD 50**.
- **Pilot**: 15 people, 5 conditions, 375 calls. It reports only valid outputs, tokens, cost and the share of each letter predicted. **No accuracy is computed or looked at**, and the pilot is not part of any analysis. Go: at least 98% valid outputs, and pilot spend plus 308 times the pilot's cost per person below USD 48. Otherwise stop; the main run happens only after an amendment.
- **Main**: all 308 people, 7,700 calls. The analysis is run once, after all calls are recorded.

## 8. Limitations known in advance

- **The people themselves saw the original order** (or an order we do not know). Their choices still contain their position habits; shuffling only hides these from the model. The highest accuracy that can be reached is therefore lower than with the original order, and S1 is not an estimate of how much people care about content.
- **Order and letters change together.** S4 cannot separate a habit for a letter from other uses of the original order.
- **"Content" is broad.** It includes length, format and the default reply, not only meaning or values.
- **Typical is only typical by reply slot and task type.** It does not imitate how a real other person would react to these particular replies.
- **Same people and test items as Experiment 3**, which have already been analyzed. This experiment tests the explanation of a known result; it does not show that the result holds for new people.
- **One random order per conversation, one predicting model, one call per item.** The CIs cover the sampling of people, not these choices.

## 9. Files

| File | Content |
|---|---|
| `exp4_plan.md` | this plan |
| `exp4_build.py` | shuffled items and prompts; no model calls |
| `exp4_run.py` | model calls for one stage, with the spend cap; resumable |
| `exp4_analyze.py` | S1–S4 and the reported quantities |
| `results/exp4/` | items (not in git), judgments, meta.json, run reports, summary |

```bash
python3 -I exp4_build.py --stage pilot
python3 -I exp4_run.py --stage pilot
python3 -I exp4_build.py --stage main
python3 -I exp4_run.py --stage main
python3 -I exp4_analyze.py
```
