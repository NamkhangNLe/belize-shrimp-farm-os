# Frontier ML, unique to the farm

Competitors ship generic models trained on other people's farms. Ours learns the farm's ponds specifically, from his sensors, his samples, and his harvest ground truth. That is the power of Muse here: an agent operator that builds, runs, and improves the models as part of managing the farm, not a static dashboard with a model frozen at ship time.

## The models

### 1. Biomass state estimation
The pond is a partially observable system. Hidden state: live count, mean weight, size spread, health. Noisy observations: cast-net counts, camera samples, feed response, acoustic appetite, water quality. A state-space / Kalman-style estimator fuses them into a posterior distribution, not a point guess. Every drained harvest is ground truth that scores the estimator and updates pond-specific bias terms. Uncertainty honestly shrinks crop over crop.

### 2. Dawn oxygen crash forecasting
Dissolved oxygen follows algae photosynthesis by day and respiration by night. Model the DO curve from sensor history, temperature, salinity, algae indicators, feeding load, and weather to forecast tonight's minimum and the hour it hits. Alert and pre-aerate before the crash, not after shrimp surface. This is the highest-value prediction on the farm.

### 3. Acoustic feeding classification
Shrimp feeding clicks recorded by hydrophone, classified into appetite intensity. Trained on the farm's ponds against feed-tray checks and growth outcomes, so the classifier learns his pond acoustics, aerator noise, and species behavior. Replaces the false-positive tray signal with a learned one.

### 4. Vision count, size, and gut fullness
Phone camera light-box samples: count shrimp, estimate length/weight distribution, score gut fullness and visible health signs. Fine-tuned on the farm's own labeled samples. His data, his model, improving every sampling day.

### 5. Disease early warning
Anomaly detection across water chemistry, appetite drop, behavior change, and mortality signals, flagged days before visible outbreak where possible. In Belize after EMS, early warning plus biosecurity response is existential, and a multi-farm version becomes a regional early-warning network.

### 6. Feed optimization
Feed is the biggest cost and the biggest water-quality lever. A contextual bandit / offline RL policy recommends daily ration per pond from estimated biomass, appetite, DO forecast, and growth response, optimizing feed conversion and survival, with hard safety constraints from oxygen and disease risk. Human approves, model learns from outcomes.

### 7. Calibration meta-learning
Each pond and crop teaches correction factors: cast-net bias, tray bias, acoustic bias, estimator bias by season and density. Meta-learn across ponds so a new pond starts with the farm's prior instead of zero. This is the layer incumbents do not have, because it requires harvest ground truth joined to every prior signal.

## Why unique to the farm

- Models train on his ponds, his water, his species, his management. Generic vendor models cannot match a farm-specific posterior after two calibrated crops.
- Muse is the operator: it notices sensor drift, asks for a sample when uncertainty is high, explains a risk in plain language, and proposes the next experiment. The ML is inside an agent loop, not a chart.
- Data flywheel: better estimates, better feeding, better survival, more ground truth, better models. Distribution through the pilot farm to neighboring Belize farms compounds it.
- Open hardware, Muse Gadgets gateway, our software: no vendor lock-in, every layer inspectable and improvable.

## Honesty constraints

- No model claims accuracy before harvest validation. Estimates ship with uncertainty ranges and signal provenance.
- Life-critical oxygen fail-safes are deterministic local rules, never ML, never cloud-dependent.
- Small data first: Bayesian priors, state-space models, and calibration before deep learning. Deep models earn their place when farm data volume supports them.

## Frontier module models

Spatial Gaussian-process algae/oxygen risk, camera count/size sampling
posteriors, acoustic appetite classification, eDNA anomaly joining,
constrained feed ration optimization, aerator energy scheduling under a
deterministic local fail-safe, harvest timing/price bets with break-even
kg, and biosecurity risk scoring are stubbed with honest collecting states
in `frontier/modules.py` and specified in [FRONTIER.md](FRONTIER.md).
No model claims farm-trained accuracy at n=0.
