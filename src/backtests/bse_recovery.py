"""Evidence-preserving resolution of ordinary BSE moved-page source exceptions."""
from copy import deepcopy
from urllib.parse import parse_qs, urlsplit
from .bse_collection import price_rows


def ordinary_moved_page(failure, capture):
    if not capture or 'HTTP ' in failure.get('error', ''):
        return False
    original = urlsplit(failure.get('url', ''))
    final = urlsplit(capture.get('final_url', ''))
    return (original.scheme == 'https' and original.hostname == 'api.bseindia.com'
            and original.path == '/BseIndiaAPI/api/StockPriceCSVDownload/w'
            and capture.get('url') == failure['url']
            and final.hostname == 'api.bseindia.com' and final.path.lower() == '/error_bse.html')


def reusable_price_response(failure, capture, body):
    """An interrupted attempt may already have replaced the error cache with valid public data."""
    if not capture or 'HTTP ' in failure.get('error','') or capture.get('url') != failure.get('url'):
        return False
    url = urlsplit(capture.get('final_url',''))
    if url.scheme != 'https' or url.hostname != 'api.bseindia.com' or url.path != '/BseIndiaAPI/api/StockPriceCSVDownload/w':
        return False
    if parse_qs(url.query) != parse_qs(urlsplit(failure['url']).query):
        return False
    try:
        if body:
            list(price_rows(body, failure['start'], failure['end'], []))
    except (ValueError, UnicodeError):
        return False
    return True


def merge_attempts(original, recovery):
    """Keep original successes and failures; add only independently captured missing windows."""
    key = lambda row: (row['symbol'], row['start'], row['end'])
    windows = {key(row): deepcopy(row) for row in original['window_results']}
    expected = set(original['requested_symbols'])
    failed_codes = {key(row): parse_qs(urlsplit(row['url']).query).get('Scode', [])
                    for row in original['failures']}
    for row in recovery['window_results']:
        if row['symbol'] not in expected:
            raise ValueError('Recovery contains an unrequested symbol')
        k = key(row)
        if k in windows:
            if (windows[k]['source_sha256'], windows[k]['bse_code']) != (row['source_sha256'], row['bse_code']):
                raise ValueError('Recovery would replace an existing source window')
            continue
        if k not in failed_codes or failed_codes[k] != [row['bse_code']]:
            raise ValueError('Recovery window does not match an original failed request')
        windows[k] = deepcopy(row)
    failures = [deepcopy(row) for row in original['failures'] if key(row) not in windows]
    for row in recovery['failures']:
        if row not in failures:
            failures.append(deepcopy(row))
    result = deepcopy(original)
    result.update(window_results=sorted(windows.values(), key=key), failures=failures,
        initial_source_exceptions=deepcopy(original['failures']),
        inserted_source_versions=original['inserted_source_versions'] + recovery['inserted_source_versions'])
    return result
