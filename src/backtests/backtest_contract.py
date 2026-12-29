"""Validated single-experiment product contract; no parameter search or live orders.

Canonical values are JSON-safe. Runtime operational settings (e.g. workers) are
validated separately and cannot silently change the economic configuration.
"""
from datetime import date
from decimal import Decimal,InvalidOperation,localcontext
import hashlib,json,re

SCHEMA='UNIFIED_BACKTEST_SPEC_V1'
START='2000-01-01'
END='2026-11-30'
COSTS=('LIGHT','CENTRAL','HEAVY')
BRANCHES=('STOP_FIRST','TARGET_FIRST')
FIELDS={'schema','strategy','mode','symbols','universe','start','end','initial_cash','allocation_notional','fast','slow','stop_fraction','target_fraction','regime','costs','branches','max_positions','priority'}

def _enum(value,values,name):
 if not isinstance(value,str) or value.upper() not in values:raise ValueError(f'Unsupported {name}')
 return value.upper()

def _integer(value,name,low,high):
 if type(value) is not int or not low<=value<=high:raise ValueError(f'{name} must be an integer from {low} to {high}')
 return value

def _number_impl(value,name,*,money=False):
 if type(value) not in (str,int,float,Decimal):raise ValueError(f'{name} must be numeric')
 try:v=Decimal(str(value))
 except (InvalidOperation,ValueError):raise ValueError(f'Invalid {name}') from None
 if not v.is_finite() or v<=0 or v>Decimal('1000000000000'):raise ValueError(f'Invalid {name}')
 # Bound precision/exponents to avoid pathological configuration arithmetic.
 if v.adjusted() < -12 or len(v.as_tuple().digits)>24:raise ValueError(f'Excessive precision for {name}')
 if money and v!=v.quantize(Decimal('.01')):raise ValueError(f'{name} must use whole paise')
 return format(v,'f').rstrip('0').rstrip('.') if '.' in format(v,'f') else format(v,'f')

def _number(value,name,*,money=False):
 with localcontext() as ctx:
  ctx.prec=64
  return _number_impl(value,name,money=money)

def _day(value,name,start=START,end=END):
 if not isinstance(value,str):raise ValueError(f'Canonical {name} date required')
 try:d=date.fromisoformat(value)
 except ValueError:raise ValueError(f'Invalid {name}') from None
 if d.isoformat()!=value or not start<=value<=end:raise ValueError(f'{name} outside selected available-data scope')
 return value

def _choices(value,available,name):
 if not isinstance(value,(list,tuple)) or not value:raise ValueError(f'Nonempty {name} list required')
 chosen={_enum(v,available,name) for v in value}
 return [v for v in available if v in chosen]

def normalize_spec(request,*,available_start=START,available_end=END):
 """Return a fresh canonical configuration, rejecting ignored/unknown settings."""
 if not isinstance(request,dict):raise ValueError('Backtest configuration object required')
 unknown=set(request)-FIELDS
 if unknown:raise ValueError('Unknown settings: '+','.join(sorted(unknown)))
 if request.get('schema',SCHEMA)!=SCHEMA:raise ValueError('Unsupported configuration schema')
 symbols=request.get('symbols');universe=request.get('universe')
 if symbols is not None:
  if universe is not None:raise ValueError('Select symbols OR a universe, not both')
  if not isinstance(symbols,(list,tuple)) or not symbols or len(symbols)>500:raise ValueError('One to 500 symbols required')
  normalized=[]
  for s in symbols:
   if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9&_.-]{0,39}',s):raise ValueError('Invalid stock symbol')
   normalized.append(s.upper())
  symbols=sorted(set(normalized));universe=None
 else:universe=_enum('NIFTY500' if universe is None else universe,('NIFTY500',),'universe')
 out=dict(schema=SCHEMA,strategy=_enum(request.get('strategy','SMA_CROSSOVER'),('SMA_CROSSOVER',),'strategy'),mode=_enum(request.get('mode','INDEPENDENT'),('INDEPENDENT','SHARED'),'mode'),symbols=symbols,universe=universe,
  start=_day(request.get('start',available_start),'start',available_start,available_end),end=_day(request.get('end',available_end),'end',available_start,available_end),initial_cash=_number(request.get('initial_cash','100000'),'initial_cash',money=True),allocation_notional=_number(request.get('allocation_notional','25000'),'allocation_notional',money=True),
  fast=_integer(request.get('fast',20),'fast',1,499),slow=_integer(request.get('slow',50),'slow',2,500),stop_fraction=_number(request.get('stop_fraction','0.05'),'stop_fraction'),target_fraction=_number(request.get('target_fraction','0.10'),'target_fraction'),
  regime=_enum(request.get('regime','NONE'),('NONE','NIFTY50_SMA200','MATCHED_COVERAGE'),'regime'),costs=_choices(request.get('costs',list(COSTS)),COSTS,'costs'),branches=_choices(request.get('branches',list(BRANCHES)),BRANCHES,'branches'),max_positions=_integer(request.get('max_positions',4),'max_positions',1,500),priority=_enum(request.get('priority','SYMBOL_ASC'),('SYMBOL_ASC','SYMBOL_DESC'),'priority'))
 if out['start']>=out['end']:raise ValueError('End must be later than start')
 if out['fast']>=out['slow']:raise ValueError('Fast SMA must be shorter than slow SMA')
 if Decimal(out['allocation_notional'])>Decimal(out['initial_cash']):raise ValueError('Entry budget exceeds initial cash')
 if Decimal(out['stop_fraction'])>=1:raise ValueError('Stop fraction must be below one')
 if Decimal(out['target_fraction'])>10:raise ValueError('Target fraction must be at most ten')
 return out

def validate_workers(workers):return _integer(workers,'workers',1,4)

def spec_hash(spec,*,available_start=START,available_end=END):
 return hashlib.sha256(json.dumps(normalize_spec(spec,available_start=available_start,available_end=available_end),sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def strategy_registry(*,available_start=START,available_end=END):
 return dict(schema='UNIFIED_STRATEGY_REGISTRY_V1',strategies=[dict(id='SMA_CROSSOVER',version=1,name='True SMA crossover with brackets',modes=['INDEPENDENT','SHARED'],defaults=normalize_spec({},available_start=available_start,available_end=available_end),parameter_search=False,cash_dividends=False,forced_end_liquidation=False)],available_data=dict(start=available_start,end=available_end,universe='NIFTY500',scope='VERSIONED_AVAILABLE_DATA_EXPLORATORY_NOT_CERTIFIED_COMPLETE_HISTORY'),live_orders=False)
