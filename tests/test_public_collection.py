"""Known-source fixtures for collection, without strategy/backtest calculations."""
import csv
from datetime import datetime,timezone
from decimal import Decimal
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.public_collection import Warehouse,numeric,members,archive_rows,yahoo_rows,ecb_rows,fred_rows,fed_cross_rows,worldbank_rows
from backtests.market_provider import SourceError
from backtests.collection_reader import series_page,export_csv,read_report


def zipped(name,text):
    buffer=io.BytesIO()
    with zipfile.ZipFile(buffer,'w') as z:z.writestr(name,text)
    return buffer.getvalue()


class CollectionTests(unittest.TestCase):
    def test_current_membership_does_not_union_previous_snapshots(self):
        self.w.register('NSE:OLD',symbol='OLD',asset_class='equity')
        self.w.register('NSE:NEW',symbol='NEW',asset_class='equity')
        for key,stamp,symbol in [('old','2020-01-01','OLD'),('new','2021-01-01','NEW')]:
            self.w.db.execute('INSERT INTO snapshots VALUES(?,?,?)',(key,'nifty500',json.dumps(dict(observed_at_utc=stamp,members=[dict(symbol=symbol)]))))
        rows={r['series_id']:r for r in self.w.summary()['series']}
        self.assertFalse(rows['NSE:OLD']['current_constituent'])
        self.assertTrue(rows['NSE:NEW']['current_constituent'])
    def test_readonly_page_and_csv_preserve_all_source_versions(self):
        self.w.add('TEST','2020-01-01',self.sha,'10',price_basis='reference_only')
        cap=self.w.sources.capture('https://example.test/revision',b'revision')
        self.w.source(cap,body=b'revision');self.w.add('TEST','2020-01-01',cap['sha256'],'11',price_basis='reference_only')
        self.w.db.commit()
        page=series_page(self.tmp.name,'TEST',1,0)
        self.assertEqual(page['total_versions'],2);self.assertEqual(len(page['rows']),1)
        exported=list(csv.DictReader(io.StringIO(export_csv(self.tmp.name,'TEST').decode('utf-8-sig'))))
        self.assertEqual({r['value'] for r in exported},{'10','11'})
        self.assertTrue(all(r['open']=='' for r in exported))
    def test_reader_bounds_and_unknown_series(self):
        self.w.db.commit()
        for limit,offset in ((0,0),(201,0),(1,-1)):
            with self.assertRaises(ValueError):series_page(self.tmp.name,'TEST',limit,offset)
        with self.assertRaises(ValueError):series_page(self.tmp.name,"' OR 1=1 --")
        with self.assertRaises(ValueError):export_csv(self.tmp.name,'unknown')
    def test_missing_collection_is_reported_without_creating_prices(self):
        report=read_report(self.tmp.name)
        self.assertEqual(report['total_observations'],0)
        self.assertEqual(report['collection_status']['status'],'NOT_STARTED')
    def test_source_anomaly_is_retained_and_flagged_without_repair(self):
        self.w.add('TEST','2020-04-20',self.sha,'-37',open='17',high='18',low='0',close='-37',volume='100')
        self.w.db.commit();row=series_page(self.tmp.name,'TEST')['rows'][0]
        self.assertEqual(row['close'],'-37');self.assertIn('OHLC_RANGE_INCONSISTENCY',row['quality_flags'])
    def test_current_membership_non_eq_series_is_collected(self):
        body=zipped('prices.csv','SYMBOL,SERIES,TIMESTAMP,OPEN,HIGH,LOW,CLOSE,TOTTRDQTY,PREVCLOSE,ISIN\nREIT,RR,13-Jul-20,10,12,9,11,100,10,INE123\n')
        rows=list(archive_rows(body,[dict(symbol='REIT',isin='INE123',series='RR')],'2020-07-13'))
        self.assertEqual(len(rows),1);self.assertEqual(rows[0][3]['trading_series'],'RR')
    def test_reit_without_snapshot_series_requires_exact_isin(self):
        universe=[dict(symbol='REIT',isin='INE123')]
        header='TckrSymb,SctySrs,TradDt,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol,PrvsClsgPric,ISIN\n'
        row='REIT,RR,2026-11-27,10,12,9,11,100,10,{}\n'
        rows=list(archive_rows(zipped('prices.csv',header+row.format('INE123')),universe,'2026-11-27'))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][3]['identity_status'],'isin_confirmed')
        for isin in ('WRONG',''):
            self.assertEqual(list(archive_rows(zipped('prices.csv',header+row.format(isin)),universe,'2026-11-27')),[])
    def test_revised_archive_receipt_recovers_rr_after_old_receipt(self):
        sys.path.insert(0,str(ROOT/'scripts'))
        from collect_public_data import Collector
        body=zipped('prices.csv','TckrSymb,SctySrs,TradDt,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol,PrvsClsgPric,ISIN\nREIT,RR,2026-11-27,10,12,9,11,100,10,INE123\n')
        cap=self.w.sources.capture('https://example.test/archive.zip',body)
        self.w.source(cap,body=body);self.w.receipt(cap['sha256'],'nse-bhavcopy-v1-snapshot',0);self.w.db.commit()
        collector=Collector(Path(self.tmp.name),'2026-11-27')
        try:
            universe=[dict(symbol='REIT',isin='INE123')]
            self.assertEqual(collector.ingest_archive(body,cap,universe,'snapshot'),1)
            self.assertEqual(collector.ingest_archive(body,cap,universe,'snapshot'),0)
            collector.w.db.commit()
        finally:collector.w.db.close()
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.w=Warehouse(self.tmp.name);self.addCleanup(self.w.db.close)
        cap=self.w.sources.capture('https://example.test/source',b'public fixture')
        self.sha=cap['sha256'];self.w.source(cap,body=b'public fixture')
        self.w.register('TEST',name='Fixture',frequency='daily')
    def test_missing_values_stay_missing_and_nonfinite_rejected(self):
        for value in (None,'','…','...','.','NA','-'):self.assertIsNone(numeric(value))
        for value in ('NaN','Infinity',True,'html'):
            with self.assertRaises(ValueError):numeric(value)
        self.assertEqual(self.w.add('TEST','2020-01-01',self.sha,None),0)
        self.assertEqual(self.w.db.execute('SELECT COUNT(*) FROM observations').fetchone()[0],0)
    def test_negative_oil_prices_are_preserved(self):
        self.w.add('TEST','2020-04-20',self.sha,'-37.63',open='17.73',high='17.85',low='-40.32',close='-37.63',volume=100)
        self.assertEqual(self.w.db.execute('SELECT value FROM observations').fetchone()[0],'-37.63')
    def test_inconsistent_ohlc_is_flagged_without_repair(self):
        self.w.add('TEST','2020-01-01',self.sha,'12',open=10,high=11,low=9,close=12)
        data=json.loads(self.w.db.execute('SELECT payload FROM observations').fetchone()[0])
        self.assertEqual(data['close'],'12');self.assertIn('OHLC_RANGE_INCONSISTENCY',data['quality_flags'])
    def test_idempotence_and_conflicting_duplicate(self):
        self.assertEqual(self.w.add('TEST','2020-01-01',self.sha,10),1)
        self.assertEqual(self.w.add('TEST','2020-01-01',self.sha,10),0)
        with self.assertRaisesRegex(ValueError,'duplicate'):self.w.add('TEST','2020-01-01',self.sha,11)
    def test_revisions_not_overwritten(self):
        self.w.add('TEST','2020-01-01',self.sha,10)
        cap=self.w.sources.capture('https://example.test/revised',b'revision');self.w.source(cap,body=b'revision')
        self.w.add('TEST','2020-01-01',cap['sha256'],11)
        summary=self.w.summary()['series'][0]
        self.assertEqual(summary['observations'],1);self.assertEqual(summary['stored_versions'],2)
        self.assertEqual(summary['inception_coverage'],'not_certified')
    def test_bad_provenance_rejected(self):
        with self.assertRaisesRegex(ValueError,'checksum'):self.w.source(dict(sha256=self.sha),body=b'bad')
    def test_official_501_members_are_not_arbitrarily_trimmed(self):
        header='Company Name,Symbol,Series,ISIN Code\n'
        master='SYMBOL,NAME OF COMPANY,SERIES,DATE OF LISTING,ISIN NUMBER\n'
        for i in range(501):
            header+=f'Company {i},TEST{i},EQ,INE{i:09d}\n'
            master+=f'TEST{i},Company {i},EQ,01-JAN-2000,INE{i:09d}\n'
        self.assertEqual(len(members(header.encode(),master.encode())),501)
        with self.assertRaises(SourceError):members((header+'Company 0,TEST0,EQ,INE000000000\n').encode(),master.encode())
    def test_archive_identity_and_two_digit_dates(self):
        body=zipped('prices.csv','SYMBOL,SERIES,TIMESTAMP,OPEN,HIGH,LOW,CLOSE,TOTTRDQTY,PREVCLOSE,ISIN\nOLDNAME,BE,13-Jul-20,10,12,9,11,100,10,INE123\nTEST,EQ,13-Jul-20,10,12,9,11,100,10,OLDISIN\n')
        rows=list(archive_rows(body,[dict(symbol='TEST',isin='INE123')],'2020-07-13'))
        self.assertEqual(len(rows),2);self.assertEqual(rows[0][1],'2020-07-13')
        self.assertEqual(rows[0][3]['identity_status'],'isin_confirmed')
        self.assertEqual(rows[1][3]['identity_status'],'historical_isin_unverified')
        self.assertEqual(rows[0][3]['trading_series'],'BE')
    def test_wrong_archive_schema_fails(self):
        with self.assertRaises(SourceError):list(archive_rows(zipped('bad.csv','a,b\n1,2'),[],'2020-01-01'))
    def test_ecb_pair_direction_and_same_day_cross(self):
        body=zipped('eurofxref-hist.csv','Date,USD,INR\n2020-01-02,1.25,100\n2020-01-03,N/A,N/A\n')
        rows=list(ecb_rows(body,'2020-01-02'))
        self.assertEqual(rows[0][2],'100');self.assertEqual(Decimal(rows[1][2]),Decimal(80))
        self.assertEqual(len(rows),2)
    def test_fed_cross_uses_product_not_inverse_or_nearest_date(self):
        inr=b'observation_date,DEXINUS\n1999-01-04,42\n1999-01-05,.\n'
        eur=b'observation_date,DEXUSEU\n1999-01-04,1.2\n1999-01-05,1.3\n'
        rows=list(fed_cross_rows(inr,eur,'1999-01-05'))
        self.assertEqual(Decimal(rows[0][1]),Decimal('50.4'));self.assertIsNone(rows[1][1])
    def test_fred_missing_days_remain_observations_of_absence(self):
        rows=list(fred_rows(b'observation_date,DEXINUS\n1973-01-02,8.02\n1973-01-03,.\n','1973-01-03'))
        self.assertEqual(len(rows),2);self.assertIsNone(numeric(rows[1][1]))
    def test_chart_dates_use_exchange_timezone_and_identity(self):
        timestamp=int(datetime(2020,1,2,0,30,tzinfo=timezone.utc).timestamp())
        item=dict(meta=dict(symbol='CL=F',exchangeTimezoneName='America/New_York'),timestamp=[timestamp],
                  indicators=dict(quote=[dict(open=[-2],high=[0],low=[-5],close=[-3],volume=[100])]))
        body=json.dumps(dict(chart=dict(result=[item],error=None))).encode()
        self.assertEqual(list(yahoo_rows(body,'CL=F','2020-01-01'))[0][0],'2020-01-01')
        with self.assertRaises(SourceError):list(yahoo_rows(body,'GC=F','2020-01-02'))
    def test_monthly_values_never_become_invented_daily_data(self):
        headings={'A':'','B':'Gold','C':'Silver','D':'Copper','E':'Crude oil, Brent','F':'Crude oil, WTI','G':'Crude oil, average'}
        units={k:'($/unit)' for k in 'BCDEFGHIJKLMNOP'}
        values={'A':'1960M01',**{k:'10' for k in 'BCDEFG'}}
        current={'A':'2026M11',**{k:'20' for k in 'BCDEFG'}}
        with patch('backtests.public_collection.xlsx_sheets',return_value=[('Monthly Prices',[headings,units,values,current])]):
            rows=list(worldbank_rows(b'fixture','2026-11-24'))
        self.assertEqual(len(rows),6);self.assertEqual({r[1] for r in rows},{'1960-01'})
        self.assertFalse(any('open' in r[3] for r in rows))


if __name__=='__main__':unittest.main()
