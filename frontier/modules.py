"""Frontier SOTA module stubs for a successful, profiting shrimp farm.

Built ahead of farm data. Every estimator reports ``collecting`` with its
sample count ``n`` until real pond records and drained-harvest ground truth
validate it. Nothing here claims farm-trained accuracy. Life-critical
aerator fail-safes are deterministic local rules, never ML or cloud.
"""
import math
import time
from dataclasses import dataclass


@dataclass(frozen=True)
class Estimate:
    module: str
    value: float | None
    low: float | None
    high: float | None
    n: int
    status: str  # "collecting" until validated on farm data
    note: str


def _finite(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _collecting(module: str, n: int, note: str) -> Estimate:
    return Estimate(module, None, None, None, n, "collecting", note)


def algae_crash_risk(secchi_cm: float, dawn_do_mg_l: float | None, n: int = 0) -> Estimate:
    """Spatial algae/oxygen risk placeholder; needs transect history."""
    # Hard DO override: clear water never masks suffocating shrimp, any n.
    if dawn_do_mg_l is not None and not _finite(dawn_do_mg_l):
        return Estimate("bathymetry_algae", None, None, None, n, "alert",
                        "invalid dawn DO reading: aerators ON, check probe")
    if not _finite(secchi_cm) or secchi_cm < 0:
        return Estimate("bathymetry_algae", None, None, None, n, "alert",
                        "invalid Secchi reading: re-measure, do not trust risk score")
    if dawn_do_mg_l is not None and dawn_do_mg_l < 4.5:
        risk = 0.95 if dawn_do_mg_l < 3.5 else 0.75
        return Estimate("bathymetry_algae", risk, risk - 0.05, 1.0, n, "alert",
                        f"dawn DO {dawn_do_mg_l} mg/L override: aerate now")
    if n < 14 or dawn_do_mg_l is None:
        return _collecting("bathymetry_algae", n, "needs 14+ transect days with dawn DO")
    risk = max(0.0, min(1.0, max(0.0, (40 - secchi_cm) / 40) + (5 - dawn_do_mg_l) / 5))
    return Estimate("bathymetry_algae", risk, max(0.0, risk - 0.2), min(1.0, risk + 0.2),
                    n, "estimated", "interval wide until harvest calibration")


def camera_sample(count: int, net_area_m2: float, pond_area_m2: float, n: int = 0,
                  overdispersion: float = 3.0) -> Estimate:
    """Cast-net/camera density extrapolation with sampling uncertainty."""
    if count < 0 or net_area_m2 <= 0 or pond_area_m2 <= 0:
        raise ValueError("count >= 0 and areas > 0 required")
    density = count / net_area_m2
    total = density * pond_area_m2
    # Poisson sampling error on the count, before pond bias calibration.
    err = ((count * overdispersion) ** 0.5 / net_area_m2) * pond_area_m2 if count else pond_area_m2 / net_area_m2  # shrimp clump: overdispersed, not Poisson
    return Estimate("camera_sampling", total, max(0.0, total - 1.96 * err), total + 1.96 * err,
                    n, "collecting" if n == 0 else "estimated",
                    "sampling only, not census; bias learned at drain")


def acoustic_appetite(click_rate_per_min: float, n: int = 0) -> Estimate:
    if n < 30:
        return _collecting("acoustic_feeding", n, "needs 30+ labeled feeding sessions")
    score = max(0.0, min(1.0, click_rate_per_min / 100.0))
    return Estimate("acoustic_feeding", score, max(0.0, score - 0.15), min(1.0, score + 0.15),
                    n, "estimated", "pond acoustics and aerator noise learned on farm")


def edna_risk(positive_targets: int, total_targets: int, n: int = 0,
              lethal_positive_targets: int = 0) -> Estimate:
    if total_targets <= 0 or not 0 <= positive_targets <= total_targets:
        raise ValueError("0 <= positive <= total and total > 0 required")
    if not 0 <= lethal_positive_targets <= total_targets:
        raise ValueError("0 <= lethal_positive_targets <= total required")
    if lethal_positive_targets > 0:  # AHPND/WSSV: never diluted across benign targets
        return Estimate("edna", 1.0, 0.9, 1.0, n, "alert",
                        "lethal pathogen positive: quarantine + confirmatory PCR now")
    if n < 4:
        return _collecting("edna", n, "needs 4+ sample rounds; lab result is not diagnosis alone")
    frac = positive_targets / total_targets
    return Estimate("edna", frac, max(0.0, frac - 0.25), min(1.0, frac + 0.25),
                    n, "estimated", "join with chemistry, appetite, mortality anomalies")


def feed_ration_kg(biomass_kg: float, ration_pct: float, dawn_do_forecast: float,
                   n: int = 0, temp_c: float | None = None, nh3_mg_l: float | None = None,
                   no2_n_mg_l: float | None = None, molting: bool = False) -> Estimate:
    """Ration with hard oxygen/biology safety constraints; human approves."""
    if not _finite(biomass_kg) or biomass_kg < 0 or not _finite(ration_pct) or not 0 <= ration_pct <= 10:
        raise ValueError("biomass >= 0 and ration_pct within 0-10 required")
    if not _finite(dawn_do_forecast):
        return Estimate("feed_optimizer", 0.0, 0.0, 0.0, n, "alert",
                        "invalid dawn DO forecast: no feed until DO verified, aerators ON")
    for _name, _v in (("nh3_mg_l", nh3_mg_l), ("no2_n_mg_l", no2_n_mg_l), ("temp_c", temp_c)):
        if _v is not None and not _finite(_v):
            return Estimate("feed_optimizer", 0.0, 0.0, 0.0, n, "alert",
                            f"invalid {_name} reading: no feed until verified")
    if nh3_mg_l is not None and nh3_mg_l > 0.05:
        return Estimate("feed_optimizer", 0.0, 0.0, 0.0, n, "alert",
                        "NH3-N >0.05 toxic: no feed until water exchanged")
    ration = biomass_kg * ration_pct / 100.0
    if dawn_do_forecast < 3.5:
        ration *= 0.5
        note = "halved: dawn DO forecast below 3.5 mg/L safety bound"
    elif dawn_do_forecast < 4.5:
        ration *= 0.8
        note = "reduced 20%: dawn DO forecast below 4.5 mg/L"
    else:
        note = "full ration within oxygen safety bound"
    if no2_n_mg_l is not None and no2_n_mg_l > 0.5:
        ration *= 0.5; note += "; halved: NO2-N elevated"
    if molting:
        ration *= 0.7; note += "; reduced 30%: molt (soft shell, low appetite)"
    if temp_c is not None and temp_c < 24:
        ration *= 0.7; note += "; reduced 30%: cold water"
    return Estimate("feed_optimizer", ration, ration * 0.85, ration * 1.15, n,
                    "collecting" if n == 0 else "estimated", note)


def aerator_decision(do_mg_l, threshold: float = 4.0, off_threshold: float = 4.5,
                     was_on: bool = False, reading_ts=None, now=None,
                     max_age_s: float = 900) -> dict:
    """Delegate to the one canonical fail-safe in gateway.commands (no duplicate
    logic to drift). Fails ON on invalid/stale/clock-skewed readings."""
    from gateway.commands import aerator_failsafe
    return aerator_failsafe(do_mg_l, threshold=threshold, off_threshold=off_threshold,
                            was_on=was_on, reading_ts=reading_ts, now=now,
                            max_age_s=max_age_s)


def harvest_bet(expected_kg_gain: float, price_per_kg: float, hold_cost: float,
                mortality_risk_pct: float, standing_kg: float, n: int = 0,
                size_class_price_per_kg: float | None = None) -> Estimate:
    """Price one extra hold period: gain vs cost and mortality risk."""
    price = size_class_price_per_kg or price_per_kg  # count-class jumps drive hold decisions
    gain = expected_kg_gain * price
    risk_cost = standing_kg * mortality_risk_pct / 100.0 * price
    net = gain - hold_cost - risk_cost
    breakeven_kg = (hold_cost + risk_cost) / price if price > 0 else float("inf")
    band = max(abs(net) * 0.3, 0.15 * (abs(gain) + hold_cost + risk_cost))  # never zero at break-even
    return Estimate("harvest_optimizer", net, net - band, net + band, n,
                    "collecting" if n == 0 else "estimated",
                    f"break-even gain {breakeven_kg:.1f} kg; do/skip/test-small")


def biosecurity_alert(neighbor_reports: int, shared_equipment_events: int, n: int = 0) -> Estimate:
    score = min(1.0, 0.4 * neighbor_reports + 0.2 * shared_equipment_events)
    return Estimate("biosecurity", score, max(0.0, score - 0.2), min(1.0, score + 0.2), n,
                    "collecting" if n == 0 else "estimated",
                    "opt-in anonymized neighbor network; quarantine workflow on alert")


def labor_route(tasks: list[dict]) -> list[dict]:
    """Route daily tasks: highest pond risk first, dawn checks before feeding."""
    order = {"dawn_check": 0, "transect": 1, "feeding": 2, "sampling": 3, "maintenance": 4}
    return sorted(tasks, key=lambda t: (order.get(t.get("kind", ""), 9), -t.get("risk", 0.0)))


def traceability_passport(crop: dict) -> dict:
    """Crop passport from records already kept; missing fields stay explicit."""
    fields = ["post_larvae_source", "pl_pcr_clearance", "stocking_date", "feed_lots",
              "treatments", "water_history_ref", "harvest_lot",
              "baha_registration", "doe_effluent_licence", "aquaculture_licence",
              "haccp_processor"]  # BAHA / DOE / Aquaculture Development Act (Cap. 204:01)
    return {f: crop.get(f) for f in fields} | {
        "complete": all(crop.get(f) for f in fields),
        "note": "QR-linked buyer passport; gaps shown, never invented",
    }


def squeeze_ranking(levers: list[dict], cash_available: float | None = None) -> list[dict]:
    """Rank profit levers by marginal $/acre net of test cost.

    Each lever: name, gain_per_acre, cost_per_acre, acres. Honest at n=0:
    caller supplies estimates; ranking is arithmetic, not farm proof.
    """
    ranked = []
    for lever in levers:
        net_per_acre = lever["gain_per_acre"] - lever["cost_per_acre"]
        capital = lever["cost_per_acre"] * lever.get("acres", 1)
        ranked.append({**lever, "net_per_acre": net_per_acre,
                       "net_total": net_per_acre * lever.get("acres", 1),
                       "capital_required": capital,
                       "roi": (net_per_acre / lever["cost_per_acre"]) if lever["cost_per_acre"] else None,
                       "feasible": cash_available is None or capital <= cash_available,
                       "breakeven_gain_per_acre": lever["cost_per_acre"]})
    # Feasible first, then ROI: $10/ac for $90 beats $5,000/ac for $100 when cash
    # is scarce. Zero-cost only wins when gain is positive; a zero-cost loss
    # ranks last, never first.
    def _score(i):
        if i["roi"] is not None:
            return i["roi"]
        return 9e9 if i["gain_per_acre"] > 0 else -9e9
    return sorted(ranked, key=lambda i: (not i["feasible"], -_score(i)))
