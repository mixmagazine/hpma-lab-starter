# Week 1 — Patterns + first crew (Dec 7–13)

## Study (~3 hrs)

- DeepLearning.AI — *AI Agentic Design Patterns with AutoGen*
- DeepLearning.AI — *Multi AI Agent Systems with crewAI*
- Anthropic — *Building Effective Agents* (workflows vs. agents)

## Build (~6 hrs)

3-agent research crew: Researcher (web search, public sources only) →
Analyst (synthesis) → Editor (final memo). First task: a one-page brief on
a Letter 5 tracker item, e.g. this week's neocloud prices.

Use CrewAI or plain SDK calls — either is fine for Week 1; the point is the
pattern and the measurement, not the framework. Log every run with
`cost_logger.log_run(...)` and copy the totals into `METRICS.md`.

`week1/crew.py` is a ready plain-SDK version (stdlib only, Anthropic or
OpenAI key from `.env`): Researcher extracts cited claims from a `--sources`
file of pasted public notes, Analyst synthesizes, Editor writes the brief
under a cite-or-flag rule (every number carries an [S#] marker or gets cut).
Real runs auto-log to `runs.jsonl`; `--dry-run` never logs. `week1/RUN_PLAN.md`
lists 10 measured runs (including the deliberately ambiguous one) sized to
hit the done-criteria by the Sunday check-in.

## Break it on purpose

Give the crew an ambiguous task, log what happens in `FAILURES.md`.

## Done when

- Crew produces a usable brief end-to-end
- `METRICS.md` has ≥10 runs
- `FAILURES.md` has ≥3 entries
