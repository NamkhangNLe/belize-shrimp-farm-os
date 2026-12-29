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

## Deep CS architecture

As deep CS as a farm can usefully carry, each layer profit-gated and honest
at n=0:

- **Distributed offline sync / event sourcing:** Pi, phone, and buoys are
  edge writers. Append-only event log, idempotency keys, SHA-256 checksums,
  vector-clock style ordering per pond, conflict-free corrections as new
  versions, outbox with retry/backoff and dead-letter queue. Internet loss
  loses nothing; sync resumes and deduplicates.
- **Stream processing:** sensor and record streams windowed by pond and
  hour; dawn-window aggregates, rate-of-change alarms, late/out-of-order
  data handled by event time, not arrival time.
- **Digital twin:** per-pond state estimator (live count, mean weight, size
  spread, oxygen, algae, health) updated by every observation, simulated
  forward under feed/aerate/treat scenarios before money is spent.
- **MPC optimization/control:** model-predictive control over feed ration,
  aeration, and water exchange with hard safety constraints; deterministic
  local fail-safe always overrides the optimizer.
- **Computer vision:** camera count/size/gut-fullness, algae color, surface
  behavior; farm-labeled fine-tuning, sampling uncertainty explicit.
- **Acoustic ML:** hydrophone feeding-click classification against tray and
  growth labels, aerator-noise robust, pond-specific.
- **Spatial GP / 3D:** Gaussian-process oxygen and algae surfaces over pond
  bathymetry, uncertainty widening away from stations; 3D map shows where
  we know and where we guess.
- **Bayesian experimental design:** next sample, station, or test-small
  intervention chosen by expected information gain per dollar.
- **Causal inference:** intervention effects estimated with confounders
  logged (weather, density, feed lot), difference-in-differences across
  ponds where possible; correlation never sold as cause.
- **Anomaly detection:** chemistry, appetite, mortality, and behavior
  anomalies flagged against pond-specific baselines, days before visible
  outbreak where the signal exists.
- **Lineage and checksums:** every estimate traces to source records,
  model version, and calibration state; checksums verified on backup
  restore, because an untested backup is not a backup.
- **APIs:** ingestion, records, estimates, alerts, and export APIs with
  per-device credentials, least-privilege roles, and audit log.
- **Security (designed, NOT implemented):** encrypted transport, signed device messages, role-based
  access, secrets never in repo or chat, public demo data separated from
  private farm data, anonymized public copy.

```mermaid
flowchart TB
  E[Edge: phone, handheld, buoys, camera, hydrophone] --> L[Append-only event log on Pi]
  L --> S[Stream processing: windows, alarms]
  S --> T[Digital twin per pond]
  T --> O[MPC + economics optimizer]
  O --> D[Decision: feed / aerate / treat / spend?]
  D --> H[Harvest truth at drain]
  H --> T
  L --> B[Backup: USB + cloud DB + sheet/export]
```

## For the farmer's father: experience is the prior

Respectful framing, because it is true: decades of pond experience are the
prior every model starts from, not something software replaces. The handheld
meter does not argue with his eye; it checks the eye at dawn, station by
station, and records where the eye was right. Sensors are never pushed
head-on: sensorless records first, handheld proof second, buoys only when
the numbers show yield or profit left on the table. Every step is priced,
test-small, and reversible. The pitch is yield and profit per acre with
less guesswork and less hand work, proven on one pond before any scale-up.

Plain summary: We write down what the pond does every day, measure oxygen
by hand at the same spots, and learn from each harvest how good our guesses
were. That means less wasted feed, fewer dawn oxygen crashes, and more
shrimp sold per acre. Nothing expensive is bought until a small test proves
it pays.

Resumen en espanol: Anotamos lo que hace el estanque cada dia, medimos el
oxigeno a mano en los mismos puntos y aprendemos de cada cosecha que tan
buenas fueron nuestras estimaciones. Asi se desperdicia menos alimento, hay
menos caidas de oxigeno al amanecer y se venden mas camarones por acre.
No se compra nada caro hasta que una prueba pequena demuestre que paga.

## Outside the box, profit-gated

- **Satellite algae/weather:** free or cheap imagery for bloom and rainfall
  context before buying drone time.
- **Insurance:** parametric weather/disease cover priced from farm records;
  records lower premiums only if the insurer credits them, verified first.
- **Carbon/mangrove:** mangrove buffer and effluent quality as possible
  credit or buyer-premium assets; eligibility and measurement cost checked
  before any claim.
- **Cooperative biosecurity:** neighboring farms share anonymized disease
  alerts and bulk-buy feed/gear; trust and data rules agreed up front.
- **Robotics sampling:** floating sampler or camera raft only if hand
  sampling labor and error cost more than the robot.
- **Solar aeration:** solar plus battery aeration where grid/generator cost
  per oxygen-hour beats it on measured numbers.
- **Supplier A/B:** feed, post-larvae, and chemical suppliers tested
  pond-vs-pond with causal logging, winner gets volume.
- **Market timing:** size-class price curves, buyer calendars, and cash
  timing joined to harvest optimizer; sell the size the market pays for.

## Profit squeeze ranking

Every lever ranked by marginal dollars per acre, break-even, and
test-small design. Illustrative ordering until farm numbers land; the
ranking recomputes from real costs, prices, and survival.

| Lever | Squeeze | Break-even test |
|---|---|---|
| Feed waste / FCR | Ration from biomass posterior + appetite | kg feed saved vs sampling cost |
| Dawn survival | Handheld transect, then buoys, fail-safe aeration | One crash avoided vs meter/node cost |
| Energy | Aerator scheduling, solar where priced right | $/oxygen-hour vs crash risk |
| Harvest timing/size | Drain at price-optimal size class | Extra kg and price vs mortality/hold cost |
| Labor | Routed dawn checks, transect order, task log | Hours saved vs record time |
| Chemicals/treatments | Priced bets, test-small ponds | Yield gain range vs treatment cost |
| Cash timing | Feed/PL purchase timing, buyer terms | Interest/discount vs storage risk |
| Buyer premium | Traceability passport, size consistency | Premium/kg vs record cost |
| Insurance/credits | Records-backed cover, mangrove/carbon | Premium/credit vs measurement cost |

## Business OS

Running the farm as a business, Muse briefs on cadence:

- **Ops cadence:** dawn check, daily rounds, weekly pond review, crop
  post-mortem at drain, season planning.
- **Cashflow:** feed, post-larvae, energy, labor, chemicals, sales; cash
  surprises flagged before they land, purchase timing optimized.
- **Inventory:** feed lots, chemicals, spare probes, fuel; reorder points
  from usage, not memory.
- **Labor:** routed tasks, completion log, hand-work hours per pond.
- **Sales:** buyer list, size-class prices, lot traceability, terms.
- **Suppliers:** A/B results, prices, reliability, volume decisions.
- **Compliance:** biosecurity, effluent, export and buyer requirements,
  records generated from daily logs.
- **Risk register:** disease, oxygen, weather, price, cash, equipment;
  each with owner, trigger, and pre-agreed response.
- **KPI dashboard:** survival, kg/acre, FCR, profit/crop, dawn crashes,
  hand-work hours, cash position; demo labeled, real data only when real.
- **Decision log:** every priced bet, decision, and outcome; posterior ROI
  updates so the farm learns what actually pays.
- **Muse briefs:** daily plain-language brief, weekly squeeze ranking,
  harvest readiness and break-even summary; Spanish summary available.

## AI frontier farm roadmap

How this becomes an AI frontier farm, level by level, each level gated on
profit and proof, human approval always on spend, treatment, and harvest:

| Level | Farm state | AI state | Gate to next |
|---|---|---|---|
| 0 Record | Phone/Pi records, experience priors | Daily brief, economics bets | 30+ days records, no data loss |
| 1 Measure | Handheld transect, camera samples | Spatial GP map, dawn-risk forecast | Transect proves variation/crashes |
| 2 Sense | 3-5 buoys, local fail-safe | Stream alarms, digital twin v1 | One crash avoided or feed saved > node cost |
| 3 Estimate | Acoustic + vision + eDNA workflows | Biomass posterior, anomaly detection | Harvest calibration error shrinking |
| 4 Optimize | Feed/aerator/harvest optimizers, MPC | Contextual bandit, causal A/B | FCR/survival/profit beats prior crop |
| 5 Autonomy, human-approved | Closed-loop suggestions, routed labor | Bayesian experiment design, twin scenarios | Human approves every spend/treatment/drain |
| 6 Network | Multi-farm biosecurity, benchmarking | Meta-learning across ponds/farms | Opt-in anonymized, regional early warning |

**Data flywheel:** records and sensors feed the digital twin; twin scenarios
price each decision; harvest truth calibrates every estimator; calibrated
estimates improve feeding, aeration, and timing; better survival and FCR
produce more ground truth and more profit to fund the next level. The
flywheel only spins with real data: at n=0 it is design, not proof.

**Digital twin:** per-pond hidden state (count, weight, spread, oxygen,
algae, health) with uncertainty, simulated forward under interventions
before money moves. **Autonomy boundary:** AI recommends and routes,
deterministic fail-safes protect oxygen, humans approve spend, treatments,
stocking, and harvest. **Benchmark:** every crop scored against prior crop
and published vendor claims on survival, kg/acre, FCR, profit, dawn
crashes, and estimate error at drain. **Publishable:** anonymized methods,
calibration curves, and negative results are publishable research assets;
farm identity and private data never publish without operator consent.
Profit gates decide every level: no level scales because it is frontier,
only because the last level paid.


Audit 2026-12-28 fixes: P0 backup/fail-ON/sync/idempotency/DO+eDNA overrides fixed in code with regression tests. Biology fields (TAN/NH3, NO2, alkalinity, H2S, molt, PL PCR), BAHA/DOE/Aquaculture Act fields, pilot-agreement + business templates added. Portable stack is system of record (Pi SQLite + export); Muse/Space is optional copilot layer, farm owns raw records, CSV/SQLite export anytime.
