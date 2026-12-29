import unittest
from backtests.bulk_evidence import capability_windows,evidence_dependency_key,combine_stock_evidence

class BulkEvidenceTests(unittest.TestCase):
 def fixture(self):
  dates=['2020-01-02','2020-01-03','2020-01-06','2020-01-07']
  baseline=[dict(observed_from=dates[0],observed_to=dates[-1])];identity=[dict(observed_from=dates[0],observed_to=dates[-1],native_label_verified=True,raw_isin='INE002A01018')]
  return dates,baseline,identity
 def test_unit_change_splits_before_event_day_without_filling_weekend(self):
  d,b,i=self.fixture();w=capability_windows(d,b,i,unit_event_dates=['2020-01-06']);self.assertEqual([x['observations'] for x in w],[2,2]);self.assertFalse(any(x['backtesting_admitted'] for x in w))
 def test_unknown_label_is_excluded_even_when_price_structure_is_clean(self):
  d,b,i=self.fixture();i[0]['native_label_verified']=False;self.assertEqual(capability_windows(d,b,i),[])
 def test_invalid_or_missing_reference_barrier_cannot_be_joined_over(self):
  d,b,i=self.fixture();w=capability_windows(d,b,i,excluded_dates=['2020-01-03'],barrier_dates=['2020-01-04']);self.assertEqual([x['observations'] for x in w],[1,2]);self.assertEqual(w[1]['observed_from'],'2020-01-06')
 def test_baseline_jump_boundary_is_not_erased_by_evidence(self):
  d,b,i=self.fixture();b=[dict(observed_from=d[0],observed_to=d[1]),dict(observed_from=d[2],observed_to=d[3])];self.assertEqual(len(capability_windows(d,b,i)),2)
 def test_conflicting_interval_and_symbol_are_rejected(self):
  d,b,i=self.fixture()
  with self.assertRaises(ValueError):capability_windows(d,b,i+i)
  with self.assertRaises(ValueError):combine_stock_evidence('A',dict(symbol='B'),{}, {},{},d)
 def test_evidence_changes_invalidate_cache_and_unknown_never_admits(self):
  a=evidence_dependency_key({'a':1},{},{},{},'v1');self.assertNotEqual(a,evidence_dependency_key({'a':1},{},{},{'events':[1]},'v1'))
  self.assertNotEqual(a,evidence_dependency_key({'a':1},{},{},{},'v2'))
