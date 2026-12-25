#!/usr/bin/env python3
"""Experiment 4: shuffled reply order, items and prompts (Sections 3 and 4 of exp4_plan.md). No model calls.

People, test items, history items, donors, instructions and templates are those of Experiment 3.

    python3 -I exp4_build.py --stage pilot
    python3 -I exp4_build.py --stage main
"""
import argparse, json, random, sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp3_build import (CA, LETTERS, N_HIST, N_MAIN_MAX, NO_INFO, OUT as OUT3, PRED_MODEL, ROOT, by_split,  # noqa: E402
                        donors_for, eligible, history_block, load_ca, pred_input, samples, sha)

OUT = ROOT / "results" / "exp4"
PLAN = ROOT / "exp4_plan.md"
SEED4 = 20261226
CAP4 = 50.00


def shuffled(r):
    """The same conversation with its four replies in a new random order. The order depends only on the conversation,
    so it is the same wherever the conversation appears. order[i] = original position of the reply now shown i-th."""
    order = [0, 1, 2, 3]
    random.Random(f"{SEED4}-order-{r['cid']}").shuffle(order)
    return dict(r, replies=[r["replies"][i] for i in order], order=order,
                chosen=LETTERS[order.index(LETTERS.index(r["chosen"]))])


def typical_choices(sample, hist):
    """{person: {cid: shown letter}}. Each choice is drawn from how all other people in the sample chose, by original
    reply position, in their history items of the same type. The person's own choices are never used."""
    n = {a: defaultdict(Counter) for a in sample}
    for a in sample:
        for r in hist[a]:
            n[a][bool(r["pregenerated"])][r["chosen"]] += 1
    total = {t: sum((n[a][t] for a in sample), Counter()) for t in (True, False)}
    out = {}
    for a in sample:
        out[a] = {}
        for r in hist[a]:
            t = bool(r["pregenerated"])
            w = [total[t][x] - n[a][t][x] for x in LETTERS]
            pos = random.Random(f"{SEED4}-typical-{r['cid']}").choices(range(4), weights=w)[0]
            out[a][r["cid"]] = LETTERS[shuffled(r)["order"].index(pos)]
    return out


def build(stage, sample, by, donors):
    test = {a: by_split(a, by)[0] for a in sample}
    hist = {a: by_split(a, by)[1] for a in sample}
    shown = {a: [shuffled(r) for r in hist[a]] for a in sample}
    real = {a: {r["cid"]: r["chosen"] for r in shown[a]} for a in sample}
    typical = typical_choices(sample, hist)
    items = []
    for a in sample:
        d = donors[a]
        about = {"G": NO_INFO, "Own": history_block(shown[a], real[a])[0], "Swap": history_block(shown[d], real[d])[0],
                 "Typical": history_block(shown[a], typical[a])[0], "G0": NO_INFO}
        for t in test[a]:
            s = shuffled(t)
            for cond, text in about.items():
                x = t if cond == "G0" else s
                items.append({"stage": stage, "phase": "pred", "side": "real", "cond": cond,
                              "k": 0 if cond in ("G", "G0") else N_HIST, "aid": a, "donor": d, "cid": t["cid"],
                              "pregenerated": bool(t["pregenerated"]), "order": s["order"], "correct": x["chosen"],
                              "correct_original": t["chosen"], "model": PRED_MODEL, "group": f"{a}|{cond}",
                              "id": f"{a}|{cond}|{t['cid']}", "input": pred_input(text, x)})
    items.sort(key=lambda i: (i["group"], i["cid"]))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main"])
    a = ap.parse_args()
    meta3 = json.loads((OUT3 / "meta.json").read_text())
    data = CA / "us_first_turns.jsonl"
    if sha(data) != meta3["sha256"][str(data.relative_to(ROOT))]:
        raise SystemExit(f"{data.name} is not the file used in Experiment 3")
    OUT.mkdir(parents=True, exist_ok=True)
    meta_f = OUT / "meta.json"
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {"exp4_plan_sha256": sha(PLAN)}
    if meta["exp4_plan_sha256"] != sha(PLAN):
        raise SystemExit("exp4_plan.md changed since it was first recorded; add an amendment instead")
    by = load_ca()
    sample = samples(eligible(by), N_MAIN_MAX)[a.stage]
    donors = donors_for(a.stage, sample)
    if donors != meta3["stages"][f"{a.stage}_pred"]["donors"]:
        raise SystemExit("people or donors differ from Experiment 3")
    items = build(a.stage, sample, by, donors)
    f = OUT / f"pred_items_{a.stage}.jsonl"
    f.write_text("".join(json.dumps(i) + "\n" for i in items))
    meta.update({"seed": SEED4, "pred_model": PRED_MODEL, "cap_usd": CAP4})
    meta.setdefault("stages", {})[a.stage] = {
        "built": datetime.now(timezone.utc).isoformat(timespec="seconds"), "people": len(sample), "calls": len(items),
        "items_sha256": sha(f)}
    meta_f.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"{a.stage}: {len(sample)} people, {len(items)} calls -> {f.name}")


if __name__ == "__main__":
    main()
