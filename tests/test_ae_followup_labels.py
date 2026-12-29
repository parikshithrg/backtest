import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_ae_unbound import rows,validate_policy
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/literal_ae_followup_20261202.json').read_text())
class FollowupLabelsTests(unittest.TestCase):
 def test_later_dated_label_does_not_certify_earlier_identity(self):
  p=policy();r=list(rows(archive(symbol='TNPL',series='AE',day='15-JAN-1998'),p,{'1998-01-15'}))[0][3];self.assertFalse(r['label_earlier_identity_verified']);self.assertEqual(r['source_label_anchor_date'],'1998-10-12');self.assertNotIn('related_nse_series',r)
 def test_bare_niit_label_and_correct_settlement_preserved(self):
  r=list(rows(archive(symbol='NIIT',series='AE',day='30-DEC-1998'),policy(),{'1998-12-30'}))[0][3];self.assertEqual(r['security_name_as_printed'],'NIIT');self.assertEqual(r['settlement_basis'],'rolling_T_plus_3_Wednesday_market_lot');self.assertEqual(r['published_settlement_date'],'1999-01-04')
 def test_pinned_label_date_and_settlement_review_cannot_drift(self):
  p=policy();d=json.loads((ROOT/'data/public_collection/series_evidence/nse_ae_1998.json').read_text());validate_policy(p,d);p['label_anchor_metadata']['TNPL']['issued_on']='1997-01-01'
  with self.assertRaises(ValueError):validate_policy(p,d)
  p=policy();p['settlement_review_sha256']='0'*64
  with self.assertRaises(ValueError):validate_policy(p,d)
