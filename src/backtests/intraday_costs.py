"""Explicit per-order current-tariff scenario, not historical fee certification."""
from decimal import Decimal as D,ROUND_HALF_UP,localcontext

def fill_cost(quantity,price,side,anchor):
    if type(quantity) is not int or quantity<=0 or side not in ('buy','sell'):raise ValueError('Whole positive fill and buy/sell required')
    price=D(price)
    if not price.is_finite() or price<=0:raise ValueError('Positive finite fill price required')
    with localcontext() as c:
        c.prec=40;value=price*quantity;rounding=lambda x:x.quantize(D('.01'),rounding=ROUND_HALF_UP)
        brokerage=rounding(min(value*D(anchor['brokerage_fraction']),D(anchor['brokerage_cap_per_order'])))
        exchange=rounding(value*D(anchor['nse_transaction_fraction']));sebi=rounding(value*D(anchor['sebi_fraction']))
        parts=dict(brokerage=brokerage,exchange=exchange,sebi=sebi,
                   stt=rounding(value*D(anchor['stt_sell_fraction'])) if side=='sell' else D('0'),
                   stamp=rounding(value*D(anchor['stamp_buy_fraction'])) if side=='buy' else D('0'),
                   gst=rounding((brokerage+exchange+sebi)*D(anchor['gst_fraction'])))
        return dict(components={k:str(v) for k,v in parts.items()},total=str(sum(parts.values(),D(0))),cost_model_id=anchor['id'],historical_all_in_certified=False)
