"""Attach dated event evidence to raw observed windows without widening admission."""
from datetime import date


def day(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError('Canonical ISO date required')
    return value


def annotate_window(window, events):
    """A known-event-free interval is not certified complete action coverage.

    Evidence event dates describe ex/record/native-label roles. They are not
    interchangeable execution dates. Intersecting native-boundary spans retain
    timing mismatches without manufacturing additional sessions.
    """
    left, right = day(window['observed_from']), day(window['observed_to'])
    if left > right:
        raise ValueError('Reversed study interval')
    seen = set()
    hits = []
    for event in events:
        case_id = event['case_id']
        if case_id in seen:
            raise ValueError('Duplicate event case')
        seen.add(case_id)
        dates = event.get('dated_facts', [])
        local = [fact for fact in dates if left <= day(fact['date']) <= right]
        span = event.get('native_boundary_span')
        intersects = False
        if span:
            start, end = day(span['from']), day(span['to'])
            if start > end:
                raise ValueError('Reversed native boundary')
            intersects = start <= right and left <= end
        restriction_hits = []
        for restriction in event.get('restriction_spans', []):
            start, end = day(restriction['from']), day(restriction['to'])
            if start > end:
                raise ValueError('Reversed restriction interval')
            if start <= right and left <= end:
                restriction_hits.append(restriction)
        if local or intersects or restriction_hits:
            hits.append(dict(case_id=case_id, symbol=event['symbol'],
                local_dated_facts=local, native_boundary_span_intersects=intersects,
                intersecting_restriction_spans=restriction_hits,
                declared_terms_state=event['declared_terms_state'],
                accounting_gates=list(event.get('accounting_gates', [])),
                canonical_entitlement=event.get('canonical_entitlement'),
                latest_accounting_review=event.get('latest_accounting_review'),
                source_qualifications=event.get('source_qualifications'),
                execution_admitted=False))
    return dict(window, reviewed_boundary_cases=sorted(hits, key=lambda x:x['case_id']),
        reviewed_boundary_case_count=len(hits),
        no_reviewed_boundary_intersection=not hits,
        complete_corporate_action_coverage_certified=False,
        adjusted_return_admitted=False, execution_admitted=False,
        backtesting_admitted=False)
