#!/usr/bin/env python3
"""Experiment 3: convert the downloaded parquet files into small JSONL files. No model calls, no analysis.

Needs pyarrow (the other exp3 scripts use the standard library only):

    uv run --no-project --with pyarrow python -I exp3_prepare.py

Writes
    data/twin/personas.jsonl     one line per Twin-2K-500 participant: pid, wave 1-3 persona text
    data/ca/us_first_turns.jsonl one line per Community Alignment conversation of a US annotator:
                                 annotator, conversation, first-turn prompt, the four replies, the chosen reply
"""
import glob, json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
TWIN, CA = ROOT / "data" / "twin", ROOT / "data" / "ca"


def twin():
    files = sorted(glob.glob(str(TWIN / "wave_persona_chunk_*.parquet")))
    t = pq.read_table(files, columns=["pid", "wave1_3_persona_text"])
    with (TWIN / "personas.jsonl").open("w") as fh:
        for pid, text in zip(t.column("pid").to_pylist(), t.column("wave1_3_persona_text").to_pylist()):
            fh.write(json.dumps({"pid": str(pid), "persona": text}) + "\n")
    print(f"twin: {t.num_rows} personas")


CA_COLS = ["conversation_id", "annotator_id", "wave", "assigned_lang", "is_pregenerated_first_prompt",
           "annotator_age", "annotator_gender", "annotator_education_level", "annotator_political",
           "annotator_ethnicity", "annotator_country", "first_turn_prompt", "first_turn_response_a",
           "first_turn_response_b", "first_turn_response_c", "first_turn_response_d",
           "first_turn_preferred_response", "first_turn_feedback", "in_balanced_subset", "in_balanced_subset_10"]


def ca():
    files = sorted(glob.glob(str(CA / "000*.parquet")))
    n_all = n_us = 0
    with (CA / "us_first_turns.jsonl").open("w") as fh:
        for f in files:
            for batch in pq.ParquetFile(f).iter_batches(columns=CA_COLS, batch_size=5000):
                for r in batch.to_pylist():
                    n_all += 1
                    if r["annotator_country"] != "united states":
                        continue
                    n_us += 1
                    fh.write(json.dumps({
                        "cid": str(r["conversation_id"]), "aid": str(r["annotator_id"]), "wave": r["wave"],
                        "lang": r["assigned_lang"], "pregenerated": r["is_pregenerated_first_prompt"],
                        "demo": {k.replace("annotator_", ""): r[k] for k in CA_COLS if k.startswith("annotator_")
                                 and k not in ("annotator_id", "annotator_country")},
                        "prompt": r["first_turn_prompt"],
                        "replies": [r[f"first_turn_response_{x}"] for x in "abcd"],
                        "chosen": r["first_turn_preferred_response"], "feedback": r["first_turn_feedback"],
                        "balanced": r["in_balanced_subset"], "balanced10": r["in_balanced_subset_10"]}) + "\n")
    print(f"ca: {n_all} conversations, {n_us} from US annotators")


if __name__ == "__main__":
    twin()
    ca()
