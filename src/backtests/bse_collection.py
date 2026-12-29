"""Official BSE CSV collection, kept separate from NSE observations."""
import csv
from datetime import date, datetime, timedelta
import io
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

from .market_provider import SourceError
from .public_collection import numeric

BASE = 'https://api.bseindia.com/BseIndiaAPI/api/'
MASTER_URL = BASE + 'ListofScripData/w?' + urlencode(dict(Group='', Scripcode='', industry='', segment='Equity', status='Active'))
YEARS_URL = BASE + 'CreateSPCYear/w'


def collection_end(requested, saved_through, today, queued_batch):
    """Keep a historical batch horizon stable across days; explicit dates take precedence."""
    if requested is not None:
        return date.fromisoformat(requested).isoformat()
    if queued_batch and saved_through is not None:
        return date.fromisoformat(saved_through).isoformat()
    return (date.fromisoformat(today) - timedelta(days=1)).isoformat()


class BSEHTTP:
    """Ordinary public download; no challenge solving or refusal retries."""
    def __init__(self, store, timeout=25):
        self.store = store
        self.timeout = timeout

    def get(self, url, refresh=False):
        cached = self.store.cached(url)
        if cached and not refresh:
            # A previously captured ordinary error redirect is evidence, not reusable price data.
            # Retry the same public request once; HTTP refusals still raise below without retries.
            final = urlsplit(cached.get('final_url', url))
            if not (final.hostname == 'api.bseindia.com' and final.path.lower() == '/error_bse.html'):
                return cached
        request = Request(url, headers={'User-Agent':'Mozilla/5.0',
            'Referer':'https://www.bseindia.com/', 'Accept':'text/csv,application/json,*/*'})
        try:
            with urlopen(request, timeout=self.timeout) as response:
                body = response.read()
                capture = self.store.capture(url, body, status=response.status,
                    content_type=response.headers.get('Content-Type',''), final_url=response.url)
        except HTTPError as error:
            raise SourceError(f'BSE HTTP {error.code}; collection stopped, no refusal bypass') from error
        except (URLError, TimeoutError, OSError) as error:
            raise SourceError(f'BSE unavailable: {error}') from error
        time.sleep(.25)
        return capture


def available_years(body):
    try:
        rows = json.loads(body)
    except (ValueError, UnicodeError) as error:
        raise SourceError('BSE year selector returned non-JSON') from error
    if not isinstance(rows, list) or not rows or any(not isinstance(r, dict) or 'YearValue' not in r for r in rows):
        raise SourceError('Invalid BSE year selector')
    years = sorted({int(r['YearValue']) for r in rows if re.fullmatch(r'\d{4}', str(r['YearValue']))})
    if not years or min(years) < 1800 or max(years) > date.today().year + 1:
        raise SourceError('Unexpected BSE years')
    return years


def map_master(body, members):
    try:
        rows = json.loads(body)
    except (ValueError, UnicodeError) as error:
        raise SourceError('BSE security master returned non-JSON') from error
    required = {'SCRIP_CD','ISIN_NUMBER','Scrip_Name','scrip_id','Status','Segment'}
    if not isinstance(rows, list) or not rows or any(not isinstance(r, dict) or not required <= r.keys() for r in rows):
        raise SourceError('Invalid BSE security master')
    by_isin = {}
    for r in rows:
        code = str(r['SCRIP_CD']).strip(); isin = str(r['ISIN_NUMBER'] or '').strip()
        if r['Status'] != 'Active' or r['Segment'] != 'Equity':
            continue
        if not re.fullmatch(r'\d{6}', code):
            raise SourceError('Invalid BSE scrip code')
        if not re.fullmatch(r'IN[A-Z0-9]{10}', isin):
            continue
        by_isin.setdefault(isin, {})[code] = r
    matched = []; review = []
    for member in members:
        matches = by_isin.get(member['isin'], {})
        if len(matches) != 1:
            review.append(dict(symbol=member['symbol'], isin=member['isin'],
                status='ambiguous_current_isin' if matches else 'no_exact_current_isin_match', codes=sorted(matches)))
            continue
        code, row = next(iter(matches.items()))
        matched.append(dict(nse_symbol=member['symbol'], bse_code=code, isin=member['isin'],
            name=row['Scrip_Name'], bse_symbol=row['scrip_id'], mapping_basis='exact_unique_current_master_isin',
            history_identity='historical_scrip_code_continuity_unverified'))
    return matched, review


def history_url(code, start, end):
    if not re.fullmatch(r'\d{6}', str(code)):
        raise ValueError('Invalid BSE code')
    first = date.fromisoformat(start); last = date.fromisoformat(end)
    if first > last or first.year != last.year:
        raise ValueError('BSE requests must be bounded to one calendar year')
    return BASE + 'StockPriceCSVDownload/w?' + urlencode(dict(pageType='0', rbType='D', Scode=code,
        FDates=first.strftime('%d/%m/%Y'), TDates=last.strftime('%d/%m/%Y'), Seg='C', sortorder='true'))


def pending_batch(mappings, years, end, receipt_parsers, gap_counts, limit):
    """Prioritise incomplete download attempts, not prices or study performance."""
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 100:
        raise ValueError('Batch size must be between 1 and 100')
    date.fromisoformat(end)
    queue = []
    for mapping in mappings:
        missing = []; completed = 0
        for year in years:
            if year > int(end[:4]):
                continue
            first = f'{year}-01-01'; last = min(f'{year}-12-31', end)
            parser = f"bse-raw-csv-v2-{mapping['bse_code']}-{first}-{last}"
            if parser in receipt_parsers:
                completed += 1
            else:
                missing.append(dict(start=first, end=last))
        if missing:
            queue.append(dict(symbol=mapping['nse_symbol'], bse_code=mapping['bse_code'],
                missing_window_attempts=len(missing), completed_window_attempts=completed,
                nse_reference_absences=gap_counts.get(mapping['nse_symbol'], 0),
                missing_windows=missing))
    queue.sort(key=lambda r:(r['completed_window_attempts'] == 0, -r['nse_reference_absences'], r['symbol']))
    return dict(selection_basis='Resume partial attempts first, then largest unexplained NSE reference-date absences, then symbol',
        limitation='Completed download attempts do not certify available prices, historical identity or calendar completeness',
        pending_instruments=len(queue), selected_symbols=[r['symbol'] for r in queue[:limit]], queue=queue)


def price_rows(body, start, end, conflict_review=None):
    fields = {'Date','Open Price','High Price','Low Price','Close Price','No.of Shares'}
    reader = csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
    if not fields <= set(reader.fieldnames or ()):
        raise SourceError('BSE response is not the expected price CSV')
    seen = {}; conflicts = {}
    for original in reader:
        extra = original.get(None, [])
        if any(v not in ('', '@') for v in extra):
            raise SourceError('Unexpected BSE CSV trailing fields')
        row = {k.strip(): v.strip() for k, v in original.items() if k and v is not None}
        if not row.get('Date'):
            if any(row.values()):
                raise SourceError('Undated BSE CSV row')
            continue
        day = None
        for fmt in ('%d-%B-%Y', '%d-%b-%Y', '%d/%m/%Y', '%Y-%m-%d'):
            try:
                day = datetime.strptime(row['Date'], fmt).date().isoformat(); break
            except ValueError:
                pass
        if day is None or not start <= day <= end:
            raise SourceError('BSE CSV date outside requested window or invalid')
        payload = dict(open=numeric(row['Open Price']), high=numeric(row['High Price']),
            low=numeric(row['Low Price']), close=numeric(row['Close Price']), volume=numeric(row['No.of Shares']),
            price_basis='BSE_reported_unadjusted', exchange='BSE',
            identity_status='current_master_isin_link_historical_code_continuity_unverified')
        for key, field in [('wap','WAP'), ('trades','No. of Trades'), ('turnover','Total Turnover (Rs.)'),
                           ('deliverable_quantity','Deliverable Quantity')]:
            if field in row:
                payload[key] = numeric(row[field])
        if day in conflicts:
            if payload not in conflicts[day]:
                conflicts[day].append(payload)
            continue
        if day in seen:
            if seen[day] != payload:
                if conflict_review is None:
                    raise SourceError('Conflicting duplicate BSE date')
                conflicts[day] = [seen.pop(day), payload]
            continue
        seen[day] = payload
    if conflict_review is not None:
        conflict_review.extend(dict(session=day, source_rows=rows) for day, rows in sorted(conflicts.items()))
    for day, payload in sorted(seen.items()):
        yield day, payload['close'], payload
