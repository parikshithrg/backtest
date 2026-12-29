"""Native action evidence for ISIN boundaries; no date shifts or price factors."""
from collections import Counter
from datetime import date,timedelta
from decimal import Decimal
from fractions import Fraction
import json,re
from pathlib import Path
from .bulk_action_evidence import event_date,subject_kinds
from .data_store import digest,encoded,immutable_write
UNIT={'split','bonus','rights','demerger','merger','consolidation','capital_reduction'}

def case_id(c):return '|'.join(c[k] for k in ('symbol','old_isin','new_isin','new_native_date'))

def explicit_terms(subject):
 if not isinstance(subject,str):return []
 s=subject.casefold();s=re.sub(r'\b(?:rs|re|inr)\.?\s*(?=\d)','',s);s=re.sub(r'/\s*-','',s);s=re.sub(r'\bper\s+share\b','',s);s=re.sub(r'\s+',' ',s);terms=[]
 for m in re.finditer(r'\b(?:split|splt|spl|sub[- ]?division)\b[^\d]{0,100}(\d+(?:\.\d+)?)\s+(?:to)[^\d]{0,20}(\d+(?:\.\d+)?)',s):
  if re.match(r'(?:splt|spl)\b',m[0]) and not re.search(r'(?:\bfv|\bface\s+value)\s*$',s[:m.start()]):continue
  old,new=Decimal(m[1]),Decimal(m[2])
  if old<=new or new<=0:continue
  ratio=Fraction(old)/Fraction(new);terms.append(dict(kind='split',old_face_value_inr=str(old),new_face_value_inr=str(new),declared_new_units_per_old_unit=dict(numerator=ratio.numerator,denominator=ratio.denominator),terms_as_printed=m[0],ratio_applied=False))
 for m in re.finditer(r'\bbonus\b[^\d]{0,25}(\d+)\s*:\s*(\d+)',s):
  if min(int(m[1]),int(m[2]))>0:terms.append(dict(kind='bonus',declared_bonus_units=int(m[1]),existing_units=int(m[2]),terms_as_printed=m[0],ratio_applied=False))
 return list({encoded({k:v for k,v in t.items() if k!='terms_as_printed'}):t for t in terms}.values())

def reconcile_case(case,rows,nearby_days=30):
 left=date.fromisoformat(case['previous_native_date']);right=date.fromisoformat(case['new_native_date'])
 if left>=right:raise ValueError('Reversed native boundary')
 if nearby_days<0:raise ValueError('Negative context horizon')
 exact=[];inside=[];nearby=[];nonunit=[]
 for item in rows:
  r=item['raw_api_row'];sm=r.get('symbol')==case['symbol'];im=r.get('isin') in {case['old_isin'],case['new_isin']}
  if not(sm or im) or not item['ex_date']:continue
  d=date.fromisoformat(item['ex_date'])
  if not left-timedelta(days=nearby_days)<=d<=right+timedelta(days=nearby_days):continue
  terms=explicit_terms(r.get('subject'));kinds=list(item['kinds']);abbrev=not(set(kinds)&UNIT) and any(t['kind']=='split' for t in terms)
  if abbrev:kinds=sorted((set(kinds)-{'unknown'})|{'split'})
  relation='EXACT_PREVIOUS_NATIVE_DATE' if d==left else 'STRICT_NATIVE_BOUNDARY_INTERVAL' if left<d<=right else 'NEARBY_OUTSIDE_INTERVAL_REVIEW_ONLY'
  v={**item,'kinds':kinds,'date_relation':relation,'identity_match_basis':'CURRENT_SYMBOL_AND_API_ISIN_LABEL' if sm and im else 'CURRENT_SYMBOL_ONLY' if sm else 'API_ISIN_LABEL_ONLY','explicit_terms':terms,'abbreviated_split_terms_recognized':abbrev,'economic_continuity_certified':False,'raw_api_isin_not_historical_identity_certificate':True}
  if set(kinds)&UNIT:
   (exact if d==left else inside if left<d<=right else nearby).append(v)
  elif relation!='NEARBY_OUTSIDE_INTERVAL_REVIEW_ONLY':nonunit.append(v)
 supported=inside or exact
 signatures={}
 for v in supported:
  for t in v['explicit_terms']:
   if t['kind']=='split':key=(str(Decimal(t['old_face_value_inr']).normalize()),str(Decimal(t['new_face_value_inr']).normalize()))
   else:
    ratio=Fraction(t['declared_bonus_units'],t['existing_units']);key=(ratio.numerator,ratio.denominator)
   signatures.setdefault(t['kind'],set()).add(key)
 status='DIRECT_INTERVAL_UNIT_EVENT_CANDIDATE' if inside else 'EXACT_PREVIOUS_NATIVE_DATE_UNIT_EVENT_CANDIDATE' if exact else 'NEARBY_UNIT_EVENT_REVIEW_ONLY' if nearby else 'NO_DIRECT_UNIT_EVENT_CANDIDATE'
 return dict(case_id=case_id(case),boundary=case,status=status,exact_interval_unit_candidates=inside,exact_previous_native_date_unit_candidates=exact,nearby_unit_candidates_review_only=nearby,non_unit_boundary_records=nonunit,supported_candidate_has_explicit_terms=any(v['explicit_terms'] for v in supported),conflicting_explicit_term_variants=any(len(values)>1 for values in signatures.values()),combined_terms_need_sequence_review=len(signatures)>1,ex_dates_shifted=False,price_adjustments_applied=False,economic_continuity_certified=False,backtesting_admitted=False,qualification='Ex-date and observed native identifier date remain distinct. Exact-left evidence repairs interval exclusion only. Nearby events are review context, not promoted. No current faceVal or favourable price-jump inference.')

def run_direct(project_root,output):
 root=Path(project_root).resolve();output=Path(output).resolve();bulk=root/'outputs/bulk-evidence-20261215';qp=bulk/'next_repair_queue.json';cases=json.loads(qp.read_bytes())['unit_boundaries_without_candidate_event'];sources=json.loads((bulk/'actions/summary_v3.json').read_bytes())['sources'];rows=[];verified=[]
 if len(cases)!=99 or len({case_id(c) for c in cases})!=99:raise ValueError('Expected frozen99casequeue')
 for source in sources:
  cap=source['capture'];path=Path(source.get('native_path') or source['path']);body=path.read_bytes()
  if digest(body)!=cap['sha256'] or len(body)!=cap['bytes'] or digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))!=cap['capture_id']:raise ValueError('Native capture changed')
  raw=json.loads(body)
  if not isinstance(raw,list):raise ValueError('Expected native API array')
  verified.append(dict(capture=cap,path=str(path),native_path=str(path),role=source['role'],rows=len(raw)))
  for n,r in enumerate(raw,1):
   try:d=event_date(r.get('exDate'))
   except (ValueError,AttributeError):continue
   rows.append(dict(source_sha256=cap['sha256'],source_row_number=n,ex_date=d,kinds=subject_kinds(r.get('subject')),raw_api_row=r))
 results={case_id(c):reconcile_case(c,rows) for c in cases};counts=Counter(x['status'] for x in results.values());exact=[x for v in results.values() for x in v['exact_previous_native_date_unit_candidates']]
 summary=dict(schema='direct-boundary-native-action-summary-v1',cases=99,native_sources=len(verified),native_action_rows=len(rows),status_counts=dict(counts),exact_left_candidate_cases=sum(bool(v['exact_previous_native_date_unit_candidates']) for v in results.values()),strict_interval_candidate_cases=sum(bool(v['exact_interval_unit_candidates']) for v in results.values()),exact_left_source_candidate_records=len(exact),exact_left_identity_match_basis_record_counts=dict(Counter(x['identity_match_basis'] for x in exact)),abbreviated_split_case_count=sum(any(x['abbreviated_split_terms_recognized'] for x in v['exact_previous_native_date_unit_candidates']) for v in results.values()),supported_cases_with_explicit_terms=sum(v['supported_candidate_has_explicit_terms'] for v in results.values()),conflicting_explicit_terms=sum(v['conflicting_explicit_term_variants'] for v in results.values()),combined_terms_sequence_review=sum(v['combined_terms_need_sequence_review'] for v in results.values()),input_queue_path=str(qp),input_queue_sha256=digest(qp.read_bytes()),per_case_sha256=digest(encoded(results)),sources=verified,prices_changed=0,backtesting_admitted=False,network_requests=0)
 immutable_write(output/'per_case_v2.json',encoded(results));immutable_write(output/'summary_v2.json',encoded(summary));return summary

if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--project',type=Path,default=Path(__file__).resolve().parents[2]);a=p.parse_args();s=run_direct(a.project,a.output);print(json.dumps({k:v for k,v in s.items() if k!='sources'},indent=2))
