"""Append-only SQLite store. No data loss: WAL, full-row checksums, versions, dead-letter."""
import sqlite3, json, hashlib, uuid, time, os, csv, tempfile
SCHEMA="""
CREATE TABLE IF NOT EXISTS records(
 id TEXT PRIMARY KEY, idempotency_key TEXT UNIQUE NOT NULL, kind TEXT NOT NULL,
 pond_id TEXT, ts TEXT NOT NULL, observer TEXT, source TEXT NOT NULL,
 payload TEXT NOT NULL, checksum TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1,
 supersedes TEXT, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS outbox(
 idempotency_key TEXT PRIMARY KEY, status TEXT NOT NULL DEFAULT 'pending',
 attempts INTEGER NOT NULL DEFAULT 0, last_error TEXT, next_retry REAL NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS dead_letter(
 idempotency_key TEXT PRIMARY KEY, error TEXT, moved_at REAL NOT NULL);
CREATE INDEX IF NOT EXISTS idx_records_pond_kind_ts ON records(pond_id,kind,ts);
CREATE INDEX IF NOT EXISTS idx_outbox_status_retry ON outbox(status,next_retry);
CREATE TRIGGER IF NOT EXISTS no_update_records BEFORE UPDATE ON records
 BEGIN SELECT RAISE(ABORT,'append-only: corrections are new versions'); END;
CREATE TRIGGER IF NOT EXISTS no_delete_records BEFORE DELETE ON records
 BEGIN SELECT RAISE(ABORT,'append-only: never delete originals'); END;
"""
class IdempotencyConflict(ValueError): pass
def row_checksum(kind,pond_id,ts,observer,source,payload,version,supersedes):
    canon={"kind":kind,"pond_id":pond_id,"ts":ts,"observer":observer,"source":source,
           "payload":payload,"version":version,"supersedes":supersedes}
    return hashlib.sha256(json.dumps(canon,sort_keys=True).encode()).hexdigest()
def checksum(payload):  # legacy helper, payload-only; new records use row_checksum
    return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
class Store:
    def __init__(self,path):
        self.path=path; self.db=sqlite3.connect(path,timeout=30); self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL"); self.db.execute("PRAGMA synchronous=FULL")
        self.db.execute("PRAGMA busy_timeout=30000")
        self.db.executescript(SCHEMA); self.db.commit()
    def append(self,kind,payload,pond_id=None,ts=None,observer=None,source="phone",idempotency_key=None,supersedes=None,version=1):
        key=idempotency_key or str(uuid.uuid4())
        ts_supplied=ts is not None
        ts=ts or time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
        cs=row_checksum(kind,pond_id,ts,observer,source,payload,version,supersedes)
        row=self.db.execute("SELECT * FROM records WHERE idempotency_key=?",(key,)).fetchone()
        if row:
            # Same key + same content = duplicate. Compare every field explicitly;
            # ts only when caller supplied it (auto-ts differs on a legit retry).
            # A reused key for another pond/observer/source/version is a conflict,
            # never a silent duplicate that drops that pond's record.
            same=(row["kind"]==kind and row["pond_id"]==pond_id
                  and row["observer"]==observer and row["source"]==source
                  and json.loads(row["payload"])==payload
                  and row["version"]==version and row["supersedes"]==supersedes
                  and (not ts_supplied or row["ts"]==ts))
            if same:
                return {"id":row["id"],"idempotency_key":key,"duplicate":True}
            raise IdempotencyConflict(f"idempotency_key {key!r} already used with different content")
        rid=str(uuid.uuid4())
        with self.db:
            self.db.execute("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
              (rid,key,kind,pond_id,ts,observer,source,json.dumps(payload,sort_keys=True),cs,version,supersedes,time.time()))
            self.db.execute("INSERT OR IGNORE INTO outbox(idempotency_key) VALUES (?)",(key,))
        return {"id":rid,"idempotency_key":key,"duplicate":False,"checksum":cs}
    def correct(self,original_key,payload,allow_branch=False,**kw):
        row=self.db.execute("SELECT * FROM records WHERE idempotency_key=?",(original_key,)).fetchone()
        if not row: raise KeyError(original_key)
        if not allow_branch and self.db.execute("SELECT 1 FROM records WHERE supersedes=?",(original_key,)).fetchone():
            raise ValueError(f"{original_key!r} already corrected; correct the latest version or allow_branch=True")
        return self.append(row["kind"],payload,pond_id=kw.get("pond_id",row["pond_id"]),
            ts=kw.get("ts",row["ts"]),observer=kw.get("observer",row["observer"]),
            source=kw.get("source","correction"),supersedes=original_key,version=row["version"]+1,
            idempotency_key=kw.get("idempotency_key"))
    def pending(self,now=None):
        now=now or time.time()
        return [dict(r) for r in self.db.execute(
          "SELECT r.* FROM records r JOIN outbox o USING(idempotency_key) WHERE o.status='pending' AND o.next_retry<=? ORDER BY r.created_at",(now,))]
    def mark_synced(self,key):
        with self.db: self.db.execute("UPDATE outbox SET status='synced' WHERE idempotency_key=?",(key,))
    def mark_failed(self,key,error,max_attempts=5,now=None):
        now=now or time.time()
        row=self.db.execute("SELECT attempts FROM outbox WHERE idempotency_key=?",(key,)).fetchone()
        attempts=(row["attempts"] if row else 0)+1
        with self.db:
            if attempts>=max_attempts:
                self.db.execute("UPDATE outbox SET status='dead',attempts=?,last_error=? WHERE idempotency_key=?",(attempts,error,key))
                self.db.execute("INSERT OR REPLACE INTO dead_letter VALUES (?,?,?)",(key,error,now))
            else:
                self.db.execute("UPDATE outbox SET attempts=?,last_error=?,next_retry=? WHERE idempotency_key=?",
                                (attempts,error,now+min(3600,2**attempts*30),key))
        return attempts
    def dead_letters(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM dead_letter ORDER BY moved_at")]
    def replay_dead_letter(self,key):
        with self.db:
            self.db.execute("DELETE FROM dead_letter WHERE idempotency_key=?",(key,))
            cur=self.db.execute("UPDATE outbox SET status='pending',attempts=0,next_retry=0 WHERE idempotency_key=?",(key,))
        return cur.rowcount>0
    def verify_checksums(self):
        bad=[]
        for r in self.db.execute("SELECT * FROM records"):
            expect=row_checksum(r["kind"],r["pond_id"],r["ts"],r["observer"],r["source"],
                                json.loads(r["payload"]),r["version"],r["supersedes"])
            # Legacy payload-only checksums (pre-audit records) also accepted.
            if expect!=r["checksum"] and checksum(json.loads(r["payload"]))!=r["checksum"]:
                bad.append(r["idempotency_key"])
        return bad
    def _atomic_write(self,path,write_fn):
        d=os.path.dirname(os.path.abspath(path)); fd,tmp=tempfile.mkstemp(dir=d)
        try:
            with os.fdopen(fd,"w",newline="") as f: write_fn(f); f.flush(); os.fsync(f.fileno())
            os.replace(tmp,path)
        except BaseException:
            if os.path.exists(tmp): os.unlink(tmp)
            raise
    def export_json(self,path):
        rows=[dict(r) for r in self.db.execute("SELECT * FROM records ORDER BY created_at")]
        for r in rows: r["payload"]=json.loads(r["payload"])
        self._atomic_write(path,lambda f: f.write(json.dumps(rows,indent=2))); return len(rows)
    def export_csv(self,path):
        rows=[dict(r) for r in self.db.execute("SELECT * FROM records ORDER BY created_at")]
        fields=["id","idempotency_key","kind","pond_id","ts","observer","source","payload","checksum","version","supersedes","created_at"]
        def write(f):
            wtr=csv.DictWriter(f,fieldnames=fields); wtr.writeheader(); wtr.writerows(rows)
        self._atomic_write(path,write); return len(rows)
    def backup(self,path):
        # Online backup API: consistent snapshot incl. WAL contents. Never copyfile a live WAL DB.
        dest=sqlite3.connect(path)
        try: self.db.backup(dest)
        finally: dest.close()
        return path
    def count(self,pond_id=None):
        if pond_id is None: return self.db.execute("SELECT COUNT(*) c FROM records").fetchone()["c"]
        return self.db.execute("SELECT COUNT(*) c FROM records WHERE pond_id=?",(pond_id,)).fetchone()["c"]

    def close(self): self.db.close()
