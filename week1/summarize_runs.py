"""Summarize hpma-lab runs.jsonl for METRICS.md (Week 1 check-in).

Usage (from repo root):  python3 summarize_runs.py [path/to/runs.jsonl]
- Excludes smoke-test entries.
- Recomputes cost for $0.00 entries from 'tokens in=X out=Y' in notes,
  at grok-4.3 list $1.25/M in, $2.50/M out (override with env
  PRICE_INPUT_PER_MTOK / PRICE_OUTPUT_PER_MTOK).
- Logged success is only non-empty + '[S' marker; judge verdicts yourself.
"""
import json, os, re, sys
path = sys.argv[1] if len(sys.argv) > 1 else "runs.jsonl"
pin = float(os.environ.get("PRICE_INPUT_PER_MTOK", "1.25"))
pout = float(os.environ.get("PRICE_OUTPUT_PER_MTOK", "2.50"))
rows = [json.loads(l) for l in open(path) if l.strip()]
rows = [r for r in rows if r.get("task") != "smoke-test"]
total = 0.0
for i, r in enumerate(rows, 1):
    cost = float(r.get("cost_usd", 0))
    note = ""
    if cost == 0:
        m = re.search(r"tokens in=(\d+) out=(\d+)", r.get("notes", ""))
        if m:
            cost = int(m.group(1))/1e6*pin + int(m.group(2))/1e6*pout
            note = " (recomputed from tokens)"
    total += cost
    print(f"{i}. {r.get('ts_utc','')[:10]} | {r.get('task','')[:70]} | logged_success={r.get('success')} | ${cost:.4f}{note}")
n = len(rows)
print(f"\nRuns: {n}  Total cost: ${total:.4f}  Cost/task: ${total/n:.4f}" if n else "\nNo runs found.")
print("Success %: fill from your own verdicts, not logged_success.")
