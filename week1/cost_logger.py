"""Minimal cost logger for hpma-lab Week 1.

Usage from the repo root:
    python3 week1/cost_logger.py --smoke-test
    # from your crew code:
    from week1.cost_logger import log_run
    log_run(task="research brief: neocloud prices", success=True,
            cost_usd=0.42, notes="first end-to-end run")

Appends one JSON line per run to runs.jsonl (git-ignored). Cost is whatever
your provider reports for the run — pass it in explicitly; this module does
not call any API and does not estimate token prices.
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

RUNS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs.jsonl")


def log_run(task, success, cost_usd, notes=""):
    entry = {
        "ts_utc": datetime.now(timezone.utc).isoformat(),
        "task": task,
        "success": bool(success),
        "cost_usd": round(float(cost_usd), 4),
        "notes": notes,
    }
    with open(RUNS_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry


def totals():
    if not os.path.exists(RUNS_FILE):
        return {"runs": 0, "success": 0, "total_cost_usd": 0.0}
    rows = [json.loads(line) for line in open(RUNS_FILE, encoding="utf-8") if line.strip()]
    return {
        "runs": len(rows),
        "success": sum(1 for r in rows if r.get("success")),
        "total_cost_usd": round(sum(float(r.get("cost_usd", 0)) for r in rows), 4),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()
    if args.smoke_test:
        entry = log_run(task="smoke-test", success=True, cost_usd=0.0,
                        notes="logger works; delete this line from runs.jsonl")
        print(f"logged: {entry}")
        print(f"totals: {totals()}")
        sys.exit(0)
    parser.print_help()
