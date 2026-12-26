#!/usr/bin/env python3
"""Experiment 4: exploratory analyses done after the results were known. Not part of exp4_plan.md, no model calls.

Q1  how much of the gain comes from predicting the default reply? (test items with a pre-generated opening message, where
    the dataset's fourth reply is a separately generated, short default reply)
Q2  do Swap and Typical histories differ from no information?
Q3  does the personal gain differ between item types, and does it depend on test items that the donor also answered?

    python3 -I exp4_posthoc.py        # writes results/exp4/posthoc_summary.md
"""
import json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import LETTERS, by_split, load_ca  # noqa: E402
from exp3_free import cluster_stat, fmt  # noqa: E402
from exp3_posthoc import type_gap  # noqa: E402
from exp4_build import OUT  # noqa: E402

CONDS = ("G", "Own", "Swap", "Typical")
DEFAULT = 3  # original position of the default reply


def load():
    """One dict per test item: person, item type, chosen reply and predicted reply per condition, as original positions."""
    choice = {r["id"]: r["choice"] for r in map(json.loads, (OUT / "pred_judgments_main.jsonl").open())}
    tests = {}
    for i in map(json.loads, (OUT / "pred_items_main.jsonl").open()):
        if i["cond"] in CONDS:
            t = tests.setdefault((i["aid"], i["cid"]), {"aid": i["aid"], "cid": i["cid"], "donor": i["donor"], "pre": i["pregenerated"],
                                                        "chosen": LETTERS.index(i["correct_original"])})
            t[i["cond"]] = i["order"][LETTERS.index(choice[i["id"]])]
    return list(tests.values())


def diff(tests, score, a, b, tag):
    d = defaultdict(list)
    for t in tests:
        d[t["aid"]].append(int(score(t, a)) - int(score(t, b)))
    return fmt(cluster_stat(d, tag=f"exp4-posthoc-{tag}-{a}-{b}"))


def not_in_donor_history(tests):
    """Test items whose text (message and four replies) is not also one of the 20 history items of the donor."""
    by = load_ca()
    text = lambda r: (r["prompt"], *r["replies"])  # noqa: E731
    split = {a: by_split(a, by) for a in {t["aid"] for t in tests}}
    hist = {a: {text(r) for r in h} for a, (_, h) in split.items()}
    item = {(a, r["cid"]): text(r) for a, (test, _) in split.items() for r in test}
    return [t for t in tests if item[(t["aid"], t["cid"])] not in hist[t["donor"]]]


def main():
    tests = load()
    pre = [t for t in tests if t["pre"]]
    share = lambda f: sum(map(f, pre)) / len(pre)  # noqa: E731
    correct = lambda t, c: t[c] == t["chosen"]  # noqa: E731
    parts = [("All replies (accuracy)", correct),
             ("Correct because the default reply was predicted", lambda t, c: correct(t, c) and t[c] == DEFAULT),
             ("Correct because another reply was predicted", lambda t, c: correct(t, c) and t[c] != DEFAULT),
             ("Right about default or not (any other reply counts)", lambda t, c: (t[c] == DEFAULT) == (t["chosen"] == DEFAULT))]
    L = ["# Experiment 4: exploratory analyses after the results were known", "",
         "Not part of exp4_plan.md. Statistics as in the plan (bootstrap over people, sign-flip test).", "",
         "## Q1. How much of the gain comes from predicting the default reply?", "",
         f"Test items with a pre-generated opening message ({len(pre)}). Rows 2 and 3 add up to row 1.", "",
         "| Part of accuracy | Own - Swap | Own - G |", "|---|---|---|"]
    for n, (name, f) in enumerate(parts):
        L.append(f"| {name} | {diff(pre, f, 'Own', 'Swap', n)} | {diff(pre, f, 'Own', 'G', n)} |")
    L += ["", f"Share of these items on which the default reply was chosen by the person: {share(lambda t: t['chosen'] == DEFAULT):.3f}; "
              "predicted by the model: " + ", ".join(f"{c} {share(lambda t: t[c] == DEFAULT):.3f}" for c in CONDS) + ".",
          "", f"Right about default or not, Swap - G: {diff(pre, parts[3][1], 'Swap', 'G', 'q1b')}", "",
          "## Q2. Histories that are not the person's own, compared with no information (all test items)", "",
          f"- Swap - G: {diff(tests, correct, 'Swap', 'G', 'q2')}",
          f"- Typical - G: {diff(tests, correct, 'Typical', 'G', 'q2')}", "",
          "## Q3. The personal gain (Own - Swap) by kind of item", "",
          "- Pre-generated minus written by the person: "
          + type_gap([(t["aid"], t["pre"], correct(t, "Own") - correct(t, "Swap")) for t in tests], "exp4"),
          f"- Without test items that are also in the donor's history: {diff(not_in_donor_history(tests), correct, 'Own', 'Swap', 'q3')}"]
    txt = "\n".join(L) + "\n"
    (OUT / "posthoc_summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
