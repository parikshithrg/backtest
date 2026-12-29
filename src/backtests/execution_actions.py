"""Synthetic bridge from entitlement accounting to the execution cash book."""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal

from .corporate_actions import Action, Holding, Ledger, Mark, accrue, number, settle, value


@dataclass(frozen=True)
class EventRecord:
    session: str
    event_id: str
    stage: str
    eligible_units: Decimal
    tradable_units: Decimal
    pending_units: Decimal
    cash_receivables: Decimal
    cash_credit: Decimal
    source: str
    security_symbol: str | None = None
    owner_id: str | None = None
    child_units: Decimal = Decimal(0)
    child_pending: Decimal = Decimal(0)


@dataclass(frozen=True)
class RetainedChild:
    event_id: str
    parent_order_id: str
    symbol: str
    units: Decimal
    source: str


@dataclass(frozen=True)
class ChildPosition:
    symbol: str
    units: int
    pending_units: int
    price: Decimal
    market_value: Decimal
    observed_on: date
    age_calendar_days: int
    basis: str
    source: str


@dataclass(frozen=True)
class AssetValuation:
    total: Decimal
    children: tuple[ChildPosition, ...]
    non_executable_child_symbols: tuple[str, ...]


class ActionAccount:
    """Asset/claim ledger only; cash is swept to execution exactly once.

    Requires a named synthetic eligibility model. It does not infer historical
    eligibility, delivery, tax withholding or later announcement amendments.
    """
    def __init__(self, actions, sessions, instrument, policy, child_marks=(), max_child_mark_stale_days=0):
        if policy != 'synthetic_previous_close_t0':
            raise ValueError('explicit synthetic entitlement eligibility policy required')
        if not isinstance(instrument, str) or not instrument:
            raise ValueError('instrument required')
        days = tuple(date.fromisoformat(s) for s in sessions)
        if tuple(sorted(days)) != days:
            raise ValueError('event replay requires a chronological ISO session calendar')
        self.instrument = instrument
        self.ledger = Ledger(Decimal(0))
        self.events = {}
        self.records = []
        self.child_lots = []
        if (isinstance(max_child_mark_stale_days, bool) or not isinstance(max_child_mark_stale_days, int)
                or max_child_mark_stale_days < 0):
            raise ValueError('explicit nonnegative child-mark stale allowance required')
        self.max_child_mark_stale_days = max_child_mark_stale_days
        seen = set()
        for action in actions:
            if not isinstance(action, Action) or action.kind not in ('dividend', 'bonus', 'demerger'):
                raise ValueError('execution integration supports synthetic dividend/bonus/demerger only')
            if (not action.event_id or action.event_id in seen or not action.source
                    or action.parent_symbol != instrument):
                raise ValueError('duplicate event or invalid event/source/instrument identity')
            if (type(action.ex_on) is not date or type(action.known_on) is not date
                    or action.known_on >= action.ex_on or action.ex_on not in days):
                raise ValueError('event must be known before a supplied ex-session')
            for release in (action.payable_on, action.tradable_on):
                if release is not None and (type(release) is not date or release < action.ex_on):
                    raise ValueError('invalid event release date')
            if action.kind == 'dividend' and number(action.cash_per_unit) < 0:
                raise ValueError('negative dividend')
            if action.kind in ('bonus', 'demerger') and min(number(action.numerator), number(action.denominator)) <= 0:
                raise ValueError('invalid entitlement ratio')
            if action.kind == 'demerger' and (not isinstance(action.resulting_symbol, str)
                    or not action.resulting_symbol or action.resulting_symbol == instrument):
                raise ValueError('demerger requires a separate resulting symbol')
            seen.add(action.event_id)
            self.events.setdefault(action.ex_on, []).append(action)
        child_symbols = {a.resulting_symbol for group in self.events.values() for a in group if a.kind=='demerger'}
        self.child_marks = tuple(child_marks)
        mark_ids = set()
        for mark in self.child_marks:
            if (not isinstance(mark, Mark) or not isinstance(mark.symbol, str)
                    or not isinstance(mark.source, str) or type(mark.observed_on) is not date
                    or mark.symbol not in child_symbols):
                raise ValueError('child mark identity/date invalid')
            key = (mark.symbol, mark.observed_on)
            if key in mark_ids:
                raise ValueError('duplicate child observation')
            mark_ids.add(key)

    @property
    def units(self):
        return int(self.ledger.tradable_units(self.instrument))

    @property
    def pending_units(self):
        return int(self.ledger.economic_units(self.instrument))-self.units

    @property
    def receivables(self):
        return sum((c.cash_amount for c in self.ledger.claims if c.kind == 'cash'), Decimal(0))

    def record(self, session, event_id, stage, eligible, credit, source, symbol=None, owner_id=None):
        child_units = self.ledger.tradable_units(symbol) if symbol and symbol != self.instrument else Decimal(0)
        child_pending = (self.ledger.economic_units(symbol)-child_units
                         if symbol and symbol != self.instrument else Decimal(0))
        self.records.append(EventRecord(session, event_id, stage, eligible,
            Decimal(self.units), Decimal(self.pending_units), self.receivables, credit, source,
            symbol, owner_id, child_units, child_pending))

    def before_open(self, session, *, active_bracket=False, owner_id=None):
        day = date.fromisoformat(session)
        # Snapshot once, before accrual, delivery, payments or this day's fills.
        eligible = Decimal(self.units)
        distribution = Decimal(0)
        for action in sorted(self.events.get(day, ()), key=lambda a: a.event_id):
            if eligible and action.kind in ('bonus', 'demerger') and active_bracket:
                raise ValueError(f'{action.kind} adjustment of active brackets unsupported')
            if eligible and action.kind == 'demerger' and not owner_id:
                raise ValueError('demerger entitlement needs an owning parent entry')
            previous = self.receivables
            previous_child = self.ledger.economic_units(action.resulting_symbol) if action.kind=='demerger' else Decimal(0)
            self.ledger = accrue(self.ledger, action, as_of=day, eligible_units=eligible)
            distribution += self.receivables-previous
            if eligible and action.kind=='demerger':
                child_units = self.ledger.economic_units(action.resulting_symbol)-previous_child
                self.child_lots.append(RetainedChild(action.event_id, owner_id, action.resulting_symbol,
                                                     child_units, action.source))
            symbol = action.resulting_symbol if action.kind=='demerger' else None
            self.record(session, action.event_id, 'accrual', eligible, Decimal(0), action.source, symbol, owner_id)
        credits = []
        for claim in tuple(self.ledger.claims):
            if claim.release_on is None or claim.release_on > day:
                continue
            self.ledger = settle(self.ledger, claim.claim_id, as_of=day)
            cash = self.ledger.cash
            # No duplicate cash book: execution receives the credit below.
            self.ledger = replace(self.ledger, cash=Decimal(0))
            if cash:
                credits.append((claim.claim_id, cash))
            child_lot = next((lot for lot in self.child_lots if claim.claim_id==lot.event_id+':entitlement'), None)
            self.record(session, claim.claim_id, 'release', Decimal(0), cash, claim.source,
                        claim.symbol if child_lot else None, child_lot.parent_order_id if child_lot else None)
        return distribution, tuple(credits)

    def set_units(self, units, session):
        # Parent trades must never wipe children delivered by an earlier event.
        holdings = tuple(h for h in self.ledger.holdings if h.symbol != self.instrument)
        if units:
            holdings += (Holding(self.instrument, Decimal(units)),)
        self.ledger = replace(self.ledger, holdings=holdings, effective_on=date.fromisoformat(session))

    def mark(self, session, close):
        day = date.fromisoformat(session)
        latest = {}
        for mark in self.child_marks:
            if mark.observed_on <= day and (mark.symbol not in latest
                    or mark.observed_on > latest[mark.symbol].observed_on):
                latest[mark.symbol] = mark
        marks = (Mark(self.instrument, close, day, 'scenario_only', 'synthetic daily bar'),)+tuple(latest.values())
        valuation = value(self.ledger, marks, as_of=day,
                          max_stale_calendar_days=self.max_child_mark_stale_days)
        symbols = {h.symbol for h in self.ledger.holdings if h.symbol != self.instrument and h.units}
        symbols.update(c.symbol for c in self.ledger.claims if c.kind=='security' and c.symbol!=self.instrument)
        children = []
        for symbol in sorted(symbols):
            mark = latest[symbol]  # missing/stale marks already fail in value().
            units = int(self.ledger.tradable_units(symbol))
            pending = int(self.ledger.economic_units(symbol))-units
            children.append(ChildPosition(symbol,units,pending,mark.price,(units+pending)*mark.price,
                mark.observed_on,(day-mark.observed_on).days,mark.basis,mark.source))
        return AssetValuation(valuation.total, tuple(children),
                              tuple(s for s in valuation.non_executable_mark_symbols if s!=self.instrument))

    def children_for_owner(self, owner_id):
        return tuple(lot for lot in self.child_lots if lot.parent_order_id==owner_id)

    def child_value_for_owner(self, owner_id, valuation):
        by_symbol = {c.symbol:c.price for c in valuation.children}
        return sum((lot.units*by_symbol[lot.symbol] for lot in self.children_for_owner(owner_id)), Decimal(0))

    def require_full_exit_supported(self):
        if self.pending_units:
            raise ValueError('full exit with pending bonus shares unsupported; no partial exit assumed')
