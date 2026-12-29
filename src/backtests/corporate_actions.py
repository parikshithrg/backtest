"""Strict, immutable entitlement accounting. Not a simulator or a price adjuster.

Caller must supply an evidenced pre-ex entitlement snapshot. Missing evidence,
fractional allocations, unknown tradability and unavailable marks fail closed.
"""
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal


class AccountingError(ValueError):
    pass


def number(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise AccountingError('non_finite_number')
    return result


@dataclass(frozen=True)
class Holding:
    symbol: str
    units: Decimal

    def __post_init__(self):
        object.__setattr__(self, 'units', number(self.units))
        if not self.symbol or self.units < 0 or self.units != self.units.to_integral_value():
            raise AccountingError('invalid_holding')


@dataclass(frozen=True)
class Claim:
    claim_id: str
    kind: str
    symbol: str
    units: Decimal
    cash_amount: Decimal
    release_on: date | None
    source: str

    def __post_init__(self):
        object.__setattr__(self, 'units', number(self.units))
        object.__setattr__(self, 'cash_amount', number(self.cash_amount))
        if not self.claim_id or not self.source or self.kind not in {'cash', 'security', 'rights'}:
            raise AccountingError('invalid_claim_identity')
        if self.units < 0 or self.cash_amount < 0:
            raise AccountingError('negative_claim')
        if self.kind == 'cash' and (self.units != 0 or self.symbol):
            raise AccountingError('cash_claim_cannot_also_hold_security')
        if self.kind != 'cash' and (not self.symbol or self.units <= 0 or self.cash_amount != 0):
            raise AccountingError('invalid_security_claim')


@dataclass(frozen=True)
class Ledger:
    cash: Decimal
    holdings: tuple[Holding, ...] = ()
    claims: tuple[Claim, ...] = ()
    applied_event_ids: tuple[str, ...] = ()
    settled_claim_ids: tuple[str, ...] = ()
    effective_on: date | None = None

    def __post_init__(self):
        object.__setattr__(self, 'cash', number(self.cash))
        for name in ('holdings', 'claims', 'applied_event_ids', 'settled_claim_ids'):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        if self.cash < 0:
            raise AccountingError('negative_cash_leverage_not_supported')
        if len({h.symbol for h in self.holdings}) != len(self.holdings):
            raise AccountingError('duplicate_holding')
        if len({c.claim_id for c in self.claims}) != len(self.claims):
            raise AccountingError('duplicate_claim')
        if len(set(self.applied_event_ids)) != len(self.applied_event_ids):
            raise AccountingError('duplicate_applied_event')

    def tradable_units(self, symbol):
        return sum((h.units for h in self.holdings if h.symbol == symbol), Decimal(0))

    def economic_units(self, symbol):
        return self.tradable_units(symbol) + sum(
            (c.units for c in self.claims if c.kind == 'security' and c.symbol == symbol), Decimal(0)
        )


@dataclass(frozen=True)
class Action:
    event_id: str
    kind: str
    parent_symbol: str
    ex_on: date
    known_on: date | None
    source: str
    numerator: Decimal = Decimal(1)
    denominator: Decimal = Decimal(1)
    cash_per_unit: Decimal = Decimal(0)
    resulting_symbol: str = ''
    payable_on: date | None = None
    tradable_on: date | None = None


def accrue(ledger: Ledger, action: Action, *, as_of: date, eligible_units) -> Ledger:
    """Create claims before ex-date orders, using an external verified snapshot.

    This prototype supports long, fully paid cash equities only. It deliberately
    does not infer historical settlement eligibility from today's settlement cycle.
    """
    if ledger.effective_on is not None and as_of < ledger.effective_on:
        raise AccountingError('cannot_rewind_ledger')
    if not action.event_id or not action.source:
        raise AccountingError('event_identity_and_source_required')
    if action.event_id in ledger.applied_event_ids:
        raise AccountingError('event_already_applied')
    if action.known_on is None or action.known_on >= action.ex_on:
        raise AccountingError('event_not_evidenced_before_ex_session')
    if as_of != action.ex_on:
        raise AccountingError('apply_only_on_ex_date_before_orders')
    eligible = number(eligible_units)
    if eligible < 0 or eligible > ledger.economic_units(action.parent_symbol):
        raise AccountingError('invalid_eligible_snapshot')
    if eligible != eligible.to_integral_value():
        raise AccountingError('fractional_parent_snapshot_policy_required')
    for day in [action.payable_on, action.tradable_on]:
        if day is not None and day < action.ex_on:
            raise AccountingError('release_before_entitlement')
    if action.kind not in {'dividend', 'bonus', 'demerger', 'rights'}:
        raise AccountingError('unsupported_action_kind')
    applied = ledger.applied_event_ids + (action.event_id,)
    if eligible == 0:
        return replace(ledger, applied_event_ids=applied, effective_on=as_of)
    if action.kind == 'dividend':
        amount = number(action.cash_per_unit)
        if amount < 0:
            raise AccountingError('negative_distribution')
        claim = Claim(action.event_id + ':entitlement', 'cash', '', Decimal(0),
                      eligible * amount, action.payable_on, action.source)
    else:
        a, b = number(action.numerator), number(action.denominator)
        if a <= 0 or b <= 0:
            raise AccountingError('invalid_entitlement_ratio')
        units = eligible * a / b
        if units != units.to_integral_value():
            raise AccountingError('fractional_entitlement_policy_required')
        symbol = action.parent_symbol if action.kind == 'bonus' else action.resulting_symbol
        if not symbol or (action.kind != 'bonus' and symbol == action.parent_symbol):
            raise AccountingError('separate_resulting_security_required')
        claim = Claim(action.event_id + ':entitlement',
                      'rights' if action.kind == 'rights' else 'security', symbol,
                      units, Decimal(0), action.tradable_on, action.source)
    return replace(ledger, claims=ledger.claims + (claim,), applied_event_ids=applied, effective_on=as_of)


def settle(ledger: Ledger, claim_id: str, *, as_of: date) -> Ledger:
    """Release an evidenced claim once cash is payable or shares are tradable."""
    if ledger.effective_on is not None and as_of < ledger.effective_on:
        raise AccountingError('cannot_rewind_ledger')
    if claim_id in ledger.settled_claim_ids:
        raise AccountingError('claim_already_settled')
    claim = next((c for c in ledger.claims if c.claim_id == claim_id), None)
    if claim is None:
        raise AccountingError('claim_not_found')
    if claim.release_on is None:
        raise AccountingError('verified_payment_or_tradability_date_required')
    if as_of < claim.release_on:
        raise AccountingError('claim_not_yet_releasable')
    cash, holdings = ledger.cash, ledger.holdings
    if claim.kind == 'cash':
        cash += claim.cash_amount
    else:
        if claim.units != claim.units.to_integral_value():
            raise AccountingError('fractional_delivery_policy_required')
        existing = ledger.tradable_units(claim.symbol)
        holdings = tuple(h for h in holdings if h.symbol != claim.symbol) + (
            Holding(claim.symbol, existing + claim.units),
        )
    return replace(ledger, cash=cash, holdings=holdings,
                   claims=tuple(c for c in ledger.claims if c.claim_id != claim_id),
                   settled_claim_ids=ledger.settled_claim_ids + (claim_id,), effective_on=as_of)


@dataclass(frozen=True)
class Mark:
    symbol: str
    price: Decimal
    observed_on: date
    basis: str
    source: str

    def __post_init__(self):
        object.__setattr__(self, 'price', number(self.price))
        if self.price < 0 or not self.symbol or not self.source:
            raise AccountingError('invalid_mark')
        if self.basis not in {'exchange_close', 'official_reference', 'scenario_only'}:
            raise AccountingError('undeclared_mark_basis')


@dataclass(frozen=True)
class Valuation:
    total: Decimal
    spendable_cash: Decimal
    cash_receivables: Decimal
    non_executable_mark_symbols: tuple[str, ...]


def value(ledger: Ledger, marks: tuple[Mark, ...], *, as_of: date,
          max_stale_calendar_days: int = 0) -> Valuation:
    """Economic valuation only. A reference mark never authorises a fill."""
    if ledger.effective_on is not None and as_of < ledger.effective_on:
        raise AccountingError('cannot_value_future_ledger_in_past')
    if max_stale_calendar_days < 0:
        raise AccountingError('invalid_staleness_policy')
    if len({m.symbol for m in marks}) != len(marks):
        raise AccountingError('duplicate_mark')
    by_symbol = {m.symbol: m for m in marks}
    non_executable = set()

    def marked(symbol, units):
        if units == 0:
            return Decimal(0)
        if symbol not in by_symbol:
            raise AccountingError('missing_mark:' + symbol)
        m = by_symbol[symbol]
        if m.observed_on > as_of:
            raise AccountingError('future_mark:' + symbol)
        if (as_of - m.observed_on).days > max_stale_calendar_days:
            raise AccountingError('stale_mark:' + symbol)
        if m.basis != 'exchange_close':
            non_executable.add(symbol)
        return units * m.price

    receivables = sum((c.cash_amount for c in ledger.claims if c.kind == 'cash'), Decimal(0))
    total = ledger.cash + receivables
    total += sum((marked(h.symbol, h.units) for h in ledger.holdings), Decimal(0))
    total += sum((marked(c.symbol, c.units) for c in ledger.claims if c.kind != 'cash'), Decimal(0))
    return Valuation(total, ledger.cash, receivables, tuple(sorted(non_executable)))
