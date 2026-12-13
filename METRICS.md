# METRICS.md

Monthly API budget (hard cap, set in provider dashboard too): $___ / month
Budget period: Dec 2026 – Jan 2027

## How to log a run

After every run, add one row to the table for that week. Cost comes from
`week1/cost_logger.py` (or the Week 2/3 equivalent); success is judged
against the task's stated done-criteria, not "it looked good".

Columns: `date | week | task | runs | success | cost/task | notes`

## Week 1 — Patterns + first crew (Dec 7–13)

| date | task | runs | success | cost/task | notes |
| ---- | ---- | ---: | ------: | --------: | ----- |
| _example_ | research brief: neocloud prices | 1 | 1/1 | $0.42 | first end-to-end run |

{"ts_utc": "2026-12-13T20:33:46.378884+00:00", "task": "One-page brief: this week's neocloud prices and what drove them", "success": true, "cost_usd": 0.0, "notes": "tokens in=2140 out=1075; unsupported_flags=0"}
{"ts_utc": "2026-12-13T20:39:27.813375+00:00", "task": "One-page brief: this week's neocloud prices and what drove them", "success": true, "cost_usd": 0.0, "notes": "tokens in=2079 out=1024; unsupported_flags=0"}
{"ts_utc": "2026-12-13T20:45:42.189698+00:00", "task": "Brief: ANT index inclusion (Nasdaq-100 Dec 21) + Dec 15 lock-up", "success": true, "cost_usd": 0.0, "notes": "tokens in=2045 out=835; unsupported_flags=0"}
{"ts_utc": "2026-12-13T20:58:25.689026+00:00", "task": "Brief: memory contract-price forecasts (DRAM/NAND)", "success": true, "cost_usd": 0.0, "notes": "tokens in=2165 out=577; unsupported_flags=0"}
{"ts_utc": "2026-12-13T21:03:36.536172+00:00", "task": "Brief: Fed decision + dot plot implications for neocloud financing", "success": true, "cost_usd": 0.0, "notes": "tokens in=1616 out=656; unsupported_flags=0"}
{"ts_utc": "2026-12-13T21:13:39.598004+00:00", "task": "Brief: Nscale pausing data center project", "success": true, "cost_usd": 0.0, "notes": "tokens in=1247 out=426; unsupported_flags=0"}
{"ts_utc": "2026-12-13T21:24:06.294958+00:00", "task": "Brief: Anthropic index weight", "success": true, "cost_usd": 0.0, "notes": "tokens in=1479 out=490; unsupported_flags=0"}
{"ts_utc": "2026-12-13T21:29:33.100524+00:00", "task": "brief on the compute situation", "success": true, "cost_usd": 0.0, "notes": "tokens in=900 out=154; unsupported_flags=0"}
{"ts_utc": "2026-12-13T21:59:46.242678+00:00", "task": "One-page brief: this week's neocloud prices (NBIS/CRWV/IREN closes)", "success": true, "cost_usd": 0.0, "notes": "tokens in=1792 out=586; unsupported_flags=0"}

**Week 1 totals:** runs ___ · success ___% · total cost $___ · cost/task $___
**Done when:** ≥10 runs logged, ≥3 failures in FAILURES.md, one usable brief.

## Week 2 — Persistence (Dec 14–20)

| date | task | runs | success | cost/task | notes |
| ---- | ---- | ---: | ------: | --------: | ----- |

**Week 2 totals:** runs ___ · success ___% · total cost $___ · cost/task $___
**Done when:** kill-and-resume works; day-3 output reuses day-1 findings;
approval gate works.

## Week 3 — Claude Agent SDK + evals (Dec 21–27)

| date | task | runs | success | cost/task | notes |
| ---- | ---- | ---: | ------: | --------: | ----- |

**Eval harness (20 golden tasks):**
Week 1 crew baseline: ___% success, $___/task ·
Week 3 swarm: ___% success, $___/task

## Week 4 — Virtual Department v1 (Dec 28 – Jan 3)

| date | task | runs | success | cost/task | notes |
| ---- | ---- | ---: | ------: | --------: | ----- |

**Week 4 totals:** runs ___ · success ___% · total cost $___ · cost/task $___
**Steering time:** ___ min/day (target ≤30 min/day)
