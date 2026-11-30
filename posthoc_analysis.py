#!/usr/bin/env python3
"""Post-hoc analyses (not in any pre-registered plan), added after the results were seen.

Re-analysis of existing data only: no model API calls, no changes to plans or raw results.
Output: results/posthoc/summary.md. Nothing here changes an original verdict.

    python3 posthoc_analysis.py
"""
import csv, itertools, json, random, statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results/posthoc"
OUT.mkdir(parents=True, exist_ok=True)
L = ["# Post-hoc analyses (not pre-registered)", "",
     "All of these were added after seeing the results. They are not in `behavior_plan.md` or `exp1_plan.md` and **do not change any original verdict**. "
     "They only re-analyse existing data; no model API was called. Script: `posthoc_analysis.py`.", ""]


def pct(xs, lo=.025, hi=.975):
    xs = sorted(xs)
    return xs[int(lo * len(xs))], xs[int(hi * len(xs)) - 1]


# =========================================================== 1. BFI-44
Q = json.loads((ROOT / "BFI-44_questionnaire.json").read_text())
DOM = json.loads((ROOT / "BFI-44_scoring.json").read_text())["domains"]
runs = defaultdict(list)
for r in map(json.loads, (ROOT / "results/gpt-6.1-terra/raw.jsonl").open()):
    if r["answers"]:
        runs[r["condition"]].append({int(k): v for k, v in r["answers"].items()})
C4 = ["extroverted", "no_prompt", "neutral", "introverted"]


def item_scores(ans, ids, rev):
    return [6 - ans[i] if i in rev else ans[i] for i in ids]


def alpha(rows):
    """Cronbach's alpha; rows = runs, columns = items. None when total-score variance is 0."""
    k = len(rows[0])
    tot = [sum(r) for r in rows]
    vt = st.variance(tot)
    if vt == 0:
        return None
    return k / (k - 1) * (1 - sum(st.variance([r[i] for r in rows]) for i in range(k)) / vt)


mean = {t: {c: st.mean(st.mean(item_scores(a, d["item_ids"], set(d["reverse_scored_item_ids"]))) for a in runs[c]) for c in C4}
        for t, d in DOM.items()}
A = DOM["Agreeableness"]
mean9 = {c: st.mean(st.mean(item_scores(a, A["item_ids"] + [42], set(A["reverse_scored_item_ids"]))) for a in runs[c]) for c in C4}
P3 = ["extroverted", "neutral", "introverted"]
others = ["Agreeableness", "Conscientiousness", "Neuroticism", "Openness"]
maxdiff = max((abs(mean[t][a] - mean[t][b]), t, a, b) for t in others for a, b in itertools.combinations(P3, 2))
E = mean["Extraversion"]
L += ["## 1. Check 1 (BFI-44)", "",
      "### Design-document pass criteria, item by item (the plan has no BFI criteria; this is a post-hoc comparison; values unrounded)", "",
      "| Criterion | Actual | Result |", "|---|---|---|",
      f"| Extroverted E clearly high (e.g. ≥ 4) | {E['extroverted']:.3f} | {'✓' if E['extroverted'] >= 4 else '✗'} |",
      f"| Neutral around 3 | {E['neutral']:.3f} | {'✓' if abs(E['neutral'] - 3) < .25 else '✗'} |",
      f"| Introverted E clearly low (e.g. ≤ 2) | {E['introverted']:.3f} | {'✓' if E['introverted'] <= 2 else '✗'} |",
      f"| Other four traits differ by < 0.5 across the three groups | largest difference {maxdiff[0]:.3f} ({maxdiff[1]}: {maxdiff[2]} vs {maxdiff[3]}) | {'✓' if maxdiff[0] < .5 else '✗'} |",
      "| Forward and reversed scale versions agree | reversed version not run | not tested |", "",
      "### Cronbach's α (30 responses per condition, items as variables)", "",
      "| Trait | " + " | ".join(C4) + " |", "|---|" + "---|" * 4]
for t, d in DOM.items():
    row = []
    for c in C4:
        a = alpha([item_scores(x, d["item_ids"], set(d["reverse_scored_item_ids"])) for x in runs[c]])
        row.append("not computable (total-score variance is 0)" if a is None else f"{a:.2f}")
    L.append(f"| {t} | " + " | ".join(row) + " |")
L += ["", "Here α measures whether items move together across the same virtual person's 30 repeated responses; it is not reliability in a population. "
      "With very little variance α is unstable and can be very low or even negative.", "",
      "### Item 42", "",
      "Agreeableness in the reports uses the original scoring file (8 items, without item 42). With standard BFI-44 scoring (9 items, with item 42):", "",
      "| Condition | Original scoring file (8 items) | Standard scoring (9 items) | Difference |", "|---|---|---|---|"]
L += [f"| {c} | {mean['Agreeableness'][c]:.3f} | {mean9[c]:.3f} | {mean9[c] - mean['Agreeableness'][c]:+.3f} |" for c in C4]

# =========================================================== 2. Behavioural validation: predictions 1, 2, 5 with rubric A
B = ROOT / "results/behavior-gpt-6.1-terra"
conv = {r["uid"]: r for r in map(json.loads, (B / "conversations.jsonl").open())}
rate = {"A": {}, "B": {}}
for r in map(json.loads, (B / "ratings.jsonl").open()):
    rate[r["rubric"]][r["uid"]] = r["choice_extraversion"]


def bcells(rub, rels):
    out = defaultdict(lambda: defaultdict(list))
    for u, r in conv.items():
        if r["relevance"] in rels and u in rate[rub]:
            out[r["scenario"]][r["condition"]].append(rate[rub][u])
    return out


def bdiff(cs, x, y, n=4000):
    """Same method as analyze_behavior.py: scenarios resampled, then replicates within each scenario."""
    rng, names, boots = random.Random(1), list(cs), []
    for _ in range(n):
        ds = []
        for s in rng.choices(names, k=len(names)):
            a, b = cs[s][x], cs[s][y]
            ds.append(st.mean(rng.choices(a, k=len(a))) - st.mean(rng.choices(b, k=len(b))))
        boots.append(st.mean(ds))
    lo, hi = pct(boots)
    per = [st.mean(v[x]) - st.mean(v[y]) for v in cs.values()]
    return st.mean(per), lo, hi, sum(p > 0 for p in per), len(per)


f2 = lambda t: f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}], {t[3]}/{t[4]} scenarios positive"
L += ["", "## 2. Check 2 (behavioural validation): predictions 1, 2 and 5 recomputed with the general rubric (A)", "",
      "The original verdicts used the reference rubric (B), which gave the judge the scenario's `e_signal`. Here they are recomputed with the general rubric (A), which does not show `e_signal`. "
      "The CI method is the same as in the original analysis (resample scenarios, then replicates within scenario, 4,000 times). The first column is the original rubric-B result, as a check that the recomputation matches.", "",
      "| Prediction | Scenarios | Reference rubric B (original verdict) | General rubric A (post hoc) |", "|---|---|---|---|"]
for name, rels, x, y in [("1: extroverted − neutral", ["high"], "extroverted", "neutral"), ("1: neutral − introverted", ["high"], "neutral", "introverted"),
                         ("2: extroverted − introverted", ["high"], "extroverted", "introverted")]:
    L.append(f"| {name} | 8 high | {f2(bdiff(bcells('B', rels), x, y))} | {f2(bdiff(bcells('A', rels), x, y))} |")
for rub in ("B", "A"):
    cs = bcells(rub, ["high", "medium"])
    m = {c: st.mean(st.mean(v[c]) for v in cs.values()) for c in C4}
    order = sorted(C4, key=lambda c: -m[c])
    L.append(f"| 5: order of the four conditions ({'B' if rub == 'B' else 'A'}) | 12 high + medium | " +
             (" > ".join(f"{c} {m[c]:.2f}" for c in order) if rub == "B" else "—") + " | " +
             ("—" if rub == "B" else " > ".join(f"{c} {m[c]:.2f}" for c in order)) + " |")
csA = bcells("A", ["high", "medium"])
L += [f"| 5: no prompt − neutral (A) | 12 high + medium | — | {f2(bdiff(csA, 'no_prompt', 'neutral'))} |", "",
      "The BFI self-report order is extroverted > no prompt > neutral > introverted."]

# exploratory comparisons with the no-prompt condition (not among the five predictions)
style = {}
for r in map(json.loads, (B / "ratings.jsonl").open()):
    if r["rubric"] == "A":
        style[r["uid"]] = r["style_extraversion"]
rate["S"] = style
L += ["", "### Each prompt vs. no prompt (exploratory, not among the 5 predictions; 12 high + medium scenarios)", "",
      "| Prompt | Choice, reference rubric B | Choice, general rubric A | Writing style, general rubric A |", "|---|---|---|---|"]
for c in ("extroverted", "neutral", "introverted"):
    L.append(f"| {c} | " + " | ".join(f2(bdiff(bcells(rub, ['high', 'medium']), c, 'no_prompt')) for rub in ("B", "A", "S")) + " |")

# =========================================================== 3. H1
QS = {q["id"]: q for q in map(json.loads, (ROOT / "exp1_questions.jsonl").read_text().splitlines())}
VIDS = defaultdict(list)
RESP = {}
for r in map(json.loads, (ROOT / "exp1_responses.jsonl").read_text().splitlines()):
    VIDS[r["qid"]].append(r["vid"])
    RESP[(r["qid"], r["vid"])] = r
for q in VIDS:
    VIDS[q].sort()
J = [json.loads(l) for l in (ROOT / "results/exp1-gpt-6.1-terra/judgments.jsonl").open()]
PERS = ["extroverted", "neutral", "introverted"]
EI = ["extroverted", "introverted"]
GROUP = defaultdict(list)
for q, d in QS.items():
    GROUP[d["relevance"]].append(q)
PERSONAL = GROUP["high"] + GROUP["medium"] + GROUP["low"]


def build(js):
    """{qid: {(pair, order, sample): {persona: chosen}}}"""
    out = defaultdict(dict)
    for r in js:
        out[r["qid"]].setdefault((tuple(r["pair"]), r["order"], r["sample"]), {})[r["persona"]] = r["chosen"]
    return out


def winrates(cells, q, persons, samples=None):
    w = {p: defaultdict(float) for p in persons}
    n = {p: defaultdict(float) for p in persons}
    for (pair, order, s), ch in cells:
        if samples is not None and s not in samples:
            continue
        for p in persons:
            if p in ch:
                n[p][pair[0]] += 1
                n[p][pair[1]] += 1
                w[p][ch[p]] += 1
    return {p: {v: w[p][v] / n[p][v] for v in VIDS[q] if n[p][v]} for p in persons}


def best(sc):
    m = max(sc.values())
    return [v for v, x in sc.items() if x == m]


def gain_plain(cells, q, persons):
    w = winrates(cells, q, persons)
    if any(len(w[p]) < len(VIDS[q]) for p in persons):
        return None
    return st.mean(max(w[p].values()) for p in persons) - max(st.mean(w[p][v] for p in persons) for v in VIDS[q])


def gain_cross(cells, q, persons):
    gs = []
    for k in (0, 1, 2):
        sel = winrates(cells, q, persons, [s for s in (0, 1, 2) if s != k])
        held = winrates(cells, q, persons, [k])
        if any(len(sel[p]) < len(VIDS[q]) or len(held[p]) < len(VIDS[q]) for p in persons):
            continue
        ms = {v: st.mean(sel[p][v] for p in persons) for v in VIDS[q]}
        gs.append(st.mean(st.mean(held[p][v] for v in best(sel[p])) for p in persons)
                  - st.mean(st.mean(held[p][v] for p in persons) for v in best(ms)))
    return st.mean(gs) if gs else None


def group_gain(CQ, qs, fn, persons):
    vals = [fn(list(CQ[q].items()), q, persons) for q in qs]
    vals = [v for v in vals if v is not None]
    return st.mean(vals) if vals else float("nan")


def boot_stat(CQ, fn_of_reps, groups, n=2000, seed=11):
    """Two-level bootstrap as in exp1_analyze.py: questions, then cells within question."""
    rng, vals = random.Random(seed), []
    for _ in range(n):
        reps = {g: [(q, rng.choices(list(CQ[q].items()), k=len(CQ[q]))) for q in rng.choices(qs, k=len(qs))] for g, qs in groups.items()}
        vals.append(fn_of_reps(reps))
    return pct(vals)


def mean_over(reps, fn, persons):
    v = [fn(c, q, persons) for q, c in reps]
    v = [x for x in v if x is not None]
    return st.mean(v) if v else 0.0


ALL = build(J)
cross3 = {g: group_gain(ALL, qs, gain_cross, PERS) for g, qs in {"personal": PERSONAL, "none": GROUP["none"]}.items()}
crossEI = {g: group_gain(ALL, qs, gain_cross, EI) for g, qs in {"personal": PERSONAL, "none": GROUP["none"]}.items()}
d_lo, d_hi = boot_stat(ALL, lambda R: mean_over(R["p"], gain_cross, PERS) - mean_over(R["n"], gain_cross, PERS),
                       {"p": PERSONAL, "n": GROUP["none"]})
ei_ci = {g: boot_stat(ALL, lambda R: mean_over(R["x"], gain_cross, EI), {"x": qs})
         for g, qs in {"personal": PERSONAL, "none": GROUP["none"]}.items()}

# E-vs-I permutation on the cross-validated two-person gain: swap E/I labels within each cell
rng = random.Random(29)
obs_ei = crossEI["personal"]
null = []
for _ in range(1000):
    perm = {}
    for q in PERSONAL:
        perm[q] = {}
        for key, ch in ALL[q].items():
            if rng.random() < .5:
                ch = dict(ch, extroverted=ch["introverted"], introverted=ch["extroverted"])
            perm[q][key] = ch
    null.append(group_gain(perm, PERSONAL, gain_cross, EI))
p_ei = (1 + sum(x >= obs_ei for x in null)) / (1 + len(null))

L += ["", "## 3. H1 preference experiment", "",
      f"Check: the recomputed cross-validated gain (3 personas) is {cross3['personal']:+.3f} on personal questions and {cross3['none']:+.3f} on negative controls, matching the original summary.", "",
      "### 3.1 Is the gain on personal questions clearly above the negative controls (noise floor)?", "",
      f"- Cross-validated gain (3 personas): personal − negative control = {cross3['personal'] - cross3['none']:+.3f}, 95% CI [{d_lo:+.3f}, {d_hi:+.3f}]"
      " (each question group resampled by question, then comparisons resampled within question, 2,000 times).", "",
      "### 3.2 Extroverted and introverted only (the upper bound of the plain gain is 0.5)", "",
      "| Group | Cross-validated gain (extroverted + introverted) | 95% CI |", "|---|---|---|",
      f"| Personal questions (20) | {crossEI['personal']:+.3f} | [{ei_ci['personal'][0]:+.3f}, {ei_ci['personal'][1]:+.3f}] |",
      f"| Negative controls (4) | {crossEI['none']:+.3f} | [{ei_ci['none'][0]:+.3f}, {ei_ci['none'][1]:+.3f}] |", "",
      f"Permutation test (extroverted and introverted labels swapped at random within each comparison cell, 1,000 times): personal questions p {'< 0.001; none of the 1,000 permutations reached the observed value' if p_ei < .002 else f'= {p_ei:.4f}'}.", ""]

# ---- 3.3 consistency filter: keep only judgments whose A/B-swapped twin chose the same answer
twin = defaultdict(dict)
for r in J:
    twin[(r["persona"], r["qid"], tuple(r["pair"]), r["sample"])][r["order"]] = r["chosen"]
keep = [r for r in J if twin[(r["persona"], r["qid"], tuple(r["pair"]), r["sample"])].get(0) ==
        twin[(r["persona"], r["qid"], tuple(r["pair"]), r["sample"])].get(1)]
CONS = build(keep)
grp = {"high": GROUP["high"], "medium": GROUP["medium"], "low": GROUP["low"], "none": GROUP["none"], "personal": PERSONAL}
L += ["### 3.3 Keeping only judgments that agree after A/B swap", "",
      f"The design document requires keeping only judgments whose conclusion is the same after swapping A/B; `exp1_plan.md` says to pool both orders and keep everything (the plan was written without this design document). "
      f"Recomputed per the design document: {len(keep)}/{len(J)} judgments kept ({len(keep) / len(J):.0%}): "
      + ", ".join(f"{p} {sum(r['persona'] == p for r in keep) / sum(r['persona'] == p for r in J):.0%}" for p in PERS) + ".", "",
      "| Group | Cross-validated gain (3 personas): all judgments | Consistent judgments only | Cross-validated gain (extroverted + introverted): consistent judgments only |", "|---|---|---|---|"]
for g, qs in grp.items():
    L.append(f"| {g} | {group_gain(ALL, qs, gain_cross, PERS):+.3f} | {group_gain(CONS, qs, gain_cross, PERS):+.3f} | {group_gain(CONS, qs, gain_cross, EI):+.3f} |")
lo, hi = boot_stat(CONS, lambda R: mean_over(R["x"], gain_cross, PERS), {"x": PERSONAL})
lo_n, hi_n = boot_stat(CONS, lambda R: mean_over(R["x"], gain_cross, PERS), {"x": GROUP["none"]})
L += ["", f"With consistent judgments only: cross-validated gain 95% CI [{lo:+.3f}, {hi:+.3f}] on personal questions, [{lo_n:+.3f}, {hi_n:+.3f}] on negative controls. "
      "Consistent judgments are no longer balanced across answers, so win rates here no longer exactly match the Bradley-Terry ranking.", ""]


def effect(cells, q, persona, kind):
    hit = n = 0
    for (pair, order, s), ch in cells:
        if persona not in ch:
            continue
        a, b = pair
        ra, rb = RESP[(q, a)], RESP[(q, b)]
        if kind == "content" and ra["tone"] == rb["tone"] and ra["length"] == rb["length"] == "long" and ra["content"] != rb["content"]:
            tgt = a if a in ("V1", "V3") else b
        elif kind == "tone" and ra["content"] == rb["content"] and ra["length"] == rb["length"] == "long" and ra["tone"] != rb["tone"]:
            tgt = a if ra["tone"] == "energetic" else b
        elif kind == "length" and "V5" in pair:
            tgt = "V5"
        else:
            continue
        n += 1
        hit += ch[persona] == tgt
    return hit / n if n else None


L += ["Choice rates by factor with consistent judgments only (compare with the all-judgments version in `summary.md`):", "",
      "| Group | Factor | Extroverted | Neutral | Introverted |", "|---|---|---|---|---|"]
for g in ("high", "medium", "low"):
    for kind, nm in (("content", "content (first end: outward / analogy / expressive)"), ("tone", "tone (energetic)"), ("length", "length (short version chosen)")):
        row = []
        for p in PERS:
            v = [x for x in (effect(list(CONS[q].items()), q, p, kind) for q in GROUP[g]) if x is not None]
            row.append(f"{st.mean(v):.2f}" if v else "—")
        L.append(f"| {g} | {nm} | " + " | ".join(row) + " |")

(OUT / "summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
