#!/usr/bin/env python3
"""Experiment 3: descriptive statistics used to size the experiment (run before exp3_plan.md was written).

Counts, text lengths and the population share of each chosen position only. No prediction, no relation between a
person's history and their later choices.

    python3 -I exp3_describe.py
"""
import json, re, statistics as st
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    rows = [json.loads(l) for l in (ROOT / "data" / "ca" / "us_first_turns.jsonl").open()]
    valid = [r for r in rows if r["chosen"] in ("response_a", "response_b", "response_c", "response_d")
             and (r["prompt"] or "").strip() and all((x or "").strip() for x in r["replies"])]
    by = defaultdict(list)
    for r in valid:
        by[r["aid"]].append(r)
    n = sorted(len(v) for v in by.values())
    print(f"CA US: {len(rows)} conversations, {len(valid)} valid, {len(by)} annotators; "
          f"conversations per annotator median {n[len(n) // 2]}, max {n[-1]}")
    for k in (10, 15, 20, 25, 30):
        print(f"  annotators with >= {k} valid conversations: {sum(x >= k for x in n)}")
    w = [len(x.split()) for r in valid for x in r["replies"]]
    p = [len(r["prompt"].split()) for r in valid]
    print(f"  reply words median {st.median(w)}, p90 {sorted(w)[int(.9 * len(w))]}; prompt words median {st.median(p)}")
    print(f"  pre-generated opening message: {sum(r['pregenerated'] for r in valid) / len(valid):.3f}")
    print("  share of choices by position:", {k[-1].upper(): round(v / len(valid), 3)
                                              for k, v in sorted(Counter(r["chosen"] for r in valid).items())})
    demo = {r["aid"]: r["demo"] for r in valid}
    for k in ("gender", "age"):
        print(f"  {k}:", dict(Counter(d[k] for d in demo.values())))

    sex, age, chars = Counter(), Counter(), []
    for l in (ROOT / "data" / "twin" / "personas.jsonl").open():
        t = json.loads(l)["persona"]
        chars.append(len(t))
        m1 = re.search(r"What is the sex that you were assigned at birth\?.*?Answer: \d+ - (\w+)", t, re.S)
        m2 = re.search(r"How old are you\?.*?Answer: \d+ - ([\d\-+]+)", t, re.S)
        sex[m1.group(1) if m1 else None] += 1
        age[m2.group(1) if m2 else None] += 1
    chars.sort()
    print(f"Twin: {len(chars)} personas; characters median {chars[len(chars) // 2]} (about "
          f"{chars[len(chars) // 2] // 4:,} tokens), min {chars[0]}, max {chars[-1]}")
    print("  sex:", dict(sex), " age:", dict(age))


if __name__ == "__main__":
    main()
