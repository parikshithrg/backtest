"""Audit native declared terms for the original matched-boundary queue.

Chronology and literal unit terms are field capabilities, not implementation,
settlement, historical knowledge time or economic-continuity certificates.
"""
import csv,io,json,sqlite3,zipfile
from collections import Counter
from datetime import datetime,date
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from .boundary_direct_evidence import explicit_terms,case_id
from .bulk_action_evidence import event_date
from .data_store import digest,encoded,immutable_write


def classify_terms(case,events):
 left=date.fromisoformat(case['previous_native_date']);right=date.fromisoformat(case['new_native_date'])
 if left>=right:raise ValueError('Invalid native boundary')
 if not events:raise ValueError('No event evidence')
 kinds={};records=[]
 for e in events:
  row=e['raw_api_row'];d=event_date(row.get('exDate'))
  if e.get('native_row_verified') is not True:raise ValueError('Unverified native event')
  if row.get('symbol')!=case['symbol'] or not left.isoformat()<d<=right.isoformat():raise ValueError('Outside exact issuer/boundary interval')
  terms=explicit_terms(row.get('subject'));records.append({**e,'ex_date':d,'explicit_terms':terms})
  for t in terms:
   if t['kind']=='split':v=Fraction(Decimal(t['old_face_value_inr']))/Fraction(Decimal(t['new_face_value_inr']))
   elif t['kind']=='bonus':v=Fraction(t['declared_bonus_units'],t['existing_units'])
   else:continue
   kinds.setdefault(t['kind'],set()).add(v)
 conflict=any(len(v)>1 for v in kinds.values());compound='bonus' in kinds and 'split' in kinds
 declared=next(iter(kinds['split'])) if len(kinds.get('split',[]))==1 else None
 state='REVIEW_CONFLICTING_DECLARED_TERMS' if conflict else 'REVIEW_COMPOUND_BONUS_DENOMINATION' if compound else 'DECLARED_SPLIT_TERMS_AND_NATIVE_BOUNDARY_VERIFIED' if declared else 'REVIEW_UNPARSED_UNIT_TERMS'
 return dict(schema='matched-boundary-terms-v1',case_id=case_id(case),symbol=case['symbol'],original_case=case,state=state,event_records=records,declared_split_units_per_old_unit=None if declared is None else dict(numerator=declared.numerator,denominator=declared.denominator),canonical_combined_units_per_old_unit=None,compound_sequence_requires_primary_basis=compound,whole_old_unit_fraction_possible=declared.denominator>1 if declared else None,primary_implementation_check='REVIEW',settlement_credit_listing_check='REVIEW',historical_known_time_check='REVIEW',economic_continuity_certified=False,source_dates_shifted=False,prices_adjusted=False,backtesting_admitted=False,remaining_gates=['Primary implementation and eligible-holder terms','Bonus share denomination/order if compound','Fractional entitlement handling when applicable','Record/ex/allotment/credit/listing chronology and causal knowledge time','Historical event completeness and economic identity'])


def _native_quote(p,day,sha,proof):
 path=Path(proof[sha]['frozen_path']);body=path.read_bytes()
 if digest(body)!=sha:raise ValueError('Native quote archive changed')
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  found=[]
  for name in z.namelist():
   if not name.lower().endswith('.csv'):continue
   for line,row in enumerate(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))),2):
    if row.get('SYMBOL',row.get('TckrSymb'))==p['raw_symbol'] and row.get('SERIES',row.get('SctySrs'))==p['trading_series']:found.append((name,line,row))
 if len(found)!=1:raise ValueError('Ambiguous native quote')
 member,line,row=found[0]
 if row.get('ISIN',row.get('ISIN'))!=p['raw_isin']:raise ValueError('Native ISIN mismatch')
 stamp=row.get('TIMESTAMP',row.get('TradDt'));fmt='%d-%b-%Y' if 'TIMESTAMP' in row else '%Y-%m-%d'
 if datetime.strptime(stamp,fmt).date().isoformat()!=day:raise ValueError('Native date mismatch')
 for key,old,new in [('open','OPEN','OpnPric'),('high','HIGH','HghPric'),('low','LOW','LwPric'),('close','CLOSE','ClsPric'),('previous_close','PREVCLOSE','PrvsClsgPric'),('volume','TOTTRDQTY','TtlTradgVol')]:
  if Decimal(p[key])!=Decimal(row.get(old,row.get(new))):raise ValueError('Native numeric mismatch')
 return dict(session=day,raw_symbol=p['raw_symbol'],trading_series=p['trading_series'],raw_isin=p['raw_isin'],source_sha256=sha,native_path=str(path),source_member=member,source_csv_line=line,source_row=row,payload=p,native_quote_verified=True)


def run(root,output):
 root=Path(root).resolve();out=Path(output).resolve();bulk=root/'outputs/bulk-evidence-20261215';base=root/'outputs/universe-readiness-20261215/snapshot'
 qp=bulk/'combined_v2/isin_change_reconciliation.json';cases=[c for c in json.loads(qp.read_bytes()) if c['reconciliation_state']=='CANDIDATE_EVENTS_NEED_TERMS_RECONCILIATION']
 if len(cases)!=37 or len({case_id(c) for c in cases})!=37:raise ValueError('Expected original 37 exact cases')
 manifest=json.loads((base/'manifest.json').read_bytes());database=Path(manifest['database_path'])
 if digest(database.read_bytes())!=manifest['database_sha256']:raise ValueError('Frozen price snapshot changed')
 per=json.loads((bulk/'actions/per_stock_v3.json').read_bytes());sources=json.loads((bulk/'actions/summary_v3.json').read_bytes())['sources'];proof=json.loads((base/'shared_verification.json').read_bytes())['sources'];native={};source_meta={}
 for s in sources:
  cap=s['capture'];p=Path(s.get('native_path') or s['path']);body=p.read_bytes()
  if digest(body)!=cap['sha256'] or len(body)!=cap['bytes'] or digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Native action capture mismatch')
  native[cap['sha256']]=json.loads(body);source_meta[cap['sha256']]=s
 c=sqlite3.connect(database.as_uri()+'?mode=ro&immutable=1',uri=True);results={};used=set();refs=0;quotes=0
 try:
  for case in cases:
   records=[]
   for e in per[case['symbol']]['events']:
    if e['ex_date'] not in case['unit_event_candidate_dates'] or not set(e['kinds'])&{'split','bonus','rights','demerger','merger','consolidation','capital_reduction'}:continue
    for ref in e['source_references']:
     h=ref['source_sha256'];row=native[h][ref['source_row_number']-1]
     if row!=e.get('raw_api_row'):raise ValueError('Event inventory/native row mismatch')
     records.append(dict(**ref,raw_api_row=row,native_row_verified=True));used.add(h);refs+=1
   result=classify_terms(case,records);timeline=[]
   for day,label in [(case['previous_native_date'],case['old_isin']),(case['new_native_date'],case['new_isin'])]:
    rows=c.execute('select sha,payload,payload_hash from observations where series_id=? and session=?',('NSE:'+case['symbol'],day)).fetchall()
    if len(rows)!=1:raise ValueError('Ambiguous native boundary quote')
    h,p,ph=rows[0]
    if digest(p.encode())!=ph:raise ValueError('Stored payload changed')
    payload=json.loads(p)
    if payload['raw_isin']!=label:raise ValueError('Original boundary label mismatch')
    timeline.append(_native_quote(payload,day,h,proof));quotes+=1
   result['native_timeline']=timeline;results[case_id(case)]=result
 finally:c.close()
 summary=dict(schema='matched-boundary-terms-summary-v1',cases=37,stocks=len({v['symbol'] for v in results.values()}),states=dict(Counter(v['state'] for v in results.values())),literal_split_terms_verified=sum(v['declared_split_units_per_old_unit'] is not None for v in results.values()),native_action_row_references_verified=refs,native_boundary_quote_rows_verified=quotes,native_numeric_cells_verified=quotes*6,native_date_isin_cells_verified=quotes*2,compound_primary_basis_reviews=[v['case_id'] for v in results.values() if v['compound_sequence_requires_primary_basis']],fractional_unit_cases=[v['case_id'] for v in results.values() if v['whole_old_unit_fraction_possible']],implementation_settlement_reviews=37,source_api_isin_not_historical_identity_proof=True,network_requests=0,backtesting_admitted=False,price_factors_applied=0,sources=[source_meta[h] for h in sorted(used)],input_queue_sha256=digest(qp.read_bytes()),snapshot_sha256=manifest['database_sha256'],per_case_sha256=digest(encoded(results)))
 immutable_write(out/'original_cases.json',encoded(cases));immutable_write(out/'per_case.json',encoded(results));immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'validation.json',encoded(dict(passed=True,exact_original_keys_preserved=True,native_sources_verified=True,native_quote_rows=quotes,price_fitting_used=False,source_dates_shifted=False,backtesting_admitted=False)))
 return summary

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--output',type=Path,required=True);a=p.parse_args();s=run(a.root,a.output);print(json.dumps({k:v for k,v in s.items() if k!='sources'},indent=2))
