# Backend and data recording

## What exists
- Space full-stack database: ponds, water readings, feed checks, samples, interventions, inventory, stations, devices, control rules/events, harvest plans/outcomes, experiments, biosecurity, members, settings. Durable DB empty by design, demo labeled and removable.
- Google Sheet mirror/prep: Dashboard, Ponds, Daily Rounds, Water Transect, Feed, Sampling, Costs, Interventions, Harvest Truth, Questions.
- Offline field queue in Space for entries without signal.

## What was missing and is now specified
- Pi gateway service: local SQLite queue, Muse Gadgets custom commands, sync to Space backend when online, camera snapshots, weather pull, daily brief, record reminders.
- Ingestion API contract: POST /rounds, /transect, /feed, /samples, /costs, /interventions, /harvest, each with pond_id, timestamp, observer, source (phone/pi/buoy/handheld/notebook_ocr), idempotency key.
- Notebook OCR intake: photo -> structured draft -> human confirm -> record, never auto-truth.
- Sheet sync: nightly export Space -> Sheet mirror, Sheet edits never overwrite primary DB without review.
- Backup: Pi local copy + cloud DB + sheet mirror, export CSV/JSON anytime.

## Recording flow
Field phone or Pi entry -> offline queue -> sync -> Space DB primary -> ML models -> decisions -> harvest truth -> calibration. Sheet mirrors for human review and prep.
