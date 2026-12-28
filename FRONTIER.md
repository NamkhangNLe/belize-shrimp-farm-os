# Frontier modules, built ahead

Goal: a successful, profiting shrimp farm. Software, sensors, and models are
judged only against that scoreboard: survival up, harvest kg/acre up, feed
conversion ratio (FCR) down, profit per crop up, dawn oxygen crashes down,
hand work down, cash surprises down.

Honest state: **n=0 farm data.** Every module below is built ahead as design,
workflow, and tested code stubs. Each reports `collecting` with its sample
count until real pond data and drained-harvest ground truth validate it.
No module claims farm-trained accuracy, and demo or synthetic numbers are
labeled as such wherever they appear. Most shrimp farms run on notebooks,
experience, feed trays, and maybe a handheld meter; under 10% of producers
use AI tools. Spatial maps plus calibrated ML on a small hand-run farm is
the frontier wedge, but only if records and harvest truth feed it.

## Modules

### 1. Bathymetry and algae spatial map
Pond depth grid (manual sounding transects first, drone/sonar later) fused
with water color, Secchi depth, chlorophyll proxies, and satellite/drone
imagery into a spatial risk map. Gaussian-process interpolation carries an
uncertainty surface that widens away from measurements, so the map shows
where we know and where we guess. Algae bloom/crash zones, dead corners,
and aerator coverage gaps become visible before dawn oxygen does the damage.

### 2. Camera sampling
Phone camera light-box workflow: cast-net sample photographed against a
known-area grid, count and length distribution estimated, gut fullness and
visible health signs scored. Sampling, not census: estimates carry sampling
uncertainty and a pond-specific bias term learned at drain. Research tank
studies report length/weight errors around 8%/17%, so intervals stay wide
until farm-labeled samples shrink them.

### 3. Acoustic feeding
Hydrophone capture of shrimp feeding clicks, classified into appetite
intensity, replacing the false-positive feed-tray signal. Capture-ready
workflow now (record, label against tray checks and growth outcomes);
classifier trains on the pond's own acoustics and aerator noise. Industrial
systems (AQ1, ShrimpTalk) prove the signal; our version is priced for a
small farm and gated on payback.

### 4. eDNA disease early warning
Water-sample environmental DNA workflow: sample points, chain of custody,
lab result ingestion, pathogen presence joined to water chemistry, appetite,
and mortality anomalies. In Belize after EMS, early warning plus
biosecurity response is existential. Lab turnaround and cost per sample are
verified before any routine program; results never claim diagnosis alone.

### 5. Feed ration optimizer
Daily ration per pond from estimated biomass posterior, appetite signal,
dawn-oxygen forecast, and growth response, optimizing FCR and survival
under hard oxygen/disease safety constraints. Contextual-bandit style
exploration only inside safe bounds, human approves, outcome updates the
policy. Feed is the biggest cost and the biggest water-quality lever.

### 6. Aerator energy optimizer
Aeration scheduled against forecast oxygen curve, tariff, and generator
fuel, with deterministic local low-DO fail-safe that never depends on cloud,
ML, or Muse reachability. Energy saved is priced against crash risk avoided;
the optimizer may suggest, the fail-safe decides.

### 7. Harvest timing and price optimizer
Drain-date choice from growth curve, size-class price schedule, survival
risk, feed cost to hold, and cash timing. Every extra week is a priced bet:
expected kg and price gain versus mortality, FCR drift, and disease risk.
Break-even kg and break-even price ship with every recommendation.

### 8. Biosecurity neighbor alerts
Pond-to-pond and farm-to-farm spread prevention: shared-equipment log,
visitor/vehicle log, inlet water risk, neighbor disease reports, quarantine
workflow. Multi-farm version becomes a regional early-warning network,
opt-in and anonymized.

### 9. Labor routing
Daily task list routed by pond risk and location: dawn checks first where
crash risk is highest, transect stations in walking order, feeding and
sampling sequenced to cut hand work. Completion is recorded, missed tasks
escalate, and the record feeds every model above.

### 10. Buyer traceability
Crop passport from post-larvae source through feed, treatments, water
history, and harvest lot, QR-linked for buyers. Traceability is a price
premium and export-readiness asset, generated from records already kept,
not extra paperwork.

## API and plug-and-play sensor connection

Designed plug-and-play, not live-plugged yet. No ingestion API is deployed,
no Pi is paired, and no sensor is connected until the farm operator says yes
and hardware is installed.

```mermaid
flowchart LR
  H[Handheld DO/pH/salinity transect] --> P[Phone records]
  B[ESP32 buoys: DO/temp probes] -->|WiFi or LoRa| G[Raspberry Pi Muse Gadget gateway]
  C[Camera / hydrophone / eDNA results] --> G
  P --> G
  G -->|append-only queue, checksums, retry| A[Ingestion API]
  A --> D[(Space database, primary)]
  D --> M[ML + economics + alerts + graphs]
  D --> S[Sheet mirror + nightly export]
  G --> F[Local aerator fail-safe, offline]
  M --> R[Daily brief to farmer and Muse]
```

Connection layers:

- **Handheld first:** DO/pH/salinity meter at fixed transect stations,
  readings entered by phone or Pi. No wiring, no install.
- **Buoys:** DO/temperature probe to Atlas EZO circuit (I2C/UART) to ESP32
  node, solar and battery, waterproof enclosure, WiFi/LoRa to the farmhouse
  Pi, Muse Gadgets gateway queue, then database, sheet mirror, and graphs.
  The Pi stores append-only offline and syncs when internet returns.
- **Aerators:** relay plus current sensor, local fail-safe on ESP32/Pi.
  An oxygen crash turns aerators on without cloud or Muse.
- **Records API contract:** every record carries pond, station/device,
  timestamp, source, idempotency key, and SHA-256 checksum. Corrections are
  new versions, never edits. Three backup copies: Pi SQLite plus USB at the
  farmhouse, cloud database, sheet mirror plus nightly CSV/JSON export.

## Levels: what to buy, in order

Prices are estimates from Dec 2026 research, verify current price and stock
before buying. Nothing here is bought or authorized.

| Level | Buy | Rough cost | Gate |
|---|---|---|---|
| 0 Visibility | Raspberry Pi kit, power, enclosure, storage, USB backup; phone records | $150-300 | Operator yes; no pond sensors |
| 1 Handheld | DO meter (Milwaukee MW600 ~$329 or YSI EcoSense DO200A ~$441), pH tester ~$65, salinity refractometer, Secchi disk, cast net, scale, light box | $500-800 | Prove dawn/spatial variation vs farmer eye |
| 2 Buoys | 3-5 ESP32 solar nodes, industrial DO kit ~$590 per node probe kit, enclosure, battery, comms | $1,000-1,500 per buoy installed | Transect data shows crashes worth more than node cost |
| 3 Control/frontier | Aerator relays/current sensors, camera, hydrophone, drone or eDNA kits, autofeeder | Quote per item | Payback proven per module, one pond pilot first |

Skip at pilot scale: AQ1 acoustic feeders at roughly $13,300-$17,000 import
price, and handheld-only meters as dawn protection, because spot checks do
not protect oxygen at 4 AM.

## Parity, honestly

Parity on paper with JALA, Eruvaka, Tomota, and aquaManager: pond records,
water/feed/sample logs, alerts, inventory, team roles, QR tags,
traceability, EN/ES, offline queue, economics, benchmarks, camera and
acoustic capture workflows.

Ahead on decision layer: harvest calibration truth loop, uncertainty
intervals on every estimate, Gaussian-process spatial oxygen map,
dawn-crash model competition, priced intervention bets, sensorless-first
wedge, Muse Pi operating layer.

Behind on deployment: no live sensors or API deployed, no autofeeder or
acoustic hardware integrated, no farm data, users, or Belize service
network. Parity becomes real after Pi plus handheld plus first buoy are
live and one harvest calibrates the estimates.
