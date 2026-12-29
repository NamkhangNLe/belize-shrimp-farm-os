"""Muse Gadgets command stubs + weather/camera/daily brief stubs.
Register these names with the Linux Device SDK; bodies are local-first."""
import math, time
COMMANDS=["pond_status","dawn_risk","log_round","log_transect","aerator_status","daily_brief","record_reminders"]
# Biology fields every daily log must carry (audit: TAN/NH3, NO2, alkalinity, H2S, molt, PL PCR).
DAILY_LOG_FIELDS=["do_am_mg_l","do_pm_mg_l","ph_am","ph_pm","temp_c","salinity_ppt","secchi_cm",
 "tan_mg_l","nh3_mg_l","no2_n_mg_l","alkalinity_mg_l_caco3","h2s_present","molt_stage",
 "feed_kg","tray_score","mortality_count","aerator_hours","generator_hours","cash_expenses"]
PL_BATCH_FIELDS=["hatchery","pl_pcr_clearance","stocking_date","stocking_density_per_m2"]
def water_quality_alerts(do_mg_l=None,tan_mg_l=None,nh3_mg_l=None,no2_n_mg_l=None,
                         alkalinity_mg_l=None,ph_am=None,ph_pm=None,h2s_present=False):
    """Deterministic threshold alerts. Targets: DO>5 safe, <4.5 growth slows, <3 acute;
    NH3-N toxic >~0.05; alkalinity ~100-160; daily pH swing >1.0 is a problem."""
    alerts=[]
    if do_mg_l is not None:
        if not math.isfinite(do_mg_l): alerts.append("DO sensor invalid: aerators ON, check probe")
        elif do_mg_l<3.0: alerts.append("DO acute (<3.0): aerate now, bank crowding risk")
        elif do_mg_l<4.5: alerts.append("DO low (<4.5): growth/disease risk, pre-aerate")
    if nh3_mg_l is not None and nh3_mg_l>0.05: alerts.append("NH3-N >0.05 mg/L toxic: cut feed, exchange water")
    if tan_mg_l is not None and tan_mg_l>1.0: alerts.append("TAN high: check NH3 with pH/temp, cut feed")
    if no2_n_mg_l is not None and no2_n_mg_l>0.5: alerts.append("NO2-N elevated: brown-blood risk even if DO fine")
    if alkalinity_mg_l is not None and not 100<=alkalinity_mg_l<=160:
        alerts.append("Alkalinity outside 100-160 mg/L CaCO3: pH swing / failed molt risk")
    if ph_am is not None and ph_pm is not None and abs(ph_pm-ph_am)>1.0:
        alerts.append("Daily pH swing >1.0 unit")
    if h2s_present: alerts.append("H2S in sludge: do not stir bottom, aerate gently")
    return alerts
def pond_status(store,pond_id): return {"pond_id":pond_id,"records":store.count(pond_id=pond_id),
    "note":"local Pi view; cloud DB is primary after sync"}
def daily_brief(store,weather=None):
    return {"weather":weather or weather_stub(),"pending_sync":len(store.pending()),
            "reminders":["dawn transect","feed tray check","mortality count","costs logged?"]}
def weather_stub(): return {"source":"stub","note":"wire public forecast API; cache last good response on Pi"}
def camera_snapshot_stub(path="/tmp/pond.jpg"): return {"source":"stub","path":path,"note":"wire Pi camera; snapshots append-only, never overwrite"}
def aerator_failsafe(do_mg_l,threshold=4.0,off_threshold=4.5,was_on=False,
                     reading_ts=None,now=None,max_age_s=900):
    """Deterministic local rule. Never cloud-dependent. Fails ON on invalid/stale
    readings; hysteresis (on <threshold, off >off_threshold) stops relay chatter.
    Additive only: this never grants automated shutoff authority over manual override."""
    invalid = do_mg_l is None or (isinstance(do_mg_l,float) and not math.isfinite(do_mg_l))
    stale = reading_ts is not None and ((now or time.time())-reading_ts) > max_age_s
    if invalid or stale:
        return {"aerator":"on","aerators_on":True,"blocked_off":True,"source":"local_fail_safe",
                "alert":"invalid/stale DO reading: aerators ON, check probe"}
    on = do_mg_l < threshold or (was_on and do_mg_l <= off_threshold)
    return {"aerator":"on" if on else "auto","aerators_on":on,"blocked_off":on,
            "source":"local_fail_safe","do_mg_l":do_mg_l,"threshold":threshold,"off_threshold":off_threshold}
