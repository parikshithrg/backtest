"""Reconcile every open absence to existing raw and alternate-exchange evidence."""
from pathlib import Path
import json,csv,hashlib,argparse
from collections import Counter,defaultdict
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);args=p.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
paths=[root/'outputs/cross-exchange-coverage-20261127/gap_evidence.json',root/'outputs/gap-evidence-v1/gap_evidence.json']
cross=json.loads(paths[0].read_text())['gaps'];raw=json.loads(paths[1].read_text())['gaps'];index={(g['symbol'],g['session']):g for g in raw};assert len(index)==len(raw)
reviewed={'BEL':'docs/BEL_FORCEMOT_FACT_GAP_INVESTIGATION.md','FORCEMOT':'docs/BEL_FORCEMOT_FACT_GAP_INVESTIGATION.md','FACT':'docs/BEL_FORCEMOT_FACT_GAP_INVESTIGATION.md','MINDACORP':'docs/MINDACORP_HISTORY_REVIEW.md','TATACOMM':'docs/VSNL_HISTORY_REVIEW.md'}
# Resolve actual report name rather than assume an existing document.
for s in ('BEL','FORCEMOT','FACT'):
 candidates=list((root/'docs').glob('*GAP*INVEST*'))
 reviewed[s]=str(candidates[0].relative_to(root)) if len(candidates)==1 else 'data/public_collection/gap_investigations.json'
rows=[]
for g in cross:
 key=g['symbol'],g['session'];assert key in index;r=index[key];assert r['verified_archives'] and not r['failed_archives']
 assert r['classification'] in ('no_matching_row_in_verified_archive','noneligible_series_row_present'),key
 task='HISTORICAL_SERIES_DEFINITION' if r['candidates'] else {'NO_COLLECTED_BSE_ROW':'OLDER_ARCHIVE_OR_LISTING_EVIDENCE','BSE_QUOTE_AVAILABLE_IDENTITY_UNVERIFIED':'DATED_CROSS_EXCHANGE_IDENTITY','BSE_QUARANTINED_DATE_REVIEW':'BSE_QUARANTINE_REVIEW'}[g['classification']]
 rows.append(dict(symbol=g['symbol'],session=g['session'],task=task,raw_classification=r['classification'],bse_classification=g['classification'],verified_nse_archive_sha256=r['verified_archives'],alternate_source_sha256=g['source_sha256'],excluded_rows=r['candidates'],existing_investigation=reviewed.get(g['symbol']),status='OPEN',next_action={'HISTORICAL_SERIES_DEFINITION':'Obtain period-specific exchange series/instrument definitions before eligibility review','OLDER_ARCHIVE_OR_LISTING_EVIDENCE':'Find earlier public archive or dated dealings/suspension evidence; do not repeat unchanged verified archives','DATED_CROSS_EXCHANGE_IDENTITY':'Verify dated issuer/ISIN continuity; retain BSE series separately','BSE_QUARANTINE_REVIEW':'Resolve preserved conflicting source rows without selecting a favourable quote'}[task]))
assert len(rows)==34746 and len({(r['symbol'],r['session']) for r in rows})==34746
(out/'gap_worklist.json').write_text(json.dumps(dict(schema='historical-gap-worklist-v1',scope='Unresolved observed-reference absences; no closure or price recovery implied',input_hashes={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},gaps=rows),sort_keys=True))
by=defaultdict(list)
for r in rows:by[r['symbol'],r['task']].append(r)
summary=[]
for (s,t),items in by.items():
 summary.append(dict(symbol=s,task=t,unresolved_dates=len(items),first=min(r['session'] for r in items),last=max(r['session'] for r in items),existing_investigation=reviewed.get(s,''),priority_basis='Fresh identity evidence can qualify existing separate quotes' if t=='DATED_CROSS_EXCHANGE_IDENTITY' else 'Unresolved absence or exclusion; fresh source evidence required'))
summary.sort(key=lambda r:(bool(r['existing_investigation']),{'BSE_QUARANTINE_REVIEW':0,'HISTORICAL_SERIES_DEFINITION':1,'DATED_CROSS_EXCHANGE_IDENTITY':2,'OLDER_ARCHIVE_OR_LISTING_EVIDENCE':3}[r['task']],-r['unresolved_dates'],r['symbol']))
with (out/'gap_batch_queue.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
counts=Counter(r['task'] for r in rows)
result=dict(status='ALL_OPEN_GAPS_RECONCILED_TO_PRIOR_EVIDENCE',gaps=len(rows),symbols=len({r['symbol'] for r in rows}),batch_tickets=len(summary),tasks=dict(counts),unmatched_evidence=0,new_price_observations=0,gaps_resolved=0,already_retained_anomalies_excluded_from_worklist=sum(r['classification']=='eligible_row_present_requires_review' for r in raw),next_fresh_identity_batches=[r for r in summary if r['task']=='DATED_CROSS_EXCHANGE_IDENTITY' and not r['existing_investigation']][:10])
(out/'gap_queue_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
