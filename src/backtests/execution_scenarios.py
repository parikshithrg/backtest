"""Conditional execution terms and synthetic-only delivery ledger."""
from dataclasses import dataclass
from decimal import Decimal,localcontext,ROUND_HALF_UP,ROUND_CEILING,ROUND_FLOOR
from fractions import Fraction
from copy import deepcopy
from types import MappingProxyType
from .return_accounting import positive_ratio
from datetime import date
from .execution_terms import context,decimal
from .historical_execution_terms import lookup_reference_term,delivery_cost_coverage

SCENARIOS=(dict(id='LIGHT',reserve='0.0025',slippage='0.0005',credit_delay=3),
           dict(id='CENTRAL',reserve='0.005',slippage='0.001',credit_delay=5),
           dict(id='HEAVY',reserve='0.01',slippage='0.0025',credit_delay=10))
BROKER_SCOPE='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY'
STT_SCOPE='RECOGNIZED_EXCHANGE_COMPANY_EQUITY_ACTUAL_DELIVERY'
TICK=Decimal('.05')

def scenario(s):
    if not any(s==expected for expected in SCENARIOS):raise ValueError('Exact predeclared stress scenario required')
    return s

def modeled_price(raw,side,s):
    scenario(s);raw=decimal(raw)
    if raw<=0 or side not in ('buy','sell'):raise ValueError('Positive quote and supported side required')
    with localcontext(context()):
        shift=decimal(s['slippage']);p=raw*(1+shift if side=='buy' else 1-shift)
        result=(p/TICK).to_integral_value(rounding=ROUND_CEILING if side=='buy' else ROUND_FLOOR)*TICK
        if result<=0:raise ValueError('Nonpositive modeled price')
        return result

def modeled_cost(terms,session,side,quantity,price,s):
    scenario(s)
    if type(quantity) is not int or quantity<=0 or side not in ('buy','sell'):raise ValueError('Positive whole quantity and buy/sell required')
    price=decimal(price)
    if price<=0:raise ValueError('Positive execution-price input required')
    stt=lookup_reference_term(terms,kind='COST_COMPONENT',on=session,scope=STT_SCOPE,component='STT')
    if stt['term'] is None:raise ValueError('Delivery STT reference required')
    broker=lookup_reference_term(terms,kind='COST_COMPONENT',on=session,scope=BROKER_SCOPE,component='BROKERAGE')
    coverage=delivery_cost_coverage(terms,on=session,brokerage_scope=BROKER_SCOPE)
    with localcontext(context()):
        notional=price*quantity
        known={'STT':(notional*decimal(stt['term']['rate_fraction'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)}
        ids={'STT':stt['term']['id']}
        if broker['term'] is not None:
            known['BROKERAGE']=(notional*decimal(broker['term']['rate_fraction'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP);ids['BROKERAGE']=broker['term']['id']
        reserve=(notional*decimal(s['reserve'])).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)
        return dict(known_reference_components=known,reference_ids=ids,residual_reserve=reserve,
            unresolved_historical_components=coverage['missing_components'],total_modeled_charge=sum(known.values(),Decimal(0))+reserve,
            historical_all_in_certified=False,rounding='MODEL_PER_FILL_HALF_UP_CENTS',reserve_is_proven_upper_bound=False)

class ObservedSessions(tuple):
    def __new__(cls,sessions):
        values=tuple(sessions)
        if not values or list(values)!=sorted(set(values)) or any(date.fromisoformat(d).isoformat()!=d for d in values):raise ValueError('Ordered canonical source-observed dates required')
        return super().__new__(cls,values)

def credit_record(sessions,index,s):
    scenario(s)
    sessions=sessions if isinstance(sessions,ObservedSessions) else ObservedSessions(sessions)
    if type(index) is not int or not 0<=index<len(sessions):raise ValueError('Valid source-observed ordinal required')
    due=index+s['credit_delay']
    return dict(source_index=index,due_source_observed_index=due,due_session=sessions[due] if due<len(sessions) else None,
        state='PENDING_BEYOND_HORIZON' if due>=len(sessions) else 'MODELED_OBSERVED_SESSION_CREDIT',historical_settlement_certified=False)

def capacity_proxy(prior_volume):
    v=decimal(prior_volume)
    if v<0 or v!=v.to_integral_value():raise ValueError('Nonnegative whole native quantity proxy required')
    return int(Fraction(v)/1000)

class SyntheticDeliveryLedger:
    """No market-data runner: only synthetic tests of the declared delivery model."""
    def __init__(self,sessions,s,terms,initial_cash,*,data_origin='synthetic'):
        if data_origin!='synthetic':raise ValueError('Actual-data execution requires independent admission; unavailable here')
        self.sessions=ObservedSessions(sessions);self.s=MappingProxyType(dict(scenario(s)));self.terms=deepcopy(terms)
        self.cash=self.spendable=decimal(initial_cash)
        if self.cash<0:raise ValueError('No borrowing')
        self.i=-1;self.lots=[];self.cash_claims=[];self.fills=[];self.events=[];self.seen_events=set();self.exited=-1
    def units(self):return sum(l['quantity'] for l in self.lots)
    def sellable(self):return sum(l['quantity'] for l in self.lots if l['due_index']<=self.i)
    def advance(self,index,*,bonuses=()):
        if type(index) is not int or index!=self.i+1 or index>=len(self.sessions):raise ValueError('Advance every observed model date in order')
        # Validate and stage the whole event/credit batch before changing state.
        batch=tuple(bonuses);seen=set(self.seen_events);staged_lots=[];staged_events=[];units=self.units()
        for e in batch:
            if e['event_id'] in seen or e['effective_on']!=self.sessions[index]:raise ValueError('Unique current-ex-date bonus required')
            factor=positive_ratio(e['new_units_per_old_unit'])
            if factor!=2:raise ValueError('Initial model only supports documented1:1bonus')
            seen.add(e['event_id']);added=units;units+=added
            credit=credit_record(self.sessions,index,self.s)
            if added:staged_lots.append(dict(quantity=added,due_index=credit['due_source_observed_index'],kind='PENDING_BONUS',event_id=e['event_id']))
            staged_events.append(dict(event_id=e['event_id'],eligible_added_units=added,credit=credit,eligibility='MODELED_TRADE_DATE_ECONOMIC_OWNERSHIP_NOT_LEGAL_CERTIFICATION'))
        due=[claim for claim in self.cash_claims if not claim['released'] and claim['due_index']<=index]
        with localcontext(context()):
            spendable=self.spendable+sum((c['amount'] for c in due),Decimal(0))
            if not 0<=spendable<=self.cash:raise ValueError('Invalid cash-release state')
        self.i=index;self.spendable=spendable;self.seen_events=seen
        for claim in due:claim['released']=True
        self.lots.extend(staged_lots);self.events.extend(staged_events)
    def _capacity(self,q,prior_volume,prior_session):
        if self.i<=0 or prior_session!=self.sessions[self.i-1]:raise ValueError('Only previous observed volume available at model open')
        return q<=capacity_proxy(prior_volume)
    def _reject(self,reason):return dict(status='REJECTED',reason=reason)
    def buy(self,raw_open,quantity,*,prior_volume,prior_session):
        if type(quantity) is not int or quantity<=0:raise ValueError('Positive whole requested quantity required')
        if self.units():return self._reject('ALREADY_OWNED_PENDING_OR_CREDITED')
        if self.exited==self.i:return self._reject('NO_SAME_SESSION_REENTRY')
        if not self._capacity(quantity,prior_volume,prior_session):return self._reject('PRIOR_VOLUME_PROXY_CAP')
        price=modeled_price(raw_open,'buy',self.s);fees=modeled_cost(self.terms,self.sessions[self.i],'buy',quantity,price,self.s)
        with localcontext(context()):
            cost=price*quantity+fees['total_modeled_charge']
            if cost>self.spendable:return self._reject('INSUFFICIENT_SPENDABLE_CASH')
            self.cash-=cost;self.spendable-=cost
        credit=credit_record(self.sessions,self.i,self.s);self.lots.append(dict(quantity=quantity,due_index=credit['due_source_observed_index'],kind='PENDING_PURCHASE'))
        fill=dict(session=self.sessions[self.i],side='buy',quantity=quantity,price=price,fees=fees,credit=credit,synthetic_only=True);self.fills.append(fill);return fill
    def exit(self,raw_open,*,prior_volume,prior_session):
        quantity=self.units()
        if not quantity:return self._reject('NO_POSITION')
        if self.sellable()!=quantity:return self._reject('PENDING_STOCK_OR_BONUS_UNITS')
        if not self._capacity(quantity,prior_volume,prior_session):return self._reject('PRIOR_VOLUME_PROXY_CAP')
        price=modeled_price(raw_open,'sell',self.s);fees=modeled_cost(self.terms,self.sessions[self.i],'sell',quantity,price,self.s)
        with localcontext(context()):
            proceeds=price*quantity-fees['total_modeled_charge']
            if proceeds<0:raise ValueError('Negative sale proceeds unsupported')
            self.cash+=proceeds
        credit=credit_record(self.sessions,self.i,self.s);self.cash_claims.append(dict(amount=proceeds,due_index=credit['due_source_observed_index'],released=False));self.lots=[];self.exited=self.i
        fill=dict(session=self.sessions[self.i],side='sell',quantity=quantity,price=price,fees=fees,credit=credit,synthetic_only=True);self.fills.append(fill);return fill
    def mark(self,raw_close):
        p=decimal(raw_close)
        if p<=0:raise ValueError('Positive raw mark required')
        with localcontext(context()):
            return dict(cash=self.cash,spendable=self.spendable,economic_units=self.units(),sellable_units=self.sellable(),pending_units=self.units()-self.sellable(),equity=self.cash+p*self.units(),synthetic_only=True)
