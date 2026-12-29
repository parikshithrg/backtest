"""Replay reviewed public issuer/stock split captures, preserving all raw quotes."""
import argparse,json,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import DatasetStore,atomic_json,immutable_write,encoded,digest
from backtests.public_collection import Warehouse
from backtests.nse_split_evidence import split_evidence
PINS={2009:'e4430b0e73dcce067ad8dc977506c0eda11e9628ee1331d1dd3048754cfc1ee2',2010:'cb5a66505837a8623f354e057089b06b66b2dce5141d3d75250265b20fc52a74',2011:'86d939da2e0f57c5e33072e3a2dd86473780a59b020961d24093ae803f852042'}
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--inputs',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();store=DatasetStore(ROOT/'data/public_collection/identity_research')
 reports=[r for r in json.loads((a.inputs/'captures.json').read_text()) if 'capture' in r and 'error' not in r];probes=json.loads((a.inputs/'action_probe.json').read_text());sources=[]
 for report in reports:
  cap=report['capture'];body=store.read_capture(cap)
  if digest(body)!=PINS[report['year']] or not body.startswith(b'%PDF-'):raise ValueError('Unreviewed issuer report')
  sources.append(cap)
 if {r['year'] for r in reports}!={2009,2010,2011}:raise ValueError('Missing reviewed report')
 for probe in probes:
  if 'capture' in probe:sources.append(probe['capture'])
 native=next(p for p in probes if p.get('symbol')=='HSCL')['capture'];rows=json.loads(store.read_capture(native))
 if not isinstance(rows,list) or len(rows)!=1:raise ValueError('Ambiguous action reply')
 event=split_evidence(rows[0],symbol='HSCL',isin='INE019C01026');event['source_sha256']=native['sha256']
 data=dict(schema='dated-issuer-identity-and-action-evidence-v1',symbol='HSCL',old_issuer_name='Himadri Chemicals & Industries Limited',historical_nse_symbol='HCIL',bse_code='500184',
  old_isin='INE019C01018',new_isin='INE019C01026',old_isin_anchors=[dict(as_of='2009-03-31',year=2009,pdf_page=67,printed_page=65,source_sha256=PINS[2009]),dict(as_of='2010-03-31',year=2010,pdf_page=37,printed_page=69,source_sha256=PINS[2010])],
  listing_code_anchors=[dict(year=2009,pdf_page=65,printed_page=63,source_sha256=PINS[2009]),dict(year=2011,pdf_page=65,printed_page=64,source_sha256=PINS[2011])],
  new_isin_anchor=dict(year=2011,pdf_pages=[50,68],printed_pages=[49,67],source_sha256=PINS[2011]),split=event,
  empty_legacy_symbol_response_is_absence_proof=False,raw_isin_backfilled=False,raw_prices_changed=False,earlier_continuity_certified=False,ordinary_gaps_closed=0,execution_admitted=False)
 w=Warehouse(ROOT/'data/public_collection')
 try:
  observed=[]
  for sid in ['NSE:HSCL','BSE:500184']:
   for day,sha,value,payload,payload_hash in w.db.execute('SELECT session,sha,value,payload,payload_hash FROM observations WHERE series_id=? AND session BETWEEN ? AND ? ORDER BY session,sha',(sid,'2010-11-01','2010-11-12')):
    raw=json.loads(payload);observed.append(dict(series_id=sid,session=day,value=value,source_sha256=sha,raw_symbol=raw.get('raw_symbol'),raw_isin=raw.get('raw_isin'),previous_close=raw.get('previous_close'),payload_hash=payload_hash))
  data['observed_boundary_quotes']=observed;data['supersedes_evidence_id']='b8329be94d0f710dbef2db219d59e6db2a4bab31f3e7b898958695dcfa616445';data['revision_reason']='Use the native stored payload hash; superseded evidence used newline-terminated derived JSON hashes under that field name';data['evidence_id']=digest(encoded(data))
  immutable_write(a.output/'evidence-v2.json',encoded(data))
  with w.db:
   for cap in sources:w.source(cap,path=store.object_path(cap['sha256']))
  immutable_write(w.root/'identity_evidence/himadri_split_identity_2010_20261203_v2.json',encoded(data));atomic_json(w.root/'coverage.json',w.summary())
 finally:w.db.close()
 print(json.dumps(dict(evidence_id=data['evidence_id'],native_report_sources=len(reports),native_action_responses=len([x for x in probes if 'capture' in x]),ex_date=event['ex_date'],record_date=event['record_date'],boundary_quotes=len(observed),new_prices=0),indent=2))
if __name__=='__main__':main()
