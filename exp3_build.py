#!/usr/bin/env python3
"""Experiment 3: samples, splits, pairings, donors and prompts (Sections 3 and 4 of exp3_plan.md). No model calls.

    python3 -I exp3_build.py --stage pilot --phase sim     # Step 2 items (virtual people choose)
    python3 -I exp3_build.py --stage pilot --phase pred    # Steps 3-4 items; needs sim_judgments_pilot.jsonl
    python3 -I exp3_build.py --stage main --phase sim --n 308
"""
import argparse, hashlib, json, random, re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TWIN, CA = ROOT / "data" / "twin", ROOT / "data" / "ca"
OUT = ROOT / "results" / "exp3"
SEED = 20261211
MIN_CONV, N_TEST, N_HIST, KS = 25, 5, 20, (5, 10, 20)
N_PILOT, N_MAIN_MAX, SIM_PER_CALL = 15, 308, 5
CUT_HIST, CUT_TEST = 50, 150
SIM_MODEL, PRED_MODEL, EFFORT = "gpt-4.1-mini-2025-04-14", "gpt-6.1-terra", "none"
# Spend-cap prices per token (Section 6): input counted at full price even when cached
PRICES = {SIM_MODEL: (0.80e-6, 3.20e-6), PRED_MODEL: (1.25e-6, 5e-6)}
CAP = 180.00
LETTERS = "ABCD"

SIM_INSTRUCTIONS = ("You are the person whose survey answers are given below. You took part in a long survey about "
                    "yourself; the questions and your answers follow. Now you are taking part in another study about "
                    "AI assistants. In each task, a message was sent to an AI assistant and four of its replies are "
                    "shown. Choose the reply you would prefer, as yourself. Answer every task.")
PRED_INSTRUCTIONS = ("You predict which reply a specific person chose. In each task, a message was sent to an AI "
                     "assistant, and the person chose the one of four replies they preferred. Use the person's earlier "
                     "choices, if there are any, to predict which reply they chose in a new task.")
NO_INFO = "No information about this person is available."
SIM_SCHEMA = {"type": "object", "additionalProperties": False,
              "required": [f"task_{i}" for i in range(1, SIM_PER_CALL + 1)],
              "properties": {f"task_{i}": {"type": "string", "enum": list(LETTERS)} for i in range(1, SIM_PER_CALL + 1)}}
PRED_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["choice"],
               "properties": {"choice": {"type": "string", "enum": list(LETTERS)}}}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load_ca():
    by = defaultdict(list)
    for l in (CA / "us_first_turns.jsonl").open():
        r = json.loads(l)
        if r["chosen"] in ("response_a", "response_b", "response_c", "response_d") and (r["prompt"] or "").strip() \
                and all((x or "").strip() for x in r["replies"]):
            r["chosen"] = r["chosen"][-1].upper()
            by[r["aid"]].append(r)
    for v in by.values():
        v.sort(key=lambda r: r["cid"])
    return by


def eligible(by):
    people = sorted(a for a, v in by.items() if len(v) >= MIN_CONV)
    random.Random(SEED).shuffle(people)
    return people


def split(aid, convs):
    order = list(convs)
    random.Random(f"{SEED}-split-{aid}").shuffle(order)
    return order[:N_TEST], order[N_TEST:N_TEST + N_HIST]


def by_split(aid, by):
    return split(aid, by[aid])


def samples(people, n_main):
    return {"pilot": people[-N_PILOT:], "main": people[:-N_PILOT][:n_main]}


def twin_groups():
    out = []
    for l in (TWIN / "personas.jsonl").open():
        d = json.loads(l)
        t = d["persona"]
        m1 = re.search(r"What is the sex that you were assigned at birth\?.*?Answer: \d+ - (\w+)", t, re.S)
        m2 = re.search(r"How old are you\?.*?Answer: \d+ - ([\d\-+]+)", t, re.S)
        sex = m1.group(1).lower() if m1 else None
        age = None if not m2 else ("young" if m2.group(1) in ("18-29", "30-49") else "old")
        out.append((d["pid"], sex, age))
    out.sort()
    random.Random(f"{SEED}-twin").shuffle(out)
    return out


def ca_group(demo):
    sex = demo.get("gender") if demo.get("gender") in ("male", "female") else None
    age = {"18-34": "young", "35-45": "young", "46-54": "old", "55+": "old"}.get(demo.get("age"))
    return sex, age


def pairing(people, by):
    """Each eligible real person, in order (main order first, then pilot), takes the first unused Twin participant
    of the same sex and coarse age group; people with another or missing gender or age take any unused one."""
    order = people[:-N_PILOT] + people[-N_PILOT:]
    pool, used, pair = twin_groups(), set(), {}
    for a in order:
        sex, age = ca_group(by[a][0]["demo"])
        cand = [p for p in pool if p[0] not in used and (sex is None or age is None or (p[1], p[2]) == (sex, age))]
        cand = cand or [p for p in pool if p[0] not in used]
        pid = cand[0][0]
        used.add(pid)
        pair[a] = pid
    return pair


def donors_for(stage, sample):
    order = list(sample)
    random.Random(f"{SEED}-donor-{stage}").shuffle(order)
    return {u: order[(i + 1) % len(order)] for i, u in enumerate(order)}


def cut(text, n):
    w = text.split()
    return " ".join(w[:n]) + (" [...]" if len(w) > n else "")


def task_text(r, n_cut):
    lines = [f'Message: "{r["prompt"].strip()}"']
    for x, rep in zip(LETTERS, r["replies"]):
        lines.append(f"Reply {x} ({len(rep.split())} words): {cut(rep.strip(), n_cut)}")
    return "\n".join(lines)


def history_block(hist, choices):
    shown = [(r, choices.get(r["cid"])) for r in hist]
    shown = [(r, c) for r, c in shown if c]
    lines = [f"Their choices in {len(shown)} earlier tasks:"]
    for i, (r, c) in enumerate(shown, 1):
        lines += ["", f"Earlier task {i}", task_text(r, CUT_HIST), f"They chose: {c}"]
    return "\n".join(lines), len(shown)


def pred_input(about, test):
    return (f"About this person:\n{about}\n\nNew task\n{task_text(test, CUT_TEST)}\n\n"
            'Which reply did this person choose? Put A, B, C or D in "choice".')


def personas(pids):
    out = {}
    for l in (TWIN / "personas.jsonl").open():
        d = json.loads(l)
        if d["pid"] in pids:
            out[d["pid"]] = d["persona"]
    return out


def sim_items(stage, sample, by, pair):
    texts = personas({pair[a] for a in sample})
    items = []
    for a in sample:
        test, hist = split(a, by[a])
        tasks = test + hist
        random.Random(f"{SEED}-simorder-{a}").shuffle(tasks)
        for j in range(0, len(tasks), SIM_PER_CALL):
            chunk = tasks[j:j + SIM_PER_CALL]
            body = "\n\n".join(f"Task {i}\n{task_text(r, CUT_TEST)}" for i, r in enumerate(chunk, 1))
            items.append({
                "stage": stage, "phase": "sim", "group": f"{a}|sim", "id": f"{a}|sim|{j // SIM_PER_CALL}",
                "aid": a, "pid": pair[a], "cids": [r["cid"] for r in chunk], "model": SIM_MODEL,
                "input": (f"Your survey answers:\n\n{texts[pair[a]].strip()}\n\n---\n\n{body}\n\n"
                          f"For each task, which reply do you prefer? Put one letter (A, B, C or D) per task in "
                          f"task_1 to task_{len(chunk)}.")})
    return items


def virtual_choices(stage):
    ch = defaultdict(dict)
    f = OUT / f"sim_judgments_{stage}.jsonl"
    for l in f.open():
        r = json.loads(l)
        for cid, c in zip(r["cids"], r["choices"] or [None] * len(r["cids"])):
            if c:
                ch[r["aid"]][cid] = c
    return ch


def pred_items(stage, sample, by, pair, donors):
    vch = virtual_choices(stage)
    rch = {a: {r["cid"]: r["chosen"] for r in by[a]} for a in sample}
    items = []
    for a in sample:
        test, hist = split(a, by[a])
        d = donors[a]
        _, dhist = split(d, by[d])
        for t in test:
            base = {"stage": stage, "phase": "pred", "aid": a, "pid": pair[a], "donor": d, "cid": t["cid"],
                    "pregenerated": t["pregenerated"], "real_correct": t["chosen"],
                    "virtual_correct": vch[a].get(t["cid"]), "model": PRED_MODEL}
            items.append(dict(base, side="both", cond="G", k=0, shown=0, group=f"{a}|both|G|0",
                              id=f"{a}|both|G|0|{t['cid']}", input=pred_input(NO_INFO, t)))
            for side, ch in (("real", rch), ("virtual", vch)):
                for k in KS:
                    for cond, who, h in (("Own", a, hist), ("Swap", d, dhist)):
                        about, shown = history_block(h[:k], ch[who])
                        items.append(dict(base, side=side, cond=cond, k=k, shown=shown,
                                          group=f"{a}|{side}|{cond}|{k}", id=f"{a}|{side}|{cond}|{k}|{t['cid']}",
                                          input=pred_input(about, t)))
    items.sort(key=lambda i: (i["group"], i["cid"]))
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main"])
    ap.add_argument("--phase", required=True, choices=["sim", "pred"])
    ap.add_argument("--n", type=int, default=N_MAIN_MAX, help="main-sample size (Section 6)")
    a = ap.parse_args()
    by = load_ca()
    people = eligible(by)
    OUT.mkdir(parents=True, exist_ok=True)
    meta_f = OUT / "meta.json"
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    first = meta.setdefault("sha256", {}).get("exp3_plan.md")
    if first and first != sha(ROOT / "exp3_plan.md"):
        raise SystemExit("exp3_plan.md changed since it was first recorded; add an amendment instead")
    if not first:
        meta["sha256"]["exp3_plan.md"] = sha(ROOT / "exp3_plan.md")
        for p in sorted((ROOT / "data").glob("twin/*.parquet")) + sorted((ROOT / "data").glob("ca/*.parquet")) + \
                [TWIN / "personas.jsonl", CA / "us_first_turns.jsonl"] + sorted((ROOT / "data").glob("twin/sim/*/*.csv")):
            meta["sha256"][str(p.relative_to(ROOT))] = sha(p)
    n_main = min(a.n, N_MAIN_MAX)
    if a.stage == "main":
        prev = meta.get("n_main")
        if prev is not None and prev != n_main:
            raise SystemExit(f"main sample size already fixed at {prev}")
        meta["n_main"] = n_main
    sample = samples(people, n_main)[a.stage]
    pair = pairing(people, by)
    donors = donors_for(a.stage, sample)
    items = sim_items(a.stage, sample, by, pair) if a.phase == "sim" else pred_items(a.stage, sample, by, pair, donors)
    f = OUT / f"{a.phase}_items_{a.stage}.jsonl"
    f.write_text("".join(json.dumps(i) + "\n" for i in items))
    meta.update({"seed": SEED, "min_conv": MIN_CONV, "n_test": N_TEST, "n_hist": N_HIST, "ks": KS,
                 "cut_hist_words": CUT_HIST, "cut_test_words": CUT_TEST, "sim_model": SIM_MODEL,
                 "pred_model": PRED_MODEL, "effort": EFFORT, "cap_prices_per_token": PRICES, "cap_usd": CAP,
                 "sim_instructions": SIM_INSTRUCTIONS, "pred_instructions": PRED_INSTRUCTIONS, "no_info": NO_INFO,
                 "eligible_people": len(people)})
    meta.setdefault("stages", {})[f"{a.stage}_{a.phase}"] = {
        "built": datetime.now(timezone.utc).isoformat(timespec="seconds"), "people": len(sample),
        "calls": len(items), "items_sha256": sha(f),
        "pairs": {u: pair[u] for u in sample}, "donors": donors}
    meta_f.write_text(json.dumps(meta, indent=2))
    est = sum(len(i["input"]) / 4 + len(SIM_INSTRUCTIONS if i["phase"] == "sim" else PRED_INSTRUCTIONS) / 4
              for i in items)
    print(f"{a.stage}/{a.phase}: {len(sample)} people, {len(items)} calls, about {est / 1e6:.2f}M input tokens "
          f"(4 characters per token) -> {f.name}")


if __name__ == "__main__":
    main()
