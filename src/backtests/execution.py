"""Deterministic synthetic-only daily execution. No historical-data admission.

The engine consumes bars/orders, never the manual reference answers. Synthetic
dividends/bonuses/demergers are supported under an explicit policy; historical admission
and real fee/settlement schedules remain unavailable.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from typing import Callable
from .execution_actions import ActionAccount, ChildPosition, EventRecord, RetainedChild
from .rights import RightsStep
from .rights_execution import RightsBridge, RightsPosition, RightsReplay


def number(value):
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError('non-finite number')
    return result


def whole(value, *, positive=False):
    if isinstance(value, bool) or not isinstance(value, int) or value < (1 if positive else 0):
        raise ValueError('whole nonnegative integer required')
    return value


@dataclass(frozen=True)
class Bar:
    session: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int

    def __post_init__(self):
        if not isinstance(self.session, str) or not self.session:
            raise ValueError('session identifier required')
        for field in ('open', 'high', 'low', 'close'):
            object.__setattr__(self, field, number(getattr(self, field)))
        whole(self.volume)
        if not (0 < self.low <= min(self.open, self.close)
                <= max(self.open, self.close) <= self.high):
            raise ValueError('invalid OHLC')


@dataclass(frozen=True)
class Order:
    id: str
    signal_session: str
    side: str
    quantity: int
    stop: Decimal | None = None
    target: Decimal | None = None

    def __post_init__(self):
        if (not isinstance(self.id, str) or not self.id
                or not isinstance(self.signal_session, str) or not self.signal_session
                or self.side not in ('buy', 'exit')):
            raise ValueError('invalid order identity or side')
        whole(self.quantity, positive=True)
        if (self.stop is None) != (self.target is None):
            raise ValueError('v1 requires paired stop and target, or neither')
        if self.stop is not None:
            object.__setattr__(self, 'stop', number(self.stop))
            object.__setattr__(self, 'target', number(self.target))
            if self.side != 'buy' or not 0 < self.stop < self.target:
                raise ValueError('invalid bracket')


@dataclass(frozen=True)
class Config:
    initial_cash: Decimal
    fee_per_fill: Decimal
    slippage: Decimal
    tick: Decimal
    # Number of exchange sessions before sale proceeds become spendable.
    # Explicitly synthetic; never inferred from a present-day market rule.
    sale_release_delay: int
    branch: str = 'stop_first'
    dataset_kind: str = 'synthetic'

    def __post_init__(self):
        for field in ('initial_cash', 'fee_per_fill', 'slippage', 'tick'):
            object.__setattr__(self, field, number(getattr(self, field)))
        if min(self.initial_cash, self.fee_per_fill, self.slippage) < 0 or self.tick <= 0:
            raise ValueError('invalid cash/cost/tick')
        whole(self.sale_release_delay)
        if self.branch not in ('stop_first', 'target_first'):
            raise ValueError('explicit ambiguity branch required')
        if self.dataset_kind != 'synthetic':
            raise ValueError('historical admission unavailable: actions, fees and settlement unverified')


@dataclass(frozen=True)
class Fill:
    session: str
    order_id: str
    signal_session: str
    side: str
    quantity: int
    quote: Decimal
    price: Decimal
    fee: Decimal
    reason: str
    branch: str
    symbol: str = 'TEST'
    fee_components: tuple = ()
    fee_schedule_id: str | None = None


@dataclass(frozen=True)
class CashMovement:
    session: str
    kind: str
    economic_delta: Decimal
    spendable_delta: Decimal
    cash: Decimal
    spendable: Decimal
    release_session: str | None
    reference_id: str | None = None


@dataclass(frozen=True)
class Trade:
    entry: Fill
    exit: Fill
    gross: Decimal
    net: Decimal
    distributions: Decimal = Decimal(0)
    subscription_cost: Decimal = Decimal(0)


@dataclass(frozen=True)
class ParentDisposal:
    entry: Fill
    exit: Fill
    original_entry_notional: Decimal
    parent_proceeds: Decimal
    fees: Decimal
    distributions: Decimal
    retained_children: tuple[RetainedChild, ...]
    status: str = 'child_exposure_open'


@dataclass(frozen=True)
class Snapshot:
    session: str
    cash: Decimal
    spendable: Decimal
    units: int
    close: Decimal
    equity: Decimal
    unrealised_net: Decimal
    cash_receivables: Decimal = Decimal(0)
    pending_units: int = 0
    position_distribution_income: Decimal = Decimal(0)
    child_positions: tuple[ChildPosition, ...] = ()
    non_executable_child_marks: tuple[str, ...] = ()
    rights_reserved_cash: Decimal = Decimal(0)
    rights_position: RightsPosition | None = None
    subscription_cost: Decimal = Decimal(0)


@dataclass(frozen=True)
class Decision:
    session: str
    order_id: str
    reason: str


@dataclass(frozen=True)
class Result:
    fills: tuple[Fill, ...]
    cash_ledger: tuple[CashMovement, ...]
    trades: tuple[Trade, ...]
    equity: tuple[Snapshot, ...]
    decisions: tuple[Decision, ...]
    ambiguous_sessions: tuple[str, ...]
    branch: str
    actions: tuple[EventRecord, ...] = ()
    parent_disposals: tuple[ParentDisposal, ...] = ()
    retained_children: tuple[RetainedChild, ...] = ()
    instrument: str = 'TEST'
    rights_steps: tuple[RightsStep, ...] = ()


# A callback receives only an immutable completed-bar prefix, after that close.
Signal = Callable[[tuple[Bar, ...]], tuple[Order, ...]]


def _run(bars, sessions, orders, config: Config, signal: Signal | None = None, *,
        actions=(), instrument='TEST', event_policy=None, child_marks=(), max_child_mark_stale_days=0,
        rights_replay: RightsReplay | None = None, fee_model=None, release_model=None):
    bars, sessions, orders = tuple(bars), tuple(sessions), tuple(orders)
    if any(getattr(bar,'data_origin','synthetic')!='synthetic' for bar in bars):
        raise ValueError('historical data requires an admitted execution adapter; cannot relabel as synthetic')
    if not bars or tuple(b.session for b in bars) != sessions or len(set(sessions)) != len(sessions):
        raise ValueError('bars must exactly match the explicit ordered session calendar')
    if not isinstance(instrument,str) or not instrument:
        raise ValueError('instrument identity required')
    from .execution_terms import DatedFeeSchedule, ExplicitSaleRelease, day
    if fee_model is not None and not isinstance(fee_model,DatedFeeSchedule):
        raise ValueError('Explicit synthetic dated fee model required')
    if release_model is not None and not isinstance(release_model,ExplicitSaleRelease):
        raise ValueError('Explicit synthetic release model required')
    if fee_model is not None or release_model is not None:
        if [day(s) for s in sessions] != sorted(sessions):
            raise ValueError('Dated adapters require ordered ISO sessions')
    def fee_for(session,side,quantity,price):
        if fee_model is None:return config.fee_per_fill,(),None
        quote=fee_model.quote(session,side,quantity,price)
        return quote.total,quote.components,quote.schedule_id
    indices = {session: i for i, session in enumerate(sessions)}
    actions = tuple(actions)
    child_marks = tuple(child_marks)
    if rights_replay is not None and (actions or child_marks or max_child_mark_stale_days):
        raise ValueError('initial rights bridge cannot mix other corporate-action replay')
    rights=RightsBridge(rights_replay,sessions,instrument,event_policy) if rights_replay is not None else None
    if not actions and (child_marks or max_child_mark_stale_days):
        raise ValueError('child valuation inputs require action replay')
    assets = ActionAccount(actions, sessions, instrument, event_policy,
                           child_marks, max_child_mark_stale_days) if actions else None
    scheduled = {session: [] for session in sessions}
    seen = set()

    def register(order, current=None):
        if order.id in seen or order.signal_session not in indices:
            raise ValueError('duplicate order or unknown signal session')
        if current is not None and order.signal_session != current:
            raise ValueError('callback may only issue orders at the current completed close')
        if order.stop is not None and any(x % config.tick for x in (order.stop, order.target)):
            raise ValueError('bracket must align with tick')
        seen.add(order.id)
        scheduled[order.signal_session].append(order)

    for order in orders:
        register(order)
    cash = spendable = config.initial_cash
    position = None  # (opening fill, entry order)
    position_distributions = Decimal(0)
    fills, ledger, trades, snapshots, decisions, ambiguous = [], [], [], [], [], []
    parent_disposals = []
    releases = {}  # session index -> net sale proceeds
    pending = []

    def movement(i, kind, economic, available, release=None, reference_id=None):
        nonlocal cash, spendable
        cash += economic
        spendable += available
        if not 0 <= spendable <= cash:
            raise ValueError('cash deficit or invalid unsettled balance')
        ledger.append(CashMovement(sessions[i], kind, economic, available, cash,
                                   spendable, release, reference_id))

    def current_units():
        if assets:
            return assets.units
        if position is None:
            return 0
        return rights.units_for(position[0].order_id,position[0].quantity) if rights else position[0].quantity

    def rights_movements(i,steps,previous_reserved):
        projected_cash,projected_available,reserve=cash,spendable,previous_reserved
        for step in steps:
            projected_cash+=step.cash_delta
            projected_available+=step.cash_delta-step.reserve_delta
            reserve+=step.reserve_delta
            if not Decimal(0) <= projected_available <= projected_cash or not Decimal(0) <= reserve <= projected_cash-projected_available:
                raise ValueError('rights batch would violate execution cash/reserve limits')
        if reserve!=rights.reserved:
            raise ValueError('rights reserve deltas do not reconcile')
        for step in steps:
            if step.cash_delta or step.reserve_delta:
                movement(i,'rights_'+step.kind,step.cash_delta,step.cash_delta-step.reserve_delta,
                         reference_id=rights.plan.issue.event_id+':'+step.reference)

    def market(quote, buy=False):
        price = quote + config.slippage if buy else quote - config.slippage
        price = (price / config.tick).to_integral_value(
            rounding=ROUND_CEILING if buy else ROUND_FLOOR) * config.tick
        if price <= 0:
            raise ValueError('nonpositive execution price')
        return price

    def sell(i, quote, price, reason, exit_order=None):
        nonlocal position, position_distributions
        entry, entry_order = position
        if assets:
            assets.require_full_exit_supported()
        if rights:
            rights.require_exit(entry.order_id)
        quantity = current_units()
        subscription_cost=rights.cost_for(entry.order_id) if rights else Decimal(0)
        fee,components,schedule_id = fee_for(sessions[i],'sell',quantity,price)
        proceeds = quantity * price - fee
        if proceeds < 0:
            raise ValueError('fees exceeding sell proceeds unsupported')
        owner = exit_order or entry_order
        fill = Fill(sessions[i], owner.id, owner.signal_session, 'sell',
                    quantity, quote, price, fee, reason, config.branch, instrument,components,schedule_id)
        fills.append(fill)
        if release_model is None:
            due = i + config.sale_release_delay
            release = sessions[due] if due < len(sessions) else None
        else:
            release = release_model.release_for(sessions[i])
            due = next((k for k in range(i,len(sessions)) if sessions[k]>=release),len(sessions))
        movement(i, 'sell', proceeds, proceeds if due == i else Decimal(0), release, owner.id)
        if due != i:
            releases[due] = releases.get(due, Decimal(0)) + proceeds
        gross = quantity * price-entry.quantity * entry.price-subscription_cost
        children = assets.children_for_owner(entry.order_id) if assets else ()
        if children:
            parent_disposals.append(ParentDisposal(entry,fill,entry.quantity*entry.price,
                quantity*price,entry.fee+fee,position_distributions,children))
        else:
            trades.append(Trade(entry, fill, gross, gross+position_distributions-entry.fee-fee,
                                position_distributions,subscription_cost))
        if assets:
            assets.set_units(0, sessions[i])
        position = None
        position_distributions = Decimal(0)

    def bracket(i, bar, opening_only=False):
        if position is None or position[1].stop is None:
            return False
        order = position[1]
        if bar.open <= order.stop:
            sell(i, bar.open, market(bar.open), 'opening_gap_stop')
        elif bar.open >= order.target:
            sell(i, bar.open, order.target, 'target_limit_no_gap_improvement')
        elif not opening_only:
            stop, target = bar.low <= order.stop, bar.high >= order.target
            if stop and target:
                ambiguous.append(bar.session)
            if stop and (not target or config.branch == 'stop_first'):
                sell(i, order.stop, market(order.stop), 'intraday_stop')
            elif target:
                sell(i, order.target, order.target, 'target_limit')
            else:
                return False
        else:
            return False
        return True

    movement(0, 'initial', Decimal(0), Decimal(0))
    for i, bar in enumerate(bars):
        if assets:
            earned, credits = assets.before_open(bar.session,
                active_bracket=position is not None and position[1].stop is not None,
                owner_id=position[0].order_id if position else None)
            if earned and position is None:
                raise ValueError('distribution attribution requires an owning position')
            position_distributions += earned
            for claim_id, credit in credits:
                movement(i, 'dividend_payment', credit, credit, bar.session, claim_id)
        if i in releases:
            movement(i, 'release', Decimal(0), releases.pop(i), bar.session)
        if rights:
            previous_reserved=rights.reserved
            steps=rights.before_open(bar.session,spendable,current_units(),
                position[0].quantity*position[0].price+position[0].fee if position else Decimal(0),
                position[0].order_id if position else None,
                active_bracket=position is not None and position[1].stop is not None)
            rights_movements(i,steps,previous_reserved)
        exited = False
        # With no volume even an opening gap cannot be treated as a fill.
        if bar.volume:
            exited = bracket(i, bar, opening_only=True)
        for order in sorted(pending, key=lambda x: (x.side == 'buy', x.id)):
            reason = None
            if not bar.volume:
                reason = 'zero_volume_no_fill'
            elif order.side == 'exit':
                if position is None:
                    reason = 'no_position'
                elif order.quantity != current_units():
                    raise ValueError('partial exits unsupported')
                else:
                    sell(i, bar.open, market(bar.open), 'scheduled_exit', order)
                    exited = True
            elif exited:
                reason = 'no_same_session_reentry'
            elif position is not None:
                reason = 'already_invested'
            else:
                price = market(bar.open, buy=True)
                if order.stop is not None and not (
                    order.stop < bar.open < order.target and order.stop < price < order.target
                ):
                    reason = 'opening_quote_outside_bracket'
                else:
                    fee,components,schedule_id = fee_for(bar.session,'buy',order.quantity,price)
                    cost = order.quantity * price + fee
                    if cost > spendable:
                        reason = 'insufficient_spendable_cash'
                    else:
                        fill = Fill(bar.session, order.id, order.signal_session, 'buy',
                                    order.quantity, bar.open, price, fee,
                                    'next_open_entry', config.branch, instrument,components,schedule_id)
                        fills.append(fill)
                        movement(i, 'buy', -cost, -cost, reference_id=order.id)
                        position = (fill, order)
                        if assets:
                            assets.set_units(order.quantity, bar.session)
            if reason:
                decisions.append(Decision(bar.session, order.id, reason))
        if bar.volume:
            bracket(i, bar)
        if rights:
            previous_reserved=rights.reserved
            rights_movements(i,rights.after_close(bar.session,spendable),previous_reserved)
        units = current_units()
        pending_units = assets.pending_units if assets else 0
        receivables = assets.receivables if assets else Decimal(0)
        valuation = assets.mark(bar.session,bar.close) if assets else None
        owned_child_value = assets.child_value_for_owner(position[0].order_id,valuation) if assets and position else Decimal(0)
        rights_position=rights.mark(bar.session,bar.close) if rights else None
        rights_value=rights_position.asset_value if rights_position else Decimal(0)
        subscription_cost=rights.cost_for(position[0].order_id) if rights and position else Decimal(0)
        unrealised = ((units+pending_units) * bar.close+owned_child_value+rights_value-position[0].quantity*position[0].price-position[0].fee-subscription_cost
                      if position else Decimal(0))
        snapshots.append(Snapshot(bar.session, cash, spendable, units, bar.close,
                                  cash + (valuation.total if valuation else units*bar.close)+rights_value,
                                  unrealised, receivables, pending_units, position_distributions,
                                  valuation.children if valuation else (),
                                  valuation.non_executable_child_symbols if valuation else (),
                                  rights.reserved if rights else Decimal(0),rights_position,subscription_cost))
        if signal is not None:
            for order in signal(bars[:i+1]):
                register(order, bar.session)
        pending = list(scheduled[bar.session])
    decisions.extend(Decision(sessions[-1], order.id, 'no_next_session') for order in pending)
    if position:
        decisions.append(Decision(sessions[-1], position[0].order_id, 'open_position_not_liquidated'))
    if assets:
        for owner in sorted({lot.parent_order_id for lot in assets.child_lots}):
            decisions.append(Decision(sessions[-1],owner,'retained_child_exposure_not_liquidated'))
    if rights and rights.unresolved:
        decisions.append(Decision(sessions[-1],rights.owner or rights.plan.issue.event_id,'rights_exposure_not_resolved'))
    return Result(tuple(fills), tuple(ledger), tuple(trades), tuple(snapshots),
                  tuple(decisions), tuple(ambiguous), config.branch,
                  tuple(assets.records) if assets else (),tuple(parent_disposals),
                  tuple(assets.child_lots) if assets else (), instrument,rights.steps if rights else ())


def run(bars, sessions, orders, config: Config, signal: Signal | None = None, *,
        actions=(),instrument='TEST',event_policy=None,child_marks=(),max_child_mark_stale_days=0,
        rights_replay: RightsReplay | None = None,fee_model=None,release_model=None):
    """Synthetic execution in a fixed numeric context; historical guard preserved."""
    from decimal import localcontext
    from .execution_terms import context
    with localcontext(context()):
        return _run(bars,sessions,orders,config,signal,actions=actions,instrument=instrument,
            event_policy=event_policy,child_marks=child_marks,max_child_mark_stale_days=max_child_mark_stale_days,
            rights_replay=rights_replay,fee_model=fee_model,release_model=release_model)


def run_scenarios(bars, sessions, orders, config: Config, *, actions=(),
                  instrument='TEST', event_policy=None, child_marks=(), max_child_mark_stale_days=0,
                  rights_replay: RightsReplay | None = None,fee_model=None,release_model=None):
    """Complete account paths under both global intrabar ordering conventions.

    These are scenario conventions, not guaranteed global portfolio P&L bounds.
    Stateful signal callbacks are intentionally excluded from this wrapper.
    """
    from dataclasses import replace
    bars, sessions, orders = tuple(bars), tuple(sessions), tuple(orders)
    actions = tuple(actions)
    child_marks = tuple(child_marks)
    return {branch: run(bars, sessions, orders, replace(config, branch=branch), actions=actions,
                        instrument=instrument, event_policy=event_policy, child_marks=child_marks,
                        max_child_mark_stale_days=max_child_mark_stale_days,rights_replay=rights_replay,
                        fee_model=fee_model,release_model=release_model)
            for branch in ('stop_first', 'target_first')}
