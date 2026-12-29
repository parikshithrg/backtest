"""EIA daily spot assessments: separate from futures and monthly averages."""
import csv
from decimal import Decimal
from datetime import date, datetime, timedelta
from html.parser import HTMLParser
import io
import re
from .public_collection import numeric

SERIES = {
    'WTI': ('DCOILWTICO', 'Cushing, Oklahoma WTI spot price FOB', 'RWTC'),
    'BRENT': ('DCOILBRENTEU', 'Europe Brent spot price FOB', 'RBRTE'),
}


def fred_spot_rows(body, code, end):
    if code not in {x[0] for x in SERIES.values()}:
        raise ValueError('Unsupported EIA spot series')
    reader = csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
    if reader.fieldnames != ['observation_date', code]:
        raise ValueError('Unexpected spot CSV schema')
    seen = set(); cutoff = date.fromisoformat(end)
    for row in reader:
        day = date.fromisoformat(row['observation_date'])
        if day in seen:
            raise ValueError('Duplicate spot source date')
        seen.add(day)
        value = numeric(row[code])
        if day <= cutoff:
            yield day.isoformat(), value, dict(price_basis='EIA_daily_spot_assessment',
                source_series=code, frequency='daily', currency='USD', unit='USD per barrel',
                assessment_time='Not specified per observation in this source',
                quality_flags=['NONPOSITIVE_SOURCE_SPOT_VALUE'] if value is not None and Decimal(value) <= 0 else [])
    if not seen: raise ValueError('Empty FRED CSV')


class _Table(HTMLParser):
    def __init__(self):
        super().__init__(); self.rows=[]; self.row=None; self.cell=None
    def handle_starttag(self, tag, attrs):
        if tag == 'tr': self.row=[]
        if tag in ('td','th') and self.row is not None: self.cell=[]
    def handle_data(self, text):
        if self.cell is not None: self.cell.append(text)
    def handle_endtag(self, tag):
        if tag in ('td','th') and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split())); self.cell=None
        if tag == 'tr' and self.row is not None:
            self.rows.append(self.row); self.row=None; self.cell=None


def eia_spot_rows(body, end):
    table = _Table(); table.feed(body.decode('utf-8-sig'))
    found = {}; matched = 0
    for cells in table.rows:
        if not cells: continue
        match = re.fullmatch(r'(\d{4})\s+([A-Za-z]{3})-\s*(\d{1,2})\s+to\s+[A-Za-z]{3}-\s*\d{1,2}', cells[0])
        if not match: continue
        if len(cells) != 6: raise ValueError('EIA week must have five weekday cells')
        monday = datetime.strptime('-'.join(match.groups()), '%Y-%b-%d').date()
        if monday.weekday() != 0: raise ValueError('EIA week does not start on Monday')
        matched += 1
        for offset, raw in enumerate(cells[1:]):
            day = (monday + timedelta(days=offset)).isoformat()
            if day > end: continue
            if day in found: raise ValueError('Duplicate EIA date')
            found[day] = numeric(raw.replace(',',''))
    if not matched: raise ValueError('No EIA daily spot table found')
    return found
