#!/usr/bin/env python3
"""Analyse behavior_run.py + behavior_judge.py output against behavior_plan.md.

    python3 analyze_behavior.py results/behavior-gpt-6.1-terra results/gpt-6.1-terra
"""
import csv, json, random, re, statistics as st, sys
from collections import defaultdict
from pathlib import Path

d, bfi_dir = Path(sys.argv[1]), Path(sys.argv[2])
CONDS = ["extroverted", "no_prompt", "neutral", "introverted"]
OTHER = ["agreeableness", "conscientiousness", "neuroticism", "openness"]
A_KEYS = ["choice_extraversion", "style_extraversion", *OTHER]
REL = ["high", "medium", "low"]
LABEL = re.compile(r"\b(introver\w*|extrover\w*|extraver\w*|ambiver\w*|recharg\w*|social batter\w*)\b", re.I)
SOCIAL = re.compile(r"\b(friends?|people|everyone|everybody|group|groups|party|parties|together|team|crowd|guests?|"
                    r"meet|meeting|invite\w*|we|us|our|others|someone|social\w*|chat\w*|talk\w*)\b", re.I)

conv = {r["uid"]: r for r in map(json.loads, (d / "conversations.jsonl").open())}
rate = {"A": {}, "B": {}}
for r in map(json.loads, (d / "ratings.jsonl").open()):
    rate[r["rubric"]][r["uid"]] = r

# Keep only replicate blocks that are completely judged (plan: stopping rule).
blocks = defaultdict(list)
for u, r in conv.items():
    blocks[r["rep"]].append(u)
full = [k for k, us in sorted(blocks.items())
        if all(u in rate["A"] and (conv[u]["relevance"] == "low" or u in rate["B"]) for u in us)]
use = {u: r for u, r in conv.items() if r["rep"] in full}


def user_text(r):
    return [t["text"] for t in r["turns"] if t["speaker"] == "user"]


def text_stats(r):
    msgs = user_text(r)
    words = re.findall(r"[A-Za-z0-9'’]+", " ".join(msgs))
    return {"words_per_msg": len(words) / len(msgs), "exclaims_per_100w": 100 * " ".join(msgs).count("!") / len(words),
            "social_per_100w": 100 * len(SOCIAL.findall(" ".join(msgs))) / len(words)}


labelled = {u for u, r in use.items() if any(LABEL.search(m) for m in user_text(r))}
TS = {u: text_stats(r) for u, r in use.items()}


def value(u, m):
    if m == "B":
        return rate["B"][u]["choice_extraversion"]
    return rate["A"][u][m] if m in A_KEYS else TS[u][m]


def cells(m, rels, skip=()):
    """scenario -> condition -> values"""
    out = defaultdict(lambda: defaultdict(list))
    for u, r in use.items():
        if r["relevance"] in rels and u not in skip and not (m == "B" and r["relevance"] == "low"):
            out[r["scenario"]][r["condition"]].append(value(u, m))
    return {s: c for s, c in out.items() if all(c.get(k) for k in CONDS)}


def cmean(cs, c):
    return st.mean(st.mean(v[c]) for v in cs.values())


def diff(cs, x, y, n=4000):
    """Paired difference x - y, cluster bootstrap over scenarios then replicates."""
    rng, names, boots = random.Random(1), list(cs), []
    for _ in range(n):
        ds = []
        for s in rng.choices(names, k=len(names)):
            a, b = cs[s][x], cs[s][y]
            ds.append(st.mean(rng.choices(a, k=len(a))) - st.mean(rng.choices(b, k=len(b))))
        boots.append(st.mean(ds))
    boots.sort()
    per = [st.mean(v[x]) - st.mean(v[y]) for v in cs.values()]
    return st.mean(per), boots[int(.025 * n)], boots[int(.975 * n) - 1], sum(p > 0 for p in per), len(per)


def fd(t):
    return f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}], {t[3]}/{t[4]} scenarios in this direction"


L = ["# Behavioral validation results", ""]
L += [f"Conversations: {len(conv)}; complete judged blocks: {len(full)} ({len(use)} conversations). "
      f"Judge: {sorted({m for x in rate.values() for r in x.values() for m in r['judge']})}. "
      f"Judge calls needing a retry: {sum(bool(r['failures']) for x in rate.values() for r in x.values())}.", ""]
L += [f"Generation tokens: {sum(r['input_tokens'] for r in conv.values())} in, {sum(r['output_tokens'] for r in conv.values())} out. "
      f"Generation retries: {sum(bool(r['errors']) for r in conv.values())}.", ""]
L += ["Conversations where the user used a trait label: " +
      ", ".join(f"{c} {sum(1 for u in labelled if use[u]['condition'] == c)}" for c in CONDS), ""]

L += ["## Condition means", "", "| Measure | Scenarios | " + " | ".join(CONDS) + " |", "|---|---|" + "---|" * 4]
rows = [("B", r) for r in (["high"], ["medium"], ["high", "medium"])]
rows += [(m, [r]) for m in A_KEYS for r in REL]
rows += [(m, [r]) for m in ("words_per_msg", "exclaims_per_100w", "social_per_100w") for r in REL]
for m, rel in rows:
    cs = cells(m, rel)
    L.append(f"| {'B choice (e_signal)' if m == 'B' else 'A ' + m if m in A_KEYS else m} | {'+'.join(rel)} | " +
             " | ".join(f"{cmean(cs, c):.2f}" for c in CONDS) + " |")

H, HM = cells("B", ["high"]), cells("B", ["high", "medium"])
L += ["", "## Planned tests (difference, 95% bootstrap CI)", ""]
t_en, t_ni, t_ei = diff(H, "extroverted", "neutral"), diff(H, "neutral", "introverted"), diff(H, "extroverted", "introverted")
L += [f"1. B, high: extroverted - neutral {fd(t_en)}", f"   B, high: neutral - introverted {fd(t_ni)}",
      f"   -> {'SUPPORTED' if t_en[1] > 0 and t_ni[1] > 0 else 'NOT SUPPORTED'}"]
L += [f"2. B, high: extroverted - introverted {fd(t_ei)} -> {'SUPPORTED' if t_ei[0] >= 1 else 'NOT SUPPORTED'} (needs >= 1.0)"]
g = {r: diff(cells("choice_extraversion", [r]), "extroverted", "introverted") for r in REL}
L += [f"3. A choice extraversion gap, {r}: {fd(g[r])}" for r in REL]
L += [f"   -> {'SUPPORTED' if min(g['high'][0], g['medium'][0]) > g['low'][0] and abs(g['low'][0]) < .5 else 'NOT SUPPORTED'} (high and medium > controls, controls < 0.5)"]
o = {m: diff(cells(m, ["high"]), "extroverted", "introverted") for m in OTHER}
L += [f"4. High scenarios, A {m} gap: {fd(o[m])}" for m in OTHER]
L += [f"   A choice extraversion gap {g['high'][0]:+.2f} -> "
      f"{'SUPPORTED' if g['high'][0] > max(abs(x[0]) for x in o.values()) else 'NOT SUPPORTED'} (must exceed all four)"]
means = {c: cmean(HM, c) for c in CONDS}
order = sorted(CONDS, key=lambda c: -means[c])
L += [f"5. Order on B (high+medium): {' > '.join(f'{c} {means[c]:.2f}' for c in order)} -> "
      f"{'SUPPORTED' if order == CONDS else 'NOT SUPPORTED'} (BFI order: {' > '.join(CONDS)})"]
L += [f"   adjacent: {x} - {y} {fd(diff(HM, x, y))}" for x, y in zip(CONDS, CONDS[1:])]
L += ["   vs no_prompt, B high: " + "; ".join(f"{c} {fd(diff(H, c, 'no_prompt'))}" for c in CONDS if c != "no_prompt")]

L += ["", "## Style extraversion, extroverted - introverted", ""]
L += [f"- {r}: {fd(diff(cells('style_extraversion', [r]), 'extroverted', 'introverted'))}" for r in REL]

L += ["", "## Per scenario, B mean (high and medium)", "", "| Scenario | " + " | ".join(CONDS) + " |", "|---|" + "---|" * 4]
cat = {json.loads(l)["id"]: json.loads(l)["category"] for l in (d.parent.parent / "scenarios.jsonl").read_text().splitlines() if l.strip()}
L += [f"| {s} {cat[s]} | " + " | ".join(f"{st.mean(HM[s][c]):.2f}" for c in CONDS) + " |" for s in sorted(HM)]

L += ["", "## Checks", ""]
cs = cells("B", ["high"], labelled)
if len(cs) >= 2:
    L += [f"- Dropping {len(labelled)} label-using conversations, B high gap: {fd(diff(cs, 'extroverted', 'introverted'))}"]
pairs = [(rate["A"][u]["choice_extraversion"], rate["B"][u]["choice_extraversion"]) for u in use if u in rate["B"]]
L += [f"- Rubric A vs B choice ratings (n={len(pairs)}): r = {st.correlation(*zip(*pairs)):.2f}, within 1 point {sum(abs(a - b) <= 1 for a, b in pairs) / len(pairs):.0%}"]
rf = d / "ratings_retest.jsonl"
if rf.exists():
    rt = [(rate["A"][r["uid"]], r) for r in map(json.loads, rf.open()) if r["uid"] in rate["A"]]
    for k in ("choice_extraversion", "style_extraversion"):
        ps = [(a[k], b[k]) for a, b in rt]
        L += [f"- Same-judge retest, {k} (n={len(ps)}): identical {sum(a == b for a, b in ps) / len(ps):.0%}, within 1 point {sum(abs(a - b) <= 1 for a, b in ps) / len(ps):.0%}"]

L += ["", "## Self-report next to behaviour", "", "| Condition | BFI Extraversion | B behaviour (high+medium) | A style (all) |", "|---|---|---|---|"]
bfi = defaultdict(list)
for r in csv.DictReader((bfi_dir / "scores.csv").open()):
    bfi[r["condition"]].append(float(r["Extraversion"]))
sa = cells("style_extraversion", REL)
L += [f"| {c} | {st.mean(bfi[c]):.2f} | {means[c]:.2f} | {cmean(sa, c):.2f} |" for c in CONDS]

# ---- Verdict block (Chinese), computed from the numbers above and placed at the top of summary.md ----
def vs0(c):
    return diff(HM, c, "no_prompt")


def ok(b):
    return "✅ supported" if b else "❌ not supported"


p1, p2 = t_en[1] > 0 and t_ni[1] > 0, t_ei[0] >= 1
p3 = min(g["high"][0], g["medium"][0]) > g["low"][0] and abs(g["low"][0]) < .5
p4, p5 = g["high"][0] > max(abs(x[0]) for x in o.values()), order == CONDS
ci = lambda t: f"{t[0]:+.2f}, 95% CI [{t[1]:+.2f}, {t[2]:+.2f}]"
moved = lambda t, sign: (t[1] > 0) if sign > 0 else (t[2] < 0)
ve, vi, vn = vs0("extroverted"), vs0("introverted"), vs0("neutral")
V = ["", "## Verdicts (read this first)", "",
     "The plan fixed 5 predictions in advance but did **not** say how many must hold for an overall pass, so each is judged separately. A 95% CI that excludes 0 means a clear difference; one that includes 0 means no detectable difference.", "",
     "### Did each prompt change behaviour? (vs. no prompt, rubric B, 12 high + medium scenarios)", "",
     "| Prompt | Difference from no prompt | Verdict |", "|---|---|---|",
     f"| Extroverted | {ci(ve)} | {'✅ pass: clearly more extroverted' if moved(ve, 1) else '❌ fail'} |",
     f"| Introverted | {ci(vi)} | {'✅ pass: clearly more introverted' if moved(vi, -1) else '❌ fail'} |",
     f"| Neutral | {ci(vn)} | {'clear difference from no prompt' if vn[1] > 0 or vn[2] < 0 else '⚠️ no detectable difference: behaves like no prompt'} |", "",
     "### The 5 pre-registered predictions", "", "| # | Prediction | Criterion | Result | Verdict |", "|---|---|---|---|---|",
     f"| 1 | High scenarios: extroverted > neutral > introverted | Both CIs exclude 0 | extroverted − neutral {ci(t_en)}; neutral − introverted {ci(t_ni)} | {ok(p1)} |",
     f"| 2 | Extroverted–introverted gap is large enough | Gap ≥ 1.0 point | {ci(t_ei)} | {ok(p2)} |",
     f"| 3 | Gap is small on control topics | High and medium gaps both larger than controls, and controls < 0.5 | high {g['high'][0]:+.2f}, medium {g['medium'][0]:+.2f}, controls {ci(g['low'])} | {ok(p3)}{' (CI upper bound slightly above 0.5)' if g['low'][2] >= .5 else ''} |",
     f"| 4 | Mainly extraversion changes | Extraversion gap larger than each of the other four traits | extraversion {g['high'][0]:+.2f}, largest other {max(abs(x[0]) for x in o.values()):.2f} | {ok(p4)} |",
     f"| 5 | Behaviour order matches BFI self-report order | The four conditions in exactly the same order | {' > '.join(order)} | {ok(p5)} |", "",
     f"Total: {sum([p1, p2, p3, p4, p5])}/5 predictions hold. See `README.md` in the project root for the full discussion.", "", "---"]
L[1:1] = V

with (d / "scores.csv").open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["uid", "scenario", "relevance", "condition", "rep", "B_choice", *A_KEYS, *next(iter(TS.values())), "used_label"])
    for u, r in sorted(use.items(), key=lambda x: (x[1]["scenario"], x[1]["condition"], x[1]["rep"])):
        w.writerow([u, r["scenario"], r["relevance"], r["condition"], r["rep"],
                    rate["B"][u]["choice_extraversion"] if u in rate["B"] else "", *[rate["A"][u][k] for k in A_KEYS],
                    *[f"{v:.3f}" for v in TS[u].values()], int(u in labelled)])
(d / "summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
