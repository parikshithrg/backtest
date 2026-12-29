"""NSE daily-equity adapter. Public endpoints can refuse requests; never bypass."""
import csv
from datetime import date, datetime, timedelta, timezone
import http.cookiejar
import io
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPCookieProcessor, Request



class SourceError(ValueError):pass


def source_date(value):
    if value in (None,'','-'):return None
    for fmt in ('%Y-%m-%d','%d-%b-%Y','%d-%B-%Y'):
        try:return datetime.strptime(str(value),fmt).date().isoformat()
        except ValueError:pass
    raise SourceError('unrecognised source date: '+str(value))


def windows(start,end,days=75):
    if days<1:raise ValueError('positive request window size required')
    while start<=end:
        stop=min(end,start+timedelta(days=days-1))
        yield start,stop
        start=stop+timedelta(days=1)


def resolve_master(body,query):
    try:
        rows=[{k.strip():v.strip() for k,v in r.items()} for r in csv.DictReader(io.StringIO(body.decode('utf-8-sig')))]
    except (AttributeError,UnicodeError) as error:raise SourceError('security master schema invalid') from error
    if not rows or not {'SYMBOL','ISIN NUMBER','DATE OF LISTING','SERIES','NAME OF COMPANY'}<=set(rows[0]):
        raise SourceError('security master schema invalid')
    q=query.strip()
    if ':' in q:
        exchange,q=q.split(':',1)
        if exchange.upper()!='NSE':raise SourceError('initial provider supports NSE daily EQ only')
    q=q.strip().casefold()
    matches=[r for r in rows if r['SERIES']=='EQ' and
             (r['SYMBOL'].casefold()==q or r['NAME OF COMPANY'].casefold()==q)]
    if len(matches)!=1:raise SourceError('symbol/name must resolve to exactly one current NSE EQ security')
    r=matches[0]
    if not re.fullmatch(r'[A-Z0-9][A-Z0-9&._-]{0,29}',r['SYMBOL']):raise SourceError('invalid resolved symbol')
    return dict(symbol=r['SYMBOL'],exchange='NSE',series='EQ',isin=r['ISIN NUMBER'],
        name=r['NAME OF COMPANY'],listing_date=source_date(r['DATE OF LISTING']),currency='INR',
        timezone='Asia/Kolkata',listing_basis='NSE master; not original cross-exchange IPO')


class PublicHTTP:
    def __init__(self,store,timeout=20):
        self.store=store;self.timeout=timeout
        self.opener=build_opener(HTTPCookieProcessor(http.cookiejar.CookieJar()))
        self.warmed=False
    def _request(self,url):
        headers={'User-Agent':'Mozilla/5.0','Accept':'application/json,text/csv,*/*','Referer':'https://www.nseindia.com/'}
        if '/api/' in url and not self.warmed:
            # Ordinary public-session initialisation; refusal is not circumvented.
            self.warmed=True
            with self.opener.open(Request('https://www.nseindia.com/',headers=headers),timeout=self.timeout) as response:
                response.read()
        with self.opener.open(Request(url,headers=headers),timeout=self.timeout) as response:
            return response.read(),response.status,response.headers.get('Content-Type',''),response.url
    def get(self,url,*,refresh=False,max_age_seconds=None):
        cached=self.store.cached(url)
        if cached and not refresh:
            age=(datetime.now(timezone.utc)-datetime.fromisoformat(cached['retrieved_at_utc'])).total_seconds()
            if max_age_seconds is None or 0<=age<=max_age_seconds:return cached
        try:
            body,status,content_type,final_url=self._request(url)
        except HTTPError as error:
            raise SourceError(f'HTTP {error.code}: {url}; request stopped, no data fabricated') from error
        except (URLError,TimeoutError,OSError) as error:
            raise SourceError(f'public source unavailable: {url}: {error}') from error
        if status!=200:raise SourceError(f'HTTP {status}: {url}')
        time.sleep(.2)
        return self.store.capture(url,body,status=status,content_type=content_type,final_url=final_url)


class NSEProvider:
    name='nse-public-daily-v1'
    price_basis='exchange_reported_unadjusted'
    calendar_basis='nse_nifty50_reference_not_exhaustive'
    def __init__(self,http,store):self.http=http;self.store=store
    def _capture(self,url,refresh,ttl=None):
        return self.http.get(url,refresh=refresh,max_age_seconds=ttl)
    def resolve(self,query,*,refresh=False):
        capture=self._capture('https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv',refresh,86400)
        return resolve_master(self.store.read_capture(capture),query),capture
    def _json(self,url,refresh):
        capture=self._capture(url,refresh)
        try:payload=json.loads(self.store.read_capture(capture))
        except (ValueError,UnicodeError) as error:raise SourceError('source returned non-JSON/challenge instead of data') from error
        return payload,capture
    @staticmethod
    def _data(payload):
        if not isinstance(payload,dict) or not isinstance(payload.get('data'),list):
            raise SourceError('history response schema invalid; not an empty-session assertion')
        rows=payload['data']
        for key in ('totalRecords','totalrecords'):
            if key in payload and int(payload[key])>len(rows):raise SourceError('truncated source response')
        return rows
    def prices(self,instrument,start,end,*,refresh=False):
        url='https://www.nseindia.com/api/historicalOR/generateSecurityWiseHistoricalData?'+urlencode(dict(
            from_=start.strftime('%d-%m-%Y'),to=end.strftime('%d-%m-%Y'),symbol=instrument['symbol'],
            type='priceVolumeDeliverable',series=instrument['series'])).replace('from_=','from=')
        payload,capture=self._json(url,refresh);bars=[]
        for r in self._data(payload):
            if r.get('CH_SYMBOL')!=instrument['symbol'] or r.get('CH_SERIES')!=instrument['series']:
                raise SourceError('price row instrument/series mismatch')
            bars.append(dict(session=source_date(r['mTIMESTAMP']),symbol=r['CH_SYMBOL'],series=r['CH_SERIES'],
                open=r['CH_OPENING_PRICE'],high=r['CH_TRADE_HIGH_PRICE'],low=r['CH_TRADE_LOW_PRICE'],
                close=r['CH_CLOSING_PRICE'],previous_close=r.get('CH_PREVIOUS_CLS_PRICE'),
                volume=r['CH_TOT_TRADED_QTY'],source_sha256=capture['sha256']))
        return bars,capture
    def actions(self,instrument,start,end,*,refresh=False):
        url='https://www.nseindia.com/api/corporates-corporateActions?'+urlencode(dict(index='equities',
            symbol=instrument['symbol'],from_date=start.strftime('%d-%m-%Y'),to_date=end.strftime('%d-%m-%Y')))
        payload,capture=self._json(url,refresh)
        if not isinstance(payload,list):raise SourceError('corporate-action response schema invalid')
        actions=[]
        for r in payload:
            if r.get('symbol')!=instrument['symbol'] or r.get('series')!=instrument['series']:
                raise SourceError('action row instrument/series mismatch')
            if r.get('isin') and r['isin']!=instrument['isin']:raise SourceError('action ISIN mismatch; identity mapping needed')
            actions.append(dict(ex_date=source_date(r.get('exDate')),record_date=source_date(r.get('recDate')),
                purpose=r.get('subject'),verification='provider_observation_not_replay_terms',source_sha256=capture['sha256']))
        return actions,capture
    def calendar(self,start,end,*,refresh=False):
        url='https://www.nseindia.com/api/historicalOR/indicesHistory?'+urlencode(dict(indexType='NIFTY 50',
            from_=start.strftime('%d-%m-%Y'),to=end.strftime('%d-%m-%Y'))).replace('from_=','from=')
        payload,capture=self._json(url,refresh)
        return [source_date(r['EOD_TIMESTAMP']) for r in self._data(payload)],capture
