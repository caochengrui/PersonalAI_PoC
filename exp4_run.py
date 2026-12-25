#!/usr/bin/env python3
"""Experiment 4: run the model calls for one stage, under the spend cap of exp4_plan.md Section 7.

Uses the calling code of Experiment 3 (exp3_run.py) unchanged: same request, retries, grouping and cap check.
Resumable: finished calls are skipped. The report never computes accuracy (the pilot must not).

    python3 -I exp4_run.py --stage pilot
"""
import argparse, json, sys, threading
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp3_run as run3  # noqa: E402
from exp3_build import LETTERS, sha  # noqa: E402
from exp4_build import CAP4, OUT, PLAN  # noqa: E402

run3.OUT, run3.CAP = OUT, CAP4  # spent_so_far() and run_group() then count and cap Experiment 4 only
MAIN_PEOPLE, MIN_VALID, MAX_PROJECTED = 308, 0.98, 48.00


def read(kind, stage):
    f = OUT / f"pred_{kind}_{stage}.jsonl"
    return [json.loads(l) for l in f.open()] if f.exists() else []


def pilot_check():
    """The go rule of Section 7. Returns (go, text)."""
    items, recs = read("items", "pilot"), read("judgments", "pilot")
    if not items or len(recs) < len(items):
        return False, f"pilot incomplete: {len(recs)} of {len(items)} calls recorded"
    valid = sum(r["choice"] is not None for r in recs) / len(items)
    spent = sum(map(run3.cost, recs))
    projected = spent + MAIN_PEOPLE * spent / len({i["aid"] for i in items})
    go = valid >= MIN_VALID and projected < MAX_PROJECTED
    return go, (f"pilot: valid {valid:.1%} (needs {MIN_VALID:.0%}), projected total ${projected:.2f} "
                f"(must be below ${MAX_PROJECTED:.2f}): {'go' if go else 'STOP'}")


def report(stage):
    items, recs = read("items", stage), read("judgments", stage)
    ok = [r for r in recs if r["choice"] is not None]
    c, tin, tc = sum(map(run3.cost, recs)), sum(r["in"] for r in recs), sum(r["cached"] for r in recs)
    lines = [f"# Exp 4 run report: {stage}", "",
             f"- calls planned {len(items)}, recorded {len(recs)}, valid {len(ok)} ({len(ok) / max(1, len(recs)):.1%})",
             f"- people {len({i['aid'] for i in items})}; estimated cost of this stage ${c:.3f} (cap prices); "
             f"Experiment 4 so far ${run3.spent_so_far():.3f} (cap ${CAP4:.2f})",
             f"- input tokens {tin:,}, of which reported cached {tc:,}; output tokens {sum(r['out'] for r in recs):,}",
             f"- models returned: {dict(Counter(r['model'] for r in recs))}"]
    if stage == "pilot":
        lines.append(f"- {pilot_check()[1]}")
    lines += ["", "Share of each letter predicted (letters as shown to the model):", "",
              "| condition | valid calls | A | B | C | D |", "|---|---|---|---|---|---|"]
    by = defaultdict(Counter)
    for r in ok:
        by[r["cond"]][r["choice"]] += 1
    for cond, n in sorted(by.items()):
        t = sum(n.values())
        lines.append(f"| {cond} | {t} | " + " | ".join(f"{n[x] / t:.3f}" for x in LETTERS) + " |")
    txt = "\n".join(lines) + "\n"
    (OUT / f"run_report_{stage}.md").write_text(txt)
    print(txt)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["pilot", "main"])
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    meta = json.loads((OUT / "meta.json").read_text())
    if sha(PLAN) != meta["exp4_plan_sha256"]:
        raise SystemExit("exp4_plan.md changed since the items were built")
    if sha(OUT / f"pred_items_{a.stage}.jsonl") != meta["stages"][a.stage]["items_sha256"]:
        raise SystemExit("the items file is not the one recorded in meta.json")
    if a.stage == "main":
        go, text = pilot_check()
        print(text)
        if not go:
            raise SystemExit("main stage not started")
    done = {r["id"] for r in read("judgments", a.stage)}
    groups = defaultdict(list)
    for it in read("items", a.stage):
        if it["id"] not in done:
            groups[it["group"]].append(it)
    state = {"lock": threading.Lock(), "spent": run3.spent_so_far(), "inflight": 0, "stopped": False, "n": 0}
    print(f"{a.stage}: {len(done)} done, {sum(map(len, groups.values()))} to run; "
          f"estimated spend so far ${state['spent']:.3f}", flush=True)
    with (OUT / f"pred_judgments_{a.stage}.jsonl").open("a") as fh, ThreadPoolExecutor(a.workers) as ex:
        state["fh"] = fh
        for fut in [ex.submit(run3.run_group, g, state) for g in groups.values()]:
            try:
                fut.result()
            except Exception as e:
                print("fatal:", str(e)[:300], flush=True)
    if state["stopped"]:
        print(f"stopped early (spend cap or fatal error); estimate ${state['spent']:.3f}", flush=True)
    print(f"finished: {state['n']} recorded this run", flush=True)
    report(a.stage)


if __name__ == "__main__":
    main()
