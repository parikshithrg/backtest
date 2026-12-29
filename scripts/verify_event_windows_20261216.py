"""Independent range/source preservation checks for the event-window audit."""
import json,sqlite3,hashlib,bisect,csv,io,zipfile
from pathlib import Path
from decimal import Decimal
from datetime import datetime
R=Path(__file__).resolve().parents[1];O=R/'outputs/event-window-20261216';load=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checkpoint=load(O/'coordinator/preservation_before.json')
for path,h in checkpoint['files'].items():assert sha(Path(path))==h
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
for t,count in checkpoint['warehouse_counts'].items():assert c.execute('select count(*) from '+t).fetchone()[0]==count
c.close()
a=load(O/'windows/combined/results.json');b=load(O/'windows/cached_replay/results.json');assert {x['symbol']:x['result'] for x in a}=={x['symbol']:x['result'] for x in b} and all(x['cache_hit'] for x in b)
results=load(O/'combined/results.json');assert {r['symbol'] for r in results}=={x['symbol'] for x in a} and len(results)==500
cal=load(R/'outputs/bulk-evidence-20261215/calendar/per_stock.json');actions=load(R/'outputs/bulk-evidence-20261215/actions/per_stock_v3.json')
db=R/'outputs/universe-readiness-20261215/snapshot/market.sqlite3';c=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True);total=0;win_count=0
for r in results:
 s=r['symbol'];days=[];labels={}
 for d,payload in c.execute('select session,payload from observations where series_id=? and session>=? order by session,sha',('NSE:'+s,'2000-01-01')):
  p=json.loads(payload);assert d not in labels;days.append(d);labels[d]=tuple(p.get(k) or '' for k in ['raw_symbol','raw_isin','trading_series','price_basis'])
 previous=None;events=sorted({e['ex_date'] for e in actions[s]['events']});questions=set(cal[s].get('unresolved_calendar_dates',[]))|set(cal[s].get('missing_reference_dates',[]))|set(cal[s].get('calendar_conflict_dates',[]))
 for w in r['windows']:
  left,right=w['observed_from'],w['observed_to'];assert previous is None or previous<left;previous=right
  segment=days[bisect.bisect_left(days,left):bisect.bisect_right(days,right)];assert len(segment)==w['observations'] and segment[0]==left and segment[-1]==right
  assert all(labels[d]==tuple(w[k] or '' for k in ['raw_symbol','raw_isin','trading_series','price_basis']) for d in segment)
  assert not any(left<d<=right for d in events);assert not any(left<d<=right for d in questions)
  assert not w['backtesting_admitted'] and not w['adjusted_return_admitted'] and not w['execution_admitted'];assert w['return_observation_pairs']==max(0,len(segment)-1)
  total+=len(segment);win_count+=1
c.close();assert total==1995170 and win_count==17021
catalog=load(O/'combined/event_catalog.json');assert len({e['case_id'] for e in catalog})==136
assert {e['symbol'] for e in catalog if 'COMPOUND_BONUS_DENOMINATION_UNVERIFIED' in e['accounting_gates']}=={'360ONE','CGCL','BAJFINANCE'}
assert next(e for e in catalog if e['symbol']=='GPIL')['canonical_entitlement'] is None
matched=load(O/'matched_terms/per_case.json');replay=load(O/'matched_terms/independent_replay/per_case.json');assert matched==replay and len(matched)==37
quote_count=0
for case in matched.values():
 for q in case['native_timeline']:
  p=Path(q['native_path']);assert sha(p)==q['source_sha256']
  with zipfile.ZipFile(p) as z:rows=list(csv.DictReader(io.StringIO(z.read(q['source_member']).decode('utf-8-sig'))))
  row=rows[q['source_csv_line']-2];assert row['ISIN']==q['raw_isin'];assert datetime.strptime(row.get('TIMESTAMP',row.get('TradDt')),'%d-%b-%Y' if 'TIMESTAMP' in row else '%Y-%m-%d').date().isoformat()==q['session']
  for f,old,new in [('open','OPEN','OpnPric'),('high','HIGH','HghPric'),('low','LOW','LwPric'),('close','CLOSE','ClsPric'),('volume','TOTTRDQTY','TtlTradgVol'),('previous_close','PREVCLOSE','PrvsClsgPric')]:assert Decimal(q['payload'][f])==Decimal(row.get(old,row.get(new)))
  quote_count+=1
special=load(O/'special_accounting/results.json')
for src in special['sources']:assert sha(Path(src['frozen_path']))==src['capture']['sha256']
result=dict(passed=True,stocks_independently_range_checked=500,raw_rows_checked=total,windows_checked=win_count,window_cached_results_identical=500,matched_cases_replayed=37,native_boundary_quotes_independently_checked=quote_count,native_numeric_cells_checked=quote_count*6,original_boundary_catalog_cases=136,prior_frozen_inputs_and_ledgers_unchanged=True,warehouse_counts_unchanged=checkpoint['warehouse_counts'],raw_prices_modified=0,backtesting_admitted=False)
(O/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
