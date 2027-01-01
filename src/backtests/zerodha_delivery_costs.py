"""Verified current tariff scenario, not a dated historical fee reconstruction."""
from decimal import Decimal as D,ROUND_HALF_UP,localcontext
from pathlib import Path
import json
from .execution_terms import context
POLICY=json.loads((Path(__file__).resolve().parents[2]/'config/research/zerodha_nse_equity_costs_v1.json').read_text())
R={k:D(v) for k,v in POLICY['rates'].items()}
def cents(x):return D(x).quantize(D('.01'),rounding=ROUND_HALF_UP)
def rupees(x):return D(x).quantize(D(1),rounding=ROUND_HALF_UP)
def fill_fee(side,quantity,price,*,intraday=False,dp=True):
 if side not in ['buy','sell'] or type(quantity) is not int or quantity<=0:raise ValueError('Positive whole quantity and supported side required')
 price=D(price)
 if not price.is_finite() or price<=0:raise ValueError('Positive finite fill price required')
 with localcontext(context()):
  n=price*quantity;broker=cents(min(n*R['intraday_brokerage_fraction'],R['intraday_brokerage_cap'])) if intraday else D(0)
  stt=rupees(n*(R['intraday_stt_sell'] if intraday and side=='sell' else D(0) if intraday else R['delivery_stt_'+side]))
  exchange=cents(n*R['nse_transaction']);ipft=cents(n*R['nse_ipft']);sebi=cents(n*R['sebi']);stamp=rupees(n*R['stamp_intraday_buy' if intraday else 'stamp_delivery_buy']) if side=='buy' else D(0)
  gst=cents((broker+exchange+ipft+sebi)*R['gst']);dpbase=R['dp_base_standard'] if side=='sell' and not intraday and dp else D(0);dpgst=cents(dpbase*R['gst'])
  fees=dict(brokerage=broker,STT=stt,NSE_transaction=exchange,NSE_IPFT=ipft,SEBI=sebi,stamp=stamp,GST_trading=gst,DP_base=dpbase,GST_DP=dpgst)
  return dict(**fees,total=sum(fees.values(),D(0)),cost_model_id='VERIFIED_CURRENT_ZERODHA_NSE_EQUITY_V1',classification='INTRADAY_NETTED' if intraday else 'DELIVERY',current_tariff_historical_price_scenario=True,historical_all_in_certified=False,contract_note_aggregation_certified=False)
def calculator_quote(buy,sell,quantity,*,intraday=False):
 """Calculator's aggregate two-leg convention, DP excluded in its display."""
 with localcontext(context()):
  b,x=D(buy)*quantity,D(sell)*quantity
  if type(quantity) is not int or quantity<=0 or min(b,x)<=0:raise ValueError('Positive quote required')
  broker=sum((cents(min(n*R['intraday_brokerage_fraction'],R['intraday_brokerage_cap'])) for n in [b,x]),D(0)) if intraday else D(0)
  stt=rupees(x*R['intraday_stt_sell']) if intraday else rupees((b+x)*R['delivery_stt_buy'])
  ex=sum((cents(n*(R['nse_transaction']+R['nse_ipft'])) for n in [b,x]),D(0));sebi=cents((b+x)*R['sebi']);gst=cents((broker+ex+sebi)*R['gst']);stamp=rupees(b*R['stamp_intraday_buy' if intraday else 'stamp_delivery_buy'])
  fields=dict(brokerage=broker,STT=stt,exchange=ex,GST=gst,SEBI=sebi,stamp=stamp)
  return fields|dict(total_excluding_DP=sum(fields.values(),D(0)),DP_extra=D(0) if intraday else R['dp_base_standard']*(1+R['gst']))
