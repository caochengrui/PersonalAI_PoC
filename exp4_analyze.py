#!/usr/bin/env python3
"""Experiment 4: S1-S4 and the reported quantities of exp4_plan.md Sections 5 and 6 (main stage only).

    python3 -I exp4_analyze.py        # writes results/exp4/summary.md
"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import LETTERS, OUT as OUT3, by_split, load_ca  # noqa: E402
from exp3_free import boot_mean, cluster_stat, fmt, holds  # noqa: E402
from exp4_build import OUT, shuffled  # noqa: E402

CONDS = ("G", "Own", "Swap", "Typical", "G0")
OLD = {("G", 0): "G", ("Own", 20): "Own", ("Swap", 20): "Swap"}  # conditions of Experiment 3 used here


def load():
    """One dict per test item: person, item type, and 1/0 (or None if the call is missing) for each condition of this
    experiment ("Own") and of Experiment 3 ("Own3")."""
    items = [json.loads(l) for l in (OUT / "pred_items_main.jsonl").open()]
    f = OUT / "pred_judgments_main.jsonl"
    recs = {r["id"]: r["choice"] for r in map(json.loads, f.open())} if f.exists() else {}
    if len(recs) < len(items):
        raise SystemExit(f"main stage incomplete: {len(recs)} of {len(items)} calls recorded; the analysis runs once, at the end")
    tests, info = {}, {}
    for i in items:
        key = (i["aid"], i["cid"])
        t = tests.setdefault(key, {"aid": i["aid"], "cid": i["cid"], "donor": i["donor"], "pre": i["pregenerated"]})
        p = recs[i["id"]]
        t[i["cond"]] = None if p is None else int(p == i["correct"])
        info[key] = i["correct_original"]
        if i["cond"] == "G0":
            t["pred_G0"] = p
    for r in map(json.loads, (OUT3 / "pred_judgments_main.jsonl").open()):
        name, key = OLD.get((r["cond"], r["k"])), (r["aid"], r["cid"])
        if name and r["side"] in ("real", "both"):
            tests[key][name + "3"] = None if r["choice"] is None else int(r["choice"] == info[key])
            if name == "G":
                tests[key]["pred_G3"] = r["choice"]
    return list(tests.values()), len(items), sum(c is not None for c in recs.values())


def diff(tests, terms, tag, keep=lambda t: True):
    """Sum of sign x correctness per item, averaged over items, with the statistics of Experiment 3."""
    d = defaultdict(list)
    for t in tests:
        if keep(t) and all(t[c] is not None for _, c in terms):
            d[t["aid"]].append(sum(s * t[c] for s, c in terms))
    return cluster_stat(d, tag=f"exp4-{tag}")


def letter_rule(tests):
    """Always predict the letter chosen most often in the history (shuffled letters), own minus donor's history."""
    by = load_ca()
    top = {}
    for a in {t["aid"] for t in tests}:
        n = Counter(shuffled(r)["chosen"] for r in by_split(a, by)[1])
        top[a] = min(LETTERS, key=lambda x: (-n[x], x))
    truth = {(a, r["cid"]): shuffled(r)["chosen"] for a in top for r in by_split(a, by)[0]}
    d = defaultdict(list)
    for t in tests:
        y = truth[(t["aid"], t["cid"])]
        d[t["aid"]].append(int(top[t["aid"]] == y) - int(top[t["donor"]] == y))
    return cluster_stat(d, tag="exp4-letter")


S = [("S1 (primary)", "Own - Swap", [(1, "Own"), (-1, "Swap")]),
     ("S2", "Own - G", [(1, "Own"), (-1, "G")]),
     ("S3", "Own - Typical", [(1, "Own"), (-1, "Typical")]),
     ("S4", "(Own - Swap in Experiment 3) - (Own - Swap here)", [(1, "Own3"), (-1, "Swap3"), (-1, "Own"), (1, "Swap")])]


def reading(s1, s4):
    """The interpretation table of Section 5."""
    if s4["hi"] < 0:
        return "Unexpected: the gain is larger without the original letters (S4 below 0)."
    if holds(s1):
        return ("Both sources contribute: part of the original gain depended on the order and letters, and part comes "
                "from the replies." if s4["lo"] > 0 else
                "The gain comes from the replies themselves. No loss from removing the letters is detected.")
    return ("The original gain depended largely on the order and letters." if s4["lo"] > 0 else
            f"Inconclusive. The largest gain compatible with the data is about {s1['hi']:+.3f}.")


def main():
    tests, n_items, n_valid = load()
    res = {name.split()[0]: diff(tests, terms, name.split()[0]) for name, _, terms in S}
    drift = diff(tests, [(1, "G0"), (-1, "G3")], "drift")
    changed = drift["lo"] > 0 or drift["hi"] < 0
    L = ["# Experiment 4 results: shuffled reply order (real people)", "",
         f"Main stage: {len({t['aid'] for t in tests})} people, {len(tests)} test items; calls {n_items}, valid {n_valid}.", "",
         "## Hypotheses", "", "Criterion: 95% CI lower bound > 0 and permutation p < 0.05.", "",
         "| # | Quantity | Estimate [95% CI], p | Verdict |", "|---|---|---|---|"]
    for name, text, _ in S:
        r = res[name.split()[0]]
        L.append(f"| {name} | {text} | {fmt(r)} | {'holds' if holds(r) else 'does not hold'} |")
    L += ["", f"Reading fixed in the plan: {reading(res['S1'], res['S4'])}"
          + (" **S4 is unreliable (see the check for model change), so only the S1 part of this reading counts.**" if changed else ""), "",
          "## Accuracy (chance 0.25)", "", "| Condition | Here [95% CI] | Experiment 3, original order [95% CI] |", "|---|---|---|"]
    for cond in CONDS:
        cells = []
        for c in (cond, {"G0": "G"}.get(cond, cond) + "3"):
            v = defaultdict(list)
            for t in tests:
                if t.get(c) is not None:
                    v[t["aid"]].append(t[c])
            cells.append("{:.3f} [{:.3f}, {:.3f}]".format(*boot_mean(v, tag=f"exp4-acc-{c}")) if v else "not run")
        L.append(f"| {cond}{' (original order)' if cond == 'G0' else ''} | {cells[0]} | {cells[1]} |")
    L += ["", "## By item type (reported, not criteria)", "",
          "| Quantity | Pre-generated opening message | Written by the person |", "|---|---|---|"]
    for name, text, terms in S[:3]:
        cells = [fmt(diff(tests, terms, f"{name[:2]}-{pre}", lambda t: t["pre"] == pre)) for pre in (True, False)]
        L.append(f"| {text} | {cells[0]} | {cells[1]} |")
    both = [t for t in tests if t["pred_G0"] and t["pred_G3"]]
    L += ["", "## Checks", "",
          f"- Shuffling: most-frequent-letter rule, own - donor (should be near 0): {fmt(letter_rule(tests))}",
          f"- Model change: G0 - Experiment 3's G: {fmt(drift)}; same letter predicted on "
          f"{sum(t['pred_G0'] == t['pred_G3'] for t in both) / len(both):.1%} of {len(both)} items. "
          + ("The CI excludes 0: S4 is unreliable." if changed else "The CI includes 0.")]
    txt = "\n".join(L) + "\n"
    (OUT / "summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
