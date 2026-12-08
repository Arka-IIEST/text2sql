"""
Evaluate the Text-to-SQL system on eval_set.json in two modes:
  - baseline:            question -> SQL directly (no clarification)
  - with_clarification:  question -> ambiguity check -> (simulated user reply) -> SQL

Usage:
  python eval.py              # all questions
  python eval.py --limit 5    # quick trial run on the first 5 questions
  python eval.py --pause 4    # longer pause between questions if you hit rate limits
"""
import argparse
import csv
import json
import time
from datetime import date, datetime
from decimal import Decimal

from pipeline import analyze, get_results, check_sql, run_sql

# ---------------------------------------------------------------- settings
parser = argparse.ArgumentParser()
parser.add_argument("--limit", type=int, default=None, help="only run the first N questions")
parser.add_argument("--pause", type=float, default=2.0, help="seconds to wait between questions")
args = parser.parse_args()

RATE_LIMIT_WAIT = 30   # seconds to wait after a rate-limit error
MAX_RATE_RETRIES = 3


# ---------------------------------------------------------------- grading
def to_val(v):
    """Make values comparable: 123.4500 == 123.45, date == timestamp at midnight, 5 == 5.0."""
    if isinstance(v, (float, Decimal, int)) and not isinstance(v, bool):
        return round(float(v), 2)
    if isinstance(v, (date, datetime)):
        return v.strftime("%Y-%m-%d")
    return None if v is None else str(v)


def results_match(pred_rows, gold_rows):
    """Correct if same number of rows and every gold column appears (same values) in the prediction.
    Extra columns and different column order in the prediction are allowed."""
    if len(pred_rows) != len(gold_rows):
        return False
    if not gold_rows:
        return True
    pred_cols = [sorted(map(to_val, col), key=str) for col in zip(*pred_rows)]
    return all(sorted(map(to_val, g), key=str) in pred_cols for g in zip(*gold_rows))


# ---------------------------------------------------------------- rate-limit safety
def is_rate_limit(e: Exception) -> bool:
    text = f"{type(e).__name__} {e}".lower()
    return "ratelimit" in text or "rate limit" in text or "429" in text


def with_rate_retry(fn, *a, **kw):
    """Call fn; if the LLM provider says 'rate limit', wait and try again."""
    for attempt in range(MAX_RATE_RETRIES + 1):
        try:
            return fn(*a, **kw)
        except Exception as e:
            if is_rate_limit(e) and attempt < MAX_RATE_RETRIES:
                print(f"   rate limited, waiting {RATE_LIMIT_WAIT}s ...")
                time.sleep(RATE_LIMIT_WAIT)
                continue
            raise


# ---------------------------------------------------------------- one question, one mode
def run_mode(item, use_clarification: bool):
    clarifications, asked = [], False
    try:
        if use_clarification:
            a = with_rate_retry(analyze, item["question"])
            if a.is_ambiguous:
                asked = True
                reply = item["simulated_reply"] or "Use the most common interpretation."
                clarifications.append(f"Q: {a.clarifying_question} A: {reply}")
        result, _, rows = with_rate_retry(get_results, item["question"], clarifications)
        return asked, result.sql, rows, None
    except Exception as e:
        return asked, None, None, str(e)[:300]


# ---------------------------------------------------------------- main loop
items = json.load(open("eval_set.json"))
if args.limit:
    items = items[: args.limit]

# compute gold answers once (live, so they always match today's data)
gold = {}
for it in items:
    _, gold[it["id"]] = run_sql(check_sql(it["gold_sql"]))

log = []
for use_clar in [False, True]:
    mode = "with_clarification" if use_clar else "baseline"
    print(f"\n===== {mode} =====")
    for it in items:
        asked, sql, rows, err = run_mode(it, use_clar)
        correct = rows is not None and results_match(rows, gold[it["id"]])
        log.append({
            "mode": mode, "id": it["id"], "question": it["question"],
            "ambiguous": it["ambiguous"], "asked": asked, "correct": correct,
            "sql": sql, "gold_sql": it["gold_sql"], "error": err,
        })
        status = "OK " if correct else ("ERR" if err else "BAD")
        print(f"#{it['id']:<3} {status} asked={asked!s:5} {it['question'][:60]}")
        time.sleep(args.pause)

# ---------------------------------------------------------------- save + summary
with open("eval_results.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=log[0].keys())
    w.writeheader()
    w.writerows(log)


def acc(rows):
    if not rows:
        return "n/a"
    return f"{100 * sum(r['correct'] for r in rows) / len(rows):.0f}% ({sum(r['correct'] for r in rows)}/{len(rows)})"


print("\n================ SUMMARY ================")
for mode in ["baseline", "with_clarification"]:
    m = [r for r in log if r["mode"] == mode]
    print(f"{mode:20} overall {acc(m):14} | clear {acc([r for r in m if not r['ambiguous']]):14}"
          f" | ambiguous {acc([r for r in m if r['ambiguous']])}")

wc = [r for r in log if r["mode"] == "with_clarification"]
amb = [r for r in wc if r["ambiguous"]]
clear = [r for r in wc if not r["ambiguous"]]
if amb:
    print(f"Asked when needed (recall):          {sum(r['asked'] for r in amb)}/{len(amb)}")
if clear:
    print(f"Asked when NOT needed (over-asking): {sum(r['asked'] for r in clear)}/{len(clear)}")
errors = [r for r in log if r["error"]]
print(f"Errors: {len(errors)}  (details in eval_results.csv)")