"""Five-minute cash execution hypotheses, no orders or delivery-core mutation."""
from collections import Counter
from datetime import datetime,timedelta
from decimal import Decimal as D,ROUND_CEILING,ROUND_FLOOR,localcontext
from .intraday_costs import fill_cost

FLAGS=['CURRENT_MEMBERSHIP_RETROSPECTIVE','HISTORICAL_INTRADAY_ELIGIBILITY_AND_SHORTABILITY_REVIEW',
       'NATIVE_PROVIDER_ADJUSTMENTS_NOT_CERTIFIED_RAW_EXECUTION',
       'SAME_DAY_OHL_BASIS_AND_SESSION_COMPLETENESS_FILTERS_ARE_RETROSPECTIVE_SELECTION',
       'CANDLE_FILL_FEASIBILITY_OBSERVED_EX_POST','CURRENT_TARIFF_ANCHOR_NOT_HISTORICAL_FEE_RECONSTRUCTION',
       'FIXED_TICK_SLIPPAGE_CAPACITY_AND_EXIT_LIQUIDITY_MODEL_ASSUMPTIONS']

DEFAULTS=dict(schema='CASH_INTRADAY_SPEC_V1',strategy='SMA_CROSSOVER',start='2015-01-01',end='2026-12-24',
              fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='0.05',target_fraction='0.10',
              slippage_fraction='0.001',tick='0.05',entry_volume_fraction='0.01',
              last_entry='14:55',flatten='15:10',books=['LONG_ONLY','SHORT_ONLY','LONG_SHORT'],branches=['STOP_FIRST','TARGET_FIRST'],
              eligibility_policy='EQ_RESEARCH_HYPOTHESIS',symbols=None)

def normalize(request):
    if not isinstance(request,dict) or set(request)-set(DEFAULTS):raise ValueError('Unknown intraday settings')
    c={k:request.get(k,v) for k,v in DEFAULTS.items()}
    if c['schema']!='CASH_INTRADAY_SPEC_V1' or c['strategy']!='SMA_CROSSOVER':raise ValueError('Unsupported intraday strategy')
    for k in ('start','end'):
        if not isinstance(c[k],str) or datetime.fromisoformat(c[k]).date().isoformat()!=c[k]:raise ValueError('Canonical intraday dates required')
    if not '2015-01-01'<=c['start']<c['end']<='2026-12-24':raise ValueError('Intraday date range outside stored scope')
    for k in ('fast','slow'):
        if type(c[k]) is not int or not 1<=c[k]<=74:raise ValueError('SMA lengths from one to74 required')
    if not c['fast']<c['slow']:raise ValueError('Fast must be shorter than slow')
    for k in ('initial_cash','allocation_notional','stop_fraction','target_fraction','slippage_fraction','tick','entry_volume_fraction'):
        if type(c[k]) not in (str,int,float):raise ValueError('Numeric intraday setting required')
        try:v=D(str(c[k]))
        except ArithmeticError:raise ValueError('Invalid intraday numeric setting') from None
        if not v.is_finite() or v<0 or v>D('1000000000') or (v==0 and k!='slippage_fraction') or v.as_tuple().exponent < -8:raise ValueError('Invalid intraday numeric setting')
        c[k]=str(v.normalize())
    if D(c['allocation_notional'])>D(c['initial_cash']) or not D(c['stop_fraction'])<1 or not D(c['target_fraction'])<1 or D(c['slippage_fraction'])>=D('.1') or D(c['entry_volume_fraction'])>D('.1'):raise ValueError('Unsupported intraday risk/capacity setting')
    if c['tick']!='0.05' or c['last_entry']!='14:55' or c['flatten']!='15:10':raise ValueError('V1 fixes tick and session cutoffs; new timing contract required')
    for k,values in [('books',('LONG_ONLY','SHORT_ONLY','LONG_SHORT')),('branches',('STOP_FIRST','TARGET_FIRST'))]:
        if not isinstance(c[k],list) or not c[k] or any(v not in values for v in c[k]):raise ValueError('Unsupported intraday path')
        c[k]=[v for v in values if v in c[k]]
    if c['eligibility_policy'] not in ('EQ_RESEARCH_HYPOTHESIS','STRICT_RECORDED'):raise ValueError('Unsupported eligibility policy')
    if c['symbols'] is not None:
        import re
        if not isinstance(c['symbols'],list) or not c['symbols'] or any(not isinstance(s,str) or not re.fullmatch(r'[A-Z0-9][A-Z0-9&_.-]{0,39}',s) for s in c['symbols']):raise ValueError('Explicit uppercase symbols required')
        c['symbols']=sorted(set(c['symbols']))
    return c

def parse_session(rows):
    if len(rows)!=75:raise ValueError('Incomplete session')
    first=datetime.fromisoformat(rows[0]['timestamp']);day=first.date().isoformat()
    if first.strftime('%H:%M:%S')!='09:15:00' or first.utcoffset()!=timedelta(hours=5,minutes=30):raise ValueError('Invalid session clock')
    out=[]
    for i,r in enumerate(rows):
        t=datetime.fromisoformat(r['timestamp'])
        if t!=first+timedelta(minutes=5*i) or t.utcoffset()!=first.utcoffset():raise ValueError('Gap/duplicate/session transition')
        op,hi,lo,cl,vol=[D(r[k]) for k in ('open','high','low','close','volume')]
        if not all(v.is_finite() for v in (op,hi,lo,cl,vol)) or not 0<lo<=min(op,cl)<=max(op,cl)<=hi or vol<0 or vol!=int(vol):raise ValueError('Invalid native five-minute bar')
        out.append(dict(r,op=op,hi=hi,lo=lo,cl=cl,vol=int(vol),session=day))
    if len({r['window_id'] for r in rows})!=1:raise ValueError('Intra-session window split')
    return out

def basis_gate(bars,raw,known_discrepancy=False):
    if raw is None:return 'NO_PREPARED_RAW_NSE_SESSION'
    if known_discrepancy:return 'KNOWN_DAILY_INTRADAY_BASIS_DISCREPANCY'
    v=raw['native_values'];tol=D('.05')
    if any(abs(a-D(v[k]))>tol for k,a in [('open',bars[0]['op']),('high',max(b['hi'] for b in bars)),('low',min(b['lo'] for b in bars))]):return 'RAW_NSE_OHL_BASIS_UNRECONCILED'
    return 'CONDITIONAL_OHL_ANCHORED_PRICE_HYPOTHESIS_NOT_CERTIFIED'

def crossover_actions(bars,c):
    fast=slow=D(0);previous=None;actions=[None]*len(bars)
    for j,b in enumerate(bars):
        fast+=b['cl'];slow+=b['cl']
        if j>=c['fast']:fast-=bars[j-c['fast']]['cl']
        if j>=c['slow']:slow-=bars[j-c['slow']]['cl']
        if j>=c['slow']-1:
            # Multiplication avoids rounded division changing a zero crossing.
            diff=fast*c['slow']-slow*c['fast']
            if previous is not None and j+1<len(bars):
                if previous<=0<diff:actions[j+1]='LONG'
                elif previous>=0>diff:actions[j+1]='SHORT'
            previous=diff
    return actions

def market_price(quote,side,c):
    tick=D(c['tick']);value=quote*(1+D(c['slippage_fraction']) if side=='buy' else 1-D(c['slippage_fraction']))
    return (value/tick).to_integral_value(rounding=ROUND_CEILING if side=='buy' else ROUND_FLOOR)*tick

def levels(entry,direction,c):
    tick=D(c['tick']);round_tick=lambda v,up:(v/tick).to_integral_value(rounding=ROUND_CEILING if up else ROUND_FLOOR)*tick
    if direction=='LONG':stop=round_tick(entry*(1-D(c['stop_fraction'])),True);target=round_tick(entry*(1+D(c['target_fraction'])),True)
    else:stop=round_tick(entry*(1+D(c['stop_fraction'])),False);target=round_tick(entry*(1-D(c['target_fraction'])),False)
    if not (0<stop<entry<target if direction=='LONG' else 0<target<entry<stop):raise ValueError('Invalid rounded brackets')
    return stop,target

class Book:
    def __init__(self,name,branch,c,anchor):
        self.name=name;self.branch=branch;self.c=c;self.anchor=anchor;self.cash=D(c['initial_cash']);self.locked=None
        self.counts=Counter();self.rejections=Counter();self.gains=D(0);self.losses=D(0);self.fees=D(0);self.gross=D(0);self.peak=self.cash;self.max_dd=D(0);self.sessions=0
    def stats(self):
        n=self.counts['closed_trades'];state='FINITE' if self.losses else 'NO_LOSSES' if self.gains else 'NO_TRADES' if not n else 'ALL_ZERO'
        return dict(book=self.name,branch=self.branch,closed_trades=n,individual_stock_profit_factor=str(self.gains/self.losses) if self.losses else 'INF' if self.gains else '',pf_state=state,closed_net_pnl=str(self.gains-self.losses),winning_trades=self.counts['winning'],losing_trades=self.counts['losing'],long_trades=self.counts['long'],short_trades=self.counts['short'],model_costs=str(self.fees),gross_closed_pnl=str(self.gross),initial_cash=self.c['initial_cash'],ending_cash=str(self.cash),ending_equity=str(self.cash) if not self.locked else None,unresolved_claim=self.locked,accounting_check='PASS' if not self.locked and self.cash==D(self.c['initial_cash'])+self.gains-self.losses else 'UNRESOLVED_POSITION' if self.locked else 'FAIL',max_realized_drawdown_pct=str(self.max_dd*100),below_20_trades=n<20,admitted_sessions=self.sessions,rejections=dict(self.rejections),ambiguous_bars=self.counts['ambiguous'],statistical_edge_established=False)

    def run_day(self,bars,actions,emit):
        if self.locked:self.rejections['ACCOUNT_LOCKED_AFTER_UNRESOLVED_EXIT']+=1;return
        if self.cash<=0:self.rejections['MODEL_EQUITY_EXHAUSTED']+=1;return
        self.sessions+=1;position=None
        def liquid(b):return b['vol']>0 and b['hi']>b['lo']
        def exit_at(i,quote,reason,limit=False):
            nonlocal position
            b=bars[i]
            if not liquid(b):
                self.rejections['EXIT_NO_VOLUME_OR_SINGLE_PRICE_BAR']+=1
                if not limit:position['pending_exit']=reason
                return False
            direction=position['direction'];side='sell' if direction=='LONG' else 'buy';price=quote if limit else market_price(quote,side,self.c)
            fee=fill_cost(position['quantity'],price,side,self.anchor);exit_fee=D(fee['total']);entry=position['entry'];q=position['quantity'];gross=q*(price-D(entry['price']))*(1 if direction=='LONG' else -1);net=gross-D(entry['costs']['total'])-exit_fee
            self.cash+=position['reserved']+gross-exit_fee;self.fees+=exit_fee;self.gross+=gross;self.gains+=max(net,D(0));self.losses+=max(-net,D(0));self.counts['closed_trades']+=1;self.counts['winning']+=net>0;self.counts['losing']+=net<0;self.counts[direction.lower()]+=1
            record=dict(book=self.name,branch=self.branch,session=b['session'],direction=direction,quantity=q,entry=entry,exit=dict(timestamp=b['timestamp'],side=side,price=str(price),quote=str(quote),reason=reason,costs=fee,source_task_id=b['source_task_id'],source_row_number=b['source_row_number']),gross_pnl=str(gross),net_pnl=str(net),costs=str(D(entry['costs']['total'])+exit_fee),equity_after=str(self.cash),short_gross_proceeds_spendable=False)
            emit(record);position=None;self.peak=max(self.peak,self.cash);self.max_dd=max(self.max_dd,(self.peak-self.cash)/self.peak);return True
        for i,b in enumerate(bars):
            time=b['timestamp'][11:16];exited=False;force=time>=self.c['flatten']
            if position:
                direction=position['direction'];op=b['op'];stop,target=position['stop'],position['target']
                if force:
                    if not exit_at(i,op,'SCHEDULED_MANUAL_FLATTEN'):
                        self.locked=dict(session=b['session'],timestamp=b['timestamp'],direction=direction,quantity=position['quantity'],entry=position['entry'],reason='MANDATORY_EXIT_UNFILLABLE_NO_OVERNIGHT_ASSUMPTION',reserved_notional=str(position['reserved']),last_observed_price=str(b['cl']))
                        break
                    exited=True
                elif position.get('pending_exit'):exited=exit_at(i,op,'PENDING_'+position['pending_exit'])
                elif (op<=stop if direction=='LONG' else op>=stop):exited=exit_at(i,op,'OPEN_GAP_STOP')
                elif (op>target if direction=='LONG' else op<target):exited=exit_at(i,target,'OPEN_TARGET_LIMIT',True)
                elif actions[i] and actions[i]!=direction:exited=exit_at(i,op,'OPPOSITE_SMA_CROSSOVER')
            if position is None and not exited and actions[i] and not force and time<=self.c['last_entry']:
                direction=actions[i]
                if self.name=='LONG_ONLY' and direction=='SHORT' or self.name=='SHORT_ONLY' and direction=='LONG':continue
                side='buy' if direction=='LONG' else 'sell';previous=bars[i-1];price=market_price(b['op'],side,self.c);budget=min(D(self.c['allocation_notional']),self.cash)
                quantity=int((budget/market_price(previous['cl'],side,self.c)).to_integral_value(rounding=ROUND_FLOOR))
                if quantity<1:self.rejections['BUDGET_BELOW_ONE_SHARE']+=1;continue
                if quantity>int(D(previous['vol'])*D(self.c['entry_volume_fraction'])):self.rejections['PRIOR_BAR_VOLUME_CAP']+=1;continue
                if not liquid(b) or not b['lo']<=price<=b['hi']:self.rejections['ENTRY_MODELED_FILL_NOT_OBSERVED_FEASIBLE']+=1;continue
                fee=fill_cost(quantity,price,side,self.anchor);reserved=quantity*price;outlay=reserved+D(fee['total'])
                if outlay>budget or outlay>self.cash:self.rejections['ENTRY_GAP_AND_FEES_EXCEED_BUDGET']+=1;continue
                stop,target=levels(price,direction,self.c);self.cash-=outlay;self.fees+=D(fee['total'])
                entry=dict(timestamp=b['timestamp'],side=side,price=str(price),quote=str(b['op']),costs=fee,signal_bar_start=previous['timestamp'],signal_available_at=b['timestamp'],prior_close=str(previous['cl']),prior_volume=previous['vol'],quantity=quantity,stop=str(stop),target=str(target),source_task_id=b['source_task_id'],source_row_number=b['source_row_number'])
                position=dict(direction=direction,quantity=quantity,reserved=reserved,entry=entry,stop=stop,target=target)
            if position and not force and not position.get('pending_exit'):
                direction=position['direction'];stop,target=position['stop'],position['target'];hit_stop=b['lo']<=stop if direction=='LONG' else b['hi']>=stop;hit_target=b['hi']>target if direction=='LONG' else b['lo']<target
                if hit_stop and hit_target:self.counts['ambiguous']+=1
                if hit_stop and (not hit_target or self.branch=='STOP_FIRST'):exit_at(i,stop,'INTRABAR_STOP')
                elif hit_target:exit_at(i,target,'INTRABAR_TARGET_LIMIT',True)
        if position and not self.locked:raise ValueError('Unresolved end-of-session position must lock account')
