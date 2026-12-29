import unittest,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.historical_ae_unbound import rows,validate_policy
from test_legacy_securities import archive
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'data/public_collection/identity_evidence/literal_ae_anchors_20261202.json').read_text())
class UnboundAETests(unittest.TestCase):
 def test_literal_security_label_no_current_or_issuer_invention(self):
  sid,d,v,p=list(rows(archive(symbol='MORGANSTAN',series='AE',day='15-JAN-1998'),policy(),{'1998-01-15'}))[0];self.assertEqual(sid,'NSE_HISTORICAL_AE:MORGANSTAN');self.assertEqual(p['security_name_as_printed'],'Morgan Stanley');self.assertEqual(v,'501');self.assertNotIn('related_nse_series',p);self.assertNotIn('isin',p)
 def test_no_eq_alias_or_outside_scope_admission(self):
  for s,seg,day in [('USHAINDIA','EQ','15-JAN-1998'),('USHAINDIA','AE','14-JAN-1998'),('USHAINDIA','AE','01-JAN-1999'),('GTL','AE','15-JAN-1998')]:
   from datetime import datetime
   self.assertEqual(list(rows(archive(symbol=s,series=seg,day=day),policy(),{datetime.strptime(day,'%d-%b-%Y').date().isoformat()})),[])
 def test_duplicates_and_wrong_archive_dates_fail(self):
  with self.assertRaises(ValueError):list(rows(archive(symbol='USHAINDIA',series='AE',day='15-JAN-1998',duplicate=True),policy(),{'1998-01-15'}))
  with self.assertRaises(ValueError):list(rows(archive(symbol='USHAINDIA',series='AE',day='15-JAN-1998'),policy(),{'1998-01-16'}))
 def test_native_review_labels_and_no_current_mapping_guard(self):
  p=policy();d=json.loads((ROOT/'data/public_collection/series_evidence/nse_ae_1998.json').read_text());validate_policy(p,d);p['anchors']['MORGANSTAN']='Invented legal issuer'
  with self.assertRaises(ValueError):validate_policy(p,d)
  p=policy();p['current_security_mapping']=True
  with self.assertRaises(ValueError):validate_policy(p,d)
