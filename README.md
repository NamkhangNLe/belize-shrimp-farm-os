# Belize Shrimp Farm OS

Shrimp farm management software for a shrimp farm in Belize, with Muse as the operating layer above custom hardware.

A shrimp pond is a partially observable biological system with delayed, noisy signals and catastrophic downside. You feed based on a guessed population, algae and bacteria swing oxygen overnight, disease can wipe the crop, and the truth only arrives when you drain the pond. This project makes the invisible estimable, then learns from every harvest how wrong the estimate was.

## The five problems this is built around

1. **Shrimp are super sensitive to disease and water quality.** Small swings in dissolved oxygen, pH, temperature, or salinity stress the animals and open the door to disease. In Belize, Early Mortality Syndrome cut national production by ~94% after 2015 (EMS), so biosecurity is not paperwork here, it is survival.
2. **Harvest means draining the whole pond.** Shrimp hide, so the only reliable count comes at drain. Every number before that day is an estimate.
3. **Feeding response is a false positive.** Farmers judge growth by whether shrimp come to the feed tray, but shrimp coming to eat only proves they are hungry and alive, not how many there are or how fast they are growing. Pond studies put feeding-response error at 16-49%.
4. **Algae and grass steal oxygen.** Photosynthesis raises oxygen in the day and crashes it at night. The dangerous window is dawn, roughly 2-7 AM, when nobody is watching.
5. **Nobody knows how many shrimp are in the water.** This is the big one. Biomass is average weight multiplied by a guessed live count, and the guessed count is where the money leaks: overfeed and waste feed and foul the water, underfeed and stunt growth.

## Why industry software has not solved it

The industry solved the management layer, not the ground truth:

- **Software:** JALA, Tomota, Eruvaka PondLogs, aquaManager. Pond logs, feed records, biomass calculators, harvest forecasts.
- **Water hardware:** Eruvaka PondGuard Neo and JALA Baruno measure dissolved oxygen, pH, temperature, salinity, and ORP, alert on low oxygen, and control aerators.
- **Feeding hardware:** AQ1 Systems and Eruvaka ShrimpTalk listen to shrimp feeding clicks with hydrophones and feed on demand, a better appetite signal than trays. AQ1 units import at roughly $13,300-$17,000 each, priced for industrial farms.
- **Counting and vision:** Tomota phone-camera boxes count and weigh sampled shrimp. Still sampling, not a census. Cast-net counts run about 11.6% high even when calibrated.

Adoption is low because of cost, training, connectivity, maintenance, and unclear ROI at small scale: under 10% of shrimp producers use AI tools, about 25% among top producers. Every vendor sells its own silo and locks the farmer into its dashboard and sensors.

**Our wedge:** do not compete as another sensor or dashboard vendor. Muse is the OS integration layer, calibration is the product, and the outcome is the service. We sell survival and feed-conversion improvement, not software seats.

## Architecture

```
Pond sensors (DO, pH, temp, salinity)     Aerators / feeders
        |                                        ^
        v                                        |
ESP32 sensor nodes  --->  Raspberry Pi gateway --+-- local offline fail-safe rules
                              |
                              |  Muse Gadgets Linux Device SDK
                              v
                        the farmer's Muse  (alerts, decisions, daily brief)
                              |
                              v
                        This software  (records, estimates, calibration)
```

- **Raspberry Pi on the farm** runs Meta's open-source [Muse Gadgets SDK](https://github.com/meta/muse-gadget-sdk) Linux Device SDK, turning the Pi into a Muse gadget paired to the farmer's own Muse. Pairing: SDK token from gadgets.muse.ai, then Muse app Settings > Devices with Allow community devices enabled.
- **ESP32 nodes** at ponds use the Gadgets ESP32 SDK to wire sensors and actuators to Muse.
- **Local fail-safes run on the farm, offline.** If dissolved oxygen drops below threshold, the gateway turns aerators on immediately, with no dependence on internet or Muse reachability. Shrimp die in hours without oxygen, so the life-critical loop never waits on the cloud.
- **Muse is the decision layer above the hardware:** monitoring, alerting, biomass calibration, harvest planning, and a daily brief in plain language.
- **Sensor-agnostic:** if the farmer already owns industry sensors, we hook into those instead of replacing them. The device registry records brand, model, parameters, continuous vs handheld, connectivity, and power for whatever he reports.

## What the software does

- **Pond risk board:** per-pond dawn dissolved-oxygen risk, algae/grass oxygen-crash risk, and disease-risk scoring with explainable factors, not a black-box number.
- **Field logging, phone-first:** water readings, feed-tray and acoustic appetite checks explicitly treated as weak, false-positive-prone signals, never as proof of growth.
- **Sampling:** cast-net samples with per-cast counts and known net area, camera count/size samples, hanging-scale weights.
- **Biomass and survival estimates with uncertainty ranges:** every estimate ships with a range and the signals behind it, never a fake-precise single number.
- **Truth tab, the centerpiece:** when a pond is drained, actual harvest count and weight score the prediction. The farm learns its calibration factor pond by pond, and the software ranks which signal to trust next. Uncertainty shrinks every crop.
- **Harvest and drain planning:** readiness scoring and a drain checklist.
- **Biosecurity log:** disease events, treatments, pond-to-pond and farm-to-farm spread prevention.
- **Hardware tab:** the Muse-as-OS blueprint, competitor and adoption landscape, phased pilot plan, device registry, and a copy-ready hardware list to email the farmer.

The app starts empty. Demo data is opt-in, clearly labeled, and removable. No invented records are ever presented as the farm's real farm data.

## Hardware pilot, one pond

Provisional until the farmer reports what sensors he already has:

- Raspberry Pi (gateway + Muse Gadgets Linux SDK) with waterproof enclosure
- ESP32 sensor node(s) for pond-side sensing and relay control
- Dissolved oxygen sensing first, it is the killer: industrial DO kit, for example Atlas Scientific industrial dissolved oxygen kit at $589.99, plus pH, conductivity/salinity, and temperature probes
- Solar panel and battery, cellular or Starlink backhaul depending on farm connectivity
- Relay/contactor for aerator control, installed by an electrician
- Calibration solutions and a spare DO probe
- Sampling kit: known-area cast net, hanging scale, phone camera light box for count/size photos

Pilot cost reconciled: 1-pond Tier B optical kit ~$1,300-1,549 landed Belize (customs/GST incl., verify); 3-5 buoys at $1,000-1,500 each = $3,000-7,500 per 10-acre pond before spares/consumables. Tier B BOM (1 pond, planning prices, verify before buying): RS485 optical DO+temp
probe ~$364; 2x CT clamps ~$41; 100W solar + 20Ah LiFePO4 + controller ~$300;
ESP32 4G board ~$30; SMS alarm RTU ~$82; IP67 enclosure ~$39; surge protector
~$78; zero solution ~$18; mounting/siren/sealing ~$85. US hardware ~$1,037;
landed Belize ~$1,300-1,549 after freight, duty (~13%), environmental tax (3%),
GST (12.5%) — broker/HS-code dependent, LiFePO4 ships ocean or sourced locally.
Galvanic probes (Atlas etc.) drift/biofoul in saltwater: optical RS-485 preferred for buoys. Buy-vs-build alternative: quote Eruvaka PondGuard Neo + PondMother + ShrimpTalk only if they service Belize and share data/API access. Skip AQ1 at pilot scale on price, and skip handheld-only meters like JALA Baruno (IDR 38,888,888) because spot checks do not protect oxygen at 4 AM.

## Phased plan

1. **Instrument one pond cheap.** DO, pH, temperature, salinity, gateway, aerator fail-safe, sampling kit.
2. **Fuse signals.** DO curve + feed response + cast-net + camera into one uncertainty range per pond.
3. **Harvest ground truth.** Drained count and weight calibrate the estimate. Learn the pond's correction factor.
4. **Expand pond by pond,** then multi-farm benchmarking and biosecurity early warning across Belize farms. The pilot farmer is distribution and trust.

## Status

- Management software lives in a Muse Space (desktop/phone verified there, empty by default, labeled demo); it is NOT in this repo. This repo holds gateway/ML/frontier code + docs. Public Space link may lag latest build until synced.
- This repo is the public home for the project explanation, hardware plan, and gateway software.
- Waiting on the farm operator: what sensors he already has, pond count and size, species, power and internet reliability, who records data, harvest history.
- Next: email the farmer the hardware list and setup steps once the sensor answer lands.

## Links

- Muse Gadgets SDK: https://github.com/meta/muse-gadget-sdk
- Gadgets: https://gadgets.muse.ai

## Frontier modules, built ahead

Bathymetry/algae spatial map, camera sampling, acoustic feeding, eDNA
disease workflow, feed/aerator/harvest optimizers, biosecurity neighbor
alerts, labor routing, and buyer traceability are designed and stubbed in
[FRONTIER.md](FRONTIER.md) with tested code in `frontier/modules.py`.
Honest state: n=0 farm data, every module reports `collecting` until pond
records and drained-harvest ground truth validate it. Goal is a successful,
profiting farm, judged on survival, harvest kg/acre, FCR, profit per crop,
dawn crashes, hand work, and cash surprises. API/plug-and-play sensor
diagrams and the levels buy list (Level 0 Pi visibility, Level 1 handheld,
Level 2 buoys, Level 3 control/frontier) are in FRONTIER.md.
