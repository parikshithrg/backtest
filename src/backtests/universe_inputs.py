"""One-pass normalized packets and causal fixed-rule features. No data fetching."""
from collections.abc import Mapping
from types import SimpleNamespace
from datetime import date
from decimal import Decimal as D,localcontext
from fractions import Fraction
from .baseline_admission import MarketBar,FeatureBar
from .baseline_brackets_v2 import SPEC,BRANCHES,serial
from .execution_scenarios import SCENARIOS
from .execution_terms import context
from .historical_execution_terms import lookup_reference_term,validate_reference_terms
from .universe_kernel import simulate

RECIPE=dict(schema='FIXED_UNIVERSE_SMA_BRACKETS_V1',strategy='SMA20_50_SL5_TP10',parameters={k:v for k,v in SPEC.items() if k not in ('trial_id','primary_path','schema')},account_mode='ISOLATED_STOCK_ACCOUNTS_NOT_SHARED_CAPITAL',source_variants='ALL_DECLARED_PER_PACKET',integer_unit_actions_only=True,optimization=False)

def thaw(v):
 if isinstance(v,Mapping):return {k:thaw(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [thaw(x) for x in v]
 return serial(v)

def day(v):
 if not isinstance(v,str) or date.fromisoformat(v).isoformat()!=v:raise ValueError('Canonical session required')
 return v

def decimal(v):
 d=D(v)
 if not d.is_finite():raise ValueError('Finite values required')
 return d

def crossings(features):
 """O(n) exact rolling SMA; action[i] is known only after close[i-1]."""
 actions=[None]*len(features);fast=slow=Fraction();previous=None
 for j,b in enumerate(features):
  v=b.forward_close;fast+=v;slow+=v
  if j>=20:fast-=features[j-20].forward_close
  if j>=50:slow-=features[j-50].forward_close
  if j>=49:
   diff=fast/20-slow/50
   if previous is not None and j+1<len(features):
    if previous<=0<diff:actions[j+1]='BUY'
    elif previous>=0>diff:actions[j+1]='EXIT'
   previous=diff
 return tuple(actions)

def prepare_packet(packet):
 if packet.get('schema')!='NORMALIZED_RESEARCH_PACKET_V1':raise ValueError('Normalized packet schema required')
 if packet.get('price_basis')!='RAW_UNITS' or packet.get('cash_dividends') is not False:raise ValueError('Explicit raw units/excluded dividends required')
 if packet.get('kind') not in ('historical','synthetic'):raise ValueError('Explicit origin kind required')
 if not isinstance(packet.get('symbol'),str) or not packet['symbol']:raise ValueError('Symbol required')
 if packet['kind']=='synthetic' and not packet['symbol'].startswith('TEST:'):raise ValueError('Synthetic symbols must use TEST: namespace')
 rows=packet['rows'];events=packet['events'];terms=packet['terms'];validate_reference_terms(terms)
 if len(rows)<52:raise ValueError('At least52 observations required for execution study')
 dates=[day(r['session']) for r in rows]
 if dates!=sorted(set(dates)):raise ValueError('Unique ordered dates required')
 if packet['window']!=[dates[0],dates[-1]]:raise ValueError('Exact window binding required')
 factors={};ids=set()
 for e in events:
  if e.get('kind') not in ('BONUS','SPLIT'):raise ValueError('Unsupported economic event requires separate admission')
  if type(e.get('multiplier')) is not int or e['multiplier']<1:raise ValueError('V1 requires positive integer unit multipliers; fractional claims unsupported')
  if e['event_id'] in ids or e['effective_on'] not in dates:raise ValueError('Unique event IDs on observed dates required')
  ids.add(e['event_id']);factors[e['effective_on']]=factors.get(e['effective_on'],1)*e['multiplier']
 market=[];features=[];units=1
 with localcontext(context()):
  for row in rows:
   h=row.get('source_sha256','')
   if len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('Native source SHA required')
   v=row['native_values'];op,hi,lo,cl=[decimal(v[k]) for k in ('open','high','low','close')];vol=decimal(v['volume'])
   if not 0<lo<=min(op,cl)<=max(op,cl)<=hi or vol<=0 or vol!=vol.to_integral_value():raise ValueError('Invalid OHLC/whole positive volume; no silent deletion')
   units*=factors.get(row['session'],1);market.append(MarketBar(row['session'],op,cl,int(vol),h));features.append(FeatureBar(row['session'],Fraction(cl)*units))
  variants=packet['low_variants']
  if not variants or variants.get('NATIVE')!={}:raise ValueError('Unmodified NATIVE path mandatory')
  for name,overlays in variants.items():
   if not name or not name.replace('_','').isalnum():raise ValueError('Safe variant name required')
   for session,value in overlays.items():
    if session not in dates:raise ValueError('Overlay outside observed window')
    v=rows[dates.index(session)]['native_values'];lo=decimal(value)
    if not 0<lo<=min(decimal(v['open']),decimal(v['close'])):raise ValueError('Invalid LOW sensitivity')
  # All dates must have cost-reference coverage before generating a trade.
  for session in dates:
   if lookup_reference_term(terms,kind='COST_COMPONENT',on=session,scope='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY',component='STT')['term'] is None:raise ValueError('Cost reference coverage missing')
 bundle=SimpleNamespace(market=tuple(market),features=tuple(features),events=tuple(events),terms=tuple(terms),decision_allowed=tuple(i>=51 for i in range(len(rows))),dataset_origin=packet['dataset_origin'])
 return bundle,crossings(bundle.features)

def run_packet(packet):
 bundle,actions=prepare_packet(packet);results={}
 with localcontext(context()):
  for s in SCENARIOS:
   for branch in BRANCHES:
    for low,overlays in packet['low_variants'].items():results[f'{s["id"]}_{branch}_{low}']=serial(simulate(bundle,packet['rows'],s,branch,low,overlays,actions))
 return dict(symbol=packet['symbol'],kind=packet['kind'],window=packet['window'],recipe=RECIPE,results=results,all_declared_paths=True,statistical_edge_established=False,strict_historical_execution_certified=False)

def metrics(result):
 rows=[]
 with localcontext(context()):
  for key,r in sorted(result['results'].items()):
   pnls=[D(t['net_pnl']) for t in r['trades']];wins=sum((p for p in pnls if p>0),D(0));loss=-sum((p for p in pnls if p<0),D(0));peak=D(100000);mdd=D(0)
   for mark in r['marks']:
    eq=D(mark['equity']);peak=max(peak,eq);mdd=max(mdd,(peak-eq)/peak)
   end=r['marks'][-1];change=D(end['equity'])-100000
   rows.append(dict(symbol=result['symbol'],kind=result['kind'],path=key,start=result['window'][0],end=result['window'][1],observations=len(r['marks']),closed_trades=len(pnls),closed_net_pnl=str(sum(pnls,D(0))),ending_equity=end['equity'],account_change=str(change),net_profit_factor=str(wins/loss) if loss else 'INF' if wins else None,win_rate_pct=str(D(sum(p>0 for p in pnls))/len(pnls)*100) if pnls else None,max_drawdown_pct=str(mdd*100),model_costs=str(sum((D(f['costs']['total']) for f in r['fills']),D(0))),ending_units=end['units'],opening_gap_rejections=sum(d['reason']=='OPENING_GAP_ALLOCATION_CAP' for d in r['decisions']),account_mode=RECIPE['account_mode']))
 return rows
