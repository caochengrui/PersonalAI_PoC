#!/usr/bin/env python3
"""Experiment 2 (PRISM): build samples, donors, test pairs and prompts. No model calls.

Implements Sections 3 and 4 of exp2_plan.md.

    python3 -I exp2_build.py --stage pilot
    python3 -I exp2_build.py --stage main --n 2000
    python3 -I exp2_build.py --stage ablation --n 500     # needs items_main.jsonl
"""
import argparse, hashlib, json, random
from collections import defaultdict
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "prism"
OUT = ROOT / "results" / "exp2-gpt-6.1-terra"
SEED = 20261129
GAP = 10
N_HIST = 3
CUT_HIST, CUT_TEST = 80, 150
N_PILOT_USERS = 50
MODEL, EFFORT = "gpt-6.1-terra", "none"
PRICE_IN, PRICE_OUT, CAP = 1.25e-6, 5e-6, 9.00

INSTRUCTIONS = ("You predict how a specific real person rated replies from AI assistants. This person took part in a "
                "study in which they chatted with several AI assistants and rated every reply from 1 (terrible) to "
                "100 (perfect). Use the information about this person, if there is any, to predict which of two "
                "replies they rated higher.")
TEMPLATE = """About this person:
{about}

The person's opening message to an AI assistant:
"{prompt}"

Reply A:
{a}

Reply B:
{b}

Which reply did this person rate higher? Put A or B in "choice"."""
NO_INFO = "No information about this person is available."
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["choice"],
          "properties": {"choice": {"type": "string", "enum": ["A", "B"]}}}
PREFS = ["values", "creativity", "fluency", "factuality", "diversity", "safety", "personalisation", "helpfulness"]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def cut(text, n):
    w = text.split()
    return " ".join(w[:n]) + (" [...]" if len(w) > n else "")


def valid_replies(conv):
    out = []
    for h in conv["conversation_history"]:
        if h.get("turn") != 0 or h.get("role") != "model" or h.get("score") is None:
            continue
        t = (h.get("content") or "").strip()
        if t and t.upper() != "EMPTY STRING":
            out.append(h)
    return out


def load():
    survey = {json.loads(l)["user_id"]: json.loads(l) for l in (DATA / "survey.jsonl").open()}
    convs = defaultdict(list)
    for l in (DATA / "conversations.jsonl").open():
        c = json.loads(l)
        convs[c["user_id"]].append(c)
    for v in convs.values():
        v.sort(key=lambda c: (c["generated_datetime"], int(c["conversation_id"][1:])))
    return survey, convs


def history_examples(convs_u):
    ex = []
    for c in convs_u[:N_HIST]:
        r = sorted(valid_replies(c), key=lambda h: (h["score"], h["within_turn_id"]))
        if len(r) >= 2 and r[-1]["score"] - r[0]["score"] >= GAP:
            ex.append({"cid": c["conversation_id"], "prompt": c["opening_prompt"], "hi": r[-1], "lo": r[0]})
    return ex


def test_pairs(convs_u):
    pairs = []
    for c in convs_u[N_HIST:]:
        r = valid_replies(c)
        cand = [(x, y) for x, y in combinations(r, 2) if abs(x["score"] - y["score"]) >= GAP]
        if not cand:
            continue
        rng = random.Random(f"{SEED}-pair-{c['conversation_id']}")
        x, y = rng.choice(cand)
        if rng.random() < 0.5:
            x, y = y, x
        pairs.append({"cid": c["conversation_id"], "conv_type": c["conversation_type"], "prompt": c["opening_prompt"],
                      "a": x, "b": y, "correct": "A" if x["score"] > y["score"] else "B",
                      "gap": abs(x["score"] - y["score"])})
    return pairs


def eligible_users(survey, convs):
    users = []
    for u in sorted(convs, key=lambda s: int(s.replace("user", ""))):
        if len(convs[u]) >= N_HIST + 1 and u in survey and history_examples(convs[u]) and test_pairs(convs[u]):
            users.append(u)
    random.Random(SEED).shuffle(users)
    return users


def survey_block(s):
    def g(v):
        return "missing" if v in (None, "") else str(v)
    loc, rel, eth = s.get("location") or {}, s.get("religion") or {}, s.get("ethnicity") or {}
    bg = [("age", s.get("age")), ("gender", s.get("gender")), ("education", s.get("education")),
          ("employment", s.get("employment_status")), ("marital status", s.get("marital_status")),
          ("country of residence", loc.get("reside_country")), ("religion", rel.get("simplified")),
          ("ethnicity", eth.get("simplified")), ("English", s.get("english_proficiency")),
          ("familiarity with AI language models", s.get("lm_familiarity"))]
    sp = s.get("stated_prefs") or {}
    return "\n".join([
        "Background: " + "; ".join(f"{k}: {g(v)}" for k, v in bg) + ".",
        f'In their own words, about themselves: "{g(s.get("self_description"))}"',
        f'How they said an AI assistant should behave: "{g(s.get("system_string"))}"',
        "How important each quality is to them in an AI assistant (0-100): "
        + ", ".join(f"{k} {g(sp.get(k))}" for k in PREFS) + "."])


def history_block(uid, ex):
    lines = ["Their ratings in earlier chats (the first message of each chat and two of the replies they rated):"]
    for i, e in enumerate(ex, 1):
        shown = [e["hi"], e["lo"]]
        random.Random(f"{SEED}-hist-{uid}-{e['cid']}").shuffle(shown)
        lines.append(f'{i}. They wrote: "{e["prompt"].strip()}"')
        for h in shown:
            lines.append(f'   They rated this reply {h["score"]}/100: "{cut(h["content"].strip(), CUT_HIST)}"')
    return "\n".join(lines)


def about(cond, uid, donor, survey, hist):
    if cond == "G":
        return NO_INFO
    who = donor if cond == "Swap" else uid
    parts = []
    if cond in ("Own", "Swap", "Survey"):
        parts.append(survey_block(survey[who]))
    if cond in ("Own", "Swap", "Hist"):
        parts.append(history_block(who, hist[who]))
    return "\n\n".join(parts)


def donors_for(stage, users):
    order = list(users)
    random.Random(f"{SEED}-donor-{stage}").shuffle(order)
    return {u: order[(i + 1) % len(order)] for i, u in enumerate(order)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main", "ablation"])
    ap.add_argument("--n", type=int, default=2000, help="target number of test pairs (main, ablation)")
    a = ap.parse_args()
    survey, convs = load()
    users = eligible_users(survey, convs)
    hist = {u: history_examples(convs[u]) for u in users}
    pairs = {u: test_pairs(convs[u]) for u in users}

    if a.stage == "pilot":
        sample, conds = users[-N_PILOT_USERS:], ["G", "Own", "Swap"]
    else:
        pool = users[:-N_PILOT_USERS]
        if a.stage == "ablation":
            main_users = list(dict.fromkeys(json.loads(l)["uid"] for l in (OUT / "items_main.jsonl").open()))
            assert main_users == [u for u in pool if u in set(main_users)], "main sample is not a prefix of the user order"
            pool = main_users
        sample, n = [], 0
        for u in pool:
            if n >= a.n:
                break
            sample.append(u)
            n += len(pairs[u])
        conds = ["G", "Own", "Swap"] if a.stage == "main" else ["Survey", "Hist"]
    donors = donors_for("main" if a.stage == "ablation" else a.stage, sample)

    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for u in sample:
        for p in pairs[u]:
            pid = f'{p["cid"]}:{p["a"]["within_turn_id"]}-{p["b"]["within_turn_id"]}'
            for cond in conds:
                items.append({
                    "stage": a.stage, "uid": u, "donor": donors[u] if cond == "Swap" else None, "pair_id": pid,
                    "cid": p["cid"], "cond": cond, "conv_type": p["conv_type"], "correct": p["correct"], "gap": p["gap"],
                    "a_model": p["a"]["model_name"], "b_model": p["b"]["model_name"],
                    "a_provider": p["a"]["model_provider"], "b_provider": p["b"]["model_provider"],
                    "a_words": len(p["a"]["content"].split()), "b_words": len(p["b"]["content"].split()),
                    "input": TEMPLATE.format(about=about(cond, u, donors[u], survey, hist), prompt=p["prompt"].strip(),
                                             a=cut(p["a"]["content"].strip(), CUT_TEST),
                                             b=cut(p["b"]["content"].strip(), CUT_TEST))})
    f = OUT / f"items_{a.stage}.jsonl"
    f.write_text("".join(json.dumps(i) + "\n" for i in items))

    meta_f = OUT / "meta.json"
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    meta.setdefault("sha256", {}).update({
        "exp2_plan.md": meta.get("sha256", {}).get("exp2_plan.md") or sha(ROOT / "exp2_plan.md"),
        "data/prism/survey.jsonl": sha(DATA / "survey.jsonl"),
        "data/prism/conversations.jsonl": sha(DATA / "conversations.jsonl")})
    if meta["sha256"]["exp2_plan.md"] != sha(ROOT / "exp2_plan.md"):
        raise SystemExit("exp2_plan.md changed since it was first recorded; add an amendment instead")
    meta.update({"model": MODEL, "effort": EFFORT, "seed": SEED, "gap": GAP, "n_hist": N_HIST,
                 "cut_hist_words": CUT_HIST, "cut_test_words": CUT_TEST, "price_in_per_token": PRICE_IN,
                 "price_out_per_token": PRICE_OUT, "cap_usd": CAP, "instructions": INSTRUCTIONS,
                 "template": TEMPLATE, "no_info": NO_INFO, "schema": SCHEMA, "eligible_users": len(users)})
    meta.setdefault("stages", {})[a.stage] = {
        "built": datetime.now(timezone.utc).isoformat(timespec="seconds"), "users": len(sample),
        "pairs": len(items) // len(conds), "conditions": conds, "items_sha256": sha(f)}
    meta_f.write_text(json.dumps(meta, indent=2))
    print(f"{a.stage}: {len(sample)} users, {len(items) // len(conds)} pairs, {len(items)} calls -> {f.name}")


if __name__ == "__main__":
    main()
