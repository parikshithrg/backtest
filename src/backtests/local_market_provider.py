"""Generic offline import adapter for declared raw daily OHLCV snapshots."""
import csv
from datetime import date
import io
import json
from pathlib import Path

from .data_store import digest, encoded
from .market_provider import SourceError,resolve_master,source_date


class LocalCSVProvider:
    name='local-declared-raw-csv-v1'
    price_basis='exchange_reported_unadjusted'
    calendar_basis='user_supplied_calendar_not_verified'
    def __init__(self,store,master,prices,calendar=None,actions=None):
        self.store=store
        self.inputs={name:Path(path) if path else None for name,path in
                     [('master',master),('prices',prices),('calendar',calendar),('actions',actions)]}
        self.saved={}
    def _load(self,name):
        if name not in self.saved:
            path=self.inputs[name]
            body=path.read_bytes() if path else encoded([])
            url='local-import://'+name+'/'+digest(body)+'/'+(path.name if path else 'not_supplied')
            capture=self.store.capture(url,body,content_type='local-snapshot')
            self.saved[name]=(body,capture)
        return self.saved[name]
    def resolve(self,query,*,refresh=False):
        body,capture=self._load('master')
        return resolve_master(body,query),capture
    def prices(self,instrument,start,end,*,refresh=False):
        body,capture=self._load('prices');result=[]
        for row in csv.DictReader(io.StringIO(body.decode('utf-8-sig'))):
            if row.get('exchange','NSE')!='NSE' or row.get('currency','INR')!='INR':
                raise SourceError('local exchange/currency mismatch')
            if row.get('symbol')!=instrument['symbol'] or row.get('series','EQ')!=instrument['series']:
                raise SourceError('local price instrument/series mismatch')
            if row.get('price_basis',self.price_basis)!=self.price_basis:
                raise SourceError('adjusted/unknown price basis cannot be imported as raw')
            session=source_date(row.get('session_date') or row.get('session'))
            if session is None:raise SourceError('local session date missing')
            if start<=date.fromisoformat(session)<=end:
                result.append(dict(session=session,symbol=row['symbol'],series=row.get('series','EQ'),
                    **{name:row[name] for name in ('open','high','low','close','volume')},
                    previous_close=row.get('previous_close'),source_sha256=capture['sha256']))
        return result,capture
    def actions(self,instrument,start,end,*,refresh=False):
        body,capture=self._load('actions');items=json.loads(body)
        if not isinstance(items,list):raise SourceError('local action observations must be an array')
        if any(r.get('symbol',instrument['symbol'])!=instrument['symbol'] or
               r.get('isin',instrument['isin'])!=instrument['isin'] for r in items):
            raise SourceError('local action identity mismatch')
        return [dict(r,source_sha256=capture['sha256']) for r in items
                if r.get('ex_date') and start<=date.fromisoformat(r['ex_date'])<=end],capture
    def calendar(self,start,end,*,refresh=False):
        body,capture=self._load('calendar');items=json.loads(body)
        if not isinstance(items,list):raise SourceError('local calendar must be an array of ISO session dates')
        return [d for d in items if start<=date.fromisoformat(d)<=end],capture
