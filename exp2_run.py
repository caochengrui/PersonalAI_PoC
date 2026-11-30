#!/usr/bin/env python3
"""Experiment 2 (PRISM): run the model calls for one stage, under the spend cap of exp2_plan.md Section 6.

Resumable: finished calls are skipped. The spend estimate covers every judgments_*.jsonl in the results
folder, so the cap holds across stages. The end-of-run report never computes accuracy (the pilot must not).

    python3 -I exp2_run.py --stage pilot
"""
import argparse, json, sys, threading, time, urllib.error
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # project modules only; data stays in data/prism/

from exp2_build import CAP, EFFORT, INSTRUCTIONS, MODEL, OUT, PRICE_IN, PRICE_OUT, SCHEMA
from run_bfi import KEY, post

EST_PER_CALL = 2500 * PRICE_IN + 20 * PRICE_OUT  # conservative reservation for calls in flight


def cost(r):
    return r["in"] * PRICE_IN + r["out"] * PRICE_OUT


def spent_so_far():
    return sum(cost(json.loads(l)) for f in OUT.glob("judgments_*.jsonl") for l in f.open() if l.strip())


def call(item):
    payload = {"model": MODEL, "store": False, "reasoning": {"effort": EFFORT}, "max_output_tokens": 32,
               "instructions": INSTRUCTIONS, "input": item["input"],
               "text": {"format": {"type": "json_schema", "name": "choice", "strict": True, "schema": SCHEMA}}}
    errors, tin, tout = [], 0, 0
    for attempt in range(1, 7):
        try:
            r = post(payload)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400].replace(KEY, "***")
            if e.code not in (408, 409, 429, 500, 502, 503, 504) or "insufficient_quota" in msg:
                raise RuntimeError(f"HTTP {e.code}: {msg}")
            errors.append(f"HTTP {e.code}")
            time.sleep(2 ** attempt)
            continue
        except (urllib.error.URLError, TimeoutError) as e:
            errors.append(type(e).__name__)
            time.sleep(2 ** attempt)
            continue
        u = r.get("usage") or {}
        tin += u.get("input_tokens", 0)
        tout += u.get("output_tokens", 0)
        text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o["content"])
        try:
            choice = json.loads(text)["choice"]
            assert choice in ("A", "B")
        except Exception:
            errors.append(f"unparseable ({r.get('status')})")
            continue
        return {"pair_id": item["pair_id"], "cond": item["cond"], "uid": item["uid"], "choice": choice,
                "model": r.get("model"), "in": tin, "out": tout, "errors": errors,
                "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    return {"pair_id": item["pair_id"], "cond": item["cond"], "uid": item["uid"], "choice": None, "model": None,
            "in": tin, "out": tout, "errors": errors, "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def report(stage):
    items = [json.loads(l) for l in (OUT / f"items_{stage}.jsonl").open()]
    recs = [json.loads(l) for l in (OUT / f"judgments_{stage}.jsonl").open()] if (OUT / f"judgments_{stage}.jsonl").exists() else []
    by = defaultdict(list)
    for r in recs:
        by[r["cond"]].append(r)
    n_pairs = len({i["pair_id"] for i in items})
    lines = [f"# Exp 2 run report: {stage}", "",
             f"- calls planned {len(items)}, recorded {len(recs)}, valid {sum(r['choice'] is not None for r in recs)}"
             f" ({sum(r['choice'] is not None for r in recs) / max(1, len(recs)):.1%})",
             f"- estimated cost of this stage ${sum(map(cost, recs)):.3f}; per pair (all conditions) "
             f"${sum(map(cost, recs)) / max(1, len({r['pair_id'] for r in recs})):.5f}; pairs {n_pairs}",
             f"- estimated spend across all stages ${spent_so_far():.3f} (cap ${CAP:.2f})", "",
             "| condition | calls | valid | mean input tokens | mean output tokens | share choosing A |", "|---|---|---|---|---|---|"]
    for c, rs in by.items():
        v = [r for r in rs if r["choice"]]
        lines.append(f"| {c} | {len(rs)} | {len(v)} | {sum(r['in'] for r in rs) / len(rs):.0f} | "
                     f"{sum(r['out'] for r in rs) / len(rs):.1f} | {sum(r['choice'] == 'A' for r in v) / max(1, len(v)):.3f} |")
    txt = "\n".join(lines) + "\n"
    (OUT / f"run_report_{stage}.md").write_text(txt)
    print(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main", "ablation"])
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    items = [json.loads(l) for l in (OUT / f"items_{a.stage}.jsonl").open()]
    f = OUT / f"judgments_{a.stage}.jsonl"
    done = {(r["pair_id"], r["cond"]) for r in map(json.loads, f.open())} if f.exists() else set()
    todo = [i for i in items if (i["pair_id"], i["cond"]) not in done]
    spent = spent_so_far()
    print(f"{a.stage}: {len(done)} done, {len(todo)} to run; estimated spend so far ${spent:.3f}", flush=True)
    lock, n, stopped = threading.Lock(), 0, False
    with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
        inflight, it = set(), iter(todo)
        while True:
            while len(inflight) < a.workers and not stopped:
                if spent + (len(inflight) + 1) * EST_PER_CALL >= CAP:
                    stopped = True
                    print(f"spend cap reached (estimate ${spent:.3f}); not submitting more calls", flush=True)
                    break
                nxt = next(it, None)
                if nxt is None:
                    break
                inflight.add(ex.submit(call, nxt))
            if not inflight:
                break
            fin, inflight = wait(inflight, return_when=FIRST_COMPLETED)
            for fut in fin:
                try:
                    rec = fut.result()
                except Exception as e:
                    print("fatal:", str(e)[:300], flush=True)
                    stopped = True
                    continue
                with lock:
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    spent += cost(rec)
                    n += 1
                    if n % 500 == 0:
                        print(f"{n}/{len(todo)}  spend ${spent:.3f}", flush=True)
    print(f"finished: {n} recorded this run", flush=True)
    report(a.stage)


if __name__ == "__main__":
    main()
