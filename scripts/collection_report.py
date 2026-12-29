"""Read collection coverage, export all source versions or verify raw-source hashes."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.collection_reader import read_report,connect,export_csv
from backtests.data_store import immutable_write


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT/'data/public_collection')
    p.add_argument('--export',dest='series_id');p.add_argument('--output',type=Path)
    p.add_argument('--verify',action='store_true')
    args=p.parse_args()
    if args.series_id:
        if not args.output:p.error('--export requires --output')
        immutable_write(args.output,export_csv(args.root,args.series_id));print(args.output);return
    if args.verify:
        c=connect(args.root);errors=[];checked=0;payloads=0
        try:
            check=c.execute('PRAGMA quick_check').fetchone()[0]
            if check!='ok':errors.append(dict(kind='sqlite_integrity',detail=check))
            missing=c.execute('SELECT COUNT(*) FROM observations o LEFT JOIN sources s ON o.sha=s.sha WHERE s.sha IS NULL').fetchone()[0]
            if missing:errors.append(dict(kind='missing_source_reference',count=missing))
            for sha,path in c.execute('SELECT sha,path FROM sources'):
                try:
                    body=Path(path).read_bytes()
                    if hashlib.sha256(body).hexdigest()!=sha:errors.append(dict(kind='source_checksum',path=path))
                except OSError as e:errors.append(dict(kind='source_unavailable',path=path,error=str(e)))
                checked+=1
            for expected,payload in c.execute('SELECT payload_hash,payload FROM observations'):
                if hashlib.sha256(payload.encode()).hexdigest()!=expected:errors.append(dict(kind='stored_payload_checksum',row=payloads))
                payloads+=1
            result=dict(kind='collection_storage_integrity_check_not_price_accuracy_certification',
                        source_payloads_checked=checked,observation_payloads_checked=payloads,errors=errors,
                        status='PASSED' if not errors else 'FAILED')
            if args.output:args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n')
            print(json.dumps(result,indent=2))
            if errors:raise SystemExit(2)
        finally:c.close()
        return
    print(json.dumps(read_report(args.root),indent=2))


if __name__=='__main__':main()
