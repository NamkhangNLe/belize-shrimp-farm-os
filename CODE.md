# Gateway + ML code (built ahead of time)

No-data-loss design: append-only records (DB triggers block update/delete), idempotency keys, SHA-256 checksums, Pi SQLite WAL + synchronous FULL + local backup, cloud DB primary after sync, sheet mirror, CSV/JSON export, sync retry with backoff and dead-letter queue (records never deleted), corrections as new versions superseding originals.

- `gateway/store.py` append-only store, outbox, dead-letter, verify, export, backup
- `gateway/sync.py` idempotent sync client, transport injected
- `gateway/cli.py` ingestion CLI: rounds/transect/feed/samples/costs/interventions/harvest
- `gateway/commands.py` Muse Gadgets command stubs, weather/camera/daily-brief stubs, local aerator fail-safe
- `ml/models.py` inverse-variance biomass fusion, kernel spatial DO (not Kalman/GP yet), conformal intervals, Bayesian calibration, economics bets, labeled synthetic demo
- `tests/test_all.py` offline queue, duplicate sync, crash recovery, append-only, checksums, ML

Run: `python -m pytest tests -q` or `python -m gateway.cli --db farm.db add rounds '{"do":3.6}' --pond P1`

Honesty: app/backend live in a Muse Space, not this repo; repo holds gateway/ML/docs. Security (signed devices, RBAC, vector clocks) is designed, not implemented. Aerator fail-safe is additive/manual-override, never automated shutoff authority.
