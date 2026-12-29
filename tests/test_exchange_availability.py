import unittest
from backtests.exchange_availability import classify_withdrawal
class AvailabilityTests(unittest.TestCase):
 def run_case(self,rows):return classify_withdrawal(rows,symbol='HINDZINC',withdrawal_on='2003-04-01',admission_on='2006-11-21',evidence_hashes=['a'*64])
 def test_only_named_security_and_half_open_interval_dispositioned(self):
  rows=[dict(symbol=s,session=d,status='OPEN') for s,d in [('HINDZINC','2003-03-31'),('HINDZINC','2003-04-01'),('HINDZINC','2006-11-20'),('HINDZINC','2006-11-21'),('OTHER','2004-01-01')]]
  r=self.run_case(rows);self.assertEqual(r['explained_availability_cases'],2);self.assertEqual(r['unresolved_reference_cases'],3);self.assertEqual(r['total_reference_cases'],5);self.assertEqual(rows[1]['status'],'OPEN');self.assertTrue(all(not x['recovered_price'] and not x['backtest_admitted'] for x in r['explained_cases']))
 def test_duplicate_cases_rejected(self):
  with self.assertRaises(ValueError):self.run_case([dict(symbol='HINDZINC',session='2004-01-01')]*2)
 def test_invalid_interval_or_missing_evidence_rejected(self):
  for left,right,sha in [('2006-11-21','2003-04-01',['a'*64]),('2003-04-01','2006-11-21',[])]:
   with self.assertRaises(ValueError):classify_withdrawal([],symbol='HINDZINC',withdrawal_on=left,admission_on=right,evidence_hashes=sha)

class LedgerExtensionTests(unittest.TestCase):
 def test_existing_explanations_and_every_case_preserved(self):
  from backtests.exchange_availability import extend_ledger
  rows=[dict(symbol='OLD',session='2004-01-01'),dict(symbol='NEW',session='2004-01-01'),dict(symbol='NEW',session='2006-01-01')]
  prior=classify_withdrawal(rows,symbol='OLD',withdrawal_on='2003-01-01',admission_on='2005-01-01',evidence_hashes=['a'*64])
  result=extend_ledger(prior,[dict(symbol='NEW',withdrawal_on='2003-01-01',admission_on='2005-01-01',evidence_hashes=['b'*64])]);self.assertEqual(result['total_reference_cases'],3);self.assertEqual(result['explained_availability_cases'],2);self.assertEqual(result['unresolved_reference_cases'],1);self.assertEqual(result['explained_cases'][0],prior['explained_cases'][0]);self.assertEqual(len(prior['active_cases']),2)
 def test_inconsistent_partition_and_overlaps_rejected(self):
  from backtests.exchange_availability import extend_ledger
  prior=classify_withdrawal([dict(symbol='NEW',session='2004-01-01')],symbol='OLD',withdrawal_on='2003-01-01',admission_on='2005-01-01',evidence_hashes=['a'*64]);spec=dict(symbol='NEW',withdrawal_on='2003-01-01',admission_on='2005-01-01',evidence_hashes=['b'*64])
  with self.assertRaises(ValueError):extend_ledger(prior,[spec,spec])
  prior['explained_cases']=list(prior['active_cases'])
  with self.assertRaises(ValueError):extend_ledger(prior,[])
