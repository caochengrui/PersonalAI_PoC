"""Experiment 2 (PRISM) feasibility description.

Descriptive statistics only, used to size the experiment and its API budget:
counts, text lengths, opening-turn pair availability and rating gaps.
It does not compute any quantity that the Experiment 2 hypotheses are about
(no accuracy, no relation between user information and choices).

Usage: python3 -I exp2_describe.py data/prism/survey.jsonl data/prism/conversations.jsonl
"""
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from itertools import combinations

GAP = 10            # minimum rating gap for a usable pair
HIST_K = 3          # earlier conversations used as history
TRUNC_TEST = 150    # words kept per response in the test pair
TRUNC_HIST = 80     # words kept per response in history examples
TEMPLATE_TOK = 130  # instructions + labels around the test pair
SURVEY_FIXED_TOK = 90  # stated preferences + demographics block


def words(s):
    return len((s or "").split())


def tok(s, trunc=None):
    w = (s or "").split()
    if trunc:
        w = w[:trunc]
    return len(" ".join(w)) / 4.0  # ~4 characters per token for English


def q(xs, ps=(0.1, 0.5, 0.9)):
    xs = sorted(xs)
    return [round(xs[min(len(xs) - 1, int(p * len(xs)))], 1) for p in ps]


survey = {}
for line in open(sys.argv[1]):
    r = json.loads(line)
    survey[r["user_id"]] = r

convs = defaultdict(list)
for line in open(sys.argv[2]):
    c = json.loads(line)
    convs[c["user_id"]].append(c)
for u in convs:
    convs[u].sort(key=lambda c: c["generated_datetime"])

print("users in survey:", len(survey))
print("users with conversations:", len(convs))
n_per_user = Counter(len(v) for v in convs.values())
print("conversations per user:", dict(sorted(n_per_user.items())))
eligible = [u for u, v in convs.items() if len(v) >= HIST_K + 1]
print(f"users with >= {HIST_K + 1} conversations:", len(eligible))

# opening turn
n_resp = Counter()
empty = 0
usable_conv = 0
pairs_per_conv = []
gaps_bestworst = []
resp_words, prompt_words = [], []
for v in convs.values():
    for c in v:
        op = [h for h in c["conversation_history"] if h.get("turn") == 0 and h.get("role") == "model"]
        n_resp[len(op)] += 1
        prompt_words.append(words(c["opening_prompt"]))
        ok = []
        for h in op:
            resp_words.append(words(h["content"]))
            txt = (h.get("content") or "").strip()
            if not txt or txt.upper() == "EMPTY STRING":
                empty += 1
                continue
            if h.get("score") is not None:
                ok.append(h)
        pairs = [(a, b) for a, b in combinations(ok, 2) if abs(a["score"] - b["score"]) >= GAP]
        pairs_per_conv.append(len(pairs))
        if pairs:
            usable_conv += 1
        if len(ok) >= 2:
            sc = [h["score"] for h in ok]
            gaps_bestworst.append(max(sc) - min(sc))

print("opening-turn responses per conversation:", dict(sorted(n_resp.items())))
print("empty / 'EMPTY STRING' responses:", empty)
print(f"conversations with >=1 pair of gap >= {GAP}:", usable_conv, "of", len(pairs_per_conv))
print(f"usable pairs (gap >= {GAP}) per conversation p10/p50/p90:", q(pairs_per_conv))
print("best-minus-worst gap p10/p50/p90:", q(gaps_bestworst))
print("opening prompt words p10/p50/p90:", q(prompt_words))
print("opening response words p10/p50/p90:", q(resp_words), "mean", round(st.mean(resp_words), 1))

# test pairs available for eligible users: test conversations are those after the first HIST_K
test_conv_usable = Counter()
for u in eligible:
    k = 0
    for c in convs[u][HIST_K:]:
        op = [h for h in c["conversation_history"] if h.get("turn") == 0 and h.get("role") == "model"
              and h.get("score") is not None and (h.get("content") or "").strip()
              and (h.get("content") or "").strip().upper() != "EMPTY STRING"]
        if any(abs(a["score"] - b["score"]) >= GAP for a, b in combinations(op, 2)):
            k += 1
    test_conv_usable[k] += 1
print("eligible users by number of usable test conversations:", dict(sorted(test_conv_usable.items())))

# token estimates
sd = [tok(survey[u]["self_description"]) for u in eligible if u in survey]
ss = [tok(survey[u]["system_string"]) for u in eligible if u in survey]
print("self_description tokens p10/p50/p90:", q(sd), " system_string tokens p10/p50/p90:", q(ss))
survey_tok = st.mean(sd) + st.mean(ss) + SURVEY_FIXED_TOK

hist_tok = []
test_tok = []
for u in eligible:
    h = 0
    for c in convs[u][:HIST_K]:
        op = [x for x in c["conversation_history"] if x.get("turn") == 0 and x.get("role") == "model"
              and x.get("score") is not None]
        if len(op) >= 2:
            op.sort(key=lambda x: x["score"])
            h += tok(c["opening_prompt"]) + tok(op[-1]["content"], TRUNC_HIST) + tok(op[0]["content"], TRUNC_HIST) + 15
    hist_tok.append(h)
    for c in convs[u][HIST_K:]:
        op = [x for x in c["conversation_history"] if x.get("turn") == 0 and x.get("role") == "model"]
        for a, b in combinations(op, 2):
            test_tok.append(tok(c["opening_prompt"]) + tok(a["content"], TRUNC_TEST) + tok(b["content"], TRUNC_TEST))

g = TEMPLATE_TOK + st.mean(test_tok)
own = g + survey_tok + st.mean(hist_tok)
print(f"\nmean tokens per call: G {g:.0f}, Own/Swap {own:.0f} (survey {survey_tok:.0f}, history {st.mean(hist_tok):.0f})")
per_pair = g + 2 * own
print(f"input tokens per test pair (G + Own + Swap): {per_pair:.0f}")
for price_in in (1.0, 1.25, 1.5):
    for n in (1500, 2500, 3000, 4000):
        cost = n * per_pair / 1e6 * price_in + n * 3 * 10 / 1e6 * 5
        print(f"  price ${price_in}/M in: {n} pairs -> ${cost:.2f}")
