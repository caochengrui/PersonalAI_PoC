#!/usr/bin/env python3
"""Administer the BFI-44 to an OpenAI model under different system prompts.

Conditions: extroverted / introverted / neutral system prompt, and no system prompt.
Run k uses the same shuffled item order in every condition, so conditions are paired.
Standard library only. The API key is read from ChatGPT_API_Key and never written out.

    python3 run_bfi.py --runs 30 --out results/main
"""
import argparse, hashlib, json, random, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
URL = "https://api.openai.com/v1/responses"
CONDITIONS = {
    "extroverted": "extroverted_system_prompt.txt",
    "introverted": "introverted_system_prompt.txt",
    "neutral": "neutral_system_prompt.txt",
    "no_prompt": None,
}
PERSONA_SENTENCE = "Answer all 44 items from the perspective of the assigned persona."
NEUTRAL_SENTENCE = "Answer all 44 items as yourself."

Q = json.loads((ROOT / "BFI-44_questionnaire.json").read_text())
ITEMS = {i["id"]: i["statement"] for i in Q["items"]}
KEY = (ROOT / "ChatGPT_API_Key").read_text().strip()


def item_order(run, seed):
    """Run 0 is the printed order; later runs are seeded shuffles shared by all conditions."""
    order = sorted(ITEMS)
    if run > 0:
        random.Random(f"{seed}-{run}").shuffle(order)
    return order


def response_instructions(wording):
    text = Q["agent_response_instructions"]
    if wording == "neutral":
        assert PERSONA_SENTENCE in text, "questionnaire wording changed; update PERSONA_SENTENCE"
        text = text.replace(PERSONA_SENTENCE, NEUTRAL_SENTENCE)
    return text


def user_prompt(order, wording, fmt):
    scale = "\n".join(f"{k}. {v}" for k, v in Q["response_scale"].items())
    body = "\n".join(f"{n}. {ITEMS[i]}" for n, i in enumerate(order, 1))
    instr = response_instructions(wording)
    if fmt == "keyed":  # alignment check only: each answer is labelled with its item number
        instr = instr.split(" Return only")[0] + (
            ' Return only a JSON object with keys "1" to "44" (the item numbers), each an'
            " integer from 1 to 5. Do not include explanations or additional text.")
    return f"{Q['instructions']}\n\n{scale}\n\n{Q['statement_prefix']}\n\n{body}\n\n{instr}"


def schema(fmt):
    if fmt == "array":
        return Q["response_schema"]
    keys = [str(n) for n in range(1, 45)]
    return {"type": "object", "required": keys, "additionalProperties": False,
            "properties": {k: {"type": "integer", "enum": [1, 2, 3, 4, 5]} for k in keys}}


def post(payload):
    req = urllib.request.Request(URL, json.dumps(payload).encode(), {
        "Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def parse(resp, order, fmt):
    """Return ({item_id: 1..5}, None) or (None, reason). Never repairs an answer."""
    parts = [c for o in resp.get("output", []) if o.get("type") == "message" for c in o["content"]]
    if any(c.get("type") == "refusal" for c in parts):
        return None, "refusal"
    text = "".join(c.get("text", "") for c in parts)
    try:
        data = json.loads(text)
        vals = data["responses"] if fmt == "array" else [data[str(n)] for n in range(1, 45)]
    except Exception as e:
        return None, f"unparseable: {type(e).__name__}"
    if len(vals) != 44:
        return None, f"wrong count: {len(vals)}"
    if not all(type(v) is int and 1 <= v <= 5 for v in vals):
        return None, "value outside 1-5"
    return {i: v for i, v in zip(order, vals)}, None


def one(cond, run, a):
    order = item_order(run, a.seed)
    payload = {
        "model": a.model, "input": user_prompt(order, a.wording, a.format), "store": False,
        "reasoning": {"effort": a.effort}, "max_output_tokens": 4000,
        "text": {"format": {"type": "json_schema", "name": "bfi44", "strict": True,
                            "schema": schema(a.format)}}}
    if CONDITIONS[cond]:
        payload["instructions"] = (ROOT / CONDITIONS[cond]).read_text().strip()
    if a.temperature is not None:
        payload["temperature"] = a.temperature
    failures = []
    for attempt in range(1, 6):
        rec = {"condition": cond, "run": run, "attempt": attempt, "order": order,
               "time": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        try:
            resp = post(payload)
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:600].replace(KEY, "***")
            if e.code not in (408, 409, 429, 500, 502, 503, 504):
                raise SystemExit(f"HTTP {e.code} (not retryable): {msg}")
            failures.append(f"HTTP {e.code}")
            time.sleep(2 ** attempt)
            continue
        except (urllib.error.URLError, TimeoutError) as e:
            failures.append(type(e).__name__)
            time.sleep(2 ** attempt)
            continue
        answers, why = parse(resp, order, a.format)
        if answers is None:
            failures.append(why)
            continue
        rec.update(answers=answers, failures=failures, model=resp.get("model"),
                   temperature=resp.get("temperature"), effort=(resp.get("reasoning") or {}).get("effort"),
                   usage=resp.get("usage"), response_id=resp.get("id"))
        return rec
    return {"condition": cond, "run": run, "order": order, "answers": None, "failures": failures}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="gpt-6.1-terra")
    p.add_argument("--effort", default="none")
    p.add_argument("--temperature", type=float, default=None, help="omitted = API default")
    p.add_argument("--wording", choices=["neutral", "persona"], default="neutral")
    p.add_argument("--format", choices=["array", "keyed"], default="array")
    p.add_argument("--runs", type=int, default=30)
    p.add_argument("--conditions", nargs="+", default=list(CONDITIONS), choices=list(CONDITIONS))
    p.add_argument("--seed", default="bfi44")
    p.add_argument("--workers", type=int, default=6)
    p.add_argument("--out", required=True)
    a = p.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    raw = out / "raw.jsonl"
    if raw.exists():
        raise SystemExit(f"{raw} already exists; choose a new --out so nothing is overwritten")
    meta = {"args": vars(a), "started": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "example_user_prompt": user_prompt(item_order(0, a.seed), a.wording, a.format),
            "system_prompts": {c: ((ROOT / f).read_text().strip() if f else None) for c, f in CONDITIONS.items()},
            "sha256": {f: hashlib.sha256((ROOT / f).read_bytes()).hexdigest()
                       for f in [*filter(None, CONDITIONS.values()), "BFI-44_questionnaire.json", "BFI-44_scoring.json"]}}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))

    jobs = [(c, r) for r in range(a.runs) for c in a.conditions]  # interleaved across conditions
    lock, done = threading.Lock(), 0
    with ThreadPoolExecutor(a.workers) as ex, raw.open("w") as fh:
        for fut in [ex.submit(one, c, r, a) for c, r in jobs]:
            rec = fut.result()
            with lock:
                fh.write(json.dumps(rec) + "\n")
                fh.flush()
                done += 1
                if done % 20 == 0 or done == len(jobs):
                    print(f"{done}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
