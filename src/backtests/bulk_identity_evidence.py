"""Bulk dated native-identity evidence, without inferred historical continuity.

A valid native label means an observed symbol/ISIN/series/basis is present and
ISIN syntax/check digit pass. It is not legal-issuer, corporate-action, unit or
execution certification. Blank identifiers are never backward-filled.
"""
import argparse,csv,hashlib,io,json,re,sqlite3
from collections import Counter
from datetime import date,datetime
from functools import lru_cache
from pathlib import Path
from .data_store import digest,encoded,immutable_write

BRIDGE_SHA='6989d499b6a7900c8db9558b32e992a18a08907d6a30493c011a5c1c7de1483a'

@lru_cache(maxsize=8192)
def isin_status(value):
 if not value:return 'MISSING'
 if not isinstance(value,str) or not re.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]',value):return 'INVALID_SYNTAX'
 expanded=''.join(str(ord(c)-55) if c.isalpha() else c for c in value)
 total=sum((2*int(c)//10+2*int(c)%10) if i%2 else int(c) for i,c in enumerate(reversed(expanded)))
 return 'VALID_CHECK_DIGIT' if total%10==0 else 'INVALID_CHECK_DIGIT'


def parse_bridges(body,source_sha=BRIDGE_SHA):
 if digest(body)!=source_sha:raise ValueError('Symbol-change source checksum mismatch')
 reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
 if reader.fieldnames!=['NAME OF THE COMPANY','OLD SYMBOL','NEW SYMBOL','EFFECTIVE DATE']:raise ValueError('Unexpected symbol-change schema')
 out=[]
 for line,row in enumerate(reader,2):
  effective=datetime.strptime(row['EFFECTIVE DATE'].strip(),'%d-%b-%Y').date().isoformat()
  out.append(dict(old_symbol=row['OLD SYMBOL'].strip(),new_symbol=row['NEW SYMBOL'].strip(),effective_on=effective,issuer_as_printed=row['NAME OF THE COMPANY'].strip(),source_sha256=source_sha,source_csv_line=line))
 return out


def transition_bridge(old_symbol,new_symbol,last_old,first_new,bridges):
 """Only exact directed native-symbol transitions with effective date in bracket."""
 return [b for b in bridges if b['old_symbol']==old_symbol and b['new_symbol']==new_symbol and last_old<b['effective_on']<=first_new]


def analyze_identity(symbol,records,metadata,bridges=()):
 groups={};records_count=0;payload_errors=[]
 for record in records:
  records_count+=1;day=record['session'];date.fromisoformat(day)
  groups.setdefault(day,[])
  raw=record['payload']
  try:
   p=json.loads(raw) if isinstance(raw,str) else raw
   if not isinstance(p,dict):raise ValueError('Payload is not an object')
   if any(p.get(k) is not None and not isinstance(p.get(k),str) for k in ('raw_symbol','raw_isin','trading_series','price_basis')):raise ValueError('Native identity label is not text')
  except (ValueError,TypeError):
   payload_errors.append(dict(session=day,code='INVALID_IDENTITY_PAYLOAD'));continue
  if isinstance(raw,str) and digest(raw.encode())!=record['payload_hash']:
   payload_errors.append(dict(session=day,code='PAYLOAD_HASH_MISMATCH'));continue
  label=(p.get('raw_symbol') or '',p.get('raw_isin') or '',p.get('trading_series') or '',p.get('price_basis') or '')
  groups[day].append(dict(label=label,sha=record['sha'],payload_hash=record.get('payload_hash','')))
 selected=[];conflicts=[];count=Counter();all_isins=set()
 for day,versions in sorted(groups.items()):
  if not versions:continue
  labels={v['label'] for v in versions}
  if len(labels)!=1:
   conflicts.append(dict(session=day,code='CONFLICTING_NATIVE_IDENTITY_LABELS',labels=[list(x) for x in sorted(labels)]));continue
  chosen=min(versions,key=lambda v:v['sha']);label=chosen['label'];state=isin_status(label[1]);count[state]+=1
  if label[1]:all_isins.add(label[1])
  valid=bool(label[0] and label[2] and label[3] and state=='VALID_CHECK_DIGIT')
  count['VALID_NATIVE_LABEL']+=valid
  selected.append(dict(session=day,label=label,sha=chosen['sha'],payload_hash=chosen['payload_hash'],isin_state=state,valid=valid))
 segments=[];transitions=[]
 for row in selected:
  label=row['label']
  if not segments or tuple(segments[-1]['label'])!=label:
   if segments:
    previous=segments[-1];changed=[k for k,a,b in zip(['raw_symbol','raw_isin','trading_series','price_basis'],previous['label'],label) if a!=b]
    matches=transition_bridge(previous['raw_symbol'],label[0],previous['observed_to'],row['session'],bridges) if 'raw_symbol' in changed else []
    transitions.append(dict(session=row['session'],prior_observed=previous['observed_to'],changed_fields=changed,old_label=previous['label'],new_label=list(label),official_symbol_change_matches=matches,economic_continuity_certified=False))
   segments.append(dict(label=list(label),raw_symbol=label[0],raw_isin=label[1],trading_series=label[2],price_basis=label[3],isin_status=row['isin_state'],native_label_state='PASS' if row['valid'] else 'REVIEW',native_label_capability='Dated native quoted identity fields only',observed_from=row['session'],observed_to=row['session'],observations=0,first_source_sha256=row['sha'],last_source_sha256=row['sha'],_hash=hashlib.sha256()))
  segment=segments[-1];segment['observed_to']=row['session'];segment['observations']+=1;segment['last_source_sha256']=row['sha'];segment['_hash'].update(encoded([row['session'],row['sha'],row['payload_hash']]))
 for seg in segments:seg['source_version_manifest_sha256']=seg.pop('_hash').hexdigest()
 valid_segments=[s for s in segments if s['native_label_state']=='PASS'];latest=selected[-1] if selected else None;member=metadata.get('isin')
 result=dict(schema='bulk-native-identity-stock-v1',symbol=symbol,source_versions=records_count,observed_sessions=len(groups),selected_label_sessions=len(selected),observed_from=min(groups) if groups else None,observed_to=max(groups) if groups else None,missing_isin_observations=count['MISSING'],nonempty_isin_observations=sum(v for k,v in count.items() if k.startswith('INVALID_') or k=='VALID_CHECK_DIGIT'),valid_isin_observations=count['VALID_CHECK_DIGIT'],invalid_isin_observations=count['INVALID_SYNTAX']+count['INVALID_CHECK_DIGIT'],isin_syntax_errors=count['INVALID_SYNTAX'],isin_check_digit_errors=count['INVALID_CHECK_DIGIT'],valid_native_label_observations=count['VALID_NATIVE_LABEL'],distinct_native_isins=sorted(all_isins),current_member_isin=member,current_member_isin_status=isin_status(member),last_native_isin=latest['label'][1] if latest else None,last_native_isin_matches_current_member=bool(latest and member and latest['label'][1]==member),current_member_match_scope='Last observed dated native row only; not historical continuity',metadata_unit=metadata.get('unit'),metadata_currency=metadata.get('currency'),metadata_basis=metadata.get('price_basis'),segments=segments,segment_count=len(segments),valid_native_label_segment_count=len(valid_segments),first_valid_native_label_date=min((s['observed_from'] for s in valid_segments),default=None),last_valid_native_label_date=max((s['observed_to'] for s in valid_segments),default=None),known_identity_boundary_dates=[x['session'] for x in transitions],transitions=transitions,identity_conflicts=conflicts,payload_errors=payload_errors,identity_state='BLOCKED' if payload_errors or conflicts or count['INVALID_SYNTAX'] or count['INVALID_CHECK_DIGIT'] else 'REVIEW',economic_continuity_certified=False,price_unit_continuity_certified=False,corporate_action_coverage_certified=False,adjusted_return_capability=False,backtesting_admitted=False,limitations=['ISIN check digit validates form, not issuer authenticity or economic continuity.','Native label PASS is field-level only; not a complete identity audit PASS.','Current membership is not historical membership; no backward identifier fill.','Exact symbol-change matches do not certify splits, mergers, issuer continuity or unchanged units.','Observed segment dates do not certify contiguous exchange sessions.'])
 return result


def file_hash(path):
 h=hashlib.sha256()
 with Path(path).open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()


def run_bulk_identity(snapshot_dir,output_dir):
 snapshot_dir=Path(snapshot_dir).resolve();output_dir=Path(output_dir).resolve();load=lambda p:json.loads(p.read_text());manifest=load(snapshot_dir/'manifest.json');stocks=load(snapshot_dir/'stocks.json');proof=load(snapshot_dir/'shared_verification.json')['sources']
 if file_hash(manifest['database_path'])!=manifest['database_sha256']:raise ValueError('Frozen database changed')
 if digest(encoded(stocks))!=manifest['stock_manifest_hash']:raise ValueError('Stock manifest changed')
 native=proof[BRIDGE_SHA]
 if not native['passed']:raise ValueError('Official symbol-change source unverified')
 bridges=parse_bridges(Path(native['frozen_path']).read_bytes())
 c=sqlite3.connect(Path(manifest['database_path']).as_uri()+'?mode=ro&immutable=1',uri=True);results={}
 try:
  for stock in stocks:
   records=(dict(session=d,sha=s,payload=p,payload_hash=h) for d,s,p,h in c.execute('select session,sha,payload,payload_hash from observations where series_id=? and session>=? order by session,sha',(stock['series_id'],manifest['working_start'])))
   results[stock['symbol']]=analyze_identity(stock['symbol'],records,stock['metadata'],bridges)
 finally:c.close()
 if len(results)!=500:raise ValueError('Unexpected stock count')
 immutable_write(output_dir/'per_stock.json',encoded(results))
 fields=['symbol','state','observed_from','observed_to','observations','raw_symbol','raw_isin','isin_status','trading_series','price_basis','first_source_sha256','last_source_sha256','source_version_manifest_sha256'];stream=io.StringIO();writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
 for symbol,result in results.items():
  for seg in result['segments']:writer.writerow(dict(symbol=symbol,state=seg['native_label_state'],**{k:seg[k] for k in fields if k in seg}))
 immutable_write(output_dir/'segments.csv',stream.getvalue().encode())
 counts=Counter()
 for r in results.values():
  for key in ['source_versions','observed_sessions','missing_isin_observations','nonempty_isin_observations','valid_isin_observations','invalid_isin_observations','valid_native_label_observations','segment_count','valid_native_label_segment_count']:counts[key]+=r[key]
 summary=dict(schema='bulk-native-identity-summary-v1',snapshot_id=manifest['snapshot_id'],stock_count=len(results),counts=dict(counts),last_native_matches_current_member_stocks=sum(r['last_native_isin_matches_current_member'] for r in results.values()),stocks_with_missing_historical_isins=sum(r['missing_isin_observations']>0 for r in results.values()),stocks_with_invalid_isins=sum(r['invalid_isin_observations']>0 for r in results.values()),stocks_with_label_conflicts=sum(bool(r['identity_conflicts']) for r in results.values()),official_symbol_transition_matches=sum(len(t['official_symbol_change_matches']) for r in results.values() for t in r['transitions']),states=dict(Counter(r['identity_state'] for r in results.values())),economic_continuity_pass_stocks=0,price_unit_continuity_pass_stocks=0,backtesting_admitted=False,source_hashes=[BRIDGE_SHA],inputs=dict(database_sha256=manifest['database_sha256'],stock_manifest_hash=manifest['stock_manifest_hash']),per_stock_sha256=digest(encoded(results)),limitations='Field-level native identity labels and exact symbol-change brackets only; no full-history economic/ISIN/unit continuity certificate')
 immutable_write(output_dir/'summary.json',encoded(summary));return summary


def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--output',type=Path,required=True);args=p.parse_args();print(json.dumps(run_bulk_identity(args.snapshot,args.output),indent=2))
if __name__=='__main__':main()
