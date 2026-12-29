"""Hash-bound, narrow conditional baseline contract and fixed signal implementation."""
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from decimal import Decimal
from fractions import Fraction
import hashlib,json
from weakref import WeakValueDictionary
from .data_store import encoded
from .execution_scenarios import SCENARIOS,ObservedSessions,modeled_price,credit_record,capacity_proxy
from .return_accounting import positive_ratio

RUNTIME_ROOT=Path(__file__).resolve().parents[2]

CONTRACT=dict(schema='fixed-first-baseline-v1',series_id='NSE:RELIANCE',actual_from='2007-01-02',actual_through='2019-12-31',
 strategy='TRUE_SMA_CROSSOVER',fast=20,slow=50,warmup_completed_bars=51,requested_entry_quantity=1,initial_model_cash='100000',
 initial_state='FLAT',entry='PREV_FAST_LE_SLOW_AND_CURRENT_FAST_GT_SLOW',exit='PREV_FAST_GE_SLOW_AND_CURRENT_FAST_LT_SLOW',
 entry_retry='NEW_CROSS_ONLY',exit_retry='STICKY_UNTIL_FULLY_SOLD',initial_above_entry=False,
 execution='NEXT_OBSERVED_OPEN_DELIVERY_ONLY',scenario_ids=['LIGHT','CENTRAL','HEAVY'],all_scenarios_mandatory=True,
 cash_dividends_included=False,end_liquidation=False,arbitrary_callbacks_allowed=False,optimization_allowed=False,
 strict_historical_reconstruction_certified=False,live_orders_admitted=False)
_RESOLVED_CAPABILITIES=WeakValueDictionary()

def is_resolved_bundle(value):
 return _RESOLVED_CAPABILITIES.get(id(value)) is value

REQUIRED_ROLES={'native','candidate','causal','terms','scenario_LIGHT','scenario_CENTRAL','scenario_HEAVY','source_audit'}
REQUIRED_CODE={'src/backtests/baseline_admission.py','src/backtests/conditional_baseline.py','src/backtests/execution_scenarios.py','src/backtests/execution_terms.py','src/backtests/historical_execution_terms.py','src/backtests/return_accounting.py','src/backtests/data_store.py'}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(encoded(value)).hexdigest()
def safe_path(root,value):
 p=Path(value);p=(p if p.is_absolute() else root/p).resolve()
 if not p.is_relative_to(root.resolve()):raise ValueError('Admission path outside permitted artifact root')
 return p

def freeze(value):
 if isinstance(value,dict):return MappingProxyType({k:freeze(v) for k,v in value.items()})
 if isinstance(value,list):return tuple(freeze(v) for v in value)
 return value

@dataclass(frozen=True)
class FeatureBar:
 session:str
 forward_close:Fraction
@dataclass(frozen=True)
class MarketBar:
 session:str
 open:Decimal
 close:Decimal
 volume:int
 source_sha256:str
@dataclass(frozen=True)
class ResolvedBaseline:
 contract:object
 market:tuple
 features:tuple
 events:tuple
 decision_allowed:tuple
 terms:tuple
 dataset_origin:str
 audit_sha256:str
 capsule_sha256:str


def crossover(prefix):
 """Fixed 20/50 cross; no current-open/native row or external callback."""
 if not isinstance(prefix,tuple) or any(not isinstance(b,FeatureBar) for b in prefix):raise ValueError('Immutable feature-only prefix required')
 if len(prefix)<51:return None
 values=[b.forward_close for b in prefix[-51:]]
 if any(not isinstance(v,Fraction) or v<=0 for v in values):raise ValueError('Positive exact forward CLOSE features required')
 previous=sum(values[-21:-1],Fraction(0))/20-sum(values[:-1],Fraction(0))/50
 current=sum(values[-20:],Fraction(0))/20-sum(values[1:],Fraction(0))/50
 if previous<=0<current:return 'BUY'
 if previous>=0>current:return 'EXIT'
 return None


def resolve_release(release_path,*,root,allow_fixture=False):
 root=Path(root).resolve();load=lambda p:json.loads(p.read_text())
 release=load(safe_path(root,release_path))
 audit_path=safe_path(root,release['audit_path'])
 if sha(audit_path)!=release['audit_sha256']:raise ValueError('Admission audit hash mismatch')
 audit=load(audit_path)
 if audit.get('state')!='CONDITIONALLY_ADMITTED_FIXED_BASELINE' or audit.get('strict_historical_state')!='REVIEW' or audit.get('live_orders_admitted') is not False or audit.get('model_run_ready') is not True:raise ValueError('Narrow conditional admission required')
 roles=audit.get('audit_report_roles',{})
 if set(roles)!={'source','guard','tests'} or len(set(roles.values()))!=3 or set(roles.values())!=set(audit.get('audit_report_hashes',{})):raise ValueError('Distinct source, guard and test audit roles required')
 for path,h in audit['audit_report_hashes'].items():
  report_path=safe_path(root,path)
  if sha(report_path)!=h:raise ValueError('Independent audit report changed')
  if load(report_path).get('state')!='PASS':raise ValueError('Independent audit did not pass')
 capsule_path=safe_path(root,release['capsule_path'])
 if sha(capsule_path)!=release['capsule_sha256'] or sha(capsule_path)!=audit['capsule_sha256']:raise ValueError('Capsule hash mismatch')
 capsule=load(capsule_path)
 if digest(capsule['contract'])!=digest(CONTRACT) or audit['contract_sha256']!=digest(CONTRACT):raise ValueError('Frozen baseline contract changed')
 fixture=capsule.get('dataset_origin')=='synthetic_admission_fixture'
 if fixture and not allow_fixture:raise ValueError('Synthetic fixture not a production admission')
 if not fixture and capsule.get('dataset_origin')!='conditional_actual_history':raise ValueError('Explicit conditional actual-data origin required')
 if not fixture and root!=RUNTIME_ROOT:raise ValueError('Production receipt must bind the active project root')
 if set(capsule['code_hashes'])!=REQUIRED_CODE:raise ValueError('Complete fixed runtime code pins required')
 for path,h in capsule['code_hashes'].items():
  if sha(safe_path(root,path))!=h or sha(safe_path(RUNTIME_ROOT,path))!=h:raise ValueError('Actual runtime or artifact code changed; re-audit required')
 if set(capsule['files'])!=REQUIRED_ROLES:raise ValueError('Complete data/scenario roles required')
 values={}
 for role,ref in capsule['files'].items():
  p=safe_path(root,ref['path'])
  if sha(p)!=ref['sha256']:raise ValueError('Admitted input changed: '+role)
  values[role]=load(p)
 native=values['native']['rows'];candidate=values['candidate'];causal=values['causal'];terms=values['terms']
 if candidate['state']!='INPUTS_READY' or candidate.get('daily_observed_close_path_certified') is not True or any(len(v)!=len(native) for v in [candidate['raw_close_vector'],candidate['row_unit_basis'],causal['rows']]):raise ValueError('Admitted data count/readiness mismatch')
 if values['source_audit'].get('state')!='PASS':raise ValueError('Source audit not passed')
 if not fixture and (len(native)!=3216 or native[0]['session']!=CONTRACT['actual_from'] or native[-1]['session']!=CONTRACT['actual_through']):raise ValueError('Fixed RELIANCE window mismatch')
 dates=ObservedSessions([n['session'] for n in native]);events=candidate['implemented_unit_events']
 if len({e['event_id'] for e in events})!=len(events) or any(e['effective_on'] not in dates or e['effective_on']<=dates[0] or positive_ratio(e['new_units_per_old_unit'])!=2 for e in events):raise ValueError('Bounded exact1:1bonus schedule required')
 market=[];features=[];basis=Fraction(1)
 for i,(n,c,b,a) in enumerate(zip(native,candidate['raw_close_vector'],candidate['row_unit_basis'],causal['rows'])):
  session=n['session'];v=n['native_values']
  if session!=c['session'] or session!=b['session'] or session!=a['decision_session'] or n['source_sha256']!=c['source_sha256'] or v['close']!=c['close']:raise ValueError('Native/feature/decision binding mismatch')
  if i and a['last_source_session']!=native[i-1]['session']:raise ValueError('Feature lag mismatch')
  for e in events:
   if e['effective_on']==session:basis*=positive_ratio(e['new_units_per_old_unit'])
  unit=positive_ratio(b['eligible_units_per_initial_close_unit'])
  if unit!=basis:raise ValueError('Forward unit basis mismatch')
  op,cl,volume=Decimal(v['open']),Decimal(v['close']),Decimal(v['volume'])
  if any(not x.is_finite() or x<=0 for x in [op,cl]) or not volume.is_finite() or volume<0 or volume!=volume.to_integral_value():raise ValueError('Invalid native execution field')
  market.append(MarketBar(session,op,cl,int(volume),n['source_sha256']))
  features.append(FeatureBar(session,Fraction(Decimal(v['close']))*unit))
 for s in SCENARIOS:
  packet=values['scenario_'+s['id']]
  if packet['scenario']!=s or len(packet['rows'])!=len(native) or packet['backtesting_admitted'] is not False:raise ValueError('Complete unmodified scenario inputs required')
  for i,(bar,row) in enumerate(zip(native,packet['rows'])):
   if bar['session']!=row['session'] or bar['source_sha256']!=row['source_sha256'] or bar['native_values']['open']!=row['raw_open']:raise ValueError('Scenario/native binding mismatch')
   if row['modeled_buy_quote']!=str(modeled_price(bar['native_values']['open'],'buy',s)) or row['modeled_sell_quote']!=str(modeled_price(bar['native_values']['open'],'sell',s)):raise ValueError('Scenario quote mismatch')
   if row['assumed_purchase_credit']!=credit_record(dates,i,s) or row['assumed_sale_cash_release']!=credit_record(dates,i,s):raise ValueError('Scenario credit mismatch')
   if i and (row['previous_volume_source_session']!=dates[i-1] or row['model_max_whole_quantity']!=capacity_proxy(native[i-1]['native_values']['volume'])):raise ValueError('Prior-volume capacity mismatch')
 allowed=tuple(i>=51 and causal['rows'][i]['conditional_state']=='CONDITIONAL_READY' and causal['rows'][i-1]['conditional_state']=='CONDITIONAL_READY' for i in range(len(native)))
 bundle=ResolvedBaseline(freeze(CONTRACT),tuple(market),tuple(features),freeze(candidate['implemented_unit_events']),allowed,freeze(terms),capsule['dataset_origin'],sha(audit_path),sha(capsule_path))
 _RESOLVED_CAPABILITIES[id(bundle)]=bundle
 return bundle
