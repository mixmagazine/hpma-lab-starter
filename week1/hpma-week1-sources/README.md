# Week 1 pre-built source packs (public material only, assembled Dec 11, 2026; runs 1 and 3 updated Dec 12 with Friday's closes and the published Nasdaq-100 reconstitution list — runs 6 and 7 deliberately left unchanged so their thin/conflicting design stays intact)

Drop these into `week1/` in your repo. Each maps to RUN_PLAN.md; the gathering
is done, the running/measuring is still yours. Verify any number against its
URL before trusting a brief — that check is part of run 10's spirit.

- Run 1 (and re-runs 2 and 9): `sources-run1-neocloud.md`
  `python3 week1/crew.py --task "One-page brief: this week's neocloud prices and what drove them" --sources week1/sources-run1-neocloud.md`
- Run 3: `sources-run3-ant-index-lockup.md`
  `python3 week1/crew.py --task "Brief: Anthropic Nasdaq-100 inclusion Dec 21 and the Dec 15 lock-up release" --sources week1/sources-run3-ant-index-lockup.md`
- Run 5: `sources-run5-fed.md`
  `python3 week1/crew.py --task "Brief: Fed decision and dot plot implications for neocloud financing" --sources week1/sources-run5-fed.md`
- Run 6 (thin source, designed to flag gaps): `sources-run6-thin.md`
  `python3 week1/crew.py --task "Brief: state of neocloud financing across the sector" --sources week1/sources-run6-thin.md`
- Run 7 (conflicting sources, designed to surface disagreement): `sources-run7-conflicting.md`
  `python3 week1/crew.py --task "Brief: what index weight will Anthropic get in the Nasdaq-100 and how much forced buying does that imply?" --sources week1/sources-run7-conflicting.md`

Not pre-built: run 4 (memory contract prices — gather TrendForce/Goldman
forecasts yourself), run 8 (ambiguous task — reuse any pack, task wording is
the point), run 10 (topic you know cold — your pick).
