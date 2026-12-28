"""Frontier SOTA module stubs for a successful, profiting shrimp farm.

Built ahead of farm data. Every estimator reports ``collecting`` with its
sample count ``n`` until real pond records and drained-harvest ground truth
validate it. Nothing here claims farm-trained accuracy. Life-critical
aerator fail-safes are deterministic local rules, never ML or cloud.
"""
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


def _collecting(module: str, n: int, note: str) -> Estimate:
    return Estimate(module, None, None, None, n, "collecting", note)


def algae_crash_risk(secchi_cm: float, dawn_do_mg_l: float | None, n: int = 0) -> Estimate:
    """Spatial algae/oxygen risk placeholder; needs transect history."""
    if n < 14 or dawn_do_mg_l is None:
        return _collecting("bathymetry_algae", n, "needs 14+ transect days with dawn DO")
    risk = max(0.0, min(1.0, (40 - secchi_cm) / 40 + (5 - dawn_do_mg_l) / 5))
    return Estimate("bathymetry_algae", risk, max(0.0, risk - 0.2), min(1.0, risk + 0.2),
                    n, "estimated", "interval wide until harvest calibration")


def camera_sample(count: int, net_area_m2: float, pond_area_m2: float, n: int = 0) -> Estimate:
    """Cast-net/camera density extrapolation with sampling uncertainty."""
    if count < 0 or net_area_m2 <= 0 or pond_area_m2 <= 0:
        raise ValueError("count >= 0 and areas > 0 required")
    density = count / net_area_m2
    total = density * pond_area_m2
    # Poisson sampling error on the count, before pond bias calibration.
    err = (count ** 0.5 / net_area_m2) * pond_area_m2 if count else pond_area_m2 / net_area_m2
    return Estimate("camera_sampling", total, max(0.0, total - 1.96 * err), total + 1.96 * err,
                    n, "collecting" if n == 0 else "estimated",
                    "sampling only, not census; bias learned at drain")


def acoustic_appetite(click_rate_per_min: float, n: int = 0) -> Estimate:
    if n < 30:
        return _collecting("acoustic_feeding", n, "needs 30+ labeled feeding sessions")
    score = max(0.0, min(1.0, click_rate_per_min / 100.0))
    return Estimate("acoustic_feeding", score, max(0.0, score - 0.15), min(1.0, score + 0.15),
                    n, "estimated", "pond acoustics and aerator noise learned on farm")


def edna_risk(positive_targets: int, total_targets: int, n: int = 0) -> Estimate:
    if total_targets <= 0 or not 0 <= positive_targets <= total_targets:
        raise ValueError("0 <= positive <= total and total > 0 required")
    if n < 4:
        return _collecting("edna", n, "needs 4+ sample rounds; lab result is not diagnosis alone")
    frac = positive_targets / total_targets
    return Estimate("edna", frac, max(0.0, frac - 0.25), min(1.0, frac + 0.25),
                    n, "estimated", "join with chemistry, appetite, mortality anomalies")


def feed_ration_kg(biomass_kg: float, ration_pct: float, dawn_do_forecast: float,
                   n: int = 0) -> Estimate:
    """Ration with hard oxygen safety constraint; human approves."""
    if biomass_kg < 0 or ration_pct < 0:
        raise ValueError("biomass and ration must be >= 0")
    ration = biomass_kg * ration_pct / 100.0
    if dawn_do_forecast < 3.5:
        ration *= 0.5
        note = "halved: dawn DO forecast below 3.5 mg/L safety bound"
    elif dawn_do_forecast < 4.5:
        ration *= 0.8
        note = "reduced 20%: dawn DO forecast below 4.5 mg/L"
    else:
        note = "full ration within oxygen safety bound"
    return Estimate("feed_optimizer", ration, ration * 0.85, ration * 1.15, n,
                    "collecting" if n == 0 else "estimated", note)


def aerator_decision(do_mg_l: float, threshold: float = 4.0) -> dict:
    """Deterministic local fail-safe. Never ML, never cloud-dependent."""
    return {"aerators_on": do_mg_l < threshold, "do_mg_l": do_mg_l,
            "threshold": threshold, "source": "local_fail_safe"}


def harvest_bet(expected_kg_gain: float, price_per_kg: float, hold_cost: float,
                mortality_risk_pct: float, standing_kg: float, n: int = 0) -> Estimate:
    """Price one extra hold period: gain vs cost and mortality risk."""
    gain = expected_kg_gain * price_per_kg
    risk_cost = standing_kg * mortality_risk_pct / 100.0 * price_per_kg
    net = gain - hold_cost - risk_cost
    breakeven_kg = (hold_cost + risk_cost) / price_per_kg if price_per_kg > 0 else float("inf")
    return Estimate("harvest_optimizer", net, net - abs(net) * 0.3, net + abs(net) * 0.3, n,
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
    fields = ["post_larvae_source", "stocking_date", "feed_lots", "treatments",
              "water_history_ref", "harvest_lot"]
    return {f: crop.get(f) for f in fields} | {
        "complete": all(crop.get(f) for f in fields),
        "note": "QR-linked buyer passport; gaps shown, never invented",
    }


def squeeze_ranking(levers: list[dict]) -> list[dict]:
    """Rank profit levers by marginal $/acre net of test cost.

    Each lever: name, gain_per_acre, cost_per_acre, acres. Honest at n=0:
    caller supplies estimates; ranking is arithmetic, not farm proof.
    """
    ranked = []
    for lever in levers:
        net_per_acre = lever["gain_per_acre"] - lever["cost_per_acre"]
        ranked.append({**lever, "net_per_acre": net_per_acre,
                       "net_total": net_per_acre * lever.get("acres", 1),
                       "breakeven_gain_per_acre": lever["cost_per_acre"]})
    return sorted(ranked, key=lambda item: -item["net_per_acre"])
