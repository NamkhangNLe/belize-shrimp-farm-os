"""Append-only SQLite store. No data loss: WAL, checksums, versions, dead-letter."""
import sqlite3, json, hashlib, uuid, time, shutil, os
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
CREATE TRIGGER IF NOT EXISTS no_update_records BEFORE UPDATE ON records
 BEGIN SELECT RAISE(ABORT,'append-only: corrections are new versions'); END;
CREATE TRIGGER IF NOT EXISTS no_delete_records BEFORE DELETE ON records
 BEGIN SELECT RAISE(ABORT,'append-only: never delete originals'); END;
"""
def checksum(payload): return hashlib.sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()
class Store:
    def __init__(self,path):
        self.path=path; self.db=sqlite3.connect(path); self.db.row_factory=sqlite3.Row
        self.db.execute("PRAGMA journal_mode=WAL"); self.db.execute("PRAGMA synchronous=FULL")
        self.db.executescript(SCHEMA); self.db.commit()
    def append(self,kind,payload,pond_id=None,ts=None,observer=None,source="phone",idempotency_key=None,supersedes=None,version=1):
        key=idempotency_key or str(uuid.uuid4()); ts=ts or time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
        cur=self.db.execute("SELECT id FROM records WHERE idempotency_key=?",(key,))
        row=cur.fetchone()
        if row: return {"id":row["id"],"idempotency_key":key,"duplicate":True}
        rid=str(uuid.uuid4())
        with self.db:
            self.db.execute("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
              (rid,key,kind,pond_id,ts,observer,source,json.dumps(payload,sort_keys=True),checksum(payload),version,supersedes,time.time()))
            self.db.execute("INSERT OR IGNORE INTO outbox(idempotency_key) VALUES (?)",(key,))
        return {"id":rid,"idempotency_key":key,"duplicate":False,"checksum":checksum(payload)}
    def correct(self,original_key,payload,**kw):
        row=self.db.execute("SELECT * FROM records WHERE idempotency_key=?",(original_key,)).fetchone()
        if not row: raise KeyError(original_key)
        return self.append(row["kind"],payload,pond_id=row["pond_id"],observer=kw.get("observer"),source=kw.get("source","correction"),supersedes=original_key,version=row["version"]+1)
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
    def verify_checksums(self):
        bad=[]
        for r in self.db.execute("SELECT * FROM records"):
            if checksum(json.loads(r["payload"]))!=r["checksum"]: bad.append(r["idempotency_key"])
        return bad
    def export_json(self,path):
        rows=[dict(r) for r in self.db.execute("SELECT * FROM records ORDER BY created_at")]
        for r in rows: r["payload"]=json.loads(r["payload"])
        pathlib_write(path,json.dumps(rows,indent=2)); return len(rows)
    def backup(self,path):
        self.db.commit(); shutil.copyfile(self.path,path); return path
    def count(self): return self.db.execute("SELECT COUNT(*) c FROM records").fetchone()["c"]
def pathlib_write(path,text):
    with open(path,"w") as f: f.write(text)
