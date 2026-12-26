#!/usr/bin/env python3
"""Experiment 3: exploratory analyses done after the results were known. Not part of exp3_plan.md, no model calls.

Motivated by an external review of the paper (December 2026):
P1  letter rule: always predict the letter the person chose most often in their history
P2  survey validation with a baseline that uses no information about the person
P3  the personal gain by item type (opening message pre-generated or written by the annotator)
P4  is a person's tendency to choose reply D stable, and does it carry over between item types?
P5  are a virtual person's choices related because they were generated in the same call?
P6  counts quoted in the paper
P7  does another person's history help or mislead the model, compared with no information?
P8  spread across people of the share of each letter (named in the plan, F3, but not printed by exp3_free.py)
Statistics are those of exp3_free.py (bootstrap over people, sign-flip test).

    python3 -I exp3_posthoc.py        # writes results/exp3/posthoc_summary.md
"""
import json, math, random, sys
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import KS, LETTERS, OUT, SEED, by_split, ca_group, donors_for, pairing, twin_groups  # noqa: E402
from exp3_free import SIM, SPECS, boot_mean, cluster_stat, fmt, main_people, pearson, read_formatted, virtual_choices  # noqa: E402

SIDES = ("real", "virtual")


def load():
    by, people, sample = main_people()
    vch = virtual_choices()
    choice = {"real": {a: {r["cid"]: r["chosen"] for r in by[a]} for a in sample}, "virtual": vch}
    ok = {}  # (side, condition, person, conversation) -> prediction correct, for k = 20
    for r in map(json.loads, (OUT / "pred_judgments_main.jsonl").open()):
        if r["side"] in SIDES and r["k"] == 20:
            ok[(r["side"], r["cond"], r["aid"], r["cid"])] = int(r["choice"] == choice[r["side"]][r["aid"]][r["cid"]])
    return by, people, sample, choice, ok


def mean(v):
    return sum(v) / len(v)


def items(sample, by, value, keep=lambda a, t: True):
    """{person: [value(person, test item)]} over the test items that are kept."""
    d = defaultdict(list)
    for a in sample:
        for t in by_split(a, by)[0]:
            if keep(a, t):
                d[a].append(value(a, t))
    return d


def p1_p3(by, sample, choice, ok):
    donors = donors_for("main", sample)
    top = {s: {} for s in SIDES}
    for s in SIDES:
        for a in sample:
            n = Counter(choice[s][a][r["cid"]] for r in by_split(a, by)[1])
            top[s][a] = min(LETTERS, key=lambda x: (-n[x], x))

    def rule(s):
        return lambda a, t: int(top[s][a] == choice[s][a][t["cid"]]) - int(top[s][donors[a]] == choice[s][a][t["cid"]])

    def model(s):
        return lambda a, t: ok[(s, "Own", a, t["cid"])] - ok[(s, "Swap", a, t["cid"])]

    def stat(value, tag, keep=lambda a, t: True):
        return cluster_stat(items(sample, by, value, keep), tag=f"posthoc-{tag}")

    L = ["## P1. Letter rule: predict the letter chosen most often in the 20 history items", "",
         "| People | Rule, own history | Rule, donor's history | Own - donor of the rule | Own-20 - Swap-20 of the model |",
         "|---|---|---|---|---|"]
    for s in SIDES:
        acc = [boot_mean(items(sample, by, lambda a, t, w=w: int(top[s][w(a)] == choice[s][a][t["cid"]])), tag=f"p1-{s}-{i}")[0]
               for i, w in enumerate((lambda a: a, lambda a: donors[a]))]
        L.append(f"| {s} | {acc[0]:.3f} | {acc[1]:.3f} | {fmt(stat(rule(s), f'p1-{s}'))} | {fmt(stat(model(s), f'p1m-{s}'))} |")
    L += ["", "The model's Own-20 - Swap-20, split by whether the person and the donor have the same most frequent letter "
              "(where they do, the letter rule gives no advantage to the person's own history):", "",
          "| People | Same letter | Different letter |", "|---|---|---|"]
    for s in SIDES:
        c = [fmt(stat(model(s), f"p1-{s}-{same}", lambda a, t: (top[s][a] == top[s][donors[a]]) == same)) for same in (True, False)]
        L.append(f"| {s} | {c[0]} | {c[1]} |")

    L += ["", "## P3. Own-20 - Swap-20 by item type", "",
          "| People | Pre-generated opening message | Written by the annotator |", "|---|---|---|"]
    for s in SIDES:
        c = [fmt(stat(model(s), f"p3-{s}-{pre}", lambda a, t: bool(t["pregenerated"]) == pre)) for pre in (True, False)]
        L.append(f"| {s} | {c[0]} | {c[1]} |")
    c = [fmt(stat(lambda a, t: model("virtual")(a, t) - model("real")(a, t), f"p3-diff-{pre}",
                  lambda a, t: bool(t["pregenerated"]) == pre)) for pre in (True, False)]
    L.append(f"| virtual - real | {c[0]} | {c[1]} |")
    tests = [(a, t) for a in sample for t in by_split(a, by)[0]]
    L += ["", "Pre-generated minus written (does the gain differ between the item types?):", ""]
    for name, f in (("real", model("real")), ("virtual", model("virtual")),
                    ("virtual - real", lambda a, t: model("virtual")(a, t) - model("real")(a, t))):
        L.append(f"- {name}: {type_gap([(a, bool(t['pregenerated']), f(a, t)) for a, t in tests], name)}")
    return L + [""]


def type_gap(rows, tag):
    """rows: (person, pre-generated?, value). Mean over pre-generated items minus mean over written ones, with a 95%
    bootstrap CI over people; every resample keeps a person's items of both types."""
    per = defaultdict(lambda: [0, 0, 0, 0])
    for a, pre, v in rows:
        k = 0 if pre else 2
        per[a][k] += v
        per[a][k + 1] += 1
    people = [per[a] for a in sorted(per)]

    def gap(x):
        s = [sum(c) for c in zip(*x)]
        return s[0] / s[1] - s[2] / s[3]
    rng = random.Random(f"{SEED}-gap-{tag}")
    b = sorted(gap(rng.choices(people, k=len(people))) for _ in range(5000))
    return f"{gap(people):+.3f} [{b[124]:+.3f}, {b[4874]:+.3f}]"


def p2(paired):
    cols = [m["formatted_column"] for m in json.loads((SIM / "wave4_formatted_to_catalog_mapping.json").read_text())]
    base = SIM / SPECS["Text Persona"]
    early, late = (read_formatted(base / f"responses_{w}_formatted.csv") for w in ("wave1_3", "wave4"))
    width, order = {}, {}
    for c in cols:
        v = [d[c] for src in (early, late) for d in src.values() if c in d]
        width[c] = max(v) - min(v)
        order[c] = sorted(d[c] for d in early.values() if c in d)

    def others_median(pid):
        out = {}
        for c in cols:
            v = order[c]
            m = len(v)
            if c in early[pid]:  # median of the sorted list with this person's own answer taken out
                k, m = bisect_left(v, early[pid][c]), m - 1
                at = lambda i: v[i + (i >= k)]  # noqa: E731
            else:
                at = lambda i: v[i]  # noqa: E731
            out[c] = (at((m - 1) // 2) + at(m // 2)) / 2
        return out

    def score(pred, pid):
        t = late[pid]
        a = [1 - min(1.0, abs(pred[c] - t[c]) / width[c]) for c in cols if c in pred and c in t]
        return sum(a) / len(a)

    agents = {name: read_formatted(SIM / d / "responses_llm_imputed_formatted.csv") for name, d in SPECS.items()}
    methods = {"The person's own earlier answers (retest)": early.__getitem__,
               "Agent, full survey text (default temperature)": agents["Text Persona (Default Temperature)"].__getitem__,
               "Agent, demographics only": agents["Demographics Only"].__getitem__,
               "Median of the other participants' earlier answers": others_median}
    acc = {m: {p: score(f(p), p) for p in late} for m, f in methods.items()}
    retest = acc["The person's own earlier answers (retest)"]
    L = ["## P2. Survey validation with a baseline that uses no information about the person", "",
         "Same accuracy as F0 (1 - |answer - truth| / range, truth = wave 4). The last row uses the same questions answered "
         "by other people, which the agents did not see; it shows how much of the score needs no knowledge of the person.", "",
         "| Answers | All participants: accuracy [95% CI] | normalized [95% CI] | Paired with an annotator: accuracy [95% CI] | normalized [95% CI] |",
         "|---|---|---|---|---|"]
    groups = (sorted(late), sorted(paired))
    for m, v in acc.items():
        cells = ["{:.3f} [{:.3f}, {:.3f}]".format(*boot_mean({p: [x(p)] for p in g}, tag=f"posthoc-p2-{m}-{len(g)}-{i}"))
                 for g in groups for i, x in enumerate((v.__getitem__, lambda p: v[p] / retest[p]))]
        L.append(f"| {m} | " + " | ".join(cells) + " |")
    a, b = acc["Agent, full survey text (default temperature)"], acc["Median of the other participants' earlier answers"]
    for name, g in zip(("all", "paired"), groups):
        r = cluster_stat({p: [a[p] - b[p]] for p in g}, tag=f"posthoc-p2-{name}")
        L.append(f"{chr(10) if name == 'all' else ''}- Agent (full survey text) - median of others, {name}: {r['est']:+.3f} "
                 f"[{r['lo']:+.3f}, {r['hi']:+.3f}], p = {r['p']:.4f} ({r['people']} people)")
    n = Counter(sum(c in t for c in cols) for t in late.values())
    L.append(f"- Of the {len(cols)} wave-4 answer columns, each participant has "
             + " or ".join(f"{k} ({n[k]} people)" for k in sorted(n)) + ".")
    return L + [""]


def corr(x, y, tag, n=2000):
    """Pearson r with a bootstrap CI over people and a permutation p."""
    rng = random.Random(f"{SEED}-posthoc-{tag}")
    r, m = pearson(x, y), len(x)
    boots = []
    for _ in range(n):
        idx = [rng.randrange(m) for _ in range(m)]
        boots.append(pearson([x[i] for i in idx], [y[i] for i in idx]))
    boots.sort()
    hits, z = 0, y[:]
    for _ in range(n):
        rng.shuffle(z)
        hits += abs(pearson(x, z)) >= abs(r)
    return f"{r:+.3f} [{boots[int(0.025 * n)]:+.3f}, {boots[int(0.975 * n) - 1]:+.3f}], p = {(1 + hits) / (n + 1):.4f} (n = {m})"


def p4(by, people, sample, choice):
    share = lambda v: sum(c == "D" for c in v) / len(v)  # noqa: E731
    L = ["## P4. Tendency to choose reply D", "",
         "In first turns the fourth reply is a separately generated default reply (Zhang et al., arXiv 2507.09650, "
         "Appendix E.1). Correlations across people of the share of D choices.", "",
         "| Comparison | r [95% CI], p |", "|---|---|"]
    for s in SIDES:
        x, y = [], []
        for a in sample:
            test, hist = by_split(a, by)
            v = [choice[s][a][r["cid"]] for r in test + hist if r["pregenerated"]]
            if len(v) >= 8:
                x.append(share(v[::2]))
                y.append(share(v[1::2]))
        L.append(f"| {s}: two halves of the pre-generated items among the 25 used | {corr(x, y, f'p4-{s}')} |")
    P = {a: [r["chosen"] for r in by[a] if r["pregenerated"]] for a in people}
    O = {a: [r["chosen"] for r in by[a] if not r["pregenerated"]] for a in people}
    k = [a for a in people if len(P[a]) >= 5 and len(O[a]) >= 5]
    L += [f"| real, all conversations: two halves of the pre-generated items | {corr([share(P[a][::2]) for a in k], [share(P[a][1::2]) for a in k], 'p4-pp')} |",
          f"| real, all conversations: two halves of the items the person wrote | {corr([share(O[a][::2]) for a in k], [share(O[a][1::2]) for a in k], 'p4-oo')} |",
          f"| real, all conversations: pre-generated vs written by the person | {corr([share(P[a]) for a in k], [share(O[a]) for a in k], 'p4-po')} |",
          "", "A habit for the position D would carry over between the two item types. The person-written items are few per "
              "person, so their own reliability is low and the last correlation is limited by it.", ""]
    for pre, name in ((True, "pre-generated"), (False, "person-written")):
        w = [[len(x.split()) for x in r["replies"]] for a in sample for part in by_split(a, by) for r in part
             if bool(r["pregenerated"]) == pre]
        L.append(f"- Reply D is the shortest of the four on {sum(x[3] < min(x[:3]) for x in w) / len(w):.1%} of the {len(w)} "
                 f"{name} items used.")
    return L + [""]


def p5(by, sample, choice):
    """Letter agreement between a test item and the history items of the same person, by whether the virtual person
    answered them in the same call. Real people did not answer in these calls and serve as a reference."""
    call = {}
    for r in map(json.loads, (OUT / "sim_judgments_main.jsonl").open()):
        call.update({(r["aid"], c): r["id"] for c in r["cids"]})
    L = ["## P5. Choices of virtual people generated in the same call", "",
         "| People | Same letter, history items of the same call | Same letter, history items of other calls | Difference |", "|---|---|---|---|"]
    n = 0
    for s in SIDES:
        same, other, d = defaultdict(list), defaultdict(list), defaultdict(list)
        for a in sample:
            test, hist = by_split(a, by)
            for t in test:
                x = {True: [], False: []}
                for h in hist:
                    x[call[(a, t["cid"])] == call[(a, h["cid"])]].append(choice[s][a][t["cid"]] == choice[s][a][h["cid"]])
                n += bool(x[True]) and s == "real"
                if x[True] and x[False]:
                    u, v = (sum(x[k]) / len(x[k]) for k in (True, False))
                    same[a].append(u), other[a].append(v), d[a].append(u - v)
        cells = [f"{boot_mean(q, tag=f'p5-{s}-{i}')[0]:.3f}" for i, q in enumerate((same, other))]
        L.append(f"| {s} | {cells[0]} | {cells[1]} | {fmt(cluster_stat(d, tag=f'p5-{s}'))} |")
    return L + ["", f"Test items whose virtual choice was generated in the same call as at least one history item: {n} of {5 * len(sample)}.", ""]


def p6(by, people, sample, choice, pair):
    group = {pid: (sex, age) for pid, sex, age in twin_groups()}
    text = lambda r: (r["prompt"], *r["replies"])  # noqa: E731
    agree = boot_mean(items(sample, by, lambda a, t: int(choice["real"][a][t["cid"]] == choice["virtual"][a][t["cid"]])), tag="p6-agree")
    return ["## P6. Counts quoted in the paper", "",
            f"- Pairs matched on both sex and age group: {sum(ca_group(by[a][0]['demo']) == group[pair[a]] for a in sample)} of {len(sample)}.",
            "- Virtual person and paired real person chose the same reply, test items only: {:.3f} [{:.3f}, {:.3f}].".format(*agree),
            f"- Eligible people with an exactly repeated item (same message and replies) among their valid conversations: "
            f"{sum(len({text(r) for r in by[a]}) < len(by[a]) for a in people)} of {len(people)}."]


def p7(by, sample, choice):
    pred = {(r["side"], r["cond"], r["k"], r["aid"], r["cid"]): r["choice"]
            for r in map(json.loads, (OUT / "pred_judgments_main.jsonl").open()) if r["cond"] in ("G", "Swap")}
    L = ["", "## P7. Another person's history compared with no information (Swap-k - G)", "",
         "| k | Real people | Virtual people |", "|---|---|---|"]
    for k in KS:
        cells = []
        for s in SIDES:
            def value(a, t):
                y = choice[s][a][t["cid"]]
                return int(pred[(s, "Swap", k, a, t["cid"])] == y) - int(pred[("both", "G", 0, a, t["cid"])] == y)
            cells.append(fmt(cluster_stat(items(sample, by, value), tag=f"p7-{s}-{k}")))
        L.append(f"| {k} | {cells[0]} | {cells[1]} |")
    return L + [""]


def p8(by, sample, choice):
    L = ["## P8. Spread across people of the share of each letter", "",
         "Standard deviation across people of each person's share over the 25 items. Named in exp3_plan.md (Section 7, F3) "
         "but not printed by exp3_free.py.", "", "| People | A | B | C | D |", "|---|---|---|---|---|"]
    for s in SIDES:
        sds = []
        for x in LETTERS:
            v = [mean([choice[s][a][r["cid"]] == x for part in by_split(a, by) for r in part]) for a in sample]
            mu = mean(v)
            sds.append(math.sqrt(sum((y - mu) ** 2 for y in v) / (len(v) - 1)))
        L.append(f"| {s} | " + " | ".join(f"{x:.3f}" for x in sds) + " |")
    return L


def main():
    by, people, sample, choice, ok = load()
    pair = pairing(people, by)
    a = p1_p3(by, sample, choice, ok)
    cut = a.index("## P3. Own-20 - Swap-20 by item type")
    L = ["# Experiment 3: exploratory analyses after the results were known", "",
         "Not part of exp3_plan.md. Written in December 2026 after an external review; see the header of exp3_posthoc.py.", ""]
    L += a[:cut] + p2({pair[u] for u in sample}) + a[cut:] + p4(by, people, sample, choice)
    L += p5(by, sample, choice) + p6(by, people, sample, choice, pair) + p7(by, sample, choice) + p8(by, sample, choice)
    txt = "\n".join(L).rstrip() + "\n"
    (OUT / "posthoc_summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
