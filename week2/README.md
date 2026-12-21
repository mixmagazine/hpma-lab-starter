# HPMA Week 2 — LangGraph persistence swarm

Drop this `week2/` folder into your repo root (next to `week1/`), then run
the commands below from the repo root, top to bottom. Public data only —
nothing agency-related in memory, updates, or tasks.

## Architecture

```
START → recall → research → draft → approval_gate (interrupt) → finalize → END
          │           │                    │                        │
   memory.json   claims cite        nothing is "sent"        memo → outputs/
   [M1..M3]      [M#]/[U]           until you approve        memory + run log updated
```

- **Checkpointing:** SQLite (`week2/checkpoints.sqlite`), written
  synchronously after every node (`durability="sync"` — without it a hard
  kill loses the last checkpoint; that failure is worth knowing about).
- **Long-term memory:** `week2/memory.json`, seeded with the Dec 11
  baseline, the Dec 15 unlock outcome, and the Oracle/Micron/Friday
  confounders, each with date + source. Finalize appends what the run
  concluded, with provenance.
- **Approval gate:** LangGraph `interrupt()` before finalize. The draft
  prints, the process exits, and only `--approve` writes the memo.

## Setup (once)

```bash
pip install -r week2/requirements.txt
```

Your existing `.env` Grok key is reused (`GROK_API_KEY` or `XAI_API_KEY`,
default model `grok-4.3`, override `GROK_MODEL`). Cost defaults to
$1.25/$2.50 per Mtok if `PRICE_INPUT_PER_MTOK`/`PRICE_OUTPUT_PER_MTOK`
are unset, with a warning — verify those lines.

## 1. No-spend smoke test (~2 min, proves all three done-criteria)

```bash
python3 week2/swarm.py --mock --thread-id smoke1 --crash-after-research
# exits 137: hard kill inside draft, after research checkpointed
python3 week2/swarm.py --mock --thread-id smoke1
# resumes at draft (research does NOT re-run), prints draft, pauses at gate
python3 week2/swarm.py --mock --thread-id smoke1 --approve
# writes outputs/smoke1-memo.md, updates memory, logs the run
```

Evidence check: `outputs/node-log.jsonl` shows recall/research/draft/
approval_gate/finalize **once each** for `smoke1` — research appearing
once across a crash is the kill-and-resume proof. Mock mode proves the
plumbing only, not brief quality, and mock runs are flagged `"mock": true`
in `runs-week2.jsonl` so they can't inflate your metrics.

## 2. Live day-3 run (~10 min)

Optional: replace the contents of `week2/updates-wed.md` with new public
notes (one claim per line, outlet + date). As shipped it says "no update,"
so the brief comes from memory alone — that is the persistence test.

```bash
python3 week2/swarm.py --thread-id day3 --update week2/updates-wed.md
# read the draft at the gate; grade it before approving:
#   - does it cite [M1]-[M3] for baseline/unlock/confounder claims?
#   - any number without a marker, or a memory claim stated wrong?
python3 week2/swarm.py --thread-id day3 --approve   # or --reject
```

Grade honestly: the code does not auto-check citations. A brief that
drops markers or garbles a memory is a FAILURES.md entry, not a pass —
that's the Week 3 eval harness's first golden task, so keep the memo.

## Done criteria (Week 2)

- [ ] Kill-and-resume: smoke test above, node log shows research once
- [ ] Day-3 output visibly uses day-1 findings: live `day3` memo cites
      [M1]-[M3] without a sources file
- [ ] Approval gate exercised: one approve (and ideally one reject on a
      throwaway thread) before any memo is written
- [ ] Evidence committed: `week2/` (minus `checkpoints.sqlite`),
      `runs-week2.jsonl`, and the day3 memo. Note `outputs/` was
      gitignored in Week 1 — either `git add -f outputs/day3-memo.md`
      or copy it into `week2/`. Add `week2/checkpoints.sqlite` to
      `.gitignore`.
- [ ] Persistence write-up in the repo README (architecture above is the
      seed; add what broke — e.g. the sync-durability lesson)

## What this deliberately does not do

No live web search (memory + your pasted updates only, so citations stay
resolvable), no auto-grading (Week 3), no multi-agent fan-out yet (the
nodes are the Week 1 roles; Week 3 ports them to subagents).
