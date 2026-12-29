"""Study-specific input selection over frozen observations, not strategy admission.

Retrospective recorded-price inputs do not require a real investor's private
holdings or pre-announcement knowledge. Economic/unit continuity and causal
sampling are different evidence questions, kept separate below.
"""
from datetime import date

PROFILE_REQUIREMENTS = {
    'raw_description': ('raw_observation_description',),
    'native_labelled_recorded_pairs': ('raw_observation_description', 'native_label'),
    'observed_reference_pair_inputs': ('raw_observation_description', 'native_label', 'observed_reference_coverage'),
    'mechanical_economic_return_inputs': ('raw_observation_description', 'native_label', 'observed_reference_coverage', 'historical_economic_identity', 'corporate_action_completeness', 'economic_unit_continuity', 'exhaustive_exchange_calendar'),
    'total_return_inputs': ('raw_observation_description', 'native_label', 'observed_reference_coverage', 'historical_economic_identity', 'corporate_action_completeness', 'economic_unit_continuity', 'exhaustive_exchange_calendar', 'distribution_entitlement_accounting'),
    'causal_signal_inputs': ('raw_observation_description', 'native_label', 'observed_reference_coverage', 'historical_economic_identity', 'corporate_action_completeness', 'economic_unit_continuity', 'exhaustive_exchange_calendar', 'causal_sample_selection', 'decision_information_availability'),
    'historical_execution_inputs': ('raw_observation_description', 'native_label', 'observed_reference_coverage', 'historical_economic_identity', 'corporate_action_completeness', 'economic_unit_continuity', 'exhaustive_exchange_calendar', 'causal_sample_selection', 'decision_information_availability', 'distribution_entitlement_accounting', 'execution_accounting', 'execution_model_contract'),
}
RETROSPECTIVE_PROFILES = frozenset(('raw_description', 'native_labelled_recorded_pairs', 'observed_reference_pair_inputs', 'mechanical_economic_return_inputs', 'total_return_inputs'))
PAIR_PROFILES = frozenset(PROFILE_REQUIREMENTS) - {'raw_description'}


def _day(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError('Canonical ISO date required')
    return value


def profile_window(window):
    """Return explicit profile requirements and state, never promote unknowns.

    PASS means only the named *input* contract is met. Raw recorded pairs may
    contain unknown economic discontinuities. Their ratios are not calculated
    here and are not admitted economic returns. Retrospective boundaries are
    not evidence of a causal strategy sample-selection rule.
    """
    if any(window.get(k) is True for k in ('backtesting_admitted', 'execution_admitted', 'adjusted_return_admitted', 'price_factors_applied')):
        raise ValueError('Expected non-admitted raw window')
    left, right = _day(window['observed_from']), _day(window['observed_to'])
    if left > right:
        raise ValueError('Reversed observed range')
    n = window['observations']
    if type(n) is not int or n <= 0:
        raise ValueError('Positive integral observation count required')
    if window.get('return_observation_pairs', max(n-1, 0)) != max(n-1, 0):
        raise ValueError('Invalid within-window recorded pair count')
    capabilities = dict(window.get('capabilities', {}))
    if any(v not in ('PASS', 'REVIEW', 'BLOCKED', 'NOT_APPLICABLE') for v in capabilities.values()):
        raise ValueError('Unrecognised evidence capability state')
    profiles = {}
    for name, requirements in PROFILE_REQUIREMENTS.items():
        missing = [c for c in requirements if capabilities.get(c, 'REVIEW') != 'PASS']
        blocked = [c for c in requirements if capabilities.get(c) == 'BLOCKED']
        if name in PAIR_PROFILES and n < 2:
            missing.append('at_least_two_recorded_observations')
        state = 'BLOCKED' if blocked else 'REVIEW' if missing else 'PASS'
        profiles[name] = dict(state=state, required_capabilities=list(requirements), missing_capabilities=missing,
            blocked_capabilities=blocked, minimum_observations=2 if name in PAIR_PROFILES else 1,
            real_private_holder_records_required=False,
            actual_account_reconciliation_supported=False,
            pre_event_announcement_knowledge_required=name not in RETROSPECTIVE_PROFILES,
            causal_strategy_sample_selection_certified=capabilities.get('causal_sample_selection') == 'PASS' if name not in RETROSPECTIVE_PROFILES else False,
            input_profile_only=True, backtesting_admitted=False, execution_admitted=False)
    return dict(schema='window-profile-input-readiness-v1', symbol=window['symbol'], window_id=window['window_id'],
        observed_from=left, observed_to=right, observations=n, recorded_observation_pairs=max(n-1,0),
        raw_isin=window.get('raw_isin'), profiles=profiles,
        retrospective_partition_not_a_causal_sampling_rule=True,
        no_known_boundary_does_not_certify_action_absence=True,
        economic_returns_computed=False, price_adjustments_applied=False,
        backtesting_admitted=False, execution_admitted=False)


def select_profile_windows(stock_results, profile, *, min_observations=2, start=None, end=None):
    """Select whole frozen windows, without silently slicing unknown row counts.

    Optional range filters require the entire pre-counted window inside the
    requested range. Partial intersections are excluded; producing a subwindow
    requires recounting actual source rows in a separate audited preparation.
    """
    if profile not in PROFILE_REQUIREMENTS:
        raise ValueError('Unknown study-input profile')
    if type(min_observations) is not int or min_observations < 1:
        raise ValueError('Positive integer minimum required')
    start = _day(start) if start is not None else None
    end = _day(end) if end is not None else None
    if start and end and start > end:
        raise ValueError('Reversed request interval')
    selected=[];seen=set()
    for stock in stock_results:
        for window in stock['windows']:
            if window.get('symbol') != stock['symbol']:
                raise ValueError('Stock/window identity mismatch')
            key=window['window_id']
            if key in seen:raise ValueError('Duplicate frozen window')
            seen.add(key)
            if start and window['observed_from']<start or end and window['observed_to']>end:continue
            if window['observations']<min_observations or window['profiles'][profile]['state']!='PASS':continue
            selected.append(dict(symbol=stock['symbol'],window_id=key,observed_from=window['observed_from'],observed_to=window['observed_to'],observations=window['observations'],profile=profile,input_profile_only=True,backtesting_admitted=False))
    return sorted(selected,key=lambda x:(x['symbol'],x['observed_from'],x['window_id']))
