import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_ae_unbound import rows,validate_policy
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/literal_ae_final_labels_20261202.json').read_text())
class FinalLabelsTests(unittest.TestCase):
 def test_later_literal_labels_no_successor_or_earlier_identity_claim(self):
  p=policy();r=list(rows(archive(symbol='TVSSUZUKI',series='AE',day='14-JUL-1998'),p,{'1998-07-14'}))[0][3];self.assertEqual(r['security_name_as_printed'],'TVS -Suzuki Ltd');self.assertFalse(r['label_earlier_identity_verified']);self.assertNotIn('related_nse_series',r)
 def test_indal_is_exact_label_not_merger_mapping(self):
  r=list(rows(archive(symbol='INDAL',series='AE',day='13-NOV-1998'),policy(),{'1998-11-13'}))[0][3];self.assertEqual(r['security_name_as_printed'],'Indian Aluminium Company Limited');self.assertEqual(r['relationship_type'],'no_successor_or_current_security_mapping');self.assertIn('not_merger',r['source_label_anchor_type'])
 def test_unsupported_uti_label_and_altered_anchor_rejected(self):
  p=policy();d=json.loads((ROOT/'data/public_collection/series_evidence/nse_ae_1998.json').read_text());validate_policy(p,d);self.assertEqual(list(rows(archive(symbol='UTIUS64-CI',series='AE',day='04-SEP-1998'),p,{'1998-09-04'})),[]);p['anchors']['COCHINREFN']='Cochin Refineries Balmer Lawrie'
  with self.assertRaises(ValueError):validate_policy(p,d)
