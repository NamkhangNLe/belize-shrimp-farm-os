# Rethought plan for a 10-acre pond

Yes, sensors work on 10 acres. One sensor does not. The design changes from pond probe to sampling network.

## Why one probe fails here

10 acres is about 4 hectares, roughly 7.5 football fields. Oxygen, algae, temperature, and feed distribution vary by depth, aerator distance, wind, inlet, and bottom conditions. A single point reading can be accurate locally and wrong for the pond, creating confident bad decisions.

## Sensor design that fits

1. **Handheld transect first.** One dissolved oxygen meter, fixed stations across the pond (inlet, center, far corner, aerator flow, feeding zone), same times daily including dawn checks during risk periods. Cheap, no install, validates spatial variation and farmer experience.
2. **Floating nodes second.** 3-5 solar ESP32 buoys with DO/temperature at fixed depth, placed by transect data where variation and risk are highest, reporting to a Raspberry Pi gateway. Muse Gadgets pairing for alerts and decisions.
3. **Aerator-zone control.** Relay control by zone where aerators exist, deterministic local low-DO fail-safe, never cloud-dependent.
4. **Spatial model.** ML interpolates between stations/nodes with uncertainty widening away from measurements. The map shows where we know and where we guess.
5. **Economics gate each step.** Handheld meter pays if it prevents one bad aeration/feed decision. Buoys pay only if transect data shows dawn crashes or spatial losses worth more than node cost and maintenance.

## Sequence

- Phase 0 Pi from day one + sensorless: Raspberry Pi Muse Gadget at farmhouse, weather, camera snapshots, daily brief, record reminders, phone records, experience priors, economics bets, harvest calibration. No pond sensors, visibility starts immediately, honest limit: no live pond telemetry yet.
- Phase 1 handheld transect: we can supply the meter, farmer permission only, readings entered to Pi/software, compare to his eye.
- Phase 2 pilot nodes: 3-5 buoys plug into same Pi, Starlink or cellular backhaul, local fail-safes.
- Phase 3 scale: zones, feeders, acoustic appetite, multi-pond benchmarking.

Constraint respected: no sensors forced, every step priced, experience validated rather than replaced.

## Diagrams

### System architecture
```mermaid
flowchart LR
  A[Hand records + phone observations] --> D[Software records]
  B[Handheld DO transect stations] --> D
  C[3-5 floating sensor buoys] --> G[Raspberry Pi gateway]
  G --> M[Muse operator]
  D --> E[ML estimates + uncertainty]
  M --> E
  E --> F[Decision: feed / aerate / treat / spend?]
  F --> H[Harvest truth at drain]
  H --> E
```

### 10-acre sampling map
```mermaid
flowchart TB
  I[Inlet station] --- C[Center station] --- F[Far corner station]
  A[Aerator flow station] --- C
  T[Feeding zone station] --- C
  C -. uncertainty widens away from stations .-> U[Spatial model map]
```

### Economics bet
```mermaid
flowchart LR
  Cost --> ExpectedGain[Expected yield gain range] --> BreakEven[Break-even kg] --> Decision{Do / skip / test small} --> Outcome --> Posterior[Updated ROI model]
```

## Frontier sequence

After Pi visibility (Phase 0), handheld transect (Phase 1), and buoys
(Phase 2), frontier modules unlock in payback order: bathymetry/algae map,
camera sampling, acoustic feeding, eDNA workflow, feed/aerator/harvest
optimizers, biosecurity alerts, labor routing, traceability. See
[FRONTIER.md](FRONTIER.md) for module designs, API/plug-and-play sensor
connection diagrams, and the levels buy list with gates. Each module is
collecting at n=0 until farm data and harvest truth validate it.
