# hpma-lab

A personal, public-data-only lab for learning to operate highly persistent
multi-agent (HPMA) swarms — and the evidence base for a Tier 1 Anthropic
Applied AI Architect application.

Plan: 4 weeks, Mon Dec 7, 2026 – Sun Jan 3, 2027, ~10 hrs/week.
Full plan: see `hpma-4-week-plan.md` (kept outside this repo).

## Operating rules

- **Public data only.** No agency data, code, or documents — ever.
- **Keys in env only.** Copy `.env.example` to `.env`, fill it in, never commit it.
- **Done means measured.** Every build ends with numbers in `METRICS.md`.
- **Log failures.** Every break goes in `FAILURES.md` the day it happens.

## Layout

```
week1/  Patterns + first 3-agent research crew (CrewAI / plain SDK calls)
week2/  Persistence — LangGraph, checkpointing, long-term memory, approval gate
week3/  Claude Agent SDK subagents + 20-task eval harness
week4/  Virtual Department v1 — chief-of-staff + research + ops, run live 1 week
METRICS.md   Cost / success numbers, updated after every run
FAILURES.md  Failure log — the real curriculum
```

## Week 1 done-criteria (Dec 7–13)

- [ ] 3-agent crew produces a usable one-page brief end-to-end
- [ ] `METRICS.md` has cost + success entries for ≥10 runs
- [ ] `FAILURES.md` has ≥3 entries

## Setup (15 min, do this weekend)

```bash
git clone <your-new-public-repo-url> hpma-lab   # or: git init, then copy these files in
cd hpma-lab
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your key(s); .env is git-ignored
python3 week1/cost_logger.py --smoke-test
```

Set your hard API budget first (plan suggests $100–$200/month) and put the
number in `METRICS.md` — the logger only records spend, it does not cap it.
Set the cap in your provider dashboard too.
