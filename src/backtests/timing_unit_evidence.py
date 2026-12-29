"""Verify published action and native-label timelines without moving either date."""
from datetime import date,datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import csv,io,json,sqlite3,zipfile
from .data_store import digest,encoded,immutable_write


def _day(value):
 if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:raise ValueError('Noncanonical timeline date')
 return value


def verify_timeline(case,event,quotes,reference_dates=None):
 """Document literal chronology; market price ratios never decide acceptance."""
 ex=_day(event['ex_date']);left=_day(case['previous_native_date']);new=_day(case['new_native_date'])
 if not ex<=left<new:raise ValueError('Unexpected event/native ordering')
 if event.get('raw_api_row',{}).get('symbol')!=case['symbol']:raise ValueError('Event issuer does not match exact canonical symbol')
 if event.get('native_event_verified') is not True:raise ValueError('Unverified action bytes')
 dates=[_day(q['session']) for q in quotes]
 if dates!=sorted(set(dates)):raise ValueError('Duplicate or unordered native quotes')
 if not dates or dates[0]>=ex or dates[-1]!=new or ex not in dates or left not in dates:raise ValueError('Missing exact source timeline anchor')
 if any(q.get('native_quote_verified') is not True for q in quotes):raise ValueError('Unverified native quote')
 if any(q['raw_isin']!=case['old_isin'] for q in quotes[:-1]) or quotes[-1]['raw_isin']!=case['new_isin']:raise ValueError('Native identifiers do not form the stated boundary')
 if reference_dates is not None:
  expected=sorted(d for d in set(map(_day,reference_dates)) if dates[0]<=d<=new)
  if dates!=expected:raise ValueError('Timeline omits a source-observed reference session')
 splits=[t for t in event.get('explicit_terms',[]) if t.get('kind')=='split']
 if len(splits)!=1:raise ValueError('One explicit split declaration required; ambiguity remains review')
 term=splits[0];old_fv=Decimal(term['old_face_value_inr']);new_fv=Decimal(term['new_face_value_inr'])
 if not old_fv.is_finite() or not new_fv.is_finite() or not old_fv>new_fv>0:raise ValueError('Invalid declared split terms')
 factor=Fraction(old_fv)/Fraction(new_fv);declared=term['declared_new_units_per_old_unit']
 if factor!=Fraction(declared['numerator'],declared['denominator']):raise ValueError('Declared ratio contradicts explicit face values')
 idx=dates.index(ex);prior=quotes[idx-1];on_ex=quotes[idx]
 old_close=Decimal(prior['close']);ex_close=Decimal(on_ex['close'])
 if not old_close.is_finite() or not ex_close.is_finite() or min(old_close,ex_close)<=0:raise ValueError('Invalid price diagnostic')
 ratio=Decimal(factor.numerator)/Decimal(factor.denominator)
 return dict(schema='verified-native-unit-timeline-v1',symbol=case['symbol'],case_id='|'.join(case[k] for k in ('symbol','old_isin','new_isin','new_native_date')),original_case=case,chronology_state='PUBLISHED_EVENT_AND_NATIVE_LABEL_TIMELINES_VERIFIED',timing_fact_review_resolved=True,published_ex_date=ex,published_record_date=event.get('raw_api_row',{}).get('recDate'),last_old_native_date=left,first_new_native_date=new,old_label_observed_sessions_on_or_after_ex_date=sum(ex<=d<new for d in dates),source_observed_reference_gap_count=0 if reference_dates is not None else None,native_timeline=quotes,event_evidence=event,declared_face_values=dict(old_inr=str(old_fv),new_inr=str(new_fv)),declared_unit_ratio=dict(numerator=factor.numerator,denominator=factor.denominator),diagnostics=dict(prior_close=prior['close'],ex_date_close=on_ex['close'],observed_close_ratio=str(old_close/ex_close),return_after_declared_ratio_scaling=str(ex_close*ratio/old_close-1),acceptance_uses_price_ratio=False),source_dates_shifted=False,identifier_fields_backfilled=False,price_adjustment_factors_applied=False,economic_continuity_certified=False,full_calendar_certified=False,holding_and_execution_admitted=False,backtesting_admitted=False,remaining_limits=['Chronology is verified from native observations; cause of delayed label publication is not inferred.','Source API ISIN and current face value are not certificates of historical identity or event entitlement.','Explicit declared split terms and diagnostic market moves are not an applied adjustment or favourable-tolerance test.'])


def run_timing(project_root,output):
 root=Path(project_root).resolve();out=Path(output).resolve();base=root/'outputs/universe-readiness-20261215/snapshot';packet=root/'outputs/unit-boundaries-20261216';cases=json.loads((packet/'combined/next_review_queue.json').read_bytes())['timing_cases'];proof=json.loads((base/'shared_verification.json').read_bytes())['sources'];native_proof=json.loads((packet/'native_proof.json').read_bytes());reference=json.loads((root/'outputs/bulk-evidence-20261215/calendar/reference_calendar.json').read_bytes())
 # The calendar artifact intentionally distinguishes observed references from completeness.
 refs=reference.get('reference_dates')
 if isinstance(refs,dict):refs=list(refs)
 if refs is None:
  for key in ('dates','sessions','source_observed_dates'):
   if key in reference:refs=reference[key];break
 if refs and isinstance(refs[0],dict):refs=[r.get('session',r.get('date')) for r in refs]
 if not refs:raise ValueError('Reference date artifact schema unknown')
 c=sqlite3.connect((base/'market.sqlite3').as_uri()+'?mode=ro&immutable=1',uri=True);archives={};raw_api={};outputs={};all_checks=[];sources={}
 try:
  for item in cases:
   case=item['original_case'];candidates=item['nearby_candidates_review_only']
   if len(candidates)!=1:raise ValueError('Ambiguous source event')
   event=json.loads(json.dumps(candidates[0]));sha=event['source_sha256'];source=native_proof[sha];path=Path(source['path']);body=path.read_bytes()
   if digest(body)!=sha:raise ValueError('Native action source changed')
   if sha not in raw_api:raw_api[sha]=json.loads(body)
   raw=raw_api[sha][event['source_row_number']-1]
   if raw!=event['raw_api_row'] or datetime.strptime(raw['exDate'],'%d-%b-%Y').date().isoformat()!=event['ex_date']:raise ValueError('Native action row mismatch')
   event['native_event_verified']=True;sources[sha]=dict(capture=source.get('capture'),path=str(path),native_path=str(path),role='Previously frozen primary API action; exact row verified')
   ex=event['ex_date'];sid='NSE:'+case['symbol'];prior=c.execute('select max(session) from observations where series_id=? and session<?',(sid,ex)).fetchone()[0]
   records=c.execute('select session,sha,payload,payload_hash from observations where series_id=? and session>=? and session<=? order by session,sha',(sid,prior,case['new_native_date'])).fetchall();quotes=[]
   for day,qsha,payload,ph in records:
    if digest(payload.encode())!=ph:raise ValueError('Stored quote payload changed')
    p=json.loads(payload);source_path=Path(proof[qsha]['frozen_path']);native_body=source_path.read_bytes()
    if digest(native_body)!=qsha:raise ValueError('Native archive changed')
    if qsha not in archives:
     z=zipfile.ZipFile(io.BytesIO(native_body));archives[qsha]=[(name,n,r) for name in z.namelist() if name.lower().endswith('.csv') for n,r in enumerate(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig'))),2)]
    matches=[(name,n,r) for name,n,r in archives[qsha] if r.get('SYMBOL',r.get('TckrSymb'))==p['raw_symbol'] and r.get('SERIES',r.get('SctySrs'))==p['trading_series']]
    if len(matches)!=1:raise ValueError('Native quote match ambiguous')
    member,line,row=matches[0]
    if row['ISIN']!=p['raw_isin']:raise ValueError('Native ISIN differs')
    timestamp=row.get('TIMESTAMP',row.get('TradDt'))
    stamp=None
    for fmt in ('%d-%b-%Y','%Y-%m-%d'):
     try:stamp=datetime.strptime(timestamp,fmt).date().isoformat();break
     except (ValueError,TypeError):pass
    if stamp!=day:raise ValueError('Native quote date mismatch')
    for field,old,new in [('open','OPEN','OpnPric'),('high','HIGH','HghPric'),('low','LOW','LwPric'),('close','CLOSE','ClsPric'),('volume','TOTTRDQTY','TtlTradgVol'),('previous_close','PREVCLOSE','PrvsClsgPric')]:
     if Decimal(p[field])!=Decimal(row.get(old,row.get(new))):raise ValueError('Native numerical field differs')
    quotes.append(dict(session=day,raw_symbol=p['raw_symbol'],raw_isin=p['raw_isin'],trading_series=p['trading_series'],open=p['open'],high=p['high'],low=p['low'],close=p['close'],volume=p['volume'],previous_close=p['previous_close'],source_sha256=qsha,source_path=str(source_path),source_member=member,source_csv_line=line,stored_payload_sha256=ph,native_quote_verified=True));all_checks.append(dict(symbol=case['symbol'],session=day,source_sha256=qsha,isin=p['raw_isin']))
   result=verify_timeline(case,event,quotes,refs);outputs[result['case_id']]=result
 finally:c.close()
 summary=dict(schema='four-native-unit-timing-summary-v1',cases=len(outputs),timing_fact_resolutions=sum(r['timing_fact_review_resolved'] for r in outputs.values()),old_label_observed_sessions_on_or_after_ex_date={r['symbol']:r['old_label_observed_sessions_on_or_after_ex_date'] for r in outputs.values()},native_quote_rows_verified=len(all_checks),native_ohlcv_previous_close_cells_verified=len(all_checks)*6,native_isin_and_date_cells_verified=len(all_checks)*2,source_dates_changed=0,adjustment_factors_applied=0,economic_continuity_passes=0,network_requests=0,sources=list(sources.values()),backtesting_admitted=False)
 immutable_write(out/'per_case.json',encoded(outputs));immutable_write(out/'summary.json',encoded(summary));immutable_write(out/'native_quote_checks.json',encoded(all_checks));immutable_write(out/'validation.json',encoded(dict(passed=True,cases=len(outputs),source_observed_reference_coverage_checked=True,native_quote_rows_verified=len(all_checks),native_numerical_cells_verified=len(all_checks)*6,native_identifier_date_cells_verified=len(all_checks)*2,all_original_dates_preserved=True,market_ratio_not_acceptance_rule=True,backtesting_admitted=False)))
 return summary

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps({k:v for k,v in run_timing(a.project,a.output).items() if k!='sources'},indent=2))
