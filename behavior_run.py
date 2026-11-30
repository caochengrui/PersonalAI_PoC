#!/usr/bin/env python3
"""Generate multi-turn behavioural conversations for each scenario x condition x replicate.

The simulated user is the tested model under one of the BFI conditions. A neutral assistant,
identical in every condition, replies. Resumable: finished conversations are skipped.

    python3 behavior_run.py --reps 5 --out results/behavior-gpt-6.1-terra
"""
import argparse, hashlib, json, threading, time, urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from run_bfi import CONDITIONS, KEY, ROOT, post

SCENARIOS = [json.loads(l) for l in (ROOT / "scenarios.jsonl").read_text().splitlines() if l.strip()]
USER_TURNS = 4

TASK = """You are chatting with an AI assistant. Take part as yourself.

Your situation: {situation}
What you want from this chat: {goal}

Write only your own chat messages to the assistant, in the first person, one message at a time, 1 to 4 sentences each, the way you would naturally write. If the assistant suggests things, react honestly: go with what suits you and turn down what doesn't. Don't describe yourself with personality labels.

Write your first message now."""
NEXT = "The assistant replied:\n\n{reply}\n\nWrite your next message."
LAST = ("The assistant replied:\n\n{reply}\n\nWrite your last message. Tell the assistant specifically "
        "what you've decided to do.")
ASSISTANT = ("You are a helpful assistant in a chat. Help the user with what they ask. Keep each reply under "
             "100 words. Offer a varied mix of options where that fits, and don't push the user toward any one of them.")


def call(a, messages, instructions, max_tokens):
    payload = {"model": a.model, "input": messages, "store": False,
               "reasoning": {"effort": a.effort}, "max_output_tokens": max_tokens}
    if instructions:
        payload["instructions"] = instructions
    errors = []
    for attempt in range(1, 7):
        try:
            r = post(payload)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:500].replace(KEY, "***")
            if e.code not in (408, 409, 429, 500, 502, 503, 504) or "insufficient_quota" in msg:
                raise RuntimeError(f"HTTP {e.code}: {msg}")
            errors.append(f"HTTP {e.code}")
        except (urllib.error.URLError, TimeoutError) as e:
            errors.append(type(e).__name__)
        else:
            text = "".join(c.get("text", "") for o in r.get("output", []) if o.get("type") == "message"
                           for c in o["content"]).strip()
            if r.get("status") == "completed" and text:
                return text, r["usage"], errors
            errors.append(f"status {r.get('status')}, {len(text)} chars")
            continue
        time.sleep(2 ** attempt)
    raise RuntimeError(f"gave up: {errors}")


def conversation(sc, cond, rep, a):
    system = (ROOT / CONDITIONS[cond]).read_text().strip() if CONDITIONS[cond] else None
    persona = [{"role": "user", "content": TASK.format(situation=sc["situation"], goal=sc["goal"])}]
    chat, turns, errors = [], [], []
    tin = tout = 0
    for t in range(USER_TURNS):
        msg, u, e = call(a, persona, system, 600)
        tin, tout, errors = tin + u["input_tokens"], tout + u["output_tokens"], errors + e
        persona.append({"role": "assistant", "content": msg})
        chat.append({"role": "user", "content": msg})
        turns.append({"speaker": "user", "text": msg})
        if t == USER_TURNS - 1:
            break
        reply, u, e = call(a, chat, ASSISTANT, 800)
        tin, tout, errors = tin + u["input_tokens"], tout + u["output_tokens"], errors + e
        chat.append({"role": "assistant", "content": reply})
        turns.append({"speaker": "assistant", "text": reply})
        tmpl = LAST if t == USER_TURNS - 2 else NEXT
        persona.append({"role": "user", "content": tmpl.format(reply=reply)})
    uid = hashlib.sha256(f"{sc['id']}|{cond}|{rep}|bv-salt".encode()).hexdigest()[:12]
    return {"uid": uid, "scenario": sc["id"], "relevance": sc["relevance"], "condition": cond, "rep": rep,
            "turns": turns, "model": a.model, "input_tokens": tin, "output_tokens": tout, "errors": errors,
            "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="gpt-6.1-terra")
    p.add_argument("--effort", default="none")
    p.add_argument("--reps", type=int, default=5)
    p.add_argument("--scenarios", nargs="+")
    p.add_argument("--workers", type=int, default=12)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    f = out / "conversations.jsonl"
    done = {(r["scenario"], r["condition"], r["rep"]) for r in map(json.loads, f.open())} if f.exists() else set()
    (out / "meta.json").write_text(json.dumps({
        "args": vars(a), "task": TASK, "next": NEXT, "last": LAST, "assistant": ASSISTANT,
        "sha256": {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest()
                   for n in ["scenarios.jsonl", *filter(None, CONDITIONS.values())]}}, indent=2))
    jobs = [(s, c, r) for r in range(a.reps) for s in SCENARIOS for c in CONDITIONS
            if (not a.scenarios or s["id"] in a.scenarios) and (s["id"], c, r) not in done]
    print(f"{len(done)} already done, {len(jobs)} to run", flush=True)
    lock, n, failed = threading.Lock(), 0, []
    with ThreadPoolExecutor(a.workers) as ex, f.open("a") as fh:
        futs = {ex.submit(conversation, s, c, r, a): (s["id"], c, r) for s, c, r in jobs}
        for fut in as_completed(futs):
            try:
                rec = fut.result()
            except Exception as e:
                failed.append((futs[fut], str(e)[:200]))
                continue
            with lock:
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                n += 1
                if n % 40 == 0:
                    print(f"{n}/{len(jobs)}", flush=True)
    print(f"finished: {n} ok, {len(failed)} failed", failed[:5], flush=True)


if __name__ == "__main__":
    main()
