# AGENTS.md — Belize Shrimp Farm OS

Public, anonymized prototype: gateway/ML code and strategy docs for a
shrimp-farm operating system. The live app is a Muse Space, not this
repo. Read `README.md`, `PLAN.md`, `FRONTIER.md`, `BIOLOGY.md`,
`BUSINESS.md`, and `PILOT_AGREEMENT.md` before changing behavior.

## Build and test

Python >= 3.11, no runtime dependencies.

```sh
python3 -m pytest tests/ -q   # if pytest is installed
python3 tests/test_all.py
python3 tests/test_frontier.py
```

CI (`.github/workflows/`) runs the test suite; keep it green.
New safety behavior needs a regression test, not just a doc note.

## Non-negotiable safety rules

- Aeration fail-safe fails ON: NaN, non-numeric, stale, or
  future-timestamped dissolved-oxygen readings turn aerators on and
  alert. Never crash, never fail off.
- No automated aerator shutoff authority. Cloud/ML layers advise;
  life-critical control stays local and deterministic.
- Feed ration goes to 0 with an alert on invalid water-quality input
  (NaN ammonia/nitrite/temperature, toxic NH3). Never full ration on
  bad data.
- Idempotency conflicts raise; silently dropping a record is a bug.
- Records are append-only. Corrections supersede, never overwrite.

## Do not touch without an owner decision

- `LICENSE` — private-IP vs open-source is undecided.
- `PILOT_AGREEMENT.md` terms, pricing, or liability language.
- Alarm thresholds in `gateway/commands.py` (canonical; `frontier/`
  delegates to it — do not fork the logic).
- `.github/workflows/` — the GitHub App lacks workflows permission;
  edits there need the owner.

## Privacy

- This repo is public and anonymized. No farmer names, farm location,
  coordinates, contact details, or real farm data in code, docs,
  commits, or issues. Demo/synthetic data must be labeled as such.
- Grep your diff for personal identifiers before pushing.

## Deploy gates

- No hardware purchase, install, or pilot signature from this repo.
- No claim of live telemetry, survival, FCR, or profit results without
  measured farm data; model cards stay "n=0, collecting" until then.
- Farmers pay $0 upfront is a product rule, not a pricing experiment.
- Merging to `main` requires owner approval; open PRs, do not merge.
