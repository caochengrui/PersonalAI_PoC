#!/usr/bin/env python3
"""Experiment 3: analyses without model calls (exp3_plan.md Section 7).

F0 needs only the Twin-2K-500 files. F1-F3 also need the main stage's Step-2 output (virtual people's choices);
F3's comparison with the G prediction needs the main prediction output and is skipped until it exists.

    python3 -I exp3_free.py          # writes results/exp3/free_summary.md
"""
import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import (LETTERS, N_HIST, N_TEST, OUT, ROOT, SEED, by_split, load_ca, eligible, samples,  # noqa: E402
                        donors_for, pairing)

SIM = ROOT / "data" / "twin" / "sim"
SPECS = {"Text Persona (Default Temperature)": "Text_Persona__Default_Temperature__-_GPT4.1-mini",
         "Text Persona": "Text_Persona_-_GPT4.1-mini",
         "Demographics Only": "Demographics_Only_-_GPT4.1-mini"}


# ---------- statistics shared with exp3_analyze.py ----------

def cluster_stat(d_by_person, n_boot=5000, n_perm=10_000, tag=""):
    """d_by_person: {person: [d per item]}. Mean over items, person-cluster bootstrap CI, sign-flip p."""
    people = sorted(d_by_person)
    sums = [sum(d_by_person[u]) for u in people]
    ns = [len(d_by_person[u]) for u in people]
    est = sum(sums) / sum(ns)
    rng = random.Random(f"{SEED}-boot-{tag}")
    boots = []
    for _ in range(n_boot):
        idx = [rng.randrange(len(people)) for _ in people]
        boots.append(sum(sums[i] for i in idx) / sum(ns[i] for i in idx))
    boots.sort()
    lo, hi = boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]
    obs, hits = abs(sum(sums)), 0
    rng = random.Random(f"{SEED}-perm-{tag}")
    for _ in range(n_perm):
        hits += abs(sum(s if rng.random() < 0.5 else -s for s in sums)) >= obs - 1e-12
    return {"est": est, "lo": lo, "hi": hi, "p": (1 + hits) / (n_perm + 1), "n": sum(ns), "people": len(people)}


def boot_mean(v_by_person, n_boot=5000, tag=""):
    people = sorted(v_by_person)
    sums = [sum(v_by_person[u]) for u in people]
    ns = [len(v_by_person[u]) for u in people]
    rng = random.Random(f"{SEED}-bm-{tag}")
    b = sorted(sum(sums[i] for i in idx) / sum(ns[i] for i in idx)
               for idx in ([rng.randrange(len(people)) for _ in people] for _ in range(n_boot)))
    return sum(sums) / sum(ns), b[int(0.025 * n_boot)], b[int(0.975 * n_boot) - 1]


def holds(r):
    return r is not None and r["lo"] > 0 and r["p"] < 0.05


def fmt(r):
    return f"{r['est']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], p = {r['p']:.4f} ({r['n']} items / {r['people']} people)"


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy) if sx and sy else float("nan")


# ---------- F0: validation of the agents on Twin-2K-500 ----------

def read_formatted(path):
    rows = list(csv.reader(path.open(newline="")))
    head, data = rows[0], rows[2:]  # row 1 holds the question texts
    i_id = head.index("TWIN_ID")
    out = {}
    for r in data:
        vals = {}
        for j, h in enumerate(head):
            try:
                vals[h] = float(r[j])
            except (ValueError, IndexError):
                pass
        out[r[i_id]] = vals
    return out


def f0():
    cols = [m["formatted_column"] for m in json.loads((SIM / "wave4_formatted_to_catalog_mapping.json").read_text())]
    base = SIM / SPECS["Text Persona"]
    w13, w4 = read_formatted(base / "responses_wave1_3_formatted.csv"), read_formatted(base / "responses_wave4_formatted.csv")
    rng_col = {}
    for c in cols:
        v = [d[c] for src in (w13, w4) for d in src.values() if c in d]
        if v and max(v) > min(v):
            rng_col[c] = (min(v), max(v))

    def acc(pred, truth):
        per = {}
        for pid, t in truth.items():
            p = pred.get(pid, {})
            a = [1 - min(1.0, abs(p[c] - t[c]) / (rng_col[c][1] - rng_col[c][0])) for c in rng_col if c in p and c in t]
            if a:
                per[pid] = sum(a) / len(a)
        return per

    def col_level(pred, truth):
        a = []
        for c in rng_col:
            v = [1 - min(1.0, abs(pred[pid][c] - t[c]) / (rng_col[c][1] - rng_col[c][0]))
                 for pid, t in truth.items() if c in t and c in pred.get(pid, {})]
            if v:
                a.append(sum(v) / len(v))
        return sum(a) / len(a)

    retest = acc(w13, w4)
    agents = {name: read_formatted(SIM / d / "responses_llm_imputed_formatted.csv") for name, d in SPECS.items()}
    L = ["## F0. Validation of the agents (Twin-2K-500 published GPT-4.1-mini simulations)", "",
         f"Columns used: {len(rng_col)} of {len(cols)} mapped wave-4 answer columns (the rest have no spread). "
         f"Item accuracy = 1 - |answer - truth| / range; truth = wave-4 answer.", "",
         "| Agent | People | Accuracy (mean over people) [95% CI] | Column-level mean | Normalized: mean of per-person agent/retest [95% CI] | Ratio of means |",
         "|---|---|---|---|---|---|"]
    m_re, lo_re, hi_re = boot_mean({p: [v] for p, v in retest.items()}, tag="f0-retest")
    L.append(f"| Human retest (waves 1-3 vs wave 4) | {len(retest)} | {m_re:.3f} [{lo_re:.3f}, {hi_re:.3f}] | "
             f"{col_level(w13, w4):.3f} | 1 | 1 |")
    per = {}
    for name, pred in agents.items():
        a = acc(pred, w4)
        per[name] = a
        m, lo, hi = boot_mean({p: [v] for p, v in a.items()}, tag=f"f0-{name}")
        norm = {p: [a[p] / retest[p]] for p in a if p in retest and retest[p] > 0}
        nm, nlo, nhi = boot_mean(norm, tag=f"f0n-{name}")
        L.append(f"| {name} | {len(a)} | {m:.3f} [{lo:.3f}, {hi:.3f}] | {col_level(pred, w4):.3f} | "
                 f"{nm:.3f} [{nlo:.3f}, {nhi:.3f}] | {m / m_re:.3f} |")
    d = {p: [per["Text Persona (Default Temperature)"][p] - per["Demographics Only"][p]]
         for p in per["Demographics Only"] if p in per["Text Persona (Default Temperature)"]}
    r = cluster_stat(d, tag="f0-gap")
    L += ["", f"Demographic baseline gap (Text Persona (Default Temperature) - Demographics Only, paired by person): "
              f"{r['est']:+.3f} [{r['lo']:+.3f}, {r['hi']:+.3f}], p = {r['p']:.4f}.", "",
          "Published summary for Text Persona (Default Temperature) (`mad_accuracy_summary.xlsx`, task level): "
          "retest 0.817, agent 0.712, random 0.592; column level: 0.827, 0.717, 0.565. "
          "Differences from the table above come from the accuracy definition (range and averaging).", ""]
    return L


# ---------- F1-F3: real vs virtual people ----------

def virtual_choices(stage="main"):
    ch = defaultdict(dict)
    for l in (OUT / f"sim_judgments_{stage}.jsonl").open():
        r = json.loads(l)
        for cid, c in zip(r["cids"], r["choices"] or [None] * len(r["cids"])):
            if c:
                ch[r["aid"]][cid] = c
    return ch


def longest(r):
    w = [len(x.split()) for x in r["replies"]]
    return LETTERS[w.index(max(w))]


def main_people():
    by = load_ca()
    people = eligible(by)
    meta = json.loads((OUT / "meta.json").read_text())
    sample = samples(people, meta["n_main"])["main"]
    return by, people, sample


def f1(by, sample, vch):
    res = {}
    for side in ("real", "virtual"):
        xs, ys, keep = [], [], []
        for a in sample:
            test, hist = by_split(a, by)
            order = test + hist  # the person's shuffled order
            ch = {r["cid"]: r["chosen"] for r in order} if side == "real" else vch[a]
            odd = [ch[r["cid"]] == longest(r) for i, r in enumerate(order) if i % 2 == 0 and r["cid"] in ch]
            even = [ch[r["cid"]] == longest(r) for i, r in enumerate(order) if i % 2 == 1 and r["cid"] in ch]
            if odd and even:
                xs.append(sum(odd) / len(odd))
                ys.append(sum(even) / len(even))
                keep.append(a)
        r = pearson(xs, ys)
        rng = random.Random(f"{SEED}-f1-{side}")
        hits = 0
        for _ in range(10_000):
            y2 = ys[:]
            rng.shuffle(y2)
            hits += abs(pearson(xs, y2)) >= abs(r)
        res[side] = {"r": r, "sb": 2 * r / (1 + r), "p": (1 + hits) / 10_001, "n": len(xs),
                     "x": dict(zip(keep, xs)), "y": dict(zip(keep, ys)),
                     "mean": sum(xs + ys) / (2 * len(xs))}
    common = sorted(set(res["real"]["x"]) & set(res["virtual"]["x"]))
    rng = random.Random(f"{SEED}-f1-diff")
    boots = []
    for _ in range(5000):
        idx = [common[rng.randrange(len(common))] for _ in common]
        rv = pearson([res["virtual"]["x"][u] for u in idx], [res["virtual"]["y"][u] for u in idx])
        rr = pearson([res["real"]["x"][u] for u in idx], [res["real"]["y"][u] for u in idx])
        boots.append(rv - rr)
    boots = sorted(b for b in boots if not math.isnan(b))
    lo, hi = boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots)) - 1]
    L = ["## F1. Stability of a personal trait: choosing the longest reply (split-half, odd vs even items)", "",
         "| People | n | Mean share choosing the longest reply | r between halves | Spearman-Brown | permutation p |",
         "|---|---|---|---|---|---|"]
    for side in ("real", "virtual"):
        s = res[side]
        L.append(f"| {side} | {s['n']} | {s['mean']:.3f} | {s['r']:.3f} | {s['sb']:.3f} | {s['p']:.4f} |")
    L += ["", f"Virtual r - real r: {res['virtual']['r'] - res['real']['r']:+.3f} [{lo:+.3f}, {hi:+.3f}] "
              f"(bootstrap over pairs).", ""]
    return L


def f2(by, sample, vch, donors):
    L = ["## F2. Rule baselines on the test items", "",
         "| People | Position | Longest | Personal length rule (Own) | Personal length rule (Swap) | Own - Swap of the rule [95% CI], p |",
         "|---|---|---|---|---|---|"]
    for side in ("real", "virtual"):
        ch = {a: ({r["cid"]: r["chosen"] for r in by[a]} if side == "real" else vch[a]) for a in sample}
        hist_all = [(r, ch[a][r["cid"]]) for a in sample for r in by_split(a, by)[1] if r["cid"] in ch[a]]
        pos = Counter(c for _, c in hist_all)
        top = sorted(LETTERS, key=lambda x: (-pos[x], x))[0]
        p_pop = sum(c == longest(r) for r, c in hist_all) / len(hist_all)

        def share(a):
            h = [(r, ch[a][r["cid"]]) for r in by_split(a, by)[1] if r["cid"] in ch[a]]
            return sum(c == longest(r) for r, c in h) / len(h) if h else p_pop

        acc = defaultdict(lambda: defaultdict(list))
        d = defaultdict(list)
        for a in sample:
            s_own, s_swap = share(a), share(donors[a])
            for t in by_split(a, by)[0]:
                truth = ch[a].get(t["cid"])
                if truth is None:
                    continue
                own = longest(t) if s_own > p_pop else top
                swap = longest(t) if s_swap > p_pop else top
                acc["Position"][a].append(int(top == truth))
                acc["Longest"][a].append(int(longest(t) == truth))
                acc["Own"][a].append(int(own == truth))
                acc["Swap"][a].append(int(swap == truth))
                d[a].append(int(own == truth) - int(swap == truth))
        cells = []
        for k in ("Position", "Longest", "Own", "Swap"):
            m, lo, hi = boot_mean(acc[k], tag=f"f2-{side}-{k}")
            cells.append(f"{m:.3f} [{lo:.3f}, {hi:.3f}]")
        r = cluster_stat(d, tag=f"f2-{side}")
        L.append(f"| {side} (most common position {top}) | " + " | ".join(cells) + f" | {fmt(r)} |")
    return L + [""]


def f3(by, sample, vch, pair):
    L = ["## F3. Describing the virtual people's choices", ""]
    rows = {"real": [], "virtual": []}
    shares = {"real": defaultdict(list), "virtual": defaultdict(list)}
    agree = defaultdict(list)
    for a in sample:
        test, hist = by_split(a, by)
        for r in test + hist:
            real = r["chosen"]
            rows["real"].append((r, real))
            shares["real"][a].append(real == longest(r))
            v = vch[a].get(r["cid"])
            if v:
                rows["virtual"].append((r, v))
                shares["virtual"][a].append(v == longest(r))
                agree[a].append(int(v == real))
    L += ["| People | A | B | C | D | Chose the longest reply | SD across people of that share |", "|---|---|---|---|---|---|---|"]
    for side in ("real", "virtual"):
        c = Counter(x for _, x in rows[side])
        n = sum(c.values())
        per = [sum(v) / len(v) for v in shares[side].values() if v]
        mu = sum(per) / len(per)
        sd = math.sqrt(sum((x - mu) ** 2 for x in per) / (len(per) - 1))
        L.append(f"| {side} | " + " | ".join(f"{c[x] / n:.3f}" for x in LETTERS) +
                 f" | {sum(sum(v) for v in shares[side].values()) / n:.3f} | {sd:.3f} |")
    m, lo, hi = boot_mean(agree, tag="f3-agree")
    L += ["", f"Item-level agreement between each virtual person and their paired real person, same items: "
              f"{m:.3f} [{lo:.3f}, {hi:.3f}] (chance 0.25).", ""]
    pf = OUT / "pred_judgments_main.jsonl"
    if pf.exists():
        g = {r["cid"]: r["choice"] for r in map(json.loads, pf.open()) if r.get("cond") == "G" and r["choice"]}
        ag = defaultdict(list)
        for a in sample:
            for t in by_split(a, by)[0]:
                if t["cid"] in g:
                    ag[a].append(int(g[t["cid"]] == t["chosen"]))
        m, lo, hi = boot_mean(ag, tag="f3-g")
        L += [f"For comparison, agreement between the G prediction and the real person on test items: "
              f"{m:.3f} [{lo:.3f}, {hi:.3f}].", ""]
    return L


def main():
    L = ["# Experiment 3: analyses without model calls (exp3_plan.md Section 7)", ""] + f0()
    if (OUT / "sim_judgments_main.jsonl").exists():
        by, people, sample = main_people()
        vch = virtual_choices()
        pair = pairing(people, by)
        donors = donors_for("main", sample)
        L += f1(by, sample, vch) + f2(by, sample, vch, donors) + f3(by, sample, vch, pair)
    txt = "\n".join(L) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "free_summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
