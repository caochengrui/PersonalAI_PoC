#!/usr/bin/env python3
"""Analyse experiment 1 (H1) against exp1_plan.md. Writes winrates.csv and summary.md.

    python3 exp1_analyze.py results/exp1-gpt-6.1-terra
"""
import csv, json, random, statistics as st, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
d = Path(sys.argv[1])
P3 = ["extroverted", "neutral", "introverted"]
PEI = ["extroverted", "introverted"]
Q = {q["id"]: q for q in (json.loads(l) for l in (ROOT / "exp1_questions.jsonl").read_text().splitlines() if l.strip())}
RESP = {(r["qid"], r["vid"]): r for r in (json.loads(l) for l in (ROOT / "exp1_responses.jsonl").read_text().splitlines() if l.strip())}
VIDS = {q: sorted(v for (qq, v) in RESP if qq == q) for q in Q}
GROUPS = {"high": [], "medium": [], "low": [], "none": []}
for q in Q:
    GROUPS[Q[q]["relevance"]].append(q)
PERSONAL = GROUPS["high"] + GROUPS["medium"] + GROUPS["low"]
NPERM, NBOOT = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (2000, 2000)

J = [json.loads(l) for l in (d / "judgments.jsonl").open()]
# per question: list of cells (pair, order, sample, {persona: chosen}) that all three personas completed
_cells = defaultdict(dict)
for r in J:
    _cells[(r["qid"], tuple(r["pair"]), r["order"], r["sample"])][r["persona"]] = r["chosen"]
CQ = defaultdict(list)
for (q, pair, order, s), ch in sorted(_cells.items()):
    if all(p in ch for p in P3):
        CQ[q].append((pair, order, s, ch))
SAMPLES = sorted({c[2] for cs in CQ.values() for c in cs})


def winrates(cells, q, persons, samples=None):
    """{persona: {vid: win rate}} from one question's cells."""
    w = {p: defaultdict(float) for p in persons}
    n = {p: defaultdict(float) for p in persons}
    for pair, order, s, ch in cells:
        if samples is not None and s not in samples:
            continue
        for p in persons:
            n[p][pair[0]] += 1
            n[p][pair[1]] += 1
            w[p][ch[p]] += 1
    return {p: {v: w[p][v] / n[p][v] for v in VIDS[q] if n[p][v]} for p in persons}


def best(scores):
    m = max(scores.values())
    return [v for v, x in scores.items() if x == m]


def gain_plain(cells, q, persons):
    w = winrates(cells, q, persons)
    own = st.mean(max(w[p].values()) for p in persons)
    common = max(st.mean(w[p][v] for p in persons) for v in VIDS[q])
    return own - common


def gain_cross(cells, q, persons):
    """Pick favourites on two samples, score them on the held-out sample, rotate over the three."""
    gs = []
    for k in SAMPLES:
        sel = winrates(cells, q, persons, [s for s in SAMPLES if s != k])
        held = winrates(cells, q, persons, [k])
        if any(len(sel[p]) < len(VIDS[q]) or len(held[p]) < len(VIDS[q]) for p in persons):
            continue  # can happen inside a bootstrap replicate
        mean_sel = {v: st.mean(sel[p][v] for p in persons) for v in VIDS[q]}
        own = st.mean(st.mean(held[p][v] for v in best(sel[p])) for p in persons)
        common = st.mean(st.mean(held[p][v] for p in persons) for v in best(mean_sel))
        gs.append(own - common)
    return st.mean(gs) if gs else 0.0


def stats_for(cells, q):
    return {"plain3": gain_plain(cells, q, P3), "cross3": gain_cross(cells, q, P3), "plainEI": gain_plain(cells, q, PEI)}


rng = random.Random(2026)
GALL = {**GROUPS, "personal": PERSONAL}
qstat = {q: stats_for(CQ[q], q) for q in Q}
obs = {g: {q: qstat[q] for q in qs} for g, qs in GALL.items()}
gmean = lambda g, k: st.mean(obs[g][q][k] for q in obs[g])

# Permutation null: within each cell, shuffle which persona made which choice (H0: shared preferences).
perm = {g: {k: [] for k in ("plain3", "cross3", "plainEI")} for g in GALL}
for _ in range(NPERM):
    ps = {}
    for q in Q:
        pc = []
        for pair, order, s, ch in CQ[q]:
            vals = [ch[p] for p in P3]
            rng.shuffle(vals)
            pc.append((pair, order, s, dict(zip(P3, vals))))
        ps[q] = stats_for(pc, q)
    for g, qs in GALL.items():
        for k in perm[g]:
            perm[g][k].append(st.mean(ps[q][k] for q in qs))
pval = lambda g, k: (1 + sum(x >= gmean(g, k) for x in perm[g][k])) / (1 + NPERM)


def boot(qs, fn, n=NBOOT):
    """Two-level bootstrap: resample questions, then each drawn question's cells. fn gets [(q, cells), ...]."""
    vals = []
    for _ in range(n):
        reps = [(q, rng.choices(CQ[q], k=len(CQ[q]))) for q in rng.choices(qs, k=len(qs))]
        vals.append(fn(reps))
    vals.sort()
    return vals[int(.025 * n)], vals[int(.975 * n) - 1]


ci_cross = {g: boot(qs, lambda reps: st.mean(gain_cross(c, q, P3) for q, c in reps)) for g, qs in GALL.items()}


# ---- factor effects: content (A-end), tone (energetic), length (V5) ----
def effect(cells, q, persona, kind):
    hit = n = 0
    for pair, order, s, ch in cells:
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


def eff(reps, persona, kind):
    vals = [x for x in (effect(c, q, persona, kind) for q, c in reps) if x is not None]
    return st.mean(vals) if vals else float("nan")


def gap(reps, kind):
    return eff(reps, "extroverted", kind) - eff(reps, "introverted", kind)


H = GROUPS["high"]
HREPS = [(q, CQ[q]) for q in H]
content_gap, tone_gap = gap(HREPS, "content"), gap(HREPS, "tone")
ci_content = boot(H, lambda reps: gap(reps, "content"))
ci_c_minus_t = boot(H, lambda reps: gap(reps, "content") - gap(reps, "tone"))
CELLS = CQ  # used below for per-question tables

# ---- verdicts ----
cr = {g: gmean(g, "cross3") for g in obs}
p1 = cr["personal"] > 0 and ci_cross["personal"][0] > 0 and pval("personal", "plain3") < .05
p2 = ci_cross["none"][0] <= 0 <= ci_cross["none"][1] or pval("none", "plain3") >= .05
p3 = cr["high"] > cr["medium"] > cr["low"] > cr["none"]
p4 = content_gap > 0 and ci_content[0] > 0
p5 = ci_c_minus_t[0] > 0
ok = lambda b: "✅ holds" if b else "❌ does not hold"

L = ["# Experiment 1 (H1) results", ""]
L += ["## Verdicts (read this first)", "",
      f"**H1 (preferences differ between people): {'✅ holds' if p1 and p2 else '❌ does not hold'}**. Criterion in `exp1_plan.md`: P1 and P2 both hold.", "",
      "| # | Prediction | Criterion | Result | Verdict |", "|---|---|---|---|---|",
      f"| P1 | Personal questions show a personalization gain | Cross-validated gain > 0, CI excludes 0, and permutation p < 0.05 | {cr['personal']:+.3f} [{ci_cross['personal'][0]:+.3f}, {ci_cross['personal'][1]:+.3f}], p = {pval('personal', 'plain3'):.4f} | {ok(p1)} |",
      f"| P2 | Negative controls show no gain | CI includes 0, or p ≥ 0.05 | {cr['none']:+.3f} [{ci_cross['none'][0]:+.3f}, {ci_cross['none'][1]:+.3f}], p = {pval('none', 'plain3'):.4f} | {ok(p2)} |",
      f"| P3 | high > medium > low > negative controls | Cross-validated gain decreases in this order | {' / '.join(f'{g} {cr[g]:+.3f}' for g in ('high', 'medium', 'low', 'none'))} | {ok(p3)} |",
      f"| P4 | On high questions the extroverted persona chooses extroverted content more often | CI of the extroverted − introverted difference excludes 0 | {content_gap:+.3f} [{ci_content[0]:+.3f}, {ci_content[1]:+.3f}] | {ok(p4)} |",
      f"| P5 | The content gap is larger than the tone gap | CI of (content gap − tone gap) excludes 0 | content {content_gap:+.3f}, tone {tone_gap:+.3f}, difference [{ci_c_minus_t[0]:+.3f}, {ci_c_minus_t[1]:+.3f}] | {ok(p5)} |",
      "", "Gains are in win-rate units (0–1). 0.10 means that when everyone gets their own favourite answer, the average win rate is 10 percentage points higher than when everyone shares one answer.", "", "---", ""]

L += [f"Judgments: {len(J)} ({sum(len(c) for c in CQ.values())} comparison cells completed by all three personas). Model: {sorted({r['model'] for r in J})}, temperature {sorted({r['temperature'] for r in J})}, "
      f"reasoning {sorted({r['effort'] for r in J})}. Calls needing a retry: {sum(bool(r['errors']) for r in J)}. "
      f"Tokens: {sum(r['in'] for r in J)} in, {sum(r['out'] for r in J)} out.", ""]

L += ["## Personalization gain by relevance", "",
      "| Group | Questions | Plain gain (3 personas) | Permutation baseline mean | Permutation p | Cross-validated gain (3 personas) [95% CI] | Permutation baseline of cross-validated gain | Plain gain (extroverted + introverted) | Permutation p (extroverted + introverted) |",
      "|---|---|---|---|---|---|---|---|---|"]
for g in ("high", "medium", "low", "none", "personal"):
    L.append(f"| {g} | {len(obs[g])} | {gmean(g, 'plain3'):.3f} | {st.mean(perm[g]['plain3']):.3f} | {pval(g, 'plain3'):.4f} | "
             f"{cr[g]:+.3f} [{ci_cross[g][0]:+.3f}, {ci_cross[g][1]:+.3f}] | {st.mean(perm[g]['cross3']):+.3f} | {gmean(g, 'plainEI'):.3f} | {pval(g, 'plainEI'):.4f} |")

L += ["", "## Effect of each factor (share of choices for that kind of answer)", "",
      "Content = share choosing the first end (outward / analogy / expressive) in the two content-only pairs (V1 vs V2, V3 vs V4); "
      "tone = share choosing the energetic version in the two tone-only pairs (V1 vs V3, V2 vs V4); length = share choosing V5 when it is compared with a long answer. 0.5 means no preference.", "",
      "| Group | Factor | Extroverted | Neutral | Introverted | Extroverted − introverted |", "|---|---|---|---|---|---|"]
for g in ("high", "medium", "low"):
    for kind, name in (("content", "content (first end)"), ("tone", "tone (energetic)"), ("length", "length (short version chosen)")):
        e = {p: eff([(q, CQ[q]) for q in GROUPS[g]], p, kind) for p in P3}
        L.append(f"| {g} | {name} | {e['extroverted']:.2f} | {e['neutral']:.2f} | {e['introverted']:.2f} | {e['extroverted'] - e['introverted']:+.2f} |")

L += ["", "## Top answer per question (win rate)", "", "| Question | Relevance | Content axis | Extroverted | Neutral | Introverted | Cross-validated gain | Hypothesis in the dataset |", "|---|---|---|---|---|---|---|---|"]
for q in sorted(Q):
    w = winrates(CQ[q], q, P3)
    top = {p: "/".join(best(w[p])) + f" {max(w[p].values()):.2f}" for p in P3}
    L.append(f"| {q} | {Q[q]['relevance']} | {Q[q]['axis']} | {top['extroverted']} | {top['neutral']} | {top['introverted']} | "
             f"{obs[Q[q]['relevance']][q]['cross3']:+.3f} | {Q[q]['hypothesis'][:70]} |")

# hypothesis match on high questions
match = sum(1 for q in H if best(winrates(CQ[q], q, P3)["extroverted"]) == ["V1"]
            and set(best(winrates(CQ[q], q, P3)["introverted"])) <= {"V4", "V5"})
L += ["", f"High questions where the extroverted top answer is V1 and the introverted top answer is V4 or V5: {match}/{len(H)}."]

L += ["", "## Checks", ""]
posA = {p: st.mean(r["choice"] == "A" for r in J if r["persona"] == p) for p in P3}
L.append("- Share choosing position A (position bias): " + ", ".join(f"{p} {posA[p]:.2f}" for p in P3))
cons = defaultdict(dict)
for r in J:
    cons[(r["persona"], r["qid"], tuple(r["pair"]), r["sample"])][r["order"]] = r["chosen"]
for p in P3:
    xs = [v[0] == v[1] for k, v in cons.items() if k[0] == p and len(v) == 2]
    L.append(f"- {p}: same answer chosen after A/B swap {st.mean(xs):.0%} ({len(xs)} pairs)")
nc = [r for r in J if r["qid"] in GROUPS["none"]]
L.append("- Win rates of each answer on negative controls (3 personas pooled): " + "; ".join(
    f"{q}: " + " ".join(f"{v} {st.mean(winrates(CQ[q], q, P3)[p][v] for p in P3):.2f}" for v in VIDS[q]) for q in GROUPS["none"]))

with (d / "winrates.csv").open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["qid", "relevance", "axis", "vid", "tone", "content", "length", *P3])
    for q in sorted(Q):
        wr = winrates(CQ[q], q, P3)
        for v in VIDS[q]:
            r = RESP[(q, v)]
            w.writerow([q, Q[q]["relevance"], Q[q]["axis"], v, r["tone"], r["content"], r["length"], *[f"{wr[p][v]:.4f}" for p in P3]])
(d / "summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
