"""Sync client: idempotent push, retry, dead-letter. Transport injected for tests."""
import json
class SyncClient:
    def __init__(self,store,transport,max_attempts=5):
        self.store=store; self.transport=transport; self.max_attempts=max_attempts
    def push_pending(self,now=None):
        sent=failed=0
        for rec in self.store.pending(now=now):
            body={"id":rec["id"],"supersedes":rec["supersedes"],"idempotency_key":rec["idempotency_key"],"kind":rec["kind"],"pond_id":rec["pond_id"],
                  "ts":rec["ts"],"observer":rec["observer"],"source":rec["source"],
                  "payload":json.loads(rec["payload"]),"checksum":rec["checksum"],"version":rec["version"]}
            try:
                resp=self.transport(body)
                if resp.get("ok") or resp.get("duplicate"):
                    self.store.mark_synced(rec["idempotency_key"]); sent+=1
                else: raise RuntimeError(str(resp))
            except Exception as e:
                self.store.mark_failed(rec["idempotency_key"],str(e),self.max_attempts,now=now); failed+=1
        return {"sent":sent,"failed":failed}
