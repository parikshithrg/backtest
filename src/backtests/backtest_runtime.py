"""Per-run immutable SMA rules and prefix-preserving source window adapter."""
from types import MappingProxyType,SimpleNamespace
from dataclasses import dataclass
from decimal import Decimal as D,localcontext,ROUND_CEILING,ROUND_FLOOR
from fractions import Fraction
from bisect import bisect_left,bisect_right
from .baseline_admission import MarketBar,FeatureBar
from .execution_scenarios import modeled_price,SCENARIOS
from .execution_terms import context
from .baseline_brackets_v2 import serial
from .individual_pf import trade_stats

@dataclass(frozen=True)
class RuntimeRules:
 config:object
 def __post_init__(self):object.__setattr__(self,'config',MappingProxyType(dict(self.config)))
 @property
 def spec(self):return self.config
 def levels(self,entry):
  with localcontext(context()):
   entry=D(entry);tick=D('.05');stop=(entry*(1-D(self.config['stop_fraction']))/tick).to_integral_value(rounding=ROUND_CEILING)*tick;target=(entry*(1+D(self.config['target_fraction']))/tick).to_integral_value(rounding=ROUND_CEILING)*tick
   if not 0<stop<entry<target:raise ValueError('Tick-valid bracket required')
   return stop,target
 def requested_quantity(self,previous_close,today_bonus_factor,s):
  with localcontext(context()):return int((D(self.config['allocation_notional'])/modeled_price(D(previous_close)/today_bonus_factor,'buy',s)).to_integral_value(rounding=ROUND_FLOOR))
 def crossings(self,features):
  fast_n=self.config['fast'];slow_n=self.config['slow'];fast=slow=Fraction();previous=None;actions=[None]*len(features)
  for j,b in enumerate(features):
   fast+=b.forward_close;slow+=b.forward_close
   if j>=fast_n:fast-=features[j-fast_n].forward_close
   if j>=slow_n:slow-=features[j-slow_n].forward_close
   if j>=slow_n-1:
    diff=fast/fast_n-slow/slow_n
    if previous is not None and j+1<len(features):
     if previous<=0<diff:actions[j+1]='BUY'
     elif previous>=0>diff:actions[j+1]='EXIT'
    previous=diff
  return tuple(actions)

def prepare_episode(episode,config):
 rules=RuntimeRules(config);rows=episode['rows'];dates=[r['session'] for r in rows]
 mode=episode.get('feature_price_mode','RAW_FORWARD_UNITS')
 if mode not in ('RAW_FORWARD_UNITS','KITE_ADJUSTED_CLOSE_RESEARCH_V1'):raise ValueError('Unsupported feature price mode')
 if dates!=sorted(set(dates)):raise ValueError('Unique ordered source dates required')
 begin=bisect_left(dates,config['start']);end=bisect_right(dates,config['end'])
 if begin>=end:return None,()
 first=max(0,begin-1);factors={}
 for e in episode['events']:
  if type(e['multiplier']) is not int or e['multiplier']<1 or e['effective_on'] not in dates:raise ValueError('Unsupported unit event')
  factors[e['effective_on']]=factors.get(e['effective_on'],1)*e['multiplier']
 market=[];features=[];units=1
 for r in rows[:end]:
  v=r['native_values'];op,hi,lo,cl,vol=[D(v[k]) for k in ('open','high','low','close','volume')]
  if not all(x.is_finite() for x in (op,hi,lo,cl,vol)) or not 0<lo<=min(op,cl)<=max(op,cl)<=hi or vol<=0 or vol!=int(vol):raise ValueError('Invalid source bar')
  units*=factors.get(r['session'],1)
  feature=Fraction(cl)*units
  if mode=='KITE_ADJUSTED_CLOSE_RESEARCH_V1':
   research=r['research_price'];value=D(research['close'])
   if research['session']!=r['session'] or not value.is_finite() or value<=0 or not research.get('source_task_id') or not research.get('source_sha256') or research.get('source_row_number') is None:raise ValueError('Invalid research price provenance')
   feature=Fraction(value)
  elif 'research_price' in r:raise ValueError('Research price requires explicit feature mode')
  market.append(MarketBar(r['session'],op,cl,int(vol),r['source_sha256']));features.append(FeatureBar(r['session'],feature))
 actions=rules.crossings(features)[first:end];selected_dates=dates[first:end]
 bundle=SimpleNamespace(market=tuple(market[first:end]),features=tuple(features[first:end]),native=rows[first:end],events=tuple(e for e in episode['events'] if e['effective_on'] in selected_dates),terms=(),decision_allowed=tuple(i>=rules.config['slow']+1 and i>=begin for i in range(first,end)),dataset_origin='EXPLORATORY_VERSIONED_PRODUCT_INPUT',source_indices=tuple(range(first,end)),evaluation_start_index=begin-first,source_dates=tuple(dates[:end]))
 return bundle,actions

def path_metrics(symbol,episode_id,key,r,initial_cash):
 stats=trade_stats(r['trades']);marks=r['marks'];peak=D(initial_cash);dd=D(0)
 for m in marks:
  eq=D(m['equity']);peak=max(peak,eq);dd=max(dd,(peak-eq)/peak)
 return dict(symbol=symbol,episode_id=episode_id,path=key,start=marks[0]['session'],end=marks[-1]['session'],observations=len(marks),**stats,ending_equity=marks[-1]['equity'],account_change=str(D(marks[-1]['equity'])-D(initial_cash)),max_drawdown_pct=str(dd*100),model_costs=str(sum((D(f['costs']['total']) for f in r['fills']),D(0))),ending_units=marks[-1]['units'])

def run_independent(symbol,packet,config,benchmark=None):
 from .product_independent import simulate
 from .regime_filter import eligibility
 rules=RuntimeRules(config);episodes=[]
 for ep in packet.get('episodes',[]):
  bundle,actions=prepare_episode(ep,config)
  if bundle is None:continue
  if config['regime']!='NONE':
   if benchmark is None:raise ValueError('Versioned benchmark required')
   full_gates=eligibility(bundle.source_dates,benchmark);actions=tuple(None if a=='BUY' and (full_gates[b.session]['state']=='UNKNOWN' or config['regime']=='NIFTY50_SMA200' and full_gates[b.session]['state']!='BULLISH') else a for a,b in zip(actions,bundle.market))
  result={};metrics=[]
  with localcontext(context()):
   for scenario in SCENARIOS:
    if scenario['id'] not in config['costs']:continue
    for branch in config['branches']:
     for low,overrides in sorted(ep['low_variants'].items()):
      key=f'{scenario["id"]}_{branch}_{low}';r=simulate(bundle,bundle.native,scenario,branch,low,overrides,actions,rules=rules)
      r['marks']=r['marks'][bundle.evaluation_start_index:];r=serial(r)
      metrics.append(path_metrics(symbol,ep['episode_id'],key,r,config['initial_cash']));result[key]=r
  episodes.append(dict(episode_id=ep['episode_id'],window=[bundle.native[bundle.evaluation_start_index]['session'],bundle.native[-1]['session']],paths=result,metrics=metrics))
 return dict(symbol=symbol,status='COMPLETE' if episodes else 'NO_DATA_IN_WINDOW' if packet.get('episodes') else packet.get('status','NO_DATA_IN_WINDOW'),metadata={k:v for k,v in packet.items() if k!='episodes'},episodes=episodes,independent_episode_accounts=True,strict_historical_certification=False)
