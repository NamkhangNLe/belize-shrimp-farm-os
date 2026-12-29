import sys,os,json,tempfile,sqlite3
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
from gateway.store import Store
from gateway.sync import SyncClient
from gateway.commands import aerator_failsafe,daily_brief
from ml.models import *
def tmp(): return os.path.join(tempfile.mkdtemp(),"farm.db")
def test_append_idempotent_no_loss():
    s=Store(tmp()); a=s.append("rounds",{"x":1},idempotency_key="k1")
    b=s.append("rounds",{"x":1},idempotency_key="k1")
    assert not a["duplicate"] and b["duplicate"] and s.count()==1
def test_append_only_triggers():
    s=Store(tmp()); s.append("rounds",{"x":1},idempotency_key="k1")
    for sql in ["UPDATE records SET kind='y'","DELETE FROM records"]:
        try: s.db.execute(sql); s.db.commit(); assert False
        except sqlite3.Error: s.db.rollback()
    c=s.correct("k1",{"x":2}); assert s.count()==2  # correction = new version, original kept
def test_offline_queue_duplicate_sync_deadletter():
    s=Store(tmp()); s.append("feed",{"kg":10},idempotency_key="k1")
    seen=[]
    def ok(body): seen.append(body["idempotency_key"]); return {"ok":True}
    assert SyncClient(s,ok).push_pending()["sent"]==1
    assert SyncClient(s,ok).push_pending()["sent"]==0  # duplicate sync sends nothing
    s.append("feed",{"kg":5},idempotency_key="k2")
    def fail(body): raise RuntimeError("offline")
    for i in range(5): SyncClient(s,fail,max_attempts=5).push_pending(now=10**10+i*10000)
    assert s.db.execute("SELECT COUNT(*) c FROM dead_letter").fetchone()["c"]==1
    assert s.count()==2  # dead-letter never deletes record
def test_crash_recovery_checksums_backup_export():
    path=tmp(); s=Store(path); s.append("transect",{"do":3.6},idempotency_key="k1")
    s.db.close(); s2=Store(path)  # reopen = crash recovery via WAL
    assert s2.count()==1 and s2.verify_checksums()==[] and len(s2.pending())==1
    out=path+".json"; assert s2.export_json(out)==1 and json.load(open(out))[0]["payload"]["do"]==3.6
    assert os.path.exists(s2.backup(path+".bak"))
def test_ml():
    assert bayesian_calibration([])["state"]=="collecting"
    c=bayesian_calibration([0.83]); assert 0.83<c["factor"]<1.0  # shrunk to prior
    b=biomass_filter([(6.7,0.4)],6.5); assert b["ci90_kg"][0]<b["kg"]<b["ci90_kg"][1]
    near=gp_do([(0.1,0.5,5.8)],(0.1,0.5)); far=gp_do([(0.1,0.5,5.8)],(0.95,0.95))
    assert far["sd"]>near["sd"] and 0<=far["p_below_4"]<=1
    assert conformal_interval(100,[5,-8,3])["hi"]>100
    assert economics_bet(300,20,80,6.0,1000)["decision"]=="test_small"
    assert economics_bet(300,20,80,6.0,100)["decision"]=="skip_cash"
    assert demo()["synthetic"] is True
def test_failsafe_brief():
    assert aerator_failsafe(3.6)["blocked_off"] is True
    assert daily_brief(Store(tmp()))["pending_sync"]==0

def test_audit_p0_regressions():
    import math, time
    from gateway.store import IdempotencyConflict
    from gateway.commands import aerator_failsafe as af, water_quality_alerts, pond_status
    path=tmp(); s=Store(path); s.append("feed",{"kg":10},pond_id="P1",idempotency_key="dup",observer="dad")
    # idempotency conflict raises, identical duplicate ok
    try: s.append("feed",{"kg":999},pond_id="P1",idempotency_key="dup"); assert False
    except IdempotencyConflict: pass
    # backup actually readable with records (WAL)
    bak=path+".bak"; s.backup(bak)
    assert sqlite3.connect(bak).execute("SELECT COUNT(*) FROM records").fetchone()[0]==1
    # sync carries id + supersedes; correction preserves observer/ts, no branching
    c=s.correct("dup",{"kg":11}); bodies=[]
    SyncClient(s,lambda b: bodies.append(b) or {"ok":True}).push_pending()
    corr=[b for b in bodies if b["version"]==2][0]
    assert corr["supersedes"]=="dup" and corr["id"] and corr["observer"]=="dad"
    try: s.correct("dup",{"kg":12}); assert False
    except ValueError: pass
    # full-row checksum catches metadata tamper
    s.db.execute("DROP TRIGGER no_update_records"); s.db.execute("UPDATE records SET pond_id='WRONG' WHERE idempotency_key='dup'"); s.db.commit()
    assert "dup" in s.verify_checksums()
    # aerator fails ON: NaN/None/stale; hysteresis holds on until >4.5
    assert af(float("nan"))["aerators_on"] and af(None)["blocked_off"]
    assert af(6.0,reading_ts=time.time()-10000)["aerators_on"]
    assert af(4.2,was_on=True)["aerators_on"] and not af(4.2,was_on=False)["aerators_on"]
    assert not af(4.6,was_on=True)["aerators_on"]
    assert pond_status(s,"P1")["records"]>=1 and pond_status(s,"ZZZ")["records"]==0
    assert water_quality_alerts(nh3_mg_l=0.2,alkalinity_mg_l=50,ph_am=7.0,ph_pm=8.5)
    # csv export + dead-letter replay
    assert s.export_csv(path+".csv")>=1
    s.append("feed",{"kg":1},idempotency_key="k9")
    for i in range(5): SyncClient(s,lambda b: (_ for _ in ()).throw(RuntimeError("x"))).push_pending(now=10**10+i*10000)
    assert s.dead_letters() and s.replay_dead_letter("k9")
    # ml honesty
    assert bayesian_calibration([1.0])["state"]=="collecting"
    assert bayesian_calibration([1.0])["ci90"][1]-bayesian_calibration([1.0])["ci90"][0]>0.2
    assert conformal_interval(100,[5,-8,3])["state"]=="collecting"
    assert biomass_filter([(6.7,0.4)],6.5)["kg"]>biomass_filter([(6.7,0.4)],6.5)["median_kg"]

def test_review_regressions():
    import time
    from gateway.store import IdempotencyConflict
    from gateway.commands import aerator_failsafe as af, water_quality_alerts
    # reused key, same payload/kind, different pond = conflict, P2 not dropped silently
    s=Store(tmp()); s.append("feed",{"kg":10},pond_id="P1",idempotency_key="k1")
    try: s.append("feed",{"kg":10},pond_id="P2",idempotency_key="k1"); assert False
    except IdempotencyConflict: pass
    assert s.count()==1
    # exact retry (auto-ts) still duplicate; differing observer/source also conflict
    assert s.append("feed",{"kg":10},pond_id="P1",idempotency_key="k1")["duplicate"]
    for kw in ({"observer":"x"},{"source":"sms"}):
        try: s.append("feed",{"kg":10},pond_id="P1",idempotency_key="k1",**kw); assert False
        except IdempotencyConflict: pass
    # bad types / future ts fail ON
    assert af("err")["aerators_on"] and af(True)["aerators_on"]
    assert af(6.0,reading_ts=time.time()+3600)["aerators_on"]
    assert af(6.0,reading_ts="err")["aerators_on"]
    assert water_quality_alerts(do_mg_l="err")
    # conformal alpha-aware min n; biomass variance guards
    assert conformal_interval(100,[1]*10,alpha=0.05)["state"]=="collecting"
    assert conformal_interval(100,[1]*19,alpha=0.05)["state"]=="conformal"
    assert conformal_interval(100,[1]*9,alpha=0.1)["state"]=="conformal"
    for bad in ([(6.7,0)],[(6.7,-1)],[(float("nan"),0.4)]):
        try: biomass_filter(bad,6.5); assert False
        except ValueError: pass
    try: biomass_filter([(6.7,0.4)],6.5,prior_var=0); assert False
    except ValueError: pass
    s.close()
