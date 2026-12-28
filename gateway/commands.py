"""Muse Gadgets custom command stubs + weather/camera/daily brief stubs.
Register these names with the Linux Device SDK; bodies are local-first."""
COMMANDS=["pond_status","dawn_risk","log_round","log_transect","aerator_status","daily_brief","record_reminders"]
def pond_status(store,pond_id): return {"pond_id":pond_id,"records":store.count(),"note":"local Pi view; cloud DB is primary after sync"}
def daily_brief(store,weather=None):
    return {"weather":weather or weather_stub(),"pending_sync":len(store.pending()),
            "reminders":["dawn transect","feed tray check","mortality count","costs logged?"]}
def weather_stub(): return {"source":"stub","note":"wire public forecast API; cache last good response on Pi"}
def camera_snapshot_stub(path="/tmp/pond.jpg"): return {"source":"stub","path":path,"note":"wire Pi camera; snapshots append-only, never overwrite"}
def aerator_failsafe(do_mg_l,threshold=4.0):
    """Deterministic local rule. Never cloud-dependent."""
    return {"aerator":"on" if do_mg_l<threshold else "auto","blocked_off":do_mg_l<threshold}
