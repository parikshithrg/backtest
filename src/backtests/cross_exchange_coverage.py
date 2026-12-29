"""Compare collected exchange coverage without creating a combined price series."""
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal


def classify_gap(mapped, versions, quarantined=False):
    """Availability is evidence only: current identity never certifies old quotes."""
    if not mapped:
        return 'NO_BSE_MAPPING'
    if quarantined:
        return 'BSE_QUARANTINED_DATE_REVIEW'
    if not versions:
        return 'NO_COLLECTED_BSE_ROW'
    cells = ('open', 'high', 'low', 'close', 'volume')
    signatures = {tuple(Decimal(row[k]) if row.get(k) is not None else None
                        for k in cells) for row in versions}
    if len(signatures) > 1 or any(row.get('quality_flags') for row in versions):
        return 'BSE_QUOTE_QUALITY_REVIEW'
    return 'BSE_QUOTE_AVAILABLE_IDENTITY_UNVERIFIED'


def compare(symbol, nse_dates, reference_dates, bse_versions=None, quarantined=()):
    nse = sorted(set(nse_dates))
    reference = sorted(set(reference_dates))
    observed = set(nse)
    mapped = bse_versions is not None
    bse = bse_versions or {}
    quarantine = set(quarantined)
    gaps = []
    expected = reference[bisect_left(reference, nse[0]):bisect_right(reference, nse[-1])] if nse else []
    for session in expected:
        if session in observed:
            continue
        versions = bse.get(session, [])
        gaps.append(dict(symbol=symbol, session=session,
            classification=classify_gap(mapped, versions, session in quarantine),
            source_sha256=sorted({v['source_sha256'] for v in versions}),
            identity_status=sorted({v.get('identity_status', 'UNSPECIFIED') for v in versions}),
            quality_flags=sorted({flag for v in versions for flag in v.get('quality_flags', [])})))
    earlier = sorted(d for d in bse if nse and d < nse[0])
    counts = Counter(row['classification'] for row in gaps)
    return dict(symbol=symbol, nse_first=nse[0] if nse else None,
        nse_last=nse[-1] if nse else None, nse_observations=len(nse),
        mapped_bse=mapped, bse_first=min(bse) if bse else None,
        bse_last=max(bse) if bse else None, bse_observations=len(bse),
        earlier_bse_dates=len(earlier), earlier_bse_first=earlier[0] if earlier else None,
        earlier_bse_last=earlier[-1] if earlier else None,
        internal_nse_absences=len(gaps), gap_counts=dict(counts), gaps=gaps,
        coverage_certified=False, historical_identity_certified=False,
        prices_spliced=False)


def verified_links(metadata):
    """Reject ambiguous or contradictory current-ISIN links, not historical gaps."""
    links = {}
    for sid, row in metadata.items():
        if row.get('exchange') != 'BSE':
            continue
        nse = row.get('related_nse_series')
        if nse not in metadata or not nse.startswith('NSE:'):
            raise ValueError('BSE link has no current NSE record')
        if not row.get('isin') or row['isin'] != metadata[nse].get('isin'):
            raise ValueError('BSE/NSE current ISIN disagreement')
        if nse in links:
            raise ValueError('Ambiguous BSE mapping')
        links[nse] = sid
    return links
