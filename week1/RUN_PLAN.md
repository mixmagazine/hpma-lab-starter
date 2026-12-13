# Week 1 run plan — hitting ≥10 measured runs by Sun Dec 13, 7pm check-in

The crew code is ready (`week1/crew.py`); the weekend is for running and
measuring, not scaffolding. Each run below is one `crew.py` invocation with
its own `--sources` file of pasted public notes. Judge success against the
stated criterion, copy the row into `METRICS.md`, and log every break in
`FAILURES.md` the same day (≥3 entries needed).

Setup first (~15 min): repo pushed, `.env` filled (key + model prices),
hard API budget set in the provider dashboard and written in `METRICS.md`,
`python3 week1/crew.py --dry-run` prints the pipeline, then one real run.

| # | Task (paste public sources for each) | Success criterion |
| - | ----------------------------------- | ----------------- |
| 1 | One-page brief: this week's neocloud prices (NBIS/CRWV/IREN closes) | Brief end-to-end; every price carries an [S#] marker |
| 2 | Same task, re-run unchanged | Output stable vs run 1; note any drift in FAILURES.md if not |
| 3 | Brief: ANT index inclusion (Nasdaq-100 Dec 21) + Dec 15 lock-up | Dates and share counts cited; "eligible ≠ sold" preserved |
| 4 | Brief: memory contract-price forecasts (DRAM/NAND) | Forecast ranges cited with forecaster named |
| 5 | Brief: Fed decision + dot plot implications for neocloud financing | Separates decision (priced in) from dots (the news) |
| 6 | Brief from a single thin source (one short article) | Editor flags gaps as UNSUPPORTED instead of inventing |
| 7 | Brief from two sources that disagree on a number | Disagreement surfaced, not silently averaged |
| 8 | **Deliberately ambiguous:** "brief on the compute situation" (no scope) | Whatever it does, log it in FAILURES.md — this one is *for* the failure log |
| 9 | Run 1's task with sources in shuffled order | Conclusions unchanged; if changed, log why |
| 10 | Brief: a topic you know cold (your pick) | You can verify every claim yourself; log any error found |
| 11+ | Re-run whichever of 1–10 failed worst, after one fix | Fix recorded in FAILURES.md; success rate moves |

Notes:
- Runs 6–8 are designed to produce the ≥3 FAILURES.md entries honestly —
  thin sources, conflicting sources, ambiguous scope. Don't rescue them
  mid-run; the failure is the data.
- Dry runs never log, so they don't count toward the 10. Only real API
  runs land in `runs.jsonl`.
- If a run's brief has numbers without [S#] markers, it logs as a failure
  automatically — that's the cite-or-flag guardrail doing its job.
- Sunday 7pm check-in reviews: runs, success %, cost/task, top failure.
  Bring those four numbers from METRICS.md.
