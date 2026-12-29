"""Self-contained synthetic receipt fixture; no real stock signals."""
from pathlib import Path
from datetime import date,timedelta
import json,hashlib,shutil
from fractions import Fraction
from backtests.data_store import encoded
from backtests.baseline_admission import CONTRACT,REQUIRED_CODE,digest
from backtests.execution_scenarios import SCENARIOS,ObservedSessions,modeled_price,credit_record,capacity_proxy
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def make_fixture(root,closes=None,events=None):
 root=Path(root);root.mkdir(parents=True,exist_ok=True)
 for file in REQUIRED_CODE:
  p=root/file;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/file,p)
 events=events or []
 closes=closes or ['100']*50+['120','1','200']+['100']*15
 dates=ObservedSessions([(date(2019,1,1)+timedelta(days=i)).isoformat() for i in range(len(closes))]);native=[];raw=[];basis=[];causal=[]
 for i,(day,close) in enumerate(zip(dates,closes)):
  h=f'{i+1:064x}';native.append(dict(session=day,source_sha256=h,native_values=dict(open='100',close=str(close),volume='100000')))
  raw.append(dict(session=day,source_sha256=h,close=str(close)));unit=1
  for e in events:
   if e['effective_on']<=day:unit*=2
  basis.append(dict(session=day,eligible_units_per_initial_close_unit=dict(numerator=unit,denominator=1)))
  causal.append(dict(decision_session=day,last_source_session=dates[i-1] if i else None,conditional_state='CONDITIONAL_READY' if i>=50 else 'NOT_READY'))
 refs=[dict(source_sha256='a'*64,locator='synthetic known-rate fixture')]
 term=dict(id='stt',kind='COST_COMPONENT',component='STT',scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',state='SOURCE_SUPPORTED_REFERENCE',valid_from='2007-01-01',valid_through='2019-12-31',basis='TURNOVER',rate_fraction='.001',sides=['buy','sell'],references=refs)
 values=dict(native=dict(rows=native),candidate=dict(state='INPUTS_READY',daily_observed_close_path_certified=True,raw_close_vector=raw,row_unit_basis=basis,implemented_unit_events=events),causal=dict(rows=causal),terms=[term],source_audit=dict(state='PASS',scope='SYNTHETIC_FIXTURE'))
 for s in SCENARIOS:
  rows=[]
  for i,n in enumerate(native):rows.append(dict(session=n['session'],source_sha256=n['source_sha256'],raw_open='100',modeled_buy_quote=str(modeled_price(100,'buy',s)),modeled_sell_quote=str(modeled_price(100,'sell',s)),assumed_purchase_credit=credit_record(dates,i,s),assumed_sale_cash_release=credit_record(dates,i,s),previous_volume_source_session=dates[i-1] if i else None,model_max_whole_quantity=100 if i else 0))
  values['scenario_'+s['id']]=dict(scenario=dict(s),rows=rows,backtesting_admitted=False)
 files={}
 for role,value in values.items():
  p=root/(role+'.json');p.write_bytes(encoded(value));files[role]=dict(path=p.name,sha256=sha(p))
 capsule=dict(schema='baseline-capsule-v1',contract=CONTRACT,dataset_origin='synthetic_admission_fixture',files=files,code_hashes={file:sha(root/file) for file in REQUIRED_CODE})
 (root/'capsule.json').write_bytes(encoded(capsule))
 reports={}
 for name in ['source-audit','guard-audit','test-audit']:
  p=root/(name+'.json');p.write_bytes(encoded(dict(state='PASS',synthetic_fixture=True)));reports[p.name]=sha(p)
 audit=dict(state='CONDITIONALLY_ADMITTED_FIXED_BASELINE',strict_historical_state='REVIEW',live_orders_admitted=False,audit_report_hashes=reports,audit_report_roles={'source':'source-audit.json','guard':'guard-audit.json','tests':'test-audit.json'},model_run_ready=True,capsule_sha256=sha(root/'capsule.json'),contract_sha256=digest(CONTRACT))
 (root/'audit.json').write_bytes(encoded(audit));release=dict(audit_path='audit.json',audit_sha256=sha(root/'audit.json'),capsule_path='capsule.json',capsule_sha256=sha(root/'capsule.json'))
 (root/'release.json').write_bytes(encoded(release));return root/'release.json'
