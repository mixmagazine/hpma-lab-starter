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
