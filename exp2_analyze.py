#!/usr/bin/env python3
"""Experiment 2 (PRISM): M1, M2 and the reported quantities of exp2_plan.md Section 5 (and the exploratory ablation).

    python3 -I exp2_analyze.py        # writes results/exp2-gpt-6.1-terra/summary.md
"""
import json, random, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp2_build import OUT, SEED  # noqa: E402
from exp2_free import user_stat  # noqa: E402


def load_stage(stage):
    items = [json.loads(l) for l in (OUT / f"items_{stage}.jsonl").open()]
    recs = {(r["pair_id"], r["cond"]): r for r in map(json.loads, (OUT / f"judgments_{stage}.jsonl").open())}
    pairs = {}
    for i in items:
        p = pairs.setdefault(i["pair_id"], {k: i[k] for k in ("uid", "cid", "correct", "gap", "conv_type", "a_provider",
                                                             "b_provider", "a_words", "b_words")} | {"ok": {}, "ch": {}})
        r = recs.get((i["pair_id"], i["cond"]))
        if r and r["choice"]:
            p["ok"][i["cond"]] = r["choice"] == i["correct"]
            p["ch"][i["cond"]] = r["choice"]
    return pairs, len(items), len(recs)


def boot_mean(vals_by_user, n_boot=5000, tag=""):
    users = sorted(vals_by_user)
    sums = [sum(vals_by_user[u]) for u in users]
    ns = [len(vals_by_user[u]) for u in users]
    est = sum(sums) / sum(ns)
    rng = random.Random(f"{SEED}-bm-{tag}")
    b = sorted(sum(sums[i] for i in idx) / sum(ns[i] for i in idx)
               for idx in ([rng.randrange(len(users)) for _ in users] for _ in range(n_boot)))
    return est, b[int(0.025 * n_boot)], b[int(0.975 * n_boot) - 1]


def diff(pairs, c1, c2, tag, keep=lambda p: True):
    d = defaultdict(list)
    disc = n = 0
    for p in pairs.values():
        if keep(p) and c1 in p["ok"] and c2 in p["ok"]:
            d[p["uid"]].append(int(p["ok"][c1]) - int(p["ok"][c2]))
            disc += p["ch"][c1] != p["ch"][c2]
            n += 1
    if not d:
        return None
    est, lo, hi, pv = user_stat(d, tag=tag)
    return {"est": est, "lo": lo, "hi": hi, "p": pv, "n": n, "users": len(d), "disagree": disc / n}


def fmt(r):
    return (f"{r['est']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], p = {r['p']:.4f}, "
            f"{r['n']} pairs / {r['users']} users, conditions disagree on {r['disagree']:.1%} of pairs")


def holds(r):
    return r is not None and r["lo"] > 0 and r["p"] < 0.05


def main():
    pairs, n_items, n_recs = load_stage("main")
    L = ["# Experiment 2 (PRISM) results: model gpt-6.1-terra", "",
         f"Main stage: {len(pairs)} test pairs from {len({p['uid'] for p in pairs.values()})} users; "
         f"{n_items} calls planned, {n_recs} recorded, "
         f"{sum(len(p['ok']) for p in pairs.values())} valid.", ""]

    m1, m2 = diff(pairs, "Own", "Swap", "m1"), diff(pairs, "Own", "G", "m2")
    L += ["## Pre-registered verdicts", "",
          "| # | Comparison | Estimate [95% CI], permutation p | Criterion: CI lower bound > 0 and p < 0.05 |", "|---|---|---|---|",
          f"| M1 (primary) | Own - Swap | {fmt(m1)} | {'holds' if holds(m1) else 'does not hold'} |",
          f"| M2 (secondary) | Own - G | {fmt(m2)} | {'holds' if holds(m2) else 'does not hold'} |", ""]
    if not holds(m1):
        L += [f"M1 not detected: the largest Own - Swap difference compatible with the data is about {m1['hi']:+.3f}.", ""]

    L += ["## Accuracy by condition (share of pairs where the model picked the reply the person rated higher)", "",
          "| Condition | Accuracy [95% CI] | Share choosing A |", "|---|---|---|"]
    for c in ["G", "Own", "Swap"]:
        v = defaultdict(list)
        for p in pairs.values():
            if c in p["ok"]:
                v[p["uid"]].append(int(p["ok"][c]))
        est, lo, hi = boot_mean(v, tag=c)
        a_share = sum(p["ch"][c] == "A" for p in pairs.values() if c in p["ch"]) / sum(c in p["ch"] for p in pairs.values())
        L.append(f"| {c} | {est:.3f} [{lo:.3f}, {hi:.3f}] | {a_share:.3f} |")
    free_f = OUT / "free_baselines_main.jsonl"
    if free_f.exists():
        fb = [json.loads(l) for l in free_f.open()]
        L += ["", "Rule-based baselines on the same pairs (exp2_free.py): " + ", ".join(
            f"{k} {sum(x[k] == x['correct'] for x in fb) / len(fb):.3f}"
            for k in ["Longer", "ModelStrength", "LenRuleOwn", "LenRuleSwap"]) + "."]
    sg = diff(pairs, "Swap", "G", "swap-g")
    L += ["", f"Swap - G (does the wrong person's information hurt?): {fmt(sg)}", ""]

    L += ["## M1 and M2 by subgroup (reported, not criteria)", "", "| Subgroup | Own - Swap | Own - G |", "|---|---|---|"]
    groups = [("gap 10-19", lambda p: 10 <= p["gap"] < 20), ("gap 20-39", lambda p: 20 <= p["gap"] < 40),
              ("gap >= 40", lambda p: p["gap"] >= 40)]
    groups += [(t, (lambda t: lambda p: p["conv_type"] == t)(t)) for t in ["unguided", "values guided", "controversy guided"]]
    groups += [("no OpenAI reply in the pair (same-family sensitivity)",
                lambda p: "openai" not in (p["a_provider"], p["b_provider"]))]
    for name, keep in groups:
        a, b = diff(pairs, "Own", "Swap", "sub1-" + name, keep), diff(pairs, "Own", "G", "sub2-" + name, keep)
        L.append(f"| {name} | {a['est']:+.3f} [{a['lo']:+.3f}, {a['hi']:+.3f}] (n={a['n']}) | "
                 f"{b['est']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] |")

    if (OUT / "judgments_ablation.jsonl").exists():
        ab, _, _ = load_stage("ablation")
        for pid, p in ab.items():
            if pid in pairs:
                p["ok"].update(pairs[pid]["ok"])
                p["ch"].update(pairs[pid]["ch"])
        L += ["", "## Exploratory ablation: which information helps (not pre-registered criteria)", "",
              "| Comparison | Estimate [95% CI], p |", "|---|---|"]
        for c1, c2 in [("Survey", "G"), ("Hist", "G"), ("Own", "Survey"), ("Own", "Hist")]:
            r = diff(ab, c1, c2, f"abl-{c1}-{c2}")
            if r:
                L.append(f"| {c1} - {c2} | {fmt(r)} |")

    txt = "\n".join(L) + "\n"
    (OUT / "summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
