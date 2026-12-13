# FAILURES.md

Log every break the day it happens. A failure with no entry didn't happen —
and it can't become eval evidence or a fix.

Template per entry:

```
## YYYY-MM-DD — <short title>
- What I asked for:
- What happened:
- Likely cause:
- Fix tried / fix to try:
- Week / file:
```

## Week 1

2026-12-13 — Thin source: gaps undisclosed (run 6)
What I asked for: sector-wide neocloud financing brief from one Nscale note
What happened: accurate, cited single-company brief; no UNSUPPORTED
  markers, no flag that the sector question was unanswerable; one uncited
  inference bullet; "what to watch" added speculation under an [S1] marker
Likely cause: cite-or-flag holds on facts, no coverage check vs task scope
Fix to try: Week 2 approval gate / Week 3 rubric scores gap disclosure
  separately from citation accuracy
Week / file: Week 1, outputs/run6.md

2026-12-13 — Confident false-empty brief (run 8)
What I asked for: "brief on the compute situation" over combined runs 1–7 packs
What happened: reported "no [S#]-tagged claims" despite tagged sources;
  Editor wrote a polished meta-brief about missing data
Likely cause: input length and/or duplicate [S1] labels across packs;
  ambiguous scope confounded — run 8b isolates it
Fix to try: unique citation labels; checkpoint intermediate outputs
  (Week 2 LangGraph) so the failing stage is identifiable
Week / file: Week 1, outputs/run8.md

## Week 2

## Week 3

Top 3 failure modes from the eval harness go here, with what changed to
fix each one — that write-up is draft input #4 for the Architect application.

## Week 4
