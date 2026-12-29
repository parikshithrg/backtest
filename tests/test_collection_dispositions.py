import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.collection_dispositions import consolidate

def gap(symbol='X',day='1998-06-10',task='OLDER_ARCHIVE_OR_LISTING_EVIDENCE'):return dict(symbol=symbol,session=day,task=task,status='OPEN',verified_nse_archive_sha256=['source'],alternate_source_sha256=[])
class CollectionDispositionTests(unittest.TestCase):
 def test_absence_not_price_defect_and_no_gap_or_admission_claim(self):
  r=consolidate([gap()],[]);self.assertFalse(r['backtest_admitted']);self.assertFalse(r['collection_scope_signed_off']);self.assertEqual(r['ordinary_gaps_closed'],0);self.assertIn('NOT_PROVEN_PRICE_DEFECT',r['cases'][0]['ordinary_absence_status'])
 def test_separate_ae_definition_does_not_close_eq_gap(self):
  r=consolidate([gap('TATACOMM',task='HISTORICAL_SERIES_DEFINITION')],['1998-06-10']);self.assertEqual(r['cases'][0]['source_definition_status'],'CLARIFIED_SEPARATE_AE_ONLY');self.assertFalse(r['cases'][0]['ordinary_gap_closed']);self.assertEqual(r['recovered_prices'],0)
 def test_ticket_ids_stable_order_and_one_symbol_task_groups_dates(self):
  rows=[gap(day='1998-06-10'),gap(day='1998-06-11')];r=consolidate(rows,[]);self.assertEqual(r['stock_tickets'],1);self.assertEqual(r['tickets'],consolidate(list(reversed(rows)),[])['tickets']);self.assertEqual(r['tickets'][0]['reference_absences'],2)
 def test_conflicts_retained_and_unchanged_scans_not_recommended(self):
  r=consolidate([gap(task='BSE_QUARANTINE_REVIEW')],[]);self.assertEqual(r['cases'][0]['collection_disposition'],'SOURCE_CONFLICT_REMAINS_QUARANTINED');self.assertFalse(r['tickets'][0]['repeat_unchanged_archive_scan'])
 def test_duplicates_and_unknown_tasks_rejected(self):
  with self.assertRaises(ValueError):consolidate([gap(),gap()],[])
  with self.assertRaises(ValueError):consolidate([gap(task='invented')],[])
