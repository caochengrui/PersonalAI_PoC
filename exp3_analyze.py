#!/usr/bin/env python3
"""Experiment 3: H1-H3, V1-V3, C and the reported curves of exp3_plan.md Section 5.

    python3 -I exp3_analyze.py        # writes results/exp3/summary.md
"""
import json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import KS, OUT  # noqa: E402
from exp3_free import boot_mean, cluster_stat, fmt, holds  # noqa: E402


def load(stage="main"):
    items = [json.loads(l) for l in (OUT / f"pred_items_{stage}.jsonl").open()]
    recs = {r["id"]: r for r in map(json.loads, (OUT / f"pred_judgments_{stage}.jsonl").open())}
    # tests[(aid, cid)] = {"pre": bool, "truth": {side: letter}, "pred": {(side, cond, k): letter}}
    tests = {}
    for i in items:
        t = tests.setdefault((i["aid"], i["cid"]), {"aid": i["aid"], "pre": i["pregenerated"],
                                                    "truth": {"real": i["real_correct"], "virtual": i["virtual_correct"]},
                                                    "pred": {}})
        r = recs.get(i["id"])
        if r and r["choice"]:
            sides = ("real", "virtual") if i["side"] == "both" else (i["side"],)
            for s in sides:
                t["pred"][(s, i["cond"], i["k"])] = r["choice"]
    return tests, len(items), len(recs), sum(1 for r in recs.values() if r["choice"])


def ok(t, side, cond, k):
    p, truth = t["pred"].get((side, cond, k)), t["truth"][side]
    return None if p is None or truth is None else int(p == truth)


QUANT = {
    "growth": lambda t, s: [(+1, "Own", 20), (-1, "Swap", 20), (-1, "Own", 5), (+1, "Swap", 5)],
    "gain20": lambda t, s: [(+1, "Own", 20), (-1, "Swap", 20)],
    "own20_g": lambda t, s: [(+1, "Own", 20), (-1, "G", 0)],
}
NAMES = {"growth": "gain(20) - gain(5) = (Own-20 - Swap-20) - (Own-5 - Swap-5)",
         "gain20": "gain(20) = Own-20 - Swap-20", "own20_g": "Own-20 - G"}


def item_d(t, side, q):
    terms = QUANT[q](t, side)
    v = [ok(t, side, c, k) for _, c, k in terms]
    return None if None in v else sum(sgn * x for (sgn, _, _), x in zip(terms, v))


def quantity(tests, side, q, keep=lambda t: True, tag=""):
    d = defaultdict(list)
    for t in tests.values():
        if keep(t):
            x = item_d(t, side, q)
            if x is not None:
                d[t["aid"]].append(x)
    return cluster_stat(d, tag=f"{tag}-{side}-{q}") if d else None


def compare(tests, q, keep=lambda t: True, tag=""):
    d = defaultdict(list)
    for t in tests.values():
        if keep(t):
            r, v = item_d(t, "real", q), item_d(t, "virtual", q)
            if r is not None and v is not None:
                d[t["aid"]].append(v - r)
    return cluster_stat(d, tag=f"{tag}-cmp-{q}") if d else None


def verdict(r):
    return "holds" if holds(r) else "does not hold"


def main():
    tests, n_items, n_recs, n_valid = load()
    people = {t["aid"] for t in tests.values()}
    L = ["# Experiment 3 results: real people (Community Alignment) vs virtual people (Twin-2K-500 agents)", "",
         f"Main stage: {len(people)} people, {len(tests)} test items; prediction calls planned {n_items}, recorded "
         f"{n_recs}, valid {n_valid}. Test items without a virtual choice: "
         f"{sum(t['truth']['virtual'] is None for t in tests.values())}.", "",
         "## Pre-registered verdicts", "",
         "Criterion: 95% CI lower bound > 0 and permutation p < 0.05.", "",
         "| # | Quantity | Real people | Verdict | Virtual people | Verdict | Conclusions agree? | Virtual - real [95% CI], p | Magnitudes differ? |",
         "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for n, q in enumerate(["growth", "gain20", "own20_g"], 1):
        r, v, c = quantity(tests, "real", q, tag="main"), quantity(tests, "virtual", q, tag="main"), compare(tests, q, tag="main")
        res[q] = (r, v, c)
        agree = holds(r) == holds(v)
        differ = c["lo"] > 0 or c["hi"] < 0
        L.append(f"| H{n} / V{n}{' (primary)' if n == 1 else ''} | {NAMES[q]} | {fmt(r)} | {verdict(r)} | {fmt(v)} | "
                 f"{verdict(v)} | {'yes' if agree else 'no'} | {c['est']:+.3f} [{c['lo']:+.3f}, {c['hi']:+.3f}], "
                 f"p = {c['p']:.4f} | {'yes' if differ else 'no'} |")
    for q, (r, v, _) in res.items():
        for side, x in (("real", r), ("virtual", v)):
            if not holds(x):
                L.append(f"- {side}, {NAMES[q]}: not detected; the largest value compatible with the data is about {x['hi']:+.3f}.")
    L += ["", "## Accuracy curves (share of test items where the predicted reply is the one the person chose; chance 0.25)", "",
          "| Condition | k | Real people [95% CI] | Virtual people [95% CI] |", "|---|---|---|---|"]
    for cond, k in [("G", 0)] + [(c, k) for k in KS for c in ("Own", "Swap")]:
        cells = []
        for side in ("real", "virtual"):
            v = defaultdict(list)
            for t in tests.values():
                x = ok(t, side, cond, k)
                if x is not None:
                    v[t["aid"]].append(x)
            m, lo, hi = boot_mean(v, tag=f"curve-{side}-{cond}-{k}")
            cells.append(f"{m:.3f} [{lo:.3f}, {hi:.3f}]")
        L.append(f"| {cond} | {k} | {cells[0]} | {cells[1]} |")
    L += ["", "## Personal gain and gain over G at each k (reported, not criteria)", "",
          "| k | Real: Own - Swap | Real: Own - G | Virtual: Own - Swap | Virtual: Own - G |", "|---|---|---|---|---|"]
    for k in KS:
        QUANT[f"os{k}"] = (lambda k: lambda t, s: [(+1, "Own", k), (-1, "Swap", k)])(k)
        QUANT[f"og{k}"] = (lambda k: lambda t, s: [(+1, "Own", k), (-1, "G", 0)])(k)
        cells = []
        for side in ("real", "virtual"):
            for q in (f"os{k}", f"og{k}"):
                r = quantity(tests, side, q, tag="curve")
                cells.append(f"{r['est']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], p = {r['p']:.3f}")
        L.append(f"| {k} | " + " | ".join(cells) + " |")
    L += ["", "## Sensitivity: test items with a pre-generated opening message only", "",
          "| Quantity | Real people | Virtual people | Virtual - real |", "|---|---|---|---|"]
    pre = lambda t: t["pre"]  # noqa: E731
    for q in ["growth", "gain20", "own20_g"]:
        r, v, c = quantity(tests, "real", q, pre, "pre"), quantity(tests, "virtual", q, pre, "pre"), compare(tests, q, pre, "pre")
        L.append(f"| {NAMES[q]} | {fmt(r)} | {fmt(v)} | {fmt(c)} |")
    txt = "\n".join(L) + "\n"
    (OUT / "summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
