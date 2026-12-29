"""Synthetic single-issue bridge. Cash fields are funding views, not portfolio equity."""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal

from .corporate_actions import Mark
from .rights import (RightsIssue, CallNotice, ConversionNotice, RightsStep, accrue_issue,
    deliver_rights, subscribe_all, deliver_partly_paid, announce_call, pay_call,
    convert_fully_paid, expire_rights, value_rights)

ZERO=Decimal(0)


@dataclass(frozen=True)
class RightsReplay:
    issue: RightsIssue
    subscription_on: date | None
    decision_known_on: date | None
    calls: tuple[CallNotice,...] = ()
    conversion: ConversionNotice | None = None
    marks: tuple[Mark,...] = ()
    max_stale_calendar_days: int = 0

    def __post_init__(self):
        if not isinstance(self.issue,RightsIssue):
            raise ValueError('typed rights issue required')
        for name in ('calls','marks'):
            object.__setattr__(self,name,tuple(getattr(self,name)))
        if self.subscription_on is None:
            if self.decision_known_on is not None or self.calls or self.conversion is not None:
                raise ValueError('lapse plan cannot contain subscription instructions')
        elif (type(self.subscription_on) is not date or type(self.decision_known_on) is not date
                or not self.issue.ex_on <= self.subscription_on <= self.issue.deadline
                or self.decision_known_on >= self.subscription_on):
            raise ValueError('invalid subscription timing/knowledge')
        if self.conversion is not None and not isinstance(self.conversion,ConversionNotice):
            raise ValueError('typed conversion notice required')
        if any(not isinstance(c,CallNotice) for c in self.calls):
            raise ValueError('typed call notice required')
        if len({c.call_id for c in self.calls}) != len(self.calls):
            raise ValueError('duplicate call plan')
        if self.subscription_on is not None and any(c.due_on <= self.subscription_on for c in self.calls):
            raise ValueError('call must follow application in this bridge')
        if (isinstance(self.max_stale_calendar_days,bool) or not isinstance(self.max_stale_calendar_days,int)
                or self.max_stale_calendar_days < 0):
            raise ValueError('invalid rights mark stale allowance')
        seen=set()
        for mark in self.marks:
            if (not isinstance(mark,Mark) or type(mark.observed_on) is not date
                    or mark.symbol not in (self.issue.entitlement,self.issue.partly_paid)):
                raise ValueError('rights/partly-paid mark identity invalid')
            key=(mark.symbol,mark.observed_on)
            if key in seen:
                raise ValueError('duplicate rights mark')
            seen.add(key)


@dataclass(frozen=True)
class RightsPosition:
    event_id: str
    owner_order_id: str | None
    phase: str
    rights_units: int
    partly_paid_units: int
    converted_units: int
    pending_rights_units: int
    pending_partly_paid_units: int
    reserved_cash: Decimal
    paid_subscription: Decimal
    rights_value: Decimal
    partly_paid_value: Decimal
    asset_value: Decimal
    marks_used: tuple[Mark,...]
    non_executable_symbols: tuple[str,...]


class RightsBridge:
    def __init__(self,plan,sessions,instrument,policy):
        if not isinstance(plan,RightsReplay) or plan.issue.parent!=instrument:
            raise ValueError('rights plan parent identity mismatch')
        if policy!='synthetic_previous_close_t0':
            raise ValueError('explicit synthetic entitlement eligibility policy required')
        days=tuple(date.fromisoformat(s) for s in sessions)
        if tuple(sorted(days))!=days or plan.issue.ex_on not in days:
            raise ValueError('rights require chronological ISO calendar including ex-date')
        dates=[plan.subscription_on]+[c.due_on for c in plan.calls]
        if any(d is not None and days[0]<=d<=days[-1] and d not in days for d in dates):
            raise ValueError('application/call dates inside study must be supplied sessions')
        self.plan=plan
        self.state=None
        self.owner=None

    @property
    def reserved(self):
        return self.state.reserved if self.state else ZERO

    @property
    def unresolved(self):
        return self.state is not None and self.state.phase in ('entitled','partly_paid','fully_paid_pending_conversion')

    @property
    def steps(self):
        return self.state.records if self.state else ()

    def units_for(self,owner,default):
        return self.state.parent_units if self.state and owner==self.owner and owner is not None else default

    def cost_for(self,owner):
        return self.state.paid_subscription if self.state and owner==self.owner and owner is not None else ZERO

    def require_exit(self,owner):
        if self.unresolved and owner==self.owner:
            raise ValueError('parent exit during unresolved rights lifecycle unsupported')

    def _notices(self,state,day,include_today):
        known={c.call_id for c in state.calls}
        for notice in sorted(self.plan.calls,key=lambda c:(c.known_on,c.call_id)):
            available=notice.known_on<=day if include_today else notice.known_on<day
            if available and notice.call_id not in known:
                state=announce_call(state,notice,as_of=max(notice.known_on,state.effective_on))
                known.add(notice.call_id)
        return state

    def before_open(self,session,spendable,parent_units,parent_basis,owner,active_bracket=False):
        day=date.fromisoformat(session)
        old=self.state
        state=old
        owning=self.owner
        if state is None:
            if day!=self.plan.issue.ex_on:
                return ()
            if parent_units and active_bracket:
                raise ValueError('active brackets across entitled rights issue unsupported')
            state=accrue_issue(self.plan.issue,cash=spendable,parent_units=parent_units,
                parent_basis=parent_basis,eligible_units=parent_units,as_of=day)
            owning=owner if parent_units else None
        elif not self.unresolved:
            return ()
        else:
            # This is available funding plus its reserve, not economic portfolio cash.
            state=replace(state,cash=spendable+state.reserved)
        count=len(old.records) if old else 0
        if state.entitlement_units:
            if state.rights_units and day>state.issue.deadline:
                state=expire_rights(state,as_of=day)
            if state.phase not in ('expired','converted'):
                state=self._notices(state,day,False)
                if state.rights_units and not state.rights_credited and state.issue.rights_deliver_on is not None and day>=state.issue.rights_deliver_on:
                    state=deliver_rights(state,as_of=day)
                if self.plan.subscription_on==day:
                    state=subscribe_all(state,decision_known_on=self.plan.decision_known_on,as_of=day)
                if state.partly_paid_units and not state.partly_paid_delivered and state.issue.partly_paid_deliver_on is not None and day>=state.issue.partly_paid_deliver_on:
                    state=deliver_partly_paid(state,as_of=day)
                for notice in sorted(state.calls,key=lambda c:(c.due_on,c.call_id)):
                    if notice.due_on==day and notice.call_id not in state.paid_calls and state.partly_paid_units:
                        state=pay_call(state,notice.call_id,as_of=day)
                notice=self.plan.conversion
                if notice is not None and day>=notice.deliver_on and state.partly_paid_units:
                    state=convert_fully_paid(state,notice,as_of=day)
        self.state,self.owner=state,owning
        return state.records[count:]

    def after_close(self,session,spendable):
        if not self.unresolved:
            return ()
        day=date.fromisoformat(session)
        state=replace(self.state,cash=spendable+self.state.reserved)
        count=len(state.records)
        if state.rights_units and day>=state.issue.deadline:
            state=expire_rights(state,as_of=day)
        if state.phase not in ('expired','converted') and state.entitlement_units:
            state=self._notices(state,day,True)
        self.state=state
        return state.records[count:]

    def mark(self,session,parent_close):
        if self.state is None:
            return None
        state=self.state
        rights_value=partly_paid_value=ZERO
        pending_rights=pending_pp=0
        marks=();flags=()
        if self.unresolved:
            day=date.fromisoformat(session)
            latest={}
            for mark in self.plan.marks:
                if mark.observed_on<=day and (mark.symbol not in latest or mark.observed_on>latest[mark.symbol].observed_on):
                    latest[mark.symbol]=mark
            valuation=value_rights(state,as_of=day,
                parent_mark=Mark(state.issue.parent,parent_close,day,'scenario_only','synthetic parent close'),
                rights_mark=latest.get(state.issue.entitlement),partly_paid_mark=latest.get(state.issue.partly_paid),
                max_stale_calendar_days=self.plan.max_stale_calendar_days)
            rights_value,partly_paid_value=valuation.rights_value,valuation.partly_paid_value
            pending_rights,pending_pp=valuation.pending_rights_units,valuation.pending_partly_paid_units
            marks=tuple(m for m in valuation.marks_used if m.symbol!=state.issue.parent)
            flags=tuple(s for s in valuation.non_executable_symbols if s!=state.issue.parent)
        return RightsPosition(state.issue.event_id,self.owner,state.phase,state.rights_units,state.partly_paid_units,
            state.converted_units,pending_rights,pending_pp,state.reserved,state.paid_subscription,
            rights_value,partly_paid_value,rights_value+partly_paid_value,marks,flags)
