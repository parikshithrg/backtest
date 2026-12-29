"""Receipt-gated conditional baseline adapter, not a historical-fact certificate.

State mechanics ported from the sealed synthetic delivery ledger. The original
synthetic guard remains unchanged; actual data has explicit conditional origin.
"""
from decimal import Decimal,localcontext
from fractions import Fraction
from types import MappingProxyType
from .execution_terms import context,decimal
from .return_accounting import positive_ratio
from .execution_scenarios import (SCENARIOS,ObservedSessions,scenario,credit_record,capacity_proxy,modeled_price,modeled_cost)
from .baseline_admission import ResolvedBaseline,resolve_release,crossover,is_resolved_bundle

class _ConditionalDeliveryLedger:
    """Private state primitive; only run_first_baseline is an admitted execution API."""
    def __init__(self,bundle,s):
        if not isinstance(bundle,ResolvedBaseline) or not is_resolved_bundle(bundle):raise ValueError('Receipt-resolved baseline capability required')
        self.sessions=ObservedSessions([b.session for b in bundle.market]);self.s=MappingProxyType(dict(scenario(s)));self.terms=bundle.terms
        self.data_origin=bundle.dataset_origin
        initial_cash=bundle.contract['initial_model_cash']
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
            factor=positive_ratio(dict(e['new_units_per_old_unit']))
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
        fill=dict(session=self.sessions[self.i],side='buy',quantity=quantity,price=price,fees=fees,credit=credit,synthetic_only=self.data_origin=='synthetic_admission_fixture',conditional_model_only=True,data_origin=self.data_origin);self.fills.append(fill);return fill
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
        fill=dict(session=self.sessions[self.i],side='sell',quantity=quantity,price=price,fees=fees,credit=credit,synthetic_only=self.data_origin=='synthetic_admission_fixture',conditional_model_only=True,data_origin=self.data_origin);self.fills.append(fill);return fill
    def mark(self,raw_close):
        p=decimal(raw_close)
        if p<=0:raise ValueError('Positive raw mark required')
        with localcontext(context()):
            return dict(cash=self.cash,spendable=self.spendable,economic_units=self.units(),sellable_units=self.sellable(),pending_units=self.units()-self.sellable(),equity=self.cash+p*self.units(),synthetic_only=self.data_origin=='synthetic_admission_fixture',conditional_model_only=True,data_origin=self.data_origin)

def run_first_baseline(release_path,*,root,allow_fixture=False):
    """Run only the frozen built-in strategy and every scenario, after admission.

    Audit callers may resolve receipts without invoking this function. No
    arbitrary strategy callback or parameter/scenario override is accepted.
    """
    bundle=resolve_release(release_path,root=root,allow_fixture=allow_fixture)
    results={}
    for s in SCENARIOS:
        ledger=_ConditionalDeliveryLedger(bundle,s);exit_intent=False;decisions=[];marks=[]
        for i,bar in enumerate(bundle.market):
            events=[e for e in bundle.events if e['effective_on']==bar.session]
            ledger.advance(i,bonuses=events)
            prefix=bundle.features[:i]
            action=crossover(prefix) if bundle.decision_allowed[i] else None
            if action=='EXIT' and ledger.units():exit_intent=True
            result=None
            if bundle.decision_allowed[i] and exit_intent and ledger.units():
                result=ledger.exit(bar.open,prior_volume=bundle.market[i-1].volume,prior_session=bundle.market[i-1].session)
                if result.get('side')=='sell':exit_intent=False
            elif bundle.decision_allowed[i] and action=='BUY' and not ledger.units():
                result=ledger.buy(bar.open,bundle.contract['requested_entry_quantity'],prior_volume=bundle.market[i-1].volume,prior_session=bundle.market[i-1].session)
            if action or result:decisions.append(dict(session=bar.session,action=action,exit_intent=exit_intent,result=result))
            marks.append(dict(session=bar.session,**ledger.mark(bar.close)))
        results[s['id']]=dict(fills=ledger.fills,events=ledger.events,decisions=decisions,marks=marks,
            ending_exit_intent=exit_intent,pending_cash_claims=[c for c in ledger.cash_claims if not c['released']],cash_release_history=ledger.cash_claims,ending_stock_lots=ledger.lots,
            forced_liquidation=False,data_origin=bundle.dataset_origin,strict_historical_reconstruction_certified=False)
    return dict(schema='fixed-baseline-model-run-v1',results=results,audit_sha256=bundle.audit_sha256,capsule_sha256=bundle.capsule_sha256,
        all_scenarios_reported=True,optimization_performed=False,strict_historical_reconstruction_certified=False)
