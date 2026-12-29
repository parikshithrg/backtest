"""Explicit model assumptions for available-data exploratory research.

This extends the existing tax-equivalent stress model's *formula*, not the
source-qualified historical fee schedule. Rates outside the sealed pilot's
2007--2019 scope are extrapolated assumptions, not historical STT claims.
No source-supported term or execution admission is invented here.
"""
from datetime import date
from decimal import Decimal as D, localcontext, ROUND_HALF_UP
from .execution_terms import context
from .execution_scenarios import scenario

MODEL = dict(
    id='EXPLORATORY_TAX_EQUIVALENT_ANCHOR_V1',
    state='MODEL_ASSUMPTION_NOT_SOURCE_QUALIFIED_HISTORICAL_FEES',
    early_rate_fraction='0.00125',
    later_rate_fraction='0.001',
    rate_boundary='2012-07-01',
    legacy_reference_scope=['2007-01-01', '2019-12-31'],
    outside_scope='EXTRAPOLATE_SAME_TWO_RATE_MODEL_NOT_HISTORICAL_TAX_CERTIFICATION',
    rounding='PER_FILL_HALF_UP_CENTS',
    actual_intraday_or_delivery_costs_certified=False,
    zero_brokerage_assumed=False,
)


def stress_cost(terms, session, quantity, price, s):
    """Same per-fill reference-plus-reserve arithmetic, explicit assumed rates.

    ``terms`` remains in the signature to permit the unchanged kernel call;
    it does not confer source qualification on this separate research model.
    """
    if date.fromisoformat(session).isoformat() != session:
        raise ValueError('Canonical session required')
    scenario(s)
    with localcontext(context()):
        price = D(price)
        if type(quantity) is not int or quantity <= 0 or not price.is_finite() or price <= 0:
            raise ValueError('Positive whole fill required')
        rate = D(MODEL['early_rate_fraction'] if session < MODEL['rate_boundary'] else MODEL['later_rate_fraction'])
        notional = price * quantity
        tax = (notional * rate).quantize(D('.01'), rounding=ROUND_HALF_UP)
        reserve = (notional * D(s['reserve'])).quantize(D('.01'), rounding=ROUND_HALF_UP)
        return dict(
            tax_equivalent_model_reserve=tax,
            residual_model_reserve=reserve,
            total=tax + reserve,
            reference_term_id=None,
            cost_model_id=MODEL['id'],
            cost_evidence_state=MODEL['state'],
            assumed_tax_equivalent_rate=rate,
            extrapolated_outside_legacy_reference_scope=not (MODEL['legacy_reference_scope'][0] <= session <= MODEL['legacy_reference_scope'][1]),
            actual_intraday_or_delivery_costs_certified=False,
            zero_brokerage_assumed=False,
        )
