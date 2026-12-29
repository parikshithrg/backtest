"""Dated identity fixtures and raw-price recovery; never strategy testing."""
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.symbol_history import parse_changes,build_links,resolve_alias
from backtests.public_collection import Warehouse
from backtests.market_provider import SourceError
spec=importlib.util.spec_from_file_location('symbol_collector',ROOT/'scripts/collect_symbol_history.py')
collector=importlib.util.module_from_spec(spec);spec.loader.exec_module(collector)

HEADER='NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE\n'

def change(old,new,day):
    return parse_changes((HEADER+f'Example,{old},{new},{day}\n').encode())[0][0]


class SymbolHistoryTests(unittest.TestCase):
    def test_unknown_schema_is_rejected(self):
        with self.assertRaises(SourceError):parse_changes(b'old,new,date\nA,B,2000-01-01')
    def test_invalid_rows_are_reported_and_duplicates_deduplicated(self):
        body=(HEADER+'Example,A,B,01-JAN-2000\nExample,A,B,01-JAN-2000\nExample,C,C,01-JAN-2000\nExample,D,E,invalid\n').encode()
        rows,issues=parse_changes(body);self.assertEqual(len(rows),1);self.assertEqual(len(issues),2)
    def test_multi_step_chain_has_exact_effective_intervals(self):
        changes=[change('A','B','01-JAN-2000'),change('B','C','01-JAN-2010')]
        links,issues=build_links(changes,[dict(symbol='C',isin='CURRENT')],'2020-01-01')
        self.assertFalse(issues)
        a=next(l for l in links if l['old']=='A');b=next(l for l in links if l['old']=='B')
        self.assertIsNone(a['valid_from']);self.assertEqual(a['valid_before'],'2000-01-01')
        self.assertEqual(b['valid_from'],'2000-01-01');self.assertEqual(b['valid_before'],'2010-01-01')
        self.assertIsNone(resolve_alias(links,'A','2000-01-01','',{})[0])
        self.assertEqual(resolve_alias(links,'B','2000-01-01','',{})[0]['current'],'C')
        self.assertEqual(len(a['change_ids']),2)
    def test_future_changes_are_not_used(self):
        links,_=build_links([change('A','B','01-JAN-2030')],[dict(symbol='B',isin='B')],'2026-11-25')
        self.assertEqual(links,[])
    def test_reused_tickers_require_review(self):
        changes=[change('A','B','01-JAN-2000'),change('A','C','01-JAN-2010')]
        links,issues=build_links(changes,[dict(symbol='C',isin='C')],'2020-01-01')
        self.assertEqual(links,[]);self.assertEqual(issues[0]['code'],'REUSED_SYMBOL_REQUIRES_REVIEW')
    def test_ambiguous_simultaneous_links_require_review(self):
        changes=[change('A','C','01-JAN-2000'),change('B','C','01-JAN-2000')]
        links,issues=build_links(changes,[dict(symbol='C',isin='C')],'2020-01-01')
        self.assertFalse(links);self.assertEqual(issues[0]['code'],'AMBIGUOUS_DATED_SYMBOL_LINK')
    def test_contradictory_current_isin_prevents_linkage(self):
        links,_=build_links([change('A','B','01-JAN-2000')],[dict(symbol='B',isin='B')],'2020-01-01')
        self.assertEqual(resolve_alias(links,'A','1999-01-01','OTHER',{'OTHER':'C'})[1],'ALIAS_ISIN_CONFLICT')
    def test_round_trip_symbols_terminate_with_disjoint_date_intervals(self):
        changes=[change('A','B','01-JAN-2000'),change('B','A','01-JAN-2010')]
        links,_=build_links(changes,[dict(symbol='A',isin='A')],'2020-01-01')
        self.assertEqual(len(links),2)
        self.assertEqual(next(l for l in links if l['old']=='A')['valid_before'],'2000-01-01')


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.w=Warehouse(self.tmp.name);self.addCleanup(self.w.db.close)
        self.w.register('NSE:NEW',symbol='NEW',isin='CURRENT',asset_class='equity')
        snapshot=dict(snapshot_id='members',observed_at_utc='2026-11-25T00:00:00+00:00',members=[dict(symbol='NEW',isin='CURRENT',series='EQ')])
        self.w.db.execute('INSERT INTO snapshots VALUES(?,?,?)',('members','nifty500',json.dumps(snapshot)))
        self.body=(HEADER+'Example,OLD,NEW,01-JAN-2010\n').encode()
        self.cap=self.w.sources.capture('https://nsearchives.nseindia.com/content/equities/symbolchange.csv',self.body)
        csv='SYMBOL,SERIES,TIMESTAMP,OPEN,HIGH,LOW,CLOSE,TOTTRDQTY,PREVCLOSE\nOLD,EQ,03-JAN-2000,10,12,9,11,100,10\n'
        buffer=io.BytesIO()
        with zipfile.ZipFile(buffer,'w') as z:z.writestr('quotes.csv',csv)
        body=buffer.getvalue();cap=self.w.sources.capture('https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm03JAN2000bhav.csv.zip',body)
        self.w.source(cap,body=body);self.w.db.commit()
    def test_raw_quote_is_recovered_without_price_adjustment(self):
        result=collector.recover(self.w,self.cap,self.body,'2026-11-24')
        self.assertEqual(result['added_distinct_sessions'],1)
        payload=json.loads(self.w.db.execute("SELECT payload FROM observations WHERE series_id='NSE:NEW'").fetchone()[0])
        self.assertEqual(payload['close'],'11');self.assertEqual(payload['raw_symbol'],'OLD')
        self.assertEqual(payload['identity_status'],'official_symbol_link_economic_continuity_unverified')
        self.assertEqual(len(payload['identity_change_ids']),1)
        self.assertEqual(self.w.db.execute('SELECT COUNT(*) FROM symbol_changes').fetchone()[0],1)
    def test_existing_dates_are_preserved_even_if_old_quote_differs(self):
        cap=self.w.sources.capture('https://example.test/baseline',b'baseline');self.w.source(cap,body=b'baseline')
        self.w.add('NSE:NEW','2000-01-03',cap['sha256'],'99',identity_status='legacy_symbol_only')
        result=collector.recover(self.w,self.cap,self.body,'2026-11-24')
        self.assertEqual(result['added_distinct_sessions'],0)
        self.assertEqual(self.w.db.execute('SELECT value FROM observations').fetchall(),[('99',)])
    def test_repeated_recovery_does_not_duplicate_or_rewrite(self):
        collector.recover(self.w,self.cap,self.body,'2026-11-24')
        before=list(self.w.db.execute('SELECT series_id,session,sha,payload_hash FROM observations'))
        result=collector.recover(self.w,self.cap,self.body,'2026-11-24')
        self.assertEqual(result['added_distinct_sessions'],0)
        self.assertEqual(result['skipped_completed_sources'],1)
        self.assertEqual(before,list(self.w.db.execute('SELECT series_id,session,sha,payload_hash FROM observations')))


if __name__=='__main__':unittest.main()
