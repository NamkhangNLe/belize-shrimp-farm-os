"""Frontier module tests: honest n=0 collecting, safety bounds, priced bets."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from frontier.modules import (  # noqa: E402
    acoustic_appetite, aerator_decision, algae_crash_risk, biosecurity_alert,
    camera_sample, edna_risk, feed_ration_kg, harvest_bet, labor_route,
    traceability_passport,
)


def test_collecting_at_n0():
    assert algae_crash_risk(30, None, n=0).status == "collecting"
    assert acoustic_appetite(50, n=0).status == "collecting"
    assert edna_risk(1, 4, n=0).status == "collecting"
    assert camera_sample(20, 10, 40000, n=0).status == "collecting"


def test_camera_interval_widens():
    est = camera_sample(20, 10, 40000, n=5)
    assert est.value == 80000
    assert est.low < est.value < est.high


def test_feed_oxygen_safety():
    full = feed_ration_kg(1000, 3.0, dawn_do_forecast=6.0)
    halved = feed_ration_kg(1000, 3.0, dawn_do_forecast=3.0)
    assert full.value == 30.0
    assert halved.value == 15.0


def test_aerator_failsafe_local():
    assert aerator_decision(3.9)["aerators_on"] is True
    assert aerator_decision(4.1)["aerators_on"] is False
    assert aerator_decision(3.9)["source"] == "local_fail_safe"


def test_harvest_bet_breakeven():
    est = harvest_bet(500, 6.0, hold_cost=1000, mortality_risk_pct=2,
                      standing_kg=10000)
    assert est.value == 500 * 6.0 - 1000 - 10000 * 0.02 * 6.0
    assert "break-even" in est.note


def test_labor_route_dawn_first():
    tasks = [{"kind": "feeding", "risk": 0.9}, {"kind": "dawn_check", "risk": 0.1}]
    assert labor_route(tasks)[0]["kind"] == "dawn_check"


def test_traceability_gaps_explicit():
    passport = traceability_passport({"stocking_date": "2027-01-01"})
    assert passport["complete"] is False
    assert passport["harvest_lot"] is None


def test_biosecurity_score_bounded():
    assert biosecurity_alert(10, 10).value == 1.0


def test_squeeze_ranking():
    from frontier.modules import squeeze_ranking
    ranked = squeeze_ranking([
        {"name": "labor", "gain_per_acre": 50, "cost_per_acre": 40, "acres": 10},
        {"name": "feed", "gain_per_acre": 300, "cost_per_acre": 50, "acres": 10},
    ])
    assert ranked[0]["name"] == "feed"
    assert ranked[0]["net_total"] == 2500






def test_audit_p0_regressions():
    import math, time
    from frontier.modules import squeeze_ranking
    assert aerator_decision(float("nan"))["aerators_on"] is True
    assert aerator_decision(None)["blocked_off"] is True
    assert aerator_decision(6.0, reading_ts=time.time()-10000)["aerators_on"] is True
    assert aerator_decision(4.2, was_on=True)["aerators_on"] is True
    assert aerator_decision(4.2, was_on=False)["aerators_on"] is False
    assert algae_crash_risk(50, 2.0, n=20).value >= 0.9
    assert algae_crash_risk(50, 2.0, n=0).status == "alert"
    assert edna_risk(1, 10, n=5, lethal_positive_targets=1).value == 1.0
    assert feed_ration_kg(1000, 3.0, 6.0, nh3_mg_l=0.2).value == 0.0
    try:
        feed_ration_kg(1000, 50, 6.0); assert False
    except ValueError: pass
    hb = harvest_bet(0, 6.0, hold_cost=100, mortality_risk_pct=0, standing_kg=1000)
    assert hb.high > hb.low  # nonzero band at break-even-ish
    ranked = squeeze_ranking([
        {"name": "big", "gain_per_acre": 5100, "cost_per_acre": 5000, "acres": 1},
        {"name": "cheap", "gain_per_acre": 100, "cost_per_acre": 10, "acres": 1}])
    assert ranked[0]["name"] == "cheap"  # ROI beats raw net/acre
    assert traceability_passport({})["baha_registration"] is None


def test_review_regressions():
    import time
    from frontier.modules import squeeze_ranking
    # bad types / clock skew fail ON, never crash, never off
    assert aerator_decision("err")["aerators_on"] is True
    assert aerator_decision(True)["aerators_on"] is True
    assert aerator_decision(6.0, reading_ts=time.time()+3600)["aerators_on"] is True
    assert aerator_decision(6.0, reading_ts="err")["aerators_on"] is True
    # NaN never bypasses feed/algae safety
    f=feed_ration_kg(1000, 3.0, float("nan")); assert f.value==0.0 and f.status=="alert"
    a=algae_crash_risk(float("nan"), 5.5, n=20); assert a.status=="alert" and a.value is None
    assert algae_crash_risk(30, float("nan"), n=20).status=="alert"
    assert feed_ration_kg(1000, 3.0, 6.0, nh3_mg_l=float("nan")).status=="alert"
    # edna lethal validation
    for bad in (-1, 11):
        try: edna_risk(1, 10, n=5, lethal_positive_targets=bad); assert False
        except ValueError: pass
    # zero-cost loss ranks below a real win; zero-cost gain still first
    ranked=squeeze_ranking([
        {"name":"loss","gain_per_acre":-50,"cost_per_acre":0,"acres":1},
        {"name":"win","gain_per_acre":100,"cost_per_acre":10,"acres":1}])
    assert ranked[0]["name"]=="win" and ranked[-1]["name"]=="loss"
    ranked=squeeze_ranking([
        {"name":"win","gain_per_acre":100,"cost_per_acre":10,"acres":1},
        {"name":"free","gain_per_acre":50,"cost_per_acre":0,"acres":1}])
    assert ranked[0]["name"]=="free"


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all frontier tests passed")
