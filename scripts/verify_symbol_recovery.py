"""Independent comparison of every recovered alias quote with raw archive cells."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal
import hashlib
import io
from itertools import groupby
import json
from pathlib import Path
import sqlite3

ROOT=Path(__file__).resolve().parents[1]


def day(value):
    for fmt in ('%Y-%m-%d','%d-%b-%Y','%d-%b-%y'):
        try:return datetime.strptime(value,fmt).date().isoformat()
        except ValueError:pass
    raise ValueError('Unrecognised archive date')


def numeric(value):
    return None if value is None or str(value).strip() in ('','-','.','N/A') else Decimal(str(value).strip())


def verify(root):
    import zipfile
    c=sqlite3.connect((Path(root)/'market.sqlite3').resolve().as_uri()+'?mode=ro',uri=True)
    errors=[];checked=0;sources_checked=0
    changes={r[0]:json.loads(r[1]) for r in c.execute('SELECT change_id,metadata FROM symbol_changes')}
    rows=c.execute("SELECT sha,series_id,session,payload FROM observations WHERE json_extract(payload,'$.identity_status')='official_symbol_link_economic_continuity_unverified' ORDER BY sha,series_id,session")
    try:
        for sha,group in groupby(rows,key=lambda r:r[0]):
            group=list(group);source=c.execute('SELECT path FROM sources WHERE sha=?',(sha,)).fetchone()
            if not source:errors.append(dict(source=sha,error='Missing source'));continue
            body=Path(source[0]).read_bytes()
            if hashlib.sha256(body).hexdigest()!=sha:errors.append(dict(source=sha,error='Raw checksum mismatch'));continue
            wanted={json.loads(r[3])['raw_symbol'] for r in group};raw_values={}
            with zipfile.ZipFile(io.BytesIO(body)) as z:
                csvs=[n for n in z.namelist() if n.lower().endswith('.csv')]
                if len(csvs)!=1:raise ValueError('Unexpected source archive layout')
                with z.open(csvs[0]) as handle:
                    for r in csv.DictReader(io.TextIOWrapper(handle,encoding='utf-8-sig',newline='')):
                        r={k.strip():v.strip() for k,v in r.items() if k is not None and v is not None}
                        symbol=r.get('SYMBOL') or r.get('TckrSymb')
                        if symbol not in wanted:continue
                        modern='TradDt' in r
                        session=day(r['TradDt'] if modern else r['TIMESTAMP']);series=r.get('SctySrs') or r.get('SERIES')
                        fields=('OpnPric','HghPric','LwPric','ClsPric','TtlTradgVol','PrvsClsgPric') if modern else ('OPEN','HIGH','LOW','CLOSE','TOTTRDQTY','PREVCLOSE')
                        raw_values[(symbol,session,series)]=[numeric(r.get(f)) for f in fields]
            sources_checked+=1
            for _,sid,session,payload in group:
                p=json.loads(payload);key=(p['raw_symbol'],session,p['trading_series'])
                expected=raw_values.get(key)
                actual=[numeric(p.get(f)) for f in ('open','high','low','close','volume','previous_close')]
                if expected is None or actual!=expected or numeric(p['value'])!=expected[3]:
                    errors.append(dict(series_id=sid,session=session,error='Raw cell disagreement',source=sha))
                chain=[changes[k] for k in p['identity_change_ids']]
                valid=bool(chain) and chain[0]['new']==sid.split(':',1)[1] and chain[-1]['old']==p['raw_symbol']
                valid=valid and all(session<event['effective'] for event in chain)
                valid=valid and all(a['old']==b['new'] and b['effective']<a['effective'] for a,b in zip(chain,chain[1:]))
                earlier=[e['effective'] for e in changes.values() if e['new']==p['raw_symbol'] and e['effective']<chain[-1]['effective']]
                if earlier:valid=valid and session>=max(earlier)
                if not valid:errors.append(dict(series_id=sid,session=session,error='Dated symbol-chain disagreement'))
                checked+=1
    finally:c.close()
    return dict(status='PASSED' if not errors else 'FAILED',raw_source_archives_checked=sources_checked,
                recovered_observations_checked=checked,errors=errors,
                scope='Raw OHLCV/previous-close cells and dated symbol links only; not economic continuity or adjusted-return certification.')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT/'data/public_collection')
    p.add_argument('--output',type=Path,default=ROOT/'outputs/symbol-history-v1/raw_recovery_verification.json')
    a=p.parse_args();result=verify(a.root);a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    if result['errors']:raise SystemExit(2)


if __name__=='__main__':main()
