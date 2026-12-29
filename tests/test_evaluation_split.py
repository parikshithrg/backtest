from pathlib import Path
import tempfile,unittest,json,copy
from backtests.data_store import encoded,digest
from backtests.evaluation_split import lock_contract,validate_contract,classify_date,authorize_date,validate_activation,REQUIRED_ROLES

class EvaluationSplitTests(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.root=Path(self.t.name)
  p=dict(client_lock_date='2026-12-21',historical_partitions=[dict(id='DEVELOPMENT',start='2000-01-01',end='2015-12-31',pristine_OOS=False),dict(id='VIEWED_REPLAY',start='2016-01-01',end='2019-12-31',pristine_OOS=False),dict(id='RETROSPECTIVE',start='2020-01-01',end='2026-12-31',pristine_OOS=False)],reserved_prospective=dict(id='RESERVED',start='2027-01-01',end='2028-12-31',activation_state='BLOCKED_PENDING_PREREGISTRATION_AND_QUALIFIED_INPUTS',exchange_session_count=None),historical_pristine_OOS=False,no_strategy_preregistration_claim=True)
  self.c=lock_contract(self.root/'split.json',p,locked_at_utc='2026-12-21T05:00:00+00:00')
 def receipt(self):
  r=dict(state='FROZEN_PROSPECTIVE_ACTIVATION',contract_sha256=digest(encoded(self.c)),registered_at_utc='2026-12-22T05:00:00+00:00',protected_outcomes_inspected=False,prior_strategy_result_exposure='DISCLOSED',trial_id='TEST_ONLY_NOT_ACTUAL_ACTIVATION',artifacts={})
  for role in REQUIRED_ROLES:
   p=self.root/(role+'.json');p.write_bytes(encoded(dict(state='FROZEN',role=role,contract_sha256=r['contract_sha256'],trial_id=r['trial_id'])));r['artifacts'][role]=dict(path=p.name,sha256=digest(p.read_bytes()))
  return r
 def test_boundaries_and_no_historical_oos(self):
  self.assertEqual(classify_date(self.c,'2015-12-31')['partition'],'DEVELOPMENT');self.assertEqual(classify_date(self.c,'2016-01-01')['partition'],'VIEWED_REPLAY');self.assertTrue(classify_date(self.c,'2027-01-01')['activation_required']);self.assertFalse(classify_date(self.c,'2025-01-01')['pristine_OOS'])
 def test_reserved_dates_fail_without_activation(self):
  for purpose in ('development','retrospective_evaluation','prospective_evaluation'):
   with self.assertRaises(ValueError):authorize_date(self.c,'2027-02-01',purpose=purpose)
 def test_historical_dates_cannot_be_claimed_prospective(self):
  with self.assertRaises(ValueError):authorize_date(self.c,'2025-01-01',purpose='prospective_evaluation')
  self.assertTrue(authorize_date(self.c,'2025-01-01',purpose='retrospective_evaluation')['access_admitted'])
 def test_fictional_activation_binding_not_truth_certification(self):
  r=self.receipt();v=validate_activation(self.c,r,root=self.root);self.assertFalse(v['historical_truth_certified']);self.assertTrue(authorize_date(self.c,'2027-02-01',purpose='prospective_evaluation',activation=r,root=self.root)['access_admitted'])
 def test_late_changed_or_inspected_activation_refused(self):
  r=self.receipt()
  for update in [dict(registered_at_utc='2027-01-01T00:00:00+05:30'),dict(protected_outcomes_inspected=True),dict(contract_sha256='0'*64),dict(registered_at_utc='2026-12-01T00:00:00+00:00')]:
   bad=dict(r,**update)
   with self.assertRaises(ValueError):validate_activation(self.c,bad,root=self.root)
 def test_missing_or_changed_evidence_refused(self):
  r=self.receipt();bad=copy.deepcopy(r);bad['artifacts'].pop('prospective_logging')
  with self.assertRaises(ValueError):validate_activation(self.c,bad,root=self.root)
  (self.root/'inference.json').write_text('{}')
  with self.assertRaises(ValueError):validate_activation(self.c,r,root=self.root)
 def test_overlapping_or_positive_history_claim_refused(self):
  bad=copy.deepcopy(self.c);bad['historical_partitions'][1]['start']='2015-12-31'
  with self.assertRaises(ValueError):validate_contract(bad)
  bad=copy.deepcopy(self.c);bad['historical_partitions'][0]['pristine_OOS']=True
  with self.assertRaises(ValueError):validate_contract(bad)
 def test_existing_lock_cannot_be_overwritten(self):
  proposal={k:v for k,v in self.c.items() if k not in ('schema','state','locked_at_utc','activation_artifact_roles','future_reuse_rule')};proposal['reserved_prospective']=dict(proposal['reserved_prospective'],end='2029-12-31')
  with self.assertRaises(ValueError):lock_contract(self.root/'split.json',proposal,locked_at_utc='2026-12-21T05:00:00+00:00')
if __name__=='__main__':unittest.main()
