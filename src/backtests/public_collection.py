"""Public-source warehouse and parsers. Collection only; no strategy calculations."""
from collections import Counter
import csv
import calendar
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import xml.etree.ElementTree as ET
import zipfile

from .data_store import DatasetStore, digest, encoded, utc_now
from .market_provider import PublicHTTP, SourceError, source_date

MEMBERS_URL='https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv'
MASTER_URL='https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv'
ECB_URL='https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip'
FRED_URL='https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXINUS&cosd=1900-01-01'
WB_URL='https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx'
DAILY_SERIES={
 'GOLD_FUTURES':('GC=F','Gold futures','USD/troy_oz'),
 'SILVER_FUTURES':('SI=F','Silver futures','USD/troy_oz'),
 'WTI_FUTURES':('CL=F','WTI crude futures','USD/barrel'),
 'BRENT_FUTURES':('BZ=F','Brent crude futures','USD/barrel'),
 'COPPER_FUTURES':('HG=F','Copper futures','USD/lb'),
 'NIFTY500_INDEX':('^CRSLDX','NIFTY 500 price index','index_points'),
}

def numeric(value):
    if value is None or str(value).strip() in ('','-','.','...','…','N/A','NA'):return None
    if isinstance(value,bool):raise ValueError('Boolean numeric value')
    try:v=Decimal(str(value).strip())
    except InvalidOperation as e:raise ValueError('Non-numeric source value') from e
    if not v.is_finite():raise ValueError('Nonfinite source value')
    return str(v)


class Warehouse:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        self.sources=DatasetStore(self.root)
        self.db=sqlite3.connect(self.root/'market.sqlite3',timeout=60)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS series(id TEXT PRIMARY KEY,metadata TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS sources(sha TEXT PRIMARY KEY,path TEXT NOT NULL,metadata TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS observations(series_id TEXT,session TEXT,sha TEXT,value TEXT,payload TEXT,
          payload_hash TEXT,PRIMARY KEY(series_id,session,sha),FOREIGN KEY(series_id) REFERENCES series(id));
        CREATE INDEX IF NOT EXISTS observations_series_date ON observations(series_id,session);
        CREATE TABLE IF NOT EXISTS receipts(sha TEXT,parser TEXT,rows INTEGER,finished TEXT,
          PRIMARY KEY(sha,parser));
        CREATE TABLE IF NOT EXISTS issues(id TEXT PRIMARY KEY,source TEXT,code TEXT,detail TEXT);
        CREATE TABLE IF NOT EXISTS snapshots(id TEXT PRIMARY KEY,kind TEXT,metadata TEXT);
        CREATE TABLE IF NOT EXISTS archive_requests(session TEXT PRIMARY KEY,status TEXT,detail TEXT);
        ''')
        self.db.commit()

    def register(self,series_id,**metadata):
        self.db.execute('INSERT INTO series VALUES(?,?) ON CONFLICT(id) DO UPDATE SET metadata=excluded.metadata',
                        (series_id,json.dumps(metadata,sort_keys=True)))

    def source(self,capture,body=None,path=None):
        if body is not None:
            if digest(body)!=capture['sha256']:raise ValueError('Source checksum mismatch')
            path=self.sources.object_path(capture['sha256'])
        if path is None:raise ValueError('Source path required')
        self.db.execute('INSERT OR IGNORE INTO sources VALUES(?,?,?)',
                        (capture['sha256'],str(Path(path).resolve()),json.dumps(capture,sort_keys=True)))

    def issue(self,source,code,detail):
        value=dict(source=source,code=code,detail=detail)
        self.db.execute('INSERT OR IGNORE INTO issues VALUES(?,?,?,?)',
                        (digest(encoded(value)),str(source),code,json.dumps(detail,sort_keys=True)))

    def add(self,series_id,session,sha,value,**payload):
        if re.fullmatch(r'\d{4}',session):
            metadata=self.db.execute('SELECT metadata FROM series WHERE id=?',(series_id,)).fetchone()
            if metadata is None or json.loads(metadata[0]).get('frequency')!='annual':
                raise ValueError('Year-only period requires an annual series')
            date(int(session),1,1)
        elif re.fullmatch(r'\d{4}-\d{2}',session):date.fromisoformat(session+'-01')
        else:date.fromisoformat(session)
        value=numeric(value)
        if value is None:
            self.issue(sha,'SOURCE_MISSING_VALUE',dict(series=series_id,session=session));return 0
        payload=dict(payload,value=value)
        for name in ('open','high','low','close','volume','previous_close'):
            if name in payload:payload[name]=numeric(payload[name])
        prices=[payload.get(k) for k in ('open','high','low','close')]
        if all(p is not None for p in prices):
            o,h,l,c=map(Decimal,prices)
            if not l<=min(o,c)<=max(o,c)<=h:
                payload.setdefault('quality_flags',[]).append('OHLC_RANGE_INCONSISTENCY')
                self.issue(sha,'OHLC_RANGE_INCONSISTENCY',dict(series=series_id,session=session,values=prices))
        if payload.get('volume') is not None:
            v=Decimal(payload['volume'])
            if v<0 or v!=v.to_integral_value():
                payload.setdefault('quality_flags',[]).append('VOLUME_INVALID')
                self.issue(sha,'VOLUME_INVALID',dict(series=series_id,session=session,value=str(v)))
        body=json.dumps(payload,sort_keys=True,separators=(',',':'));sha_payload=digest(body.encode())
        prior=self.db.execute('SELECT payload_hash FROM observations WHERE series_id=? AND session=? AND sha=?',
                              (series_id,session,sha)).fetchone()
        if prior and prior[0]!=sha_payload:raise ValueError('Conflicting duplicate within source')
        return self.db.execute('INSERT OR IGNORE INTO observations VALUES(?,?,?,?,?,?)',
                               (series_id,session,sha,value,body,sha_payload)).rowcount

    def receipt(self,sha,parser,count):
        self.db.execute('INSERT OR IGNORE INTO receipts VALUES(?,?,?,?)',(sha,parser,count,utc_now()))

    def done(self,sha,parser):
        return self.db.execute('SELECT 1 FROM receipts WHERE sha=? AND parser=?',(sha,parser)).fetchone() is not None

    def summary(self):
        snapshots=[json.loads(r[0]) for r in self.db.execute("SELECT metadata FROM snapshots WHERE kind='nifty500'")]
        snapshots.sort(key=lambda s:s.get('observed_at_utc',''))
        current_symbols={r['symbol'] for r in snapshots[-1]['members']} if snapshots else set()
        counts={r[0]:r[1:] for r in self.db.execute('SELECT series_id,COUNT(DISTINCT session),MIN(session),MAX(session),COUNT(*) FROM observations GROUP BY series_id')}
        result=[]
        for series_id,metadata in self.db.execute('SELECT id,metadata FROM series ORDER BY id'):
            n,first,last,versions=counts.get(series_id,(0,None,None,0))
            meta=json.loads(metadata)
            if meta.get('asset_class')=='equity':meta['current_constituent']=meta.get('symbol') in current_symbols
            result.append(dict(series_id=series_id,**meta,observations=n,first=first,last=last,
                               stored_versions=versions,inception_coverage='not_certified'))
        return dict(schema='public-collection-report-v1',generated_at_utc=utc_now(),series=result,
                    total_observations=sum(r['observations'] for r in result),
                    source_count=self.db.execute('SELECT COUNT(*) FROM sources').fetchone()[0],
                    issue_counts=dict(self.db.execute('SELECT code,COUNT(*) FROM issues GROUP BY code')),
                    membership_snapshots=snapshots,
                    history_policy='Earliest available by source. No fabricated prehistory or cross-source splicing.',
                    scope='Public data collection only; no backtest engine or strategies run.')


def members(body,master_body):
    master={r['SYMBOL'].strip():{k.strip():v.strip() for k,v in r.items()} for r in csv.DictReader(io.StringIO(master_body.decode('utf-8-sig')))}
    rows=list(csv.DictReader(io.StringIO(body.decode('utf-8-sig'))))
    required={'Company Name','Symbol','Series','ISIN Code'}
    if not rows or not required<=rows[0].keys():raise SourceError('NIFTY 500 membership schema changed')
    if len({r['Symbol'] for r in rows})!=len(rows) or len({r['ISIN Code'] for r in rows})!=len(rows):
        raise SourceError('Duplicate membership identities')
    if not 450<=len(rows)<=550:raise SourceError('Unexpected membership count; manual review required')
    result=[]
    for r in rows:
        m=master.get(r['Symbol'])
        if m and m['ISIN NUMBER']!=r['ISIN Code']:raise SourceError('Membership/master ISIN mismatch')
        result.append(dict(symbol=r['Symbol'],name=r['Company Name'],isin=r['ISIN Code'],series=r['Series'],
                           industry=r.get('Industry'),listing_date=source_date(m['DATE OF LISTING']) if m else None))
    return result


def archive_rows(body,universe,end):
    by_symbol={r['symbol']:r for r in universe};by_isin={r['isin']:r for r in universe}
    eligible_series={'EQ','BE','BZ','SM','ST','RR'}|{r.get('series','EQ') for r in universe}
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        files=[n for n in archive.namelist() if n.lower().endswith('.csv')]
        if len(files)!=1:raise SourceError('Expected one bhavcopy CSV')
        with archive.open(files[0]) as f:
            reader=csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig',newline=''))
            if not {'SYMBOL','OPEN','TIMESTAMP'}<=set(reader.fieldnames or ()) and not {'TckrSymb','TradDt','OpnPric'}<=set(reader.fieldnames or ()):
                raise SourceError('Unknown bhavcopy schema')
            for raw in reader:
                r={k.strip():v.strip() for k,v in raw.items() if k is not None and v is not None}
                modern='TradDt' in r
                symbol=r.get('TckrSymb') or r.get('SYMBOL');isin=r.get('ISIN') or r.get('ISINCODE') or ''
                trading_series=r.get('SctySrs') or r.get('SERIES')
                if trading_series not in eligible_series:continue
                match=by_isin.get(isin) or by_symbol.get(symbol)
                if not match:continue
                # Some recorded membership snapshots omit Series. REIT rows
                # remain eligible through an exact ISIN, never symbol alone.
                if trading_series=='RR' and (not isin or isin!=match['isin']):continue
                raw_date=r['TradDt'] if modern else r['TIMESTAMP']
                try:session=source_date(raw_date)
                except SourceError:
                    session=datetime.strptime(raw_date,'%d-%b-%y').date().isoformat()
                if session>end:continue
                fields=('OpnPric','HghPric','LwPric','ClsPric','TtlTradgVol','PrvsClsgPric') if modern else ('OPEN','HIGH','LOW','CLOSE','TOTTRDQTY','PREVCLOSE')
                data=dict(zip(('open','high','low','close','volume','previous_close'),(r.get(k) for k in fields)))
                status='isin_confirmed' if isin==match['isin'] else 'historical_isin_unverified' if isin else 'legacy_symbol_only'
                yield 'NSE:'+match['symbol'],session,data['close'],dict(data,raw_symbol=symbol,raw_isin=isin,
                    trading_series=trading_series,identity_status=status,price_basis='exchange_reported_unadjusted')


def yahoo_rows(body,symbol,end):
    data=json.loads(body)
    if data.get('chart',{}).get('error'):raise SourceError(str(data['chart']['error']))
    results=data.get('chart',{}).get('result')
    if not results or len(results)!=1:raise SourceError('Missing chart result')
    item=results[0]
    if item['meta']['symbol']!=symbol:raise SourceError('Chart identity mismatch')
    quotes=item['indicators']['quote'][0];timestamps=item.get('timestamp',[])
    if not timestamps:raise SourceError('Empty chart history')
    if any(len(quotes[k])!=len(timestamps) for k in ('open','high','low','close','volume')):
        raise SourceError('Truncated chart arrays')
    from zoneinfo import ZoneInfo
    tz=ZoneInfo(item['meta']['exchangeTimezoneName'])
    market_today=datetime.now(tz).date().isoformat()
    for i,ts in enumerate(timestamps):
        session=datetime.fromtimestamp(ts,tz).date().isoformat()
        if session>end or session>=market_today:continue
        fields={k:quotes[k][i] for k in ('open','high','low','close','volume')}
        if any(fields[k] is None for k in ('open','high','low','close')):
            yield session,None,dict(reason='Source OHLC missing');continue
        yield session,fields['close'],dict(fields,price_basis='provider_reported_unadjusted',source_symbol=symbol,
                                          contract_roll_policy='provider_continuous_series_not_reconstructed')


def ecb_rows(body,end):
    with zipfile.ZipFile(io.BytesIO(body)) as archive:
        text=archive.read('eurofxref-hist.csv').decode('utf-8-sig')
    reader=csv.DictReader(io.StringIO(text))
    if not {'Date','INR','USD'}<=set(reader.fieldnames or ()):raise SourceError('ECB schema changed')
    for row in reader:
        session=date.fromisoformat(row['Date']).isoformat()
        if session>end:continue
        eur=numeric(row['INR']);usd=numeric(row['USD'])
        yield 'FX:EURINR:ECB',session,eur,dict(rate_definition='INR per EUR',price_basis='central_bank_reference')
        if eur is not None and usd is not None:
            if Decimal(usd)<=0:raise SourceError('Nonpositive ECB USD reference')
            yield 'FX:USDINR:ECB_CROSS',session,str(Decimal(eur)/Decimal(usd)),dict(
                rate_definition='INR per USD',price_basis='same_date_reference_cross',formula='ECB INR per EUR / ECB USD per EUR')


def fred_rows(body,end,series='DEXINUS'):
    reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
    if not {'observation_date',series}<=set(reader.fieldnames or ()):raise SourceError('FRED schema changed')
    for row in reader:
        session=date.fromisoformat(row['observation_date']).isoformat()
        if session<=end:yield session,row[series],dict(rate_definition='INR per USD' if series=='DEXINUS' else 'USD per EUR',price_basis='Fed_H10_NY_noon_reference')


def fed_cross_rows(inr_body,eur_body,end):
    inr={d:numeric(v) for d,v,_ in fred_rows(inr_body,end)}
    eur={d:numeric(v) for d,v,_ in fred_rows(eur_body,end,'DEXUSEU')}
    for session in sorted(eur):
        a,b=inr.get(session),eur[session]
        if a is None or b is None:
            yield session,None,dict(reason='Same-date Fed input missing');continue
        if min(Decimal(a),Decimal(b))<=0:raise SourceError('Nonpositive FX input')
        yield session,str(Decimal(a)*Decimal(b)),dict(price_basis='same_date_Fed_reference_cross',
            rate_definition='INR per EUR',formula='DEXINUS (INR/USD) * DEXUSEU (USD/EUR)')


def xlsx_sheets(body):
    """Read cached XLSX values by worksheet name, without executing formulas/macros."""
    ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        strings=[''.join(si.itertext()) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',ns)] if 'xl/sharedStrings.xml' in z.namelist() else []
        rels={r.attrib['Id']:r.attrib['Target'] for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sheet in ET.fromstring(z.read('xl/workbook.xml')).findall('m:sheets/m:sheet',ns):
            target=rels[sheet.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']]
            path=target.lstrip('/') if target.startswith('/') else 'xl/'+target
            rows=[]
            for row in ET.fromstring(z.read(path)).findall('m:sheetData/m:row',ns):
                cells={}
                for c in row.findall('m:c',ns):
                    key=re.sub(r'\d','',c.attrib['r']);value=c.find('m:v',ns)
                    if c.attrib.get('t')=='s':value=strings[int(value.text)]
                    elif c.attrib.get('t')=='inlineStr':value=''.join(c.find('m:is',ns).itertext())
                    else:value=value.text if value is not None else ''
                    cells[key]=value
                rows.append(cells)
            yield sheet.attrib['name'],rows


def worldbank_rows(body,end):
    target={'Gold':'GOLD','Silver':'SILVER','Copper':'COPPER','Crude oil, Brent':'BRENT','Crude oil, WTI':'WTI','Crude oil, average':'OIL_AVERAGE'}
    matches=[rows for name,rows in xlsx_sheets(body) if name.lower().strip()=='monthly prices']
    if len(matches)!=1:raise SourceError('Monthly Prices worksheet missing')
    rows=matches[0];header=next((r for r in rows if 'Gold' in r.values() and 'Copper' in r.values()),None)
    if header is None:raise SourceError('Commodity headings missing')
    columns={col:target[name.strip()] for col,name in header.items() if name.strip() in target}
    if len(columns)!=len(target):raise SourceError('Commodity columns incomplete')
    units=next(r for r in rows if r.get('BR')=='($/troy oz)' or sum(str(v).startswith('($/') for v in r.values())>10)
    for row in rows:
        period=row.get('A','')
        if not re.fullmatch(r'\d{4}M\d{2}',period):continue
        period=period.replace('M','-')
        # Monthly averages are collected only after the month has ended.
        year,month=map(int,period.split('-'))
        if date(year,month,calendar.monthrange(year,month)[1]).isoformat()>end:continue
        for col,key in columns.items():
            yield 'WB:'+key,period,row.get(col),dict(unit=units.get(col),price_basis='monthly_average_nominal_USD')
