#!/usr/bin/env python3
"""Experiment 2 (PRISM): analyses that need no model calls (exp2_plan.md Section 7).

F1: split-half reliability of length preference, from human ratings only.
F2: rule-based baselines on the main test pairs (longer reply, model strength, personal length rule Own/Swap).
Writes results/exp2-gpt-6.1-terra/free_summary.md and free_baselines_main.jsonl (per-pair predictions).

    python3 -I exp2_free.py
"""
import json, random, sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp2_build import GAP, N_HIST, OUT, SEED, load, valid_replies  # noqa: E402

N_PERM = 10_000


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5


def pair_obs(conv):
    """(higher-scored reply is longer) for each valid opening-turn pair with gap >= GAP and unequal word counts."""
    out = []
    for x, y in combinations(valid_replies(conv), 2):
        if abs(x["score"] - y["score"]) < GAP:
            continue
        wx, wy = len(x["content"].split()), len(y["content"].split())
        if wx == wy:
            continue
        hi, lo = (x, y) if x["score"] > y["score"] else (y, x)
        out.append(len(hi["content"].split()) > len(lo["content"].split()))
    return out


def f1(convs):
    xs, ys = [], []
    for u, v in convs.items():
        if len(v) < N_HIST + 1:
            continue
        odd = [o for i, c in enumerate(v) if i % 2 == 0 for o in pair_obs(c)]   # conversations 1, 3, 5, ...
        even = [o for i, c in enumerate(v) if i % 2 == 1 for o in pair_obs(c)]  # conversations 2, 4, 6, ...
        if len(odd) >= 3 and len(even) >= 3:
            xs.append(sum(odd) / len(odd))
            ys.append(sum(even) / len(even))
    r = pearson(xs, ys)
    rng = random.Random(f"{SEED}-f1")
    ys_p, hits = list(ys), 0
    for _ in range(N_PERM):
        rng.shuffle(ys_p)
        hits += abs(pearson(xs, ys_p)) >= abs(r)
    p = (1 + hits) / (N_PERM + 1)
    return {"users": len(xs), "r": r, "spearman_brown": 2 * r / (1 + r), "p": p,
            "mean_share_longer_wins": (sum(xs) + sum(ys)) / (2 * len(xs))}


def user_stat(d_by_user, n_boot=5000, n_perm=10_000, tag=""):
    """d_by_user: {uid: [d per pair]} with d in {-1, 0, 1}. Mean over pairs, user-cluster bootstrap CI, sign-flip p."""
    users = sorted(d_by_user)
    sums = [sum(d_by_user[u]) for u in users]
    ns = [len(d_by_user[u]) for u in users]
    est = sum(sums) / sum(ns)
    rng = random.Random(f"{SEED}-boot-{tag}")
    boots = []
    for _ in range(n_boot):
        idx = [rng.randrange(len(users)) for _ in users]
        boots.append(sum(sums[i] for i in idx) / sum(ns[i] for i in idx))
    boots.sort()
    lo, hi = boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]
    obs, hits = abs(sum(sums)), 0
    rng = random.Random(f"{SEED}-perm-{tag}")
    for _ in range(n_perm):
        hits += abs(sum(s if rng.random() < 0.5 else -s for s in sums)) >= obs
    return est, lo, hi, (1 + hits) / (n_perm + 1)


def main():
    survey, convs = load()
    lines = ["# Experiment 2: analyses without model calls (exp2_plan.md Section 7)", ""]

    r = f1(convs)
    lines += ["## F1. Split-half reliability of length preference", "",
              f"- users with >= 3 qualifying pairs in each half: {r['users']}",
              f"- mean share of pairs where the higher-scored reply is the longer one: {r['mean_share_longer_wins']:.3f}",
              f"- split-half Pearson r = {r['r']:.3f}; Spearman-Brown corrected = {r['spearman_brown']:.3f}",
              f"- permutation p (two-sided, {N_PERM:,} shuffles) = {r['p']:.4f}",
              f"- **criterion (r > 0 and p < 0.05): {'holds' if r['r'] > 0 and r['p'] < 0.05 else 'does not hold'}**", ""]

    # F2: baselines on the main test pairs
    items = [json.loads(l) for l in (OUT / "items_main.jsonl").open()]
    pairs = {i["pair_id"]: i for i in items if i["cond"] == "G"}
    donor = {i["uid"]: i["donor"] for i in items if i["cond"] == "Swap"}
    test_cids = {i["cid"] for i in items}
    test_cids |= {json.loads(l)["cid"] for l in (OUT / "items_pilot.jsonl").open()}

    wins, games, pop = defaultdict(int), defaultdict(int), []
    for u, v in convs.items():
        for c in v:
            if c["conversation_id"] in test_cids:
                continue
            for x, y in combinations(valid_replies(c), 2):
                if abs(x["score"] - y["score"]) < GAP:
                    continue
                hi, lo = (x, y) if x["score"] > y["score"] else (y, x)
                wins[hi["model_name"]] += 1
                games[hi["model_name"]] += 1
                games[lo["model_name"]] += 1
            pop += pair_obs(c)
    winrate = {m: wins[m] / games[m] for m in games}
    pop_longer = sum(pop) / len(pop) > 0.5

    def hist_share(u):
        obs = [o for c in convs[u][:N_HIST] for o in pair_obs(c)]
        return sum(obs) / len(obs) if obs else None

    def length_rule(share, aw, bw):
        want_longer = pop_longer if share is None or share == 0.5 else share > 0.5
        if aw == bw:
            return "A"
        return ("A" if aw > bw else "B") if want_longer else ("A" if aw < bw else "B")

    preds = []
    for pid, p in pairs.items():
        aw, bw = p["a_words"], p["b_words"]
        longer = "A" if aw >= bw else "B"
        wa, wb = winrate.get(p["a_model"], 0.5), winrate.get(p["b_model"], 0.5)
        strength = longer if wa == wb else ("A" if wa > wb else "B")
        preds.append({"pair_id": pid, "uid": p["uid"], "correct": p["correct"], "Longer": longer,
                      "ModelStrength": strength,
                      "LenRuleOwn": length_rule(hist_share(p["uid"]), aw, bw),
                      "LenRuleSwap": length_rule(hist_share(donor[p["uid"]]), aw, bw)})
    (OUT / "free_baselines_main.jsonl").write_text("".join(json.dumps(x) + "\n" for x in preds))

    lines += ["## F2. Rule-based baselines on the main test pairs", "",
              f"- test pairs: {len(preds)}; users: {len({x['uid'] for x in preds})}",
              f"- population share where the higher-scored reply is longer (non-test data): {sum(pop) / len(pop):.3f}", "",
              "| baseline | accuracy |", "|---|---|"]
    for k in ["Longer", "ModelStrength", "LenRuleOwn", "LenRuleSwap"]:
        lines.append(f"| {k} | {sum(x[k] == x['correct'] for x in preds) / len(preds):.3f} |")
    d = defaultdict(list)
    for x in preds:
        d[x["uid"]].append((x["LenRuleOwn"] == x["correct"]) - (x["LenRuleSwap"] == x["correct"]))
    est, lo, hi, p = user_stat(d, tag="f2-own-swap")
    lines += ["", f"- personal length rule, Own - Swap: {est:+.3f} [{lo:+.3f}, {hi:+.3f}], sign-flip p = {p:.4f} "
              "(reported, not a criterion)", ""]
    txt = "\n".join(lines)
    (OUT / "free_summary.md").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
