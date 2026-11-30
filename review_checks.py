#!/usr/bin/env python3
"""Review checks (not in any pre-registered plan), added after the 2026-11-29 review.

Re-analysis of existing data only: no model API calls, no changes to plans, raw results
or existing outputs. Output: results/posthoc/review_checks.md. Nothing here changes an original verdict.

    python3 review_checks.py
"""
import itertools, json, re, statistics as st
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results/posthoc/review_checks.md"
jl = lambda p: [json.loads(l) for l in (ROOT / p).read_text().splitlines() if l.strip()]
pc = lambda x: f"{100 * x:.1f}%"
L = ["# Review checks (not pre-registered; verdicts unchanged)", "",
     "Descriptive statistics added during the 2026-11-29 review. They only re-analyse existing data; no model API was called. "
     "They are not in `behavior_plan.md` or `exp1_plan.md` and **do not change any original verdict**. Script: `review_checks.py`.", ""]

# ------------------------------------------------------------- 1. rubric A choice ratings equal to 3
conv = {r["uid"]: r for r in jl("results/behavior-gpt-6.1-terra/conversations.jsonl")}
A = {r["uid"]: r["choice_extraversion"] for r in jl("results/behavior-gpt-6.1-terra/ratings.jsonl") if r["rubric"] == "A"}
C4 = ["extroverted", "no_prompt", "neutral", "introverted"]
L += ["## 1. Share of general-rubric (A) choice ratings that are exactly 3", "",
      "The general rubric says: \"If the topic gives no real opportunity to show this, use 3.\"", "",
      "| Scenarios | " + " | ".join(C4) + " | Total |", "|---|" + "---|" * 5]
for rel, name in (("high", "High"), ("medium", "Medium"), ("low", "Control")):
    us = [u for u in A if conv[u]["relevance"] == rel]
    cells = []
    for c in C4:
        xs = [A[u] == 3 for u in us if conv[u]["condition"] == c]
        cells.append(f"{sum(xs)}/{len(xs)} ({pc(st.mean(xs))})")
    tot = [A[u] == 3 for u in us]
    L.append(f"| {name} | " + " | ".join(cells) + f" | {sum(tot)}/{len(tot)} ({pc(st.mean(tot))}) |")

# ------------------------------------------------------------- 2-4. H1 personas
Q = {q["id"]: q for q in jl("exp1_questions.jsonl")}
VIDS = defaultdict(list)
for r in jl("exp1_responses.jsonl"):
    VIDS[r["qid"]].append(r["vid"])
P3 = ["extroverted", "neutral", "introverted"]
PERSONAL = sorted(q for q in Q if Q[q]["relevance"] != "none")
J = jl("results/exp1-gpt-6.1-terra/judgments.jsonl")
win, n = defaultdict(float), defaultdict(float)
for r in J:
    for v in r["pair"]:
        n[(r["persona"], r["qid"], v)] += 1
    win[(r["persona"], r["qid"], r["chosen"])] += 1
W = {p: {q: {v: win[(p, q, v)] / n[(p, q, v)] for v in sorted(VIDS[q])} for q in Q} for p in P3}
vec = {p: [W[p][q][v] for q in PERSONAL for v in sorted(VIDS[q])] for p in P3}
L += ["", "## 2. H1: correlation of win rates between the three personas", "",
      f"{len(PERSONAL)} personal questions × 5 answers = {len(vec['neutral'])} win rates; Pearson correlation.", "",
      "| | " + " | ".join(P3) + " |", "|---|---|---|---|"]
for a in P3:
    L.append(f"| {a} | " + " | ".join(f"{st.correlation(vec[a], vec[b]):.3f}" for b in P3) + " |")


def gain2(a, b, qs):
    """Plain (not cross-validated) two-person gain, averaged over questions."""
    g = []
    for q in qs:
        own = (max(W[a][q].values()) + max(W[b][q].values())) / 2
        common = max((W[a][q][v] + W[b][q][v]) / 2 for v in W[a][q])
        g.append(own - common)
    return st.mean(g)


L += ["", "## 3. H1: plain two-person gains (not cross-validated; mean over the 20 personal questions)", "",
      "With two people the upper bound of the plain gain is 0.5.", "", "| Pair | Plain gain |", "|---|---|"]
for a, b in itertools.combinations(P3, 2):
    L.append(f"| {a} + {b} | {gain2(a, b, PERSONAL):.3f} |")

best = lambda d: {v for v, x in d.items() if x == max(d.values())}
top = {p: {q: best(W[p][q]) for q in PERSONAL} for p in P3}
L += ["", "## 4. H1: top answer (highest win rate; ties all count)", "",
      "| | Questions (of 20) |", "|---|---|"]
for a, b in itertools.combinations(P3, 2):
    L.append(f"| {a} and {b} have the same top answer | {sum(top[a][q] == top[b][q] for q in PERSONAL)} |")
for p in P3:
    qs = [q for q in PERSONAL if "V5" in top[p][q]]
    L.append(f"| {p} ranks V5 first | {len(qs)} ({', '.join(qs) or '—'}) |")
L += ["", "V5 is the only answer whose content covers a bit of both ends; it is also the calm, short version."]

# ------------------------------------------------------------- 5. BFI neutral answers
DOM = json.loads((ROOT / "BFI-44_scoring.json").read_text())["domains"]
E = set(DOM["Extraversion"]["item_ids"])
L += ["", "## 5. BFI-44: answers of 3 by condition", "",
      "| Condition | All 8 extraversion items answered 3 in all 30 runs | Share of 3s on the other 36 items |", "|---|---|---|"]
bfi = [r for r in jl("results/gpt-6.1-terra/raw.jsonl") if r["answers"]]
for c in C4:
    runs = [{int(k): v for k, v in r["answers"].items()} for r in bfi if r["condition"] == c]
    alle = all(a[i] == 3 for a in runs for i in E)
    other = [a[i] == 3 for a in runs for i in a if i not in E]
    L.append(f"| {c} | {'yes' if alle else 'no'} | {pc(st.mean(other))} |")
L += ["", "The last sentence of the neutral prompt is \"You are not strongly one way or the other, so don't lean toward either side.\""]

# ------------------------------------------------------------- 6. prompt vocabulary in H1 reasons (rough)
TERMS = {"Extroverted-prompt words": r"\b(energ\w*|enthusias\w*|lively|excit\w*|people|friends?|talk(ing)? (it|things|problems?) (through|out)|out loud|social\w*)\b",
         "Introverted-prompt words": r"\b(calm\w*|low-key|quiet\w*|on my own|alone|recharg\w*|one-on-one|think (it|things) (through|over)|reflect\w*)\b"}
L += ["", "## 6. H1: share of reasons containing prompt vocabulary (personal questions; rough indicator)", "",
      "The regular expressions are only a rough indicator: for example, people and friends also appear in sentences such as \"I don't want to see many people\". Descriptive only.", "",
      "| Persona | Reasons | " + " | ".join(TERMS) + " |", "|---|---|---|---|"]
for p in P3:
    th = [r["thoughts"] for r in J if r["persona"] == p and r["qid"] in PERSONAL]
    L.append(f"| {p} | {len(th)} | " + " | ".join(
        f"{sum(bool(re.search(rx, t, re.I)) for t in th)} ({pc(st.mean(bool(re.search(rx, t, re.I)) for t in th))})"
        for rx in TERMS.values()) + " |")

OUT.write_text("\n".join(L) + "\n")
print("\n".join(L))
