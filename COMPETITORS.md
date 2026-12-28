# Competitor teardown: pull how they do it, do it ourselves

Goal: industry-level feature parity without buying industry software or locking into a vendor silo. Every competitor capability below is either already in our software, planned in the gateway, or deliberately skipped with a reason.

## JALA (Indonesia)
- What they do: JALA App pond management, 40+ recorded parameters, biomass/feed/harvest estimates, crop targets for duration, harvest size, survival, partial harvest. Baruno/Baruni handheld five-in-one meter: pH, temperature, salinity, dissolved oxygen, ORP, syncs to app. Baruno listed IDR 38,888,888 including VAT, RFID cards for ponds, app Pro access.
- How we do it ourselves: pond records, estimates with uncertainty, harvest planning in software. Continuous pond sensing beats handheld spot checks for dawn oxygen. RFID pond cards become QR/NFC pond tags scanned by phone, near-zero cost.
- Gap to close: price intelligence module (shrimp market prices), financing/market access partnerships. Later, not pilot.

## Eruvaka (India, Nutreco)
- What they do: PondGuard Neo optical DO + temperature, titanium body, salinity compensation, modular extra sensors. PondMother solar automatic feeder. ShrimpTalk acoustic demand feeding. PondLogs cloud dashboard, geo-tagged ponds, real-time feeding/growth, alerts, sub-users. Solar-powered devices, Latin America presence.
- How we do it ourselves: Atlas industrial DO/pH/conductivity/temp probes on ESP32 nodes, Raspberry Pi gateway, solar + battery, aerator relay fail-safe, phone-first dashboard with alerts, sub-user roles for farm workers.
- Gap to close: acoustic appetite sensing. Pilot path is a hydrophone on the Pi/ESP32 recording feeding clicks, Muse/software classifying activity. Feeder hardware only after appetite signal proves out.

## Tomota (Vietnam)
- What they do: shrimp management app, size/count/event/inventory logs, price and profit forecasts, reports. S3 smartphone counting boxes: count, weight, size variation, gut fullness from phone camera. A3 water-sample measurement box.
- How we do it ourselves: sampling logs with per-cast counts, camera light-box samples, inventory and harvest records. Profit forecast from biomass range x price scenarios, with uncertainty shown.
- Gap to close: computer-vision count/size/gut-fullness model trained on the farm's own sample photos. His farm data becomes the training set, which competitors cannot copy.

## AQ1 Systems (Australia, BioMar)
- What they do: SF200 sonic feeding controller, smart hydrophones wireless to 250m, four feeding zones, ponds to 10 ha, smart feeders with distributor, wireless aerator controller, analytics. Import records roughly $13,300-$17,000 per system unit.
- How we do it ourselves: same architecture at pilot scale for a fraction: hydrophone + gateway classification + relay aerator control. Skip their price tier entirely.
- Gap to close: multi-zone feeding orchestration, only if the farm's ponds are large enough to need zones.

## aquaManager / broader aquaculture platforms
- What they do: multi-species farm management, inventory, feeding, health, traceability, reporting, mostly quote-based enterprise pricing.
- How we do it ourselves: shrimp-specific and small-farm-specific beats generic enterprise. Traceability log from stocking to harvest is already the biosecurity + harvest record.
- Gap to close: export-grade traceability reports if the farmer sells to buyers who require them.

## Feature parity checklist

Already in our software:
- Pond records, water logging, dawn DO/algae/disease risk scoring
- Feed checks treated as weak signals, sampling with uncertainty ranges
- Biomass/survival estimation, harvest/drain planning and checklist
- Biosecurity log, device registry, hardware blueprint, pilot plan
- Estimate-vs-actual calibration learning, which none of the above do as the centerpiece

Gateway/hardware phase:
- Continuous DO/pH/temp/salinity sensing, offline aerator fail-safe
- Muse Gadgets pairing: Pi Linux SDK gateway, ESP32 pond nodes
- Alerts to the farmer's Muse, daily brief
- QR/NFC pond tags, worker sub-accounts
- Hydrophone appetite signal, feeder control after proof
- Camera count/size model from farm samples

Deliberately skipped for now:
- Buying JALA/Eruvaka/Tomota/AQ1 software or locked dashboards
- Handheld-only meters as the oxygen strategy
- Acoustic feeder systems at industrial prices before one-pond proof
- Generic multi-species enterprise features

## The moat

Software parity is now cheap; we built the management layer in minutes. The defensible parts are calibration data from real harvests, hardware that survives a full crop in saltwater, offline reliability, farmer trust, and distribution through the pilot farm in Belize. Competitors sell dashboards. We sell survival and feed-conversion outcomes, with Muse as the operator layer no incumbent has.
