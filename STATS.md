# Statistics and hill climbing

The farm improves by measured experiments, not opinions. Every model, feeding rule, and hardware change is a hill-climbing step with a baseline, a metric, and a keep-or-revert decision.

## Scoreboard, per pond per crop

- **Survival rate:** harvested count / stocked count. The headline number.
- **Feed conversion ratio (FCR):** kg feed / kg harvested biomass. The cost number.
- **Average daily growth:** grams per day from sampling to harvest.
- **Biomass estimate error:** predicted vs drained actual, percent error and whether actual fell inside the predicted uncertainty range. Target: range contains truth at least 80% of crops, median error shrinking every crop.
- **Dawn DO forecast error:** predicted nightly minimum vs measured, mean absolute error in mg/L, plus alert precision/recall for low-oxygen events.
- **Signal bias:** cast-net, tray, acoustic, and camera each scored against harvest truth. The Truth tab ranks which signal to trust next.
- **Disease lead time:** days between first anomaly flag and visible outbreak, false alarms per crop.
- **Uptime:** sensor and gateway availability, especially 2-7 AM. A model is only as good as its dawn data.

## Hill-climbing loop

1. **Baseline first.** Current practice measured for at least one pond/crop before changing anything. No baseline, no claim.
2. **One change at a time where possible:** feeding ration rule, aeration threshold, sampling frequency, estimator prior. Paired ponds when the farmer has enough ponds: treatment vs control, same stocking, same feed.
3. **Pre-register the decision rule.** Example: adopt new ration rule if FCR improves at least 5% with survival not worse, over one full crop. Decide the bar before seeing results.
4. **Sequential monitoring, honest uncertainty.** Bayesian posterior on effect size updated weekly; no peeking-and-stopping on noise. Small pond counts mean wide intervals, reported as such.
5. **Keep, revert, or iterate.** Winners become farm default and the new baseline. Losers are recorded with data, not quietly forgotten. Every crop ends with a calibration update to the estimator.
6. **Muse runs the loop:** proposes the next experiment when uncertainty is highest-value, asks for samples that most reduce estimate variance (active learning), flags drift, and writes the crop post-mortem.

## Statistical methods, matched to data size

- **Now, small data:** Bayesian state-space biomass estimation, hierarchical priors across ponds, calibration factors with shrinkage, exact intervals instead of fake precision.
- **Growing data:** gradient-boosted DO forecasting, acoustic and vision classifiers fine-tuned on farm labels, contextual bandits for feeding with safety constraints.
- **Multi-farm:** hierarchical meta-learning across farms, regional disease anomaly detection, benchmark distributions for survival/FCR by density and season.
- **Always:** holdout by crop, never random-split time series leakage; calibration plots for uncertainty ranges; drift detection on sensors before blaming shrimp.

## What hill climbing buys the farmer

Competitors ship a fixed product. the farm gets measurably better every crop: tighter biomass ranges, earlier oxygen warnings, lower FCR, higher survival, and a written record of what worked in his water. That compounding, farm-specific statistical edge is the frontier, and Muse is what makes running it practical for a small farm.
