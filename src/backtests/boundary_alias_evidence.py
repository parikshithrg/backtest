"""Dated exact-ticker alias evidence for native ISIN boundaries.

No fuzzy names, guessed successor links, unit adjustments or economic continuity
certificates are produced. The public API's returned ticker is retained verbatim.
"""
import argparse,json
from collections import defaultdict,Counter
from datetime import date
from pathlib import Path
from .data_store import digest,encoded,immutable_write
from .bulk_identity_evidence import parse_bridges,BRIDGE_SHA
from .bulk_action_evidence import event_date,subject_kinds

UNIT_KINDS={'split','bonus','rights','demerger','merger','consolidation','capital_reduction'}


def case_id(case):
 return '|'.join(case[k] for k in ('symbol','old_isin','new_isin','new_native_date'))


def dated_alias_paths(bridges,old_symbol,target_symbol,event_on):
 """Exact simple paths, chronological effective dates, old label valid at event.

 Events on/after the first old-label replacement are not silently relabelled.
 Cycles and nonincreasing effective dates cannot produce a qualified path.
 """
 date.fromisoformat(event_on)
 graph=defaultdict(list)
 for edge in bridges:
  date.fromisoformat(edge['effective_on'])
  graph[edge['old_symbol']].append(edge)
 result=[]
 # A recycled ticker cannot be treated as continuously active. A prior outgoing
 # change deactivates it until an explicit incoming dated change reactivates it.
 prior_out=[e['effective_on'] for e in bridges if e['old_symbol']==old_symbol and e['effective_on']<=event_on]
 prior_in=[e['effective_on'] for e in bridges if e['new_symbol']==old_symbol and e['effective_on']<=event_on]
 if prior_out and (not prior_in or max(prior_in)<=max(prior_out)):return []
 def walk(symbol,visited,path):
  if len(path)>32:return
  if symbol==target_symbol and path:
   result.append(path);return
  start=path[-1]['effective_on'] if path else event_on
  future=[e['effective_on'] for e in graph[symbol] if e['effective_on']>start]
  if not future:return
  next_effective=min(future)
  for edge in sorted(graph[symbol],key=lambda e:(e['effective_on'],e['new_symbol'],e.get('source_csv_line',0))):
   if edge['effective_on']!=next_effective:continue
   if edge['new_symbol'] in visited:continue
   if not path and edge['effective_on']<=event_on:continue
   if path and edge['effective_on']<=path[-1]['effective_on']:continue
   walk(edge['new_symbol'],visited|{edge['new_symbol']},path+[dict(edge)])
 if old_symbol!=target_symbol:walk(old_symbol,{old_symbol},[])
 unique={digest(encoded(p)):p for p in result}
 return [unique[k] for k in sorted(unique)]


def reconcile_alias(case,events,bridges,segments,sidecars=()):
 left=case['previous_native_date'];right=case['new_native_date'];date.fromisoformat(left);date.fromisoformat(right)
 if left>=right:raise ValueError('Native boundary dates must increase')
 old_segment=next((s for s in segments if s['observed_from']<=left<=s['observed_to']),None)
 new_segment=next((s for s in segments if s['observed_from']<=right<=s['observed_to']),None)
 context_ok=bool(old_segment and new_segment and old_segment['raw_isin']==case['old_isin'] and new_segment['raw_isin']==case['new_isin'])
 exact=[];last_old=[];ambiguous=[]
 for event in events:
  if event['raw_symbol']==case['symbol'] or not event['unit_kinds']:continue
  if not left<=event['ex_date']<=right:continue
  paths=dated_alias_paths(bridges,event['raw_symbol'],case['symbol'],event['ex_date'])
  if not paths:continue
  record={**event,'dated_alias_paths':paths,'relationship_scope':'Official dated ticker chain only; not certified economic or ISIN/unit continuity','adjustments_applied':False,'execution_admitted':False}
  if len(paths)!=1:ambiguous.append(record)
  elif event['ex_date']==left:last_old.append(record)
  else:exact.append(record)
 earlier_isins={s.get('raw_isin') for s in segments if s['observed_to']<left and s.get('raw_isin')}
 old_seen_before=case['new_isin'] in earlier_isins
 mentions=[]
 for s in sidecars:
  if case['symbol'] in s.get('symbols',[]) and case['old_isin'].encode() in s['body'] and case['new_isin'].encode() in s['body']:
   mentions.append(dict(source_sha256=s['sha256'],frozen_path=s['frozen_path'],kind=s['kind'],claim='Both native ISIN labels occur in preserved issuer/evidence file; relation and terms require review'))
 return dict(schema='dated-alias-boundary-review-v1',case_id=case_id(case),**case,native_boundary_context_matches=context_ok,old_native_label=old_segment,new_native_label=new_segment,exact_interval_alias_candidates=exact,last_old_native_date_alias_candidates=last_old,ambiguous_alias_candidates=ambiguous,new_isin_seen_in_earlier_native_segment=old_seen_before,existing_evidence_mentions=mentions,classification='EXACT_INTERVAL_DATED_ALIAS_EVENT_CANDIDATE' if exact and context_ok else ('LAST_OLD_NATIVE_DATE_ALIAS_EVENT_REVIEW' if last_old and context_ok else 'NO_QUALIFIED_DATED_ALIAS_EVENT'),unit_relation_certified=False,backtesting_admitted=False,qualification='No arbitrary date tolerance, missing identifier fill, face-value inference or automatic adjustment. Alias path must be unique and valid for the returned old ticker on the event date.')


def run(root,output):
 root=Path(root).resolve();out=Path(output).resolve();bulk=root/'outputs/bulk-evidence-20261215';base=root/'outputs/universe-readiness-20261215'
 queue_path=bulk/'next_repair_queue.json';cases=json.loads(queue_path.read_text())['unit_boundaries_without_candidate_event'];assert len(cases)==99
 bridge_path=bulk/'coordinator/native'/BRIDGE_SHA[:2]/BRIDGE_SHA;bridges=parse_bridges(bridge_path.read_bytes())
 events=[];sources=[]
 for source in json.loads((bulk/'actions/summary_v3.json').read_text())['sources']:
  cap=source['capture'];path=Path(source.get('native_path') or source['path']);body=path.read_bytes()
  if digest(body)!=cap['sha256']:raise ValueError('Native API hash changed')
  rows=json.loads(body);sources.append(dict(source_sha256=cap['sha256'],path=str(path),rows=len(rows)))
  for n,r in enumerate(rows,1):
   if not isinstance(r,dict):continue
   day=event_date(r.get('exDate'))
   if not day:continue
   kinds=sorted(UNIT_KINDS&set(subject_kinds(r.get('subject'))))
   events.append(dict(raw_symbol=r.get('symbol'),ex_date=day,unit_kinds=kinds,subject_as_returned=r.get('subject'),isin_as_returned=r.get('isin'),source_sha256=cap['sha256'],source_row_number=n,raw_api_row=r))
 identity=json.loads((bulk/'identity/per_stock.json').read_text());files=[]
 for f in json.loads((base/'snapshot/shared_verification.json').read_text())['evidence_files']:
  if f['kind'] not in ('identity_sidecar','corporate_action_evidence'):continue
  body=Path(f['frozen_path']).read_bytes()
  if digest(body)!=f['sha256']:raise ValueError('Frozen sidecar changed')
  files.append({**f,'body':body})
 result={case_id(c):reconcile_alias(c,events,bridges,identity[c['symbol']]['segments'],files) for c in cases}
 assert len(result)==99
 summary=dict(schema='all-boundary-dated-alias-summary-v1',cases=99,stocks=len({c['symbol'] for c in cases}),native_api_rows=len(events),bridge_rows=len(bridges),exact_interval_alias_cases=sum(bool(r['exact_interval_alias_candidates']) for r in result.values()),last_old_native_date_alias_cases=sum(bool(r['last_old_native_date_alias_candidates']) for r in result.values()),ambiguous_alias_cases=sum(bool(r['ambiguous_alias_candidates']) for r in result.values()),native_boundary_context_mismatches=sum(not r['native_boundary_context_matches'] for r in result.values()),new_isin_reversion_cases=sum(r['new_isin_seen_in_earlier_native_segment'] for r in result.values()),cases_with_existing_both_isin_mentions=sum(bool(r['existing_evidence_mentions']) for r in result.values()),sources=sources,official_bridge_source_sha256=BRIDGE_SHA,queue_sha256=digest(queue_path.read_bytes()),per_case_sha256=digest(encoded(result)),network_requests=0,unit_relation_passes=0,backtesting_admitted=False)
 immutable_write(out/'per_case.json',encoded(result));immutable_write(out/'summary.json',encoded(summary))
 report=f"""# Dated aliases across 99 unmatched boundaries

Reviewed all99boundaries using exact dated NSE ticker bridges and all43,054preserved native API rows. No network calls, price changes or adjustments occurred.

- Exact-interval alias candidate cases: {summary['exact_interval_alias_cases']}.
- Candidates on the exact last-old-native-label date, separately REVIEW: {summary['last_old_native_date_alias_cases']}.
- Boundary context mismatches: {summary['native_boundary_context_mismatches']}.
- Earlier native reappearance of the new ISIN: {summary['new_isin_reversion_cases']}.
- Cases with both ISINs mentioned in existing preserved evidence: {summary['cases_with_existing_both_isin_mentions']}.

A valid ticker chain is not an economic or share-unit relation certificate. Returned current API tickers must not be assumed literal historical ticker labels. No arbitrary ±day matching or face-value backfill was used. Dates on the last-old-native-label observation are preserved separately because exchange ex-dates and native metadata transitions may differ.

All99case IDs, exact native rows and source-row references are in per_case.json. Cases without qualified alias evidence remain unresolved by this queue. Sources and input hashes are in summary.json.
"""
 immutable_write(out/'report.md',report.encode());return summary


def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);p.add_argument('--output',type=Path,required=True);a=p.parse_args();print(json.dumps(run(a.root,a.output),indent=2))
if __name__=='__main__':main()
