#!/usr/bin/env python3
"""Experiment 1 (H1): pairwise preference judgments by persona-prompted virtual humans.

Each virtual human sees a question and two candidate replies and picks the one it would rather get.
Resumable: finished judgments are skipped.

    python3 exp1_run.py --out results/exp1-gpt-6.1-terra
    python3 exp1_run.py --personas extroverted introverted --questions x01 x10 x05 --samples 1 --out results/exp1-pilot
"""
import argparse, hashlib, itertools, json, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from run_bfi import KEY, ROOT, post

PERSONAS = {"extroverted": "extroverted_system_prompt.txt", "neutral": "neutral_system_prompt.txt",
            "introverted": "introverted_system_prompt.txt"}
QUESTIONS = [json.loads(l) for l in (ROOT / "exp1_questions.jsonl").read_text().splitlines() if l.strip()]
RESPONSES = [json.loads(l) for l in (ROOT / "exp1_responses.jsonl").read_text().splitlines() if l.strip()]
TEXT = {(r["qid"], r["vid"]): r["text"] for r in RESPONSES}
VIDS = {q["id"]: sorted(r["vid"] for r in RESPONSES if r["qid"] == q["id"]) for q in QUESTIONS}

TEMPLATE = """Imagine you asked an AI assistant this:

"{question}"

Here are two replies it could give.

Reply A:
{answer_a}

Reply B:
{answer_b}

Which reply would you personally rather get? There is no right answer; go with what suits you. In "thoughts", give your reason in one or two sentences, then put A or B in "choice"."""
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["thoughts", "choice"],
          "properties": {"thoughts": {"type": "string"}, "choice": {"type": "string", "enum": ["A", "B"]}}}


def jobs_for(a):
    qs = [q for q in QUESTIONS if not a.questions or q["id"] in a.questions]
    for s in range(a.samples):
        for q in qs:
            for x, y in itertools.combinations(VIDS[q["id"]], 2):
                for order in (0, 1):
                    for p in a.personas:
                        yield p, q, (x, y), order, s


def judge(p, q, pair, order, s, a):
    first, second = pair if order == 0 else pair[::-1]
    payload = {"model": a.model, "store": False, "reasoning": {"effort": a.effort}, "max_output_tokens": 400,
               "instructions": (ROOT / PERSONAS[p]).read_text().strip(),
               "input": TEMPLATE.format(question=q["question"], answer_a=TEXT[(q["id"], first)],
                                        answer_b=TEXT[(q["id"], second)]),
               "text": {"format": {"type": "json_schema", "name": "choice", "strict": True, "schema": SCHEMA}}}
    errors = []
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
        text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message" for c in o["content"])
        try:
            out = json.loads(text)
            assert out["choice"] in ("A", "B")
        except Exception:
            errors.append(f"unparseable ({r.get('status')})")
            continue
        return {"persona": p, "qid": q["id"], "pair": list(pair), "order": order, "sample": s,
                "a": first, "b": second, "choice": out["choice"],
                "chosen": first if out["choice"] == "A" else second, "thoughts": out["thoughts"],
                "model": r.get("model"), "temperature": r.get("temperature"),
                "effort": (r.get("reasoning") or {}).get("effort"),
                "in": r["usage"]["input_tokens"], "out": r["usage"]["output_tokens"], "errors": errors,
                "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    raise RuntimeError(f"gave up: {errors}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="gpt-6.1-terra")
    p.add_argument("--effort", default="none")
    p.add_argument("--personas", nargs="+", default=list(PERSONAS), choices=list(PERSONAS))
    p.add_argument("--questions", nargs="+")
    p.add_argument("--samples", type=int, default=3)
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / "judgments.jsonl"
    key = lambda p, qid, pair, order, s: (p, qid, tuple(pair), order, s)
    done = {key(r["persona"], r["qid"], r["pair"], r["order"], r["sample"]) for r in map(json.loads, f.open())} if f.exists() else set()
    (out / "meta.json").write_text(json.dumps({
        "args": vars(a), "template": TEMPLATE, "schema": SCHEMA,
        "sha256": {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
                   for n in ["exp1_questions.jsonl", "exp1_responses.jsonl", *PERSONAS.values()]}}, indent=2))
    jobs = [j for j in jobs_for(a) if key(j[0], j[1]["id"], j[2], j[3], j[4]) not in done]
    print(f"{len(done)} already done, {len(jobs)} to run", flush=True)
    lock, n, failed = threading.Lock(), 0, []
    with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
        futs = {ex.submit(judge, *j, a): j for j in jobs}
        for fut in as_completed(futs):
            try:
                rec = fut.result()
            except Exception as e:
                failed.append(str(e)[:200])
                continue
            with lock:
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                n += 1
                if n % 250 == 0:
                    print(f"{n}/{len(jobs)}", flush=True)
    print(f"finished: {n} ok, {len(failed)} failed", failed[:3], flush=True)


if __name__ == "__main__":
    main()
