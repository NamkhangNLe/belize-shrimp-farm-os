"""CLI ingestion: python -m gateway.cli --db farm.db add rounds '{"do":3.6}' --pond P1"""
import argparse,json
from .store import Store
KINDS=["rounds","transect","feed","samples","costs","interventions","harvest"]
def main():
    p=argparse.ArgumentParser(); p.add_argument("--db",default="farm.db")
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add"); a.add_argument("kind",choices=KINDS); a.add_argument("payload")
    a.add_argument("--pond"); a.add_argument("--observer"); a.add_argument("--source",default="phone")
    a.add_argument("--idempotency-key")
    sub.add_parser("pending"); e=sub.add_parser("export"); e.add_argument("path")
    ec=sub.add_parser("export-csv"); ec.add_argument("path")
    co=sub.add_parser("correct"); co.add_argument("original_key"); co.add_argument("payload")
    sub.add_parser("dead-letter"); rp=sub.add_parser("replay"); rp.add_argument("key")
    sub.add_parser("verify"); b=sub.add_parser("backup"); b.add_argument("path")
    args=p.parse_args(); store=Store(args.db)
    if args.cmd=="add": print(json.dumps(store.append(args.kind,json.loads(args.payload),pond_id=args.pond,observer=args.observer,source=args.source,idempotency_key=args.idempotency_key)))
    elif args.cmd=="pending": print(json.dumps(store.pending(),default=str))
    elif args.cmd=="export": print(store.export_json(args.path))
    elif args.cmd=="verify": print(json.dumps({"bad_checksums":store.verify_checksums(),"records":store.count()}))
    elif args.cmd=="backup": print(store.backup(args.path))
    elif args.cmd=="export-csv": print(store.export_csv(args.path))
    elif args.cmd=="correct": print(json.dumps(store.correct(args.original_key,json.loads(args.payload))))
    elif args.cmd=="dead-letter": print(json.dumps(store.dead_letters(),default=str))
    elif args.cmd=="replay": print(json.dumps({"replayed":store.replay_dead_letter(args.key)}))
if __name__=="__main__": main()
