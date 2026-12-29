"""Bulk corporate-action evidence, not adjustment factors or event completeness.

Public returned rows and existing primary-backed registry fields are observations.
An empty response or an unmatched issuer label can never certify no action.
"""
import csv,hashlib,io,json,re,sqlite3
from collections import Counter,defaultdict
from datetime import date,datetime
from pathlib import Path
from .data_store import digest,encoded,immutable_write

PRICE_SENSITIVE={'dividend','bonus','split','rights','demerger','merger','consolidation','capital_reduction'}

def event_date(value):
 if value in (None,'','-'):return None
 for fmt in ('%Y-%m-%d','%d-%b-%Y','%d-%B-%Y'):
  try:return datetime.strptime(str(value),fmt).date().isoformat()
  except ValueError:pass
 raise ValueError('Invalid action date')

def subject_kinds(subject):
 if not isinstance(subject,str) or not subject.strip():return ['unknown']
 s=subject.casefold();k=[]
 for name,patterns in [('demerger',['demerg']),('split',['split','sub-divis','subdivis']),('bonus',['bonus']),('rights',['rights']),('dividend',['dividend','div-','div.']),('consolidation',['consolidat']),('capital_reduction',['capital reduction','reduction of capital'])]:
  if any(p in s for p in patterns):k.append(name)
 if re.search(r'\bmerger\b|\bamalgam\w*\b',s):k.append('merger')
 if not k and any(p in s for p in ('agm','annual general','meeting','egm')):k.append('meeting')
 return sorted(k) or ['unknown']

def parse_api_rows(rows,sha,symbols,*,start='2000-01-01',end='2026-11-30'):
 """Preserve each accepted native row; do not choose among revisions."""
 if not isinstance(rows,list):raise ValueError('Corporate-action response must be a list')
 if not re.fullmatch('[a-f0-9]{64}',sha):raise ValueError('Invalid source SHA')
 wanted=set(symbols);accepted=[];rejected=[];outside=[]
 for line,row in enumerate(rows,1):
  if not isinstance(row,dict):rejected.append(dict(row_number=line,reason='NON_OBJECT_ROW',raw=row));continue
  symbol=row.get('symbol')
  if not isinstance(symbol,str) or not symbol or symbol.strip()!=symbol:
   rejected.append(dict(row_number=line,reason='INVALID_SYMBOL',raw=row));continue
  if symbol not in wanted:outside.append(dict(row_number=line,symbol=symbol));continue
  try:ex=event_date(row.get('exDate'));record=event_date(row.get('recDate'))
  except ValueError:rejected.append(dict(row_number=line,symbol=symbol,reason='INVALID_DATE',raw=row));continue
  if not ex:rejected.append(dict(row_number=line,symbol=symbol,reason='MISSING_EX_DATE',raw=row));continue
  if not start<=ex<=end:outside.append(dict(row_number=line,symbol=symbol,ex_date=ex,reason='OUTSIDE_DATE_SCOPE'));continue
  isin=row.get('isin')
  if isin not in (None,'','-') and not re.fullmatch('[A-Z]{2}[A-Z0-9]{9}[0-9]',str(isin)):
   rejected.append(dict(row_number=line,symbol=symbol,reason='INVALID_ISIN_FORMAT',raw=row));continue
  subject=row.get('subject');kinds=subject_kinds(subject)
  accepted.append(dict(symbol=symbol,ex_date=ex,record_date=record,kinds=kinds,subject_as_returned=subject,isin_as_returned=isin,series_as_returned=row.get('series'),source_sha256=sha,source_row_number=line,raw_api_row=row,historical_known_on=None,current_face_value_not_period_unit_proof=True,corporate_action_completeness_certified=False,execution_admitted=False))
 return dict(accepted=accepted,rejected=rejected,outside=outside,response_rows=len(rows))

def group_events(events):
 """Deduplicate exact row content while retaining source versions and variants."""
 groups={};logical=defaultdict(set)
 for event in events:
  identity={k:v for k,v in event.items() if k not in ('source_sha256','source_row_number','source_references')};key=digest(encoded(identity))
  ref=dict(source_sha256=event['source_sha256'],source_row_number=event.get('source_row_number'))
  if key not in groups:groups[key]={**identity,'event_id':key,'source_references':[]}
  if ref not in groups[key]['source_references']:groups[key]['source_references'].append(ref)
  logical[(event['symbol'],event['ex_date'],tuple(event['kinds']))].add(key)
 for keys in logical.values():
  for key in keys:groups[key]['multiple_variants_need_review']=len(keys)>1
 return sorted(groups.values(),key=lambda e:(e['symbol'],e['ex_date'],e['event_id']))

def _registry_events(body,sha,symbols,start,end):
 data=json.loads(body);out=[]
 for i,event in enumerate(data.get('events',[]),1):
  symbol=event.get('parent_symbol')
  if symbol not in symbols:continue
  field=event.get('fields',{}).get('ex_on',{});ex=event_date(field.get('value'))
  if not ex or not start<=ex<=end:continue
  record=event.get('fields',{}).get('record_on',{}).get('value')
  out.append(dict(symbol=symbol,ex_date=ex,record_date=event_date(record),kinds=[event.get('kind','unknown')],subject_as_returned='Processed primary-field registry: '+str(event.get('id')),isin_as_returned=None,series_as_returned=None,source_sha256=sha,source_row_number=i,raw_registry_event=event,date_field_status=field.get('status'),historical_known_on=None,corporate_action_completeness_certified=False,execution_admitted=False))
 return out

def observed_transitions(database,stocks):
 c=sqlite3.connect(Path(database).resolve().as_uri()+'?mode=ro&immutable=1',uri=True);result={}
 try:
  for stock in stocks:
   previous=None;rows=[];n=0;blank=0
   for day,sha,p in c.execute('select session,sha,payload from observations where series_id=? and session>=? order by session,sha',(stock['series_id'],'2000-01-01')):
    value=json.loads(p);n+=1;blank+=not bool(value.get('raw_isin'));signature=(value.get('raw_symbol'),value.get('raw_isin'),value.get('price_basis'))
    if previous and signature!=previous[1]:rows.append(dict(session=day,prior_observed=previous[0],prior_signature=list(previous[1]),new_signature=list(signature),source_sha256=sha,classification='NATIVE_QUOTE_LABEL_OR_BASIS_TRANSITION_NOT_ACTION_PROOF'))
    previous=(day,signature)
   result[stock['symbol']]=dict(observations=n,blank_isin_observations=blank,transitions=rows,unit_continuity_certified=False)
 finally:c.close()
 return result

def build_bulk_action_inventory(snapshot_dir,output_dir,captures=(),*,revision=3):
 snapshot=Path(snapshot_dir).resolve();output=Path(output_dir).resolve();stocks=json.loads((snapshot/'stocks.json').read_text());symbols={s['symbol'] for s in stocks};manifest=json.loads((snapshot/'manifest.json').read_text());proof=json.loads((snapshot/'shared_verification.json').read_text());evidence=json.loads((snapshot/'evidence_inventory.json').read_text());events=[];rejected=[];outside=[];sources=[];response_summaries=[]
 # Reuse exactly the frozen action responses, not today's mutable catalog paths.
 for sha,item in proof['sources'].items():
  cap=item.get('capture_metadata',{});url=cap.get('url','')
  if item.get('passed') and 'corporates-corporateActions?' in url:
   captures=[*captures,dict(capture=cap,path=item['frozen_path'],native_path=item['frozen_path'],role='Previously frozen NSE corporate-action API response')]
 seen=set()
 for source in captures:
  cap=source.get('capture')
  if not cap:continue
  path=Path(source.get('native_path') or source['path']);body=path.read_bytes();sha=cap['sha256']
  if digest(body)!=sha or len(body)!=cap['bytes']:raise ValueError('Action native source integrity failure')
  if (sha,cap.get('url')) in seen:continue
  seen.add((sha,cap.get('url')));sources.append(source)
  parsed=parse_api_rows(json.loads(body),sha,symbols,end=manifest['observed_cutoff']);events.extend(parsed['accepted']);rejected.extend(dict(source_sha256=sha,**x) for x in parsed['rejected']);outside.extend(dict(source_sha256=sha,**x) for x in parsed['outside']);response_summaries.append(dict(source_sha256=sha,url=cap.get('url'),response_rows=parsed['response_rows'],accepted_current_symbol_rows=len(parsed['accepted']),rejected_current_symbol_rows=len(parsed['rejected']),outside_scope_rows=len(parsed['outside']),complete_history_certified=False))
 for item in evidence.get('files',[]):
  if Path(item['path']).name!='event_evidence_registry.json':continue
  path=snapshot/'evidence'/item['sha256'][:2]/item['sha256'];body=path.read_bytes()
  if digest(body)!=item['sha256']:raise ValueError('Registry bytes changed')
  events.extend(_registry_events(body,item['sha256'],symbols,'2000-01-01',manifest['observed_cutoff']))
 grouped=group_events(events);by=defaultdict(list)
 for event in grouped:by[event['symbol']].append(event)
 transitions=observed_transitions(manifest['database_path'],stocks);per_stock={}
 for symbol in sorted(symbols):
  es=by[symbol];kinds=Counter(k for e in es for k in e['kinds']);per_stock[symbol]=dict(symbol=symbol,events=es,known_event_dates=sorted({e['ex_date'] for e in es}),price_sensitive_event_dates=sorted({e['ex_date'] for e in es if PRICE_SENSITIVE&set(e['kinds'])}),unit_change_event_dates=sorted({e['ex_date'] for e in es if (PRICE_SENSITIVE-{'dividend'})&set(e['kinds'])}),cash_dividend_dates=sorted({e['ex_date'] for e in es if 'dividend' in e['kinds']}),unknown_subject_event_dates=sorted({e['ex_date'] for e in es if 'unknown' in e['kinds']}),event_types=dict(kinds),event_count=len(es),source_hashes=sorted({ref['source_sha256'] for e in es for ref in e['source_references']}),multiple_variant_records=sum(e['multiple_variants_need_review'] for e in es),multiple_variant_groups=len({(e['ex_date'],tuple(e['kinds'])) for e in es if e['multiple_variants_need_review']}),unit_isin_transitions=transitions[symbol]['transitions'],blank_isin_observations=transitions[symbol]['blank_isin_observations'],observed_price_records=transitions[symbol]['observations'],coverage_state='REVIEW',corporate_action_completeness_certified=False,unit_continuity_certified=False,adjustments_applied=False,backtesting_admitted=False,limitations=['Returned events and processed registry fields are evidence only; absence is not no-action proof.','Only exact current-universe symbol labels are assigned; legacy/other labels remain outside-scope raw records, not guessed aliases.','Current API faceVal and ISIN can reflect current metadata and do not certify historical quoted units.','Observed raw ISIN/symbol/basis changes are boundaries, not independently certified actions or adjustment factors.'])
 summary=dict(schema='bulk-corporate-action-evidence-v1',snapshot_id=manifest['snapshot_id'],observed_cutoff=manifest['observed_cutoff'],stocks=len(symbols),stocks_with_returned_events=sum(bool(x['events']) for x in per_stock.values()),stocks_without_returned_events=sum(not x['events'] for x in per_stock.values()),accepted_event_source_rows=len(events),distinct_preserved_event_variants=len(grouped),native_api_response_rows=sum(x['response_rows'] for x in response_summaries),source_responses=len(response_summaries),rejected_rows=len(rejected),outside_scope_rows=len(outside),observed_signature_transitions=sum(len(x['unit_isin_transitions']) for x in per_stock.values()),blank_isin_observations=sum(x['blank_isin_observations'] for x in per_stock.values()),all_stocks_coverage_state='REVIEW',full_history_completeness_certified=False,backtesting_admitted=False,sources=sources,response_summaries=response_summaries,registry_source_hashes=sorted({e['source_sha256'] for e in events if 'raw_registry_event' in e}),qualifications=['Bulk source responses are not guaranteed exhaustive or historically published on the stated ex-date.','No source request is treated as a completeness certificate; empty or unassigned rows remain explicit.','Exact duplicates retain source references; same-date differing variants are not resolved favourably.'])
 summary.update(per_stock_revision=revision,per_stock_path=str(output/('per_stock_v'+str(revision)+'.json')))
 for name,data in [('per_stock_v'+str(revision)+'.json',per_stock),('rejected_rows.json',rejected),('outside_scope_rows.json',outside),('summary_v'+str(revision)+'.json',summary)]:immutable_write(output/name,encoded(data))
 return summary
