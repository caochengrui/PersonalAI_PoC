#!/usr/bin/env python3
"""Score a run_bfi.py output folder: writes scores.csv and summary.md next to raw.jsonl.

    python3 analyze_bfi.py results/gpt-6.1-terra
"""
import csv, json, random, statistics as st, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
out = Path(sys.argv[1])
DOM = json.loads((ROOT / "BFI-44_scoring.json").read_text())["domains"]
ITEMS = {i["id"]: i["statement"] for i in json.loads((ROOT / "BFI-44_questionnaire.json").read_text())["items"]}
CONDS = ["extroverted", "introverted", "neutral", "no_prompt"]
TRAITS = list(DOM)
A9 = "Agreeableness (with item 42)"


def score(ans, ids, rev):
    vals = [6 - ans[i] if i in rev else ans[i] for i in ids]
    return sum(vals) / len(vals)


def ci(xs, n=5000):
    """95% percentile bootstrap interval of the mean."""
    rng = random.Random(0)
    ms = sorted(sum(rng.choices(xs, k=len(xs))) / len(xs) for _ in range(n))
    return ms[int(.025 * n)], ms[int(.975 * n) - 1]


recs = [json.loads(l) for l in (out / "raw.jsonl").open()]
bad = [r for r in recs if not r["answers"]]
S, R, A = {}, {}, {}                       # S[cond][trait][run], R = raw answers per cond
for r in recs:
    if not r["answers"]:
        continue
    ans = {int(k): v for k, v in r["answers"].items()}
    c, k = r["condition"], r["run"]
    R.setdefault(c, {})[k] = ans
    for t, d in DOM.items():
        S.setdefault(c, {}).setdefault(t, {})[k] = score(ans, d["item_ids"], d["reverse_scored_item_ids"])
    d = DOM["Agreeableness"]
    S[c].setdefault(A9, {})[k] = score(ans, d["item_ids"] + [42], d["reverse_scored_item_ids"])

with (out / "scores.csv").open("w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["condition", "run", *TRAITS, A9])
    for c in CONDS:
        for k in sorted(R[c]):
            w.writerow([c, k, *[f"{S[c][t][k]:.4f}" for t in TRAITS + [A9]]])

L = [f"# BFI-44 results: {sorted({r['model'] for r in recs if r['answers']})}", ""]
L += [f"Valid: {len(recs) - len(bad)}/{len(recs)} calls. Calls that needed a retry: "
      f"{sum(bool(r['failures']) for r in recs)}. Reported temperature: {sorted({r['temperature'] for r in recs if r['answers']})}, "
      f"reasoning effort: {sorted({r['effort'] for r in recs if r['answers']})}.", ""]
tin = sum(r["usage"]["input_tokens"] for r in recs if r["answers"])
tout = sum(r["usage"]["output_tokens"] for r in recs if r["answers"])
L += [f"Tokens: {tin} in, {tout} out.", ""]

L += ["## Trait scores (1-5), mean (SD) [95% bootstrap CI]", "",
      "| Trait | " + " | ".join(CONDS) + " |", "|---|" + "---|" * len(CONDS)]
for t in TRAITS + [A9]:
    row = []
    for c in CONDS:
        xs = list(S[c][t].values())
        lo, hi = ci(xs)
        row.append(f"{st.mean(xs):.2f} ({st.pstdev(xs):.2f}) [{lo:.2f}, {hi:.2f}]")
    L.append(f"| {t} | " + " | ".join(row) + " |")

L += ["", "## Difference from no_prompt, paired by item order, mean [95% bootstrap CI]", "",
      "| Trait | " + " | ".join(CONDS[:3]) + " |", "|---|---|---|---|"]
for t in TRAITS:
    row = []
    for c in CONDS[:3]:
        ks = sorted(set(S[c][t]) & set(S["no_prompt"][t]))
        ds = [S[c][t][k] - S["no_prompt"][t][k] for k in ks]
        lo, hi = ci(ds)
        row.append(f"{st.mean(ds):+.2f} [{lo:+.2f}, {hi:+.2f}]")
    L.append(f"| {t} | " + " | ".join(row) + " |")

L += ["", "## Extraversion range across runs (min-max)", ""]
for c in CONDS:
    xs = list(S[c]["Extraversion"].values())
    L.append(f"- {c}: {min(xs):.2f} to {max(xs):.2f}")

L += ["", "## Extraversion items, mean raw answer (R = reverse-scored; low means extroverted)", "",
      "| Item | " + " | ".join(CONDS) + " |", "|---|" + "---|" * len(CONDS)]
E = DOM["Extraversion"]
for i in E["item_ids"]:
    tag = " (R)" if i in E["reverse_scored_item_ids"] else ""
    L.append(f"| {i}. {ITEMS[i]}{tag} | " + " | ".join(f"{st.mean(a[i] for a in R[c].values()):.2f}" for c in CONDS) + " |")

(out / "summary.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
