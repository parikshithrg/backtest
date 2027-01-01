"""Fixed, backward-looking research labels. No classifier fitting or trade filtering."""
from datetime import date
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
TREND_LABELS=('ABOVE_RISING_200','ABOVE_NONRISING_200','NOT_ABOVE_RISING_200','NOT_ABOVE_NONRISING_200')
VOL_LABELS=('VOL_LE20','VOL_GT20')
JOINT_LABELS=tuple(t+'__'+v for t in TREND_LABELS for v in VOL_LABELS)

def volatility_label(value,threshold='0.20'):
 return 'UNKNOWN' if value is None else 'VOL_GT20' if D(value)>D(threshold) else 'VOL_LE20'

def build_labels(rows,policy,blocked=()):
 rows=list(rows);dates=[r['session'] for r in rows]
 if dates!=sorted(set(dates)):raise ValueError('Benchmark dates must be unique and sorted')
 for day in dates:date.fromisoformat(day)
 prices=[];blocked=set(blocked)
 for r in rows:
  x=D(r['close'])
  if not x.is_finite() or x<=0:raise ValueError('Benchmark close must be finite and positive')
  prices.append(None if r.get('all_version_closes_agree') is False or r['session'] in blocked else x)
 result={};n=policy['trend']['level_period'];lag=policy['trend']['slope_lag'];ret_n=20
 with localcontext() as ctx:
  ctx.prec=60
  for i,r in enumerate(rows):
   trend='UNKNOWN';sma=prior_sma=slope=vol=ret=None
   if i>=n+lag-1 and all(x is not None for x in prices[i-n-lag+1:i+1]):
    current=sum((F(x) for x in prices[i-n+1:i+1]),F(0))/n;prior=sum((F(x) for x in prices[i-n-lag+1:i-lag+1]),F(0))/n
    above=F(prices[i])>current;rising=current>prior;trend=('ABOVE_' if above else 'NOT_ABOVE_')+('RISING_200' if rising else 'NONRISING_200');sma=D(current.numerator)/D(current.denominator);prior_sma=D(prior.numerator)/D(prior.denominator);slope=sma/prior_sma-1
   if i>=ret_n and all(x is not None for x in prices[i-ret_n:i+1]):
    returns=[prices[j]/prices[j-1]-1 for j in range(i-ret_n+1,i+1)];mean=sum(returns,D(0))/ret_n;var=sum(((x-mean)**2 for x in returns),D(0))/(ret_n-1);vol=(var*D(policy['volatility']['annualization_observations'])).sqrt();ret=prices[i]/prices[i-ret_n]-1
   vl=volatility_label(vol,policy['volatility']['threshold_annualized']);joint=trend+'__'+vl if 'UNKNOWN' not in (trend,vl) else 'UNKNOWN'
   result[r['session']]=dict(session=r['session'],information_end=r['session'],close=r['close'],sma200=str(sma) if sma is not None else '',sma200_lag20=str(prior_sma) if prior_sma is not None else '',sma200_slope20=str(slope) if slope is not None else '',return20=str(ret) if ret is not None else '',vol20_annualized=str(vol) if vol is not None else '',trend=trend,volatility=vl,joint=joint,reason='KNOWN_BACKWARD_OBSERVED_CLOSE_WINDOW' if joint!='UNKNOWN' else 'WARMUP_OR_BLOCKED_WINDOW',historical_publication_certified=False)
 return result

def attach_label(entry,source,by_session):
 if not source or source>=entry:raise ValueError('Regime source must precede entry')
 row=by_session.get(source)
 if row is None:return dict(regime_source_session=source,trend='UNKNOWN',volatility='UNKNOWN',joint='UNKNOWN',regime_reason='EXACT_SOURCE_SESSION_MISSING')
 if row['information_end']!=source:raise ValueError('Regime contains later information')
 return dict(regime_source_session=source,trend=row['trend'],volatility=row['volatility'],joint=row['joint'],regime_reason=row['reason'],benchmark_close=row['close'],benchmark_vol20=row['vol20_annualized'],benchmark_sma200_slope20=row['sma200_slope20'])
