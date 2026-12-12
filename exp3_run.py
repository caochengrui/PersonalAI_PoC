#!/usr/bin/env python3
"""Experiment 3: run the model calls for one stage and phase, under the spend cap of exp3_plan.md Section 6.

Resumable: finished calls are skipped. Calls of one group (same person and condition) run one after another so the
prompt cache can reuse their shared beginning; groups run in parallel. The spend estimate covers every
*_judgments_*.jsonl in results/exp3, counts all input tokens at full price, and stops new calls at the cap.
The end-of-run report never computes accuracy (the pilot must not).

    python3 -I exp3_run.py --stage pilot --phase sim
"""
import argparse, json, sys, threading, time, urllib.error, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from exp3_build import (CAP, EFFORT, LETTERS, OUT, PRED_INSTRUCTIONS, PRED_MODEL, PRED_SCHEMA, PRICES,  # noqa: E402
                        ROOT, SIM_INSTRUCTIONS, SIM_MODEL, SIM_SCHEMA)

# OpenAI Responses API. The key is read from ChatGPT_API_Key (not in the repository) and never written out.
# KEY and post() were moved here unchanged from run_bfi.py (removed with the earlier experiments).
URL = "https://api.openai.com/v1/responses"
KEY = (ROOT / "ChatGPT_API_Key").read_text().strip()


def post(payload):
    req = urllib.request.Request(URL, json.dumps(payload).encode(), {
        "Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


RESERVE = {SIM_MODEL: 32000 * PRICES[SIM_MODEL][0], PRED_MODEL: 12000 * PRICES[PRED_MODEL][0]}  # per call in flight


def cost(r):
    pi, po = PRICES[r["model_requested"]]
    return r["in"] * pi + r["out"] * po


def spent_so_far():
    return sum(cost(json.loads(l)) for f in OUT.glob("*_judgments_*.jsonl") for l in f.open() if l.strip())


def payload(item):
    if item["phase"] == "sim":
        return {"model": SIM_MODEL, "store": False, "max_output_tokens": 100, "instructions": SIM_INSTRUCTIONS,
                "input": item["input"],
                "text": {"format": {"type": "json_schema", "name": "choices", "strict": True, "schema": SIM_SCHEMA}}}
    return {"model": PRED_MODEL, "store": False, "reasoning": {"effort": EFFORT}, "max_output_tokens": 32,
            "instructions": PRED_INSTRUCTIONS, "input": item["input"],
            "text": {"format": {"type": "json_schema", "name": "choice", "strict": True, "schema": PRED_SCHEMA}}}


def parse(item, text):
    d = json.loads(text)
    if item["phase"] == "sim":
        ch = [d[f"task_{i}"] for i in range(1, len(item["cids"]) + 1)]
        assert all(c in LETTERS for c in ch)
        return ch
    assert d["choice"] in LETTERS
    return d["choice"]


def call(item):
    errors, tin, tout, tcache = [], 0, 0, 0
    keep = {k: item[k] for k in ("id", "group", "phase", "aid") if k in item}
    keep.update({k: item[k] for k in ("cids", "side", "cond", "k", "cid") if k in item})
    for attempt in range(1, 7):
        try:
            r = post(payload(item))
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400].replace(KEY, "***")
            if e.code not in (408, 409, 429, 500, 502, 503, 504) or "insufficient_quota" in msg:
                raise RuntimeError(f"HTTP {e.code}: {msg}")
            errors.append(f"HTTP {e.code}")
            time.sleep(2 ** attempt)
            continue
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            errors.append(type(e).__name__)
            time.sleep(2 ** attempt)
            continue
        u = r.get("usage") or {}
        tin += u.get("input_tokens", 0)
        tout += u.get("output_tokens", 0)
        tcache += (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
        text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message"
                       for c in o["content"])
        try:
            ans = parse(item, text)
        except Exception:
            errors.append(f"unparseable ({r.get('status')})")
            continue
        return dict(keep, **{"choices" if item["phase"] == "sim" else "choice": ans}, model=r.get("model"),
                    model_requested=item["model"], **{"in": tin, "out": tout, "cached": tcache}, errors=errors,
                    time=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    return dict(keep, **{"choices" if item["phase"] == "sim" else "choice": None}, model=None,
                model_requested=item["model"], **{"in": tin, "out": tout, "cached": tcache}, errors=errors,
                time=datetime.now(timezone.utc).isoformat(timespec="seconds"))


def run_group(group_items, state):
    out = []
    for it in group_items:
        with state["lock"]:
            if state["stopped"] or state["spent"] + RESERVE[it["model"]] * (state["inflight"] + 1) >= CAP:
                state["stopped"] = True
                break
            state["inflight"] += 1
        try:
            rec = call(it)
        except Exception:
            with state["lock"]:
                state["stopped"] = True
            raise
        finally:
            with state["lock"]:
                state["inflight"] -= 1
        with state["lock"]:
            state["fh"].write(json.dumps(rec) + "\n")
            state["fh"].flush()
            state["spent"] += cost(rec)
            state["n"] += 1
            if state["n"] % 250 == 0:
                print(f"{state['n']} calls this run, spend ${state['spent']:.2f}", flush=True)
        out.append(rec)
    return out


def report(stage, phase):
    items = [json.loads(l) for l in (OUT / f"{phase}_items_{stage}.jsonl").open()]
    f = OUT / f"{phase}_judgments_{stage}.jsonl"
    recs = [json.loads(l) for l in f.open()] if f.exists() else []
    key = "choices" if phase == "sim" else "choice"
    ok = [r for r in recs if r[key] is not None]
    people = {i["aid"] for i in items}
    c = sum(map(cost, recs))
    tin, tc = sum(r["in"] for r in recs), sum(r["cached"] for r in recs)
    lines = [f"# Exp 3 run report: {stage} / {phase}", "",
             f"- calls planned {len(items)}, recorded {len(recs)}, valid {len(ok)} ({len(ok) / max(1, len(recs)):.1%})",
             f"- people {len(people)}; estimated cost of this phase ${c:.3f} (cap prices), per person ${c / max(1, len(people)):.4f}",
             f"- input tokens {tin:,}, of which reported cached {tc:,} ({tc / max(1, tin):.1%}); output tokens "
             f"{sum(r['out'] for r in recs):,}; mean input tokens per call {tin / max(1, len(recs)):.0f}",
             f"- models returned: {dict(Counter(r['model'] for r in recs))}",
             f"- estimated spend across all exp3 stages ${spent_so_far():.3f} (cap ${CAP:.2f})", ""]
    if phase == "sim":
        letters = Counter(x for r in ok for x in r["choices"])
        n = sum(letters.values())
        lines.append("- letters chosen by virtual people: " + ", ".join(f"{x} {letters[x] / max(1, n):.3f}" for x in LETTERS))
    else:
        by = defaultdict(list)
        for r in ok:
            by[(r["side"], r["cond"], r["k"])].append(r["choice"])
        lines += ["| side | condition | k | valid calls | A | B | C | D |", "|---|---|---|---|---|---|---|---|"]
        for (s, cnd, k), v in sorted(by.items()):
            cc = Counter(v)
            lines.append(f"| {s} | {cnd} | {k} | {len(v)} | " + " | ".join(f"{cc[x] / len(v):.3f}" for x in LETTERS) + " |")
    txt = "\n".join(lines) + "\n"
    (OUT / f"run_report_{stage}_{phase}.md").write_text(txt)
    print(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main"])
    ap.add_argument("--phase", required=True, choices=["sim", "pred"])
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    items = [json.loads(l) for l in (OUT / f"{a.phase}_items_{a.stage}.jsonl").open()]
    f = OUT / f"{a.phase}_judgments_{a.stage}.jsonl"
    done = {json.loads(l)["id"] for l in f.open()} if f.exists() else set()
    groups = defaultdict(list)
    for it in items:
        if it["id"] not in done:
            groups[it["group"]].append(it)
    state = {"lock": threading.Lock(), "spent": spent_so_far(), "inflight": 0, "stopped": False, "n": 0}
    print(f"{a.stage}/{a.phase}: {len(done)} done, {sum(map(len, groups.values()))} to run in {len(groups)} groups; "
          f"estimated spend so far ${state['spent']:.3f}", flush=True)
    with f.open("a") as fh, ThreadPoolExecutor(a.workers) as ex:
        state["fh"] = fh
        futs = [ex.submit(run_group, g, state) for g in groups.values()]
        for fut in futs:
            try:
                fut.result()
            except Exception as e:
                print("fatal:", str(e)[:300], flush=True)
                state["stopped"] = True
    if state["stopped"]:
        print(f"stopped early (spend cap or fatal error); estimate ${state['spent']:.3f}", flush=True)
    print(f"finished: {state['n']} recorded this run", flush=True)
    report(a.stage, a.phase)


if __name__ == "__main__":
    main()
