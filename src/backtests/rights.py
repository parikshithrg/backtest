"""Immutable synthetic rights accounting, isolated from trade execution.

No rights trading, historical admission, refunds, forfeiture or tax model.
"""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, InvalidOperation

from .corporate_actions import Mark


ZERO = Decimal(0)


def amount(value):
    try:
        result = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError('invalid amount') from error
    if not result.is_finite() or result < 0:
        raise ValueError('finite nonnegative amount required')
    return result


def day(value):
    if type(value) is not date:
        raise ValueError('date-only timestamp required')
    return value


def whole(value):
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError('nonnegative whole units required')
    return value


@dataclass(frozen=True)
class RightsIssue:
    event_id: str
    parent: str
    entitlement: str
    partly_paid: str
    known_on: date
    ex_on: date
    rights_deliver_on: date | None
    partly_paid_deliver_on: date | None
    deadline: date
    numerator: int
    denominator: int
    full_price: Decimal
    initial_payment: Decimal
    source: str

    def __post_init__(self):
        for field in ('event_id','parent','entitlement','partly_paid','source'):
            if not isinstance(getattr(self,field),str) or not getattr(self,field):
                raise ValueError('issue identity/source required')
        if len({self.parent,self.entitlement,self.partly_paid}) != 3:
            raise ValueError('distinct parent, entitlement and partly paid symbols required')
        for field in ('known_on','ex_on','deadline'):
            day(getattr(self,field))
        if not self.known_on < self.ex_on <= self.deadline:
            raise ValueError('invalid issue knowledge/ex/deadline order')
        for release in (self.rights_deliver_on,self.partly_paid_deliver_on):
            if release is not None and day(release) < self.ex_on:
                raise ValueError('delivery before entitlement')
        if not whole(self.numerator) or not whole(self.denominator):
            raise ValueError('positive entitlement ratio required')
        for field in ('full_price','initial_payment'):
            object.__setattr__(self,field,amount(getattr(self,field)))
        if not ZERO < self.initial_payment <= self.full_price:
            raise ValueError('invalid initial/full subscription price')


@dataclass(frozen=True)
class CallNotice:
    call_id: str
    known_on: date
    due_on: date
    per_unit: Decimal
    source: str

    def __post_init__(self):
        if not isinstance(self.call_id,str) or not self.call_id or not isinstance(self.source,str) or not self.source:
            raise ValueError('call identity/source required')
        if day(self.known_on) >= day(self.due_on):
            raise ValueError('call must be known before payment date')
        object.__setattr__(self,'per_unit',amount(self.per_unit))
        if not self.per_unit:
            raise ValueError('positive call amount required')


@dataclass(frozen=True)
class ConversionNotice:
    known_on: date
    deliver_on: date
    source: str

    def __post_init__(self):
        if day(self.known_on) >= day(self.deliver_on) or not isinstance(self.source,str) or not self.source:
            raise ValueError('conversion must be evidenced before delivery')


@dataclass(frozen=True)
class RightsStep:
    on: date
    kind: str
    reference: str
    cash_delta: Decimal
    reserve_delta: Decimal
    cash: Decimal
    reserved: Decimal
    rights_units: int
    partly_paid_units: int
    parent_units: int
    source: str


@dataclass(frozen=True)
class RightsState:
    issue: RightsIssue
    effective_on: date
    cash: Decimal
    parent_units: int
    parent_basis: Decimal
    entitlement_units: int
    rights_units: int
    rights_credited: bool
    reserved: Decimal = ZERO
    subscribed_units: int = 0
    converted_units: int = 0
    lapsed_units: int = 0
    paid_subscription: Decimal = ZERO
    partly_paid_delivered: bool = False
    calls: tuple[CallNotice,...] = ()
    paid_calls: tuple[str,...] = ()
    records: tuple[RightsStep,...] = ()

    def __post_init__(self):
        day(self.effective_on)
        for field in ('cash','parent_basis','reserved','paid_subscription'):
            object.__setattr__(self,field,amount(getattr(self,field)))
        for field in ('parent_units','entitlement_units','rights_units','subscribed_units','converted_units','lapsed_units'):
            whole(getattr(self,field))
        for field in ('calls','paid_calls','records'):
            object.__setattr__(self,field,tuple(getattr(self,field)))
        if self.rights_units+self.subscribed_units+self.lapsed_units != self.entitlement_units:
            raise ValueError('entitlement units do not reconcile')
        if self.converted_units > self.subscribed_units or self.reserved > self.cash:
            raise ValueError('invalid converted inventory or cash reserve')
        if (self.subscribed_units not in (0,self.entitlement_units)
                or self.lapsed_units not in (0,self.entitlement_units)
                or self.converted_units not in (0,self.subscribed_units)):
            raise ValueError('partial exercise/lapse/conversion unsupported')
        if type(self.rights_credited) is not bool or type(self.partly_paid_delivered) is not bool:
            raise ValueError('explicit boolean delivery flags required')
        if any(not isinstance(c,CallNotice) for c in self.calls):
            raise ValueError('typed call notices required')
        commitment=self.subscribed_units*self.issue.full_price-self.paid_subscription
        if commitment < 0 or self.reserved != commitment:
            raise ValueError('subscription commitment does not reconcile')
        if len({c.call_id for c in self.calls}) != len(self.calls) or len(set(self.paid_calls)) != len(self.paid_calls):
            raise ValueError('duplicate call state')
        if set(self.paid_calls)-{c.call_id for c in self.calls}:
            raise ValueError('payment without an announced call')
        if self.issue.initial_payment+sum((c.per_unit for c in self.calls),ZERO) > self.issue.full_price:
            raise ValueError('announced calls exceed issue price')
        expected_paid=self.subscribed_units*(self.issue.initial_payment+
            sum((c.per_unit for c in self.calls if c.call_id in self.paid_calls),ZERO))
        if self.paid_subscription != expected_paid:
            raise ValueError('paid capital does not reconcile with application and calls')

    @property
    def spendable(self):
        return self.cash-self.reserved

    @property
    def partly_paid_units(self):
        return self.subscribed_units-self.converted_units

    @property
    def phase(self):
        if self.converted_units:
            return 'converted'
        if self.subscribed_units:
            return 'fully_paid_pending_conversion' if not self.reserved else 'partly_paid'
        if self.rights_units:
            return 'entitled'
        return 'expired' if self.lapsed_units else 'no_entitlement'


def _before(state,as_of):
    if day(as_of) < state.effective_on:
        raise ValueError('cannot rewind rights state')
    if state.partly_paid_units and any(c.due_on < as_of and c.call_id not in state.paid_calls for c in state.calls):
        raise ValueError('missed call requires an explicit default/forfeiture model')


def _record(before,after,as_of,kind,reference,source):
    step=RightsStep(as_of,kind,reference,after.cash-before.cash,after.reserved-before.reserved,
                    after.cash,after.reserved,after.rights_units,after.partly_paid_units,after.parent_units,source)
    return replace(after,effective_on=as_of,records=before.records+(step,))


def accrue_issue(issue,*,cash,parent_units,parent_basis,eligible_units,as_of):
    if not isinstance(issue,RightsIssue) or day(as_of) != issue.ex_on:
        raise ValueError('accrue only on the supplied ex-date')
    if whole(eligible_units) > whole(parent_units):
        raise ValueError('eligible snapshot exceeds parent holdings')
    quantity=Decimal(eligible_units)*issue.numerator/issue.denominator
    if quantity != quantity.to_integral_value():
        raise ValueError('fractional rights policy required')
    state=RightsState(issue,as_of,amount(cash),parent_units,amount(parent_basis),int(quantity),int(quantity),
                       issue.rights_deliver_on is not None and issue.rights_deliver_on <= as_of)
    step=RightsStep(as_of,'entitlement',issue.event_id,ZERO,ZERO,state.cash,ZERO,state.rights_units,0,parent_units,issue.source)
    return replace(state,records=(step,))


def deliver_rights(state,*,as_of):
    _before(state,as_of)
    if not state.rights_units or state.rights_credited:
        raise ValueError('rights delivery duplicate or no remaining rights')
    if state.issue.rights_deliver_on is None or as_of < state.issue.rights_deliver_on:
        raise ValueError('explicit rights delivery date required')
    return _record(state,replace(state,rights_credited=True),as_of,'rights_delivery',state.issue.event_id,state.issue.source)


def subscribe_all(state,*,decision_known_on,as_of):
    _before(state,as_of)
    if day(decision_known_on) >= as_of:
        raise ValueError('subscription decision must precede execution date')
    if not state.rights_units or state.subscribed_units or as_of > state.issue.deadline:
        raise ValueError('no exercisable rights or subscription past deadline')
    if not state.rights_credited:
        raise ValueError('rights not delivered')
    if any(c.due_on < as_of for c in state.calls):
        raise ValueError('subscription after an announced call date unsupported')
    quantity=state.rights_units
    required=quantity*state.issue.full_price
    if required > state.spendable:
        raise ValueError('insufficient full subscription funding including future calls')
    initial=quantity*state.issue.initial_payment
    after=replace(state,cash=state.cash-initial,reserved=required-initial,rights_units=0,
                  subscribed_units=quantity,paid_subscription=initial)
    return _record(state,after,as_of,'subscription',state.issue.event_id,state.issue.source)


def deliver_partly_paid(state,*,as_of):
    _before(state,as_of)
    if not state.partly_paid_units or state.partly_paid_delivered:
        raise ValueError('partly paid delivery duplicate or no allocation')
    if state.issue.partly_paid_deliver_on is None or as_of < state.issue.partly_paid_deliver_on:
        raise ValueError('explicit partly paid delivery date required')
    return _record(state,replace(state,partly_paid_delivered=True),as_of,'partly_paid_delivery',state.issue.event_id,state.issue.source)


def announce_call(state,notice,*,as_of):
    _before(state,as_of)
    if not isinstance(notice,CallNotice) or notice.known_on > as_of or as_of >= notice.due_on:
        raise ValueError('call notice unavailable or too late')
    if any(c.call_id==notice.call_id for c in state.calls):
        raise ValueError('duplicate call notice')
    if state.converted_units or state.issue.initial_payment+sum((c.per_unit for c in state.calls),ZERO)+notice.per_unit > state.issue.full_price:
        raise ValueError('calls exceed disclosed issue commitment or issue already converted')
    return _record(state,replace(state,calls=state.calls+(notice,)),as_of,'call_notice',notice.call_id,notice.source)


def pay_call(state,call_id,*,as_of):
    _before(state,as_of)
    notice=next((c for c in state.calls if c.call_id==call_id),None)
    if notice is None or call_id in state.paid_calls or not state.partly_paid_units:
        raise ValueError('unannounced/duplicate call payment or no subscribed shares')
    if as_of != notice.due_on:
        raise ValueError('pay call exactly on its supplied due date')
    debit=state.subscribed_units*notice.per_unit
    if debit > state.reserved or debit > state.cash:
        raise ValueError('call not fully reserved')
    after=replace(state,cash=state.cash-debit,reserved=state.reserved-debit,
                  paid_subscription=state.paid_subscription+debit,paid_calls=state.paid_calls+(call_id,))
    return _record(state,after,as_of,'call_payment',call_id,notice.source)


def convert_fully_paid(state,notice,*,as_of):
    _before(state,as_of)
    if (not isinstance(notice,ConversionNotice) or notice.known_on >= as_of or as_of < notice.deliver_on
            or not state.partly_paid_units or not state.partly_paid_delivered):
        raise ValueError('conversion needs delivered allocation and a prior conversion notice')
    if state.reserved or state.paid_subscription != state.subscribed_units*state.issue.full_price:
        raise ValueError('conversion before all subscription capital paid')
    if any(c.call_id not in state.paid_calls for c in state.calls):
        raise ValueError('conversion with unpaid announced calls')
    after=replace(state,parent_units=state.parent_units+state.partly_paid_units,
                  parent_basis=state.parent_basis+state.paid_subscription,converted_units=state.subscribed_units)
    return _record(state,after,as_of,'conversion',state.issue.event_id,notice.source)


def expire_rights(state,*,as_of):
    _before(state,as_of)
    if as_of < state.issue.deadline or not state.rights_units:
        raise ValueError('expire unexercised rights at deadline close or later')
    after=replace(state,rights_units=0,lapsed_units=state.lapsed_units+state.rights_units)
    return _record(state,after,as_of,'expiry',state.issue.event_id,state.issue.source)


@dataclass(frozen=True)
class RightsValuation:
    total: Decimal
    cash: Decimal
    reserved: Decimal
    spendable: Decimal
    parent_value: Decimal
    rights_value: Decimal
    partly_paid_value: Decimal
    pending_rights_units: int
    pending_partly_paid_units: int
    non_executable_symbols: tuple[str,...]
    as_of: date
    marks_used: tuple[Mark,...]
    max_stale_calendar_days: int


def value_rights(state,*,as_of,parent_mark=None,rights_mark=None,partly_paid_mark=None,max_stale_calendar_days=0):
    _before(state,as_of)
    if (isinstance(max_stale_calendar_days,bool) or not isinstance(max_stale_calendar_days,int)
            or max_stale_calendar_days < 0):
        raise ValueError('invalid stale allowance')
    if state.partly_paid_units and any(c.due_on <= as_of and c.call_id not in state.paid_calls for c in state.calls):
        raise ValueError('due call must be paid before close valuation')
    if state.rights_units and as_of >= state.issue.deadline:
        raise ValueError('process expiry before deadline close valuation')
    non_executable=set();marks_used=[]
    def marked(units,symbol,mark):
        if not units:
            return ZERO
        if not isinstance(mark,Mark) or mark.symbol != symbol or type(mark.observed_on) is not date:
            raise ValueError('missing/wrong mark:'+symbol)
        if mark.observed_on > as_of:
            raise ValueError('future mark:'+symbol)
        if (as_of-mark.observed_on).days > max_stale_calendar_days:
            raise ValueError('stale mark:'+symbol)
        if mark.basis != 'exchange_close':
            non_executable.add(symbol)
        marks_used.append(mark)
        return units*mark.price
    parent=marked(state.parent_units,state.issue.parent,parent_mark)
    rights=marked(state.rights_units,state.issue.entitlement,rights_mark)
    partly_paid=marked(state.partly_paid_units,state.issue.partly_paid,partly_paid_mark)
    return RightsValuation(state.cash+parent+rights+partly_paid,state.cash,state.reserved,state.spendable,
        parent,rights,partly_paid,state.rights_units if not state.rights_credited else 0,
        state.partly_paid_units if not state.partly_paid_delivered else 0,tuple(sorted(non_executable)),
        as_of,tuple(marks_used),max_stale_calendar_days)
