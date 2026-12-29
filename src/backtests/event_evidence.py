"""Field-level evidence checks; never grants historical execution admission."""
from datetime import date
from decimal import Decimal, InvalidOperation


REQUIRED = {
    'dividend': ('cash_per_unit', 'release_on'),
    'bonus': ('ratio', 'release_on'),
    'demerger': ('ratio', 'resulting_symbols', 'release_on'),
    'rights': ('ratio', 'subscription_price', 'rights_trading_on', 'rights_expiry_on',
               'call_schedule', 'conversion_on'),
}


def verified_value(event, name):
    fact = event.get('fields', {}).get(name, {})
    if (fact.get('status') != 'primary_verified'
            or not fact.get('source_url') or fact.get('value') in (None, '', [])):
        return None
    return fact['value']


def event_blockers(event):
    """Validate minimum metadata, not investor eligibility, valuation or execution.

    A downloaded date, ex-date, record date or later allotment notice must not
    silently stand in for when an event was known before the ex-session.
    """
    kind = event.get('kind')
    if kind not in REQUIRED:
        return ('unsupported_event_kind',)
    issues = []
    required = ('ex_on', 'known_on') + REQUIRED[kind]
    for name in required:
        if verified_value(event, name) is None:
            issues.append('missing_or_unverified:' + name)
    for name in ('ex_on', 'known_on', 'release_on', 'rights_trading_on',
                 'rights_expiry_on', 'conversion_on'):
        value = verified_value(event, name)
        if value is not None:
            try:
                date.fromisoformat(value)
            except (ValueError, TypeError):
                issues.append('invalid_date:' + name)
    ex, known = verified_value(event, 'ex_on'), verified_value(event, 'known_on')
    if ex and known and not any(x.startswith('invalid_date:') for x in issues):
        if date.fromisoformat(known) >= date.fromisoformat(ex):
            issues.append('not_known_before_ex_session')
        release = verified_value(event, 'release_on')
        if release and date.fromisoformat(release) < date.fromisoformat(ex):
            issues.append('release_before_ex_session')
    for name in ('cash_per_unit', 'subscription_price'):
        value = verified_value(event, name)
        if value is not None:
            try:
                amount = Decimal(str(value))
                if not amount.is_finite() or amount <= 0:
                    raise ValueError('invalid amount')
            except (ValueError, InvalidOperation):
                issues.append('invalid_positive_amount:' + name)
    ratio = verified_value(event, 'ratio')
    if ratio is not None:
        try:
            parts = ratio.split(':')
            if len(parts) != 2 or any(int(p) <= 0 or str(int(p)) != p for p in parts):
                raise ValueError('invalid ratio')
        except (ValueError, TypeError, AttributeError):
            issues.append('invalid_ratio')
    if kind == 'demerger':
        children = verified_value(event, 'resulting_symbols')
        if children is not None and (not isinstance(children, list) or not children
                or any(not isinstance(s, str) or not s or s == event.get('parent_symbol') for s in children)
                or len(set(children)) != len(children)):
            issues.append('invalid_resulting_symbols')
    return tuple(issues)
