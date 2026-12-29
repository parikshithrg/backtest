import unittest,json,copy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.readiness_plan import build_plan,collection_gate,queue_csv
ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'config/universe_readiness_v1.json').read_text())
def progress(complete=False):return dict(milestones=[dict(id=i,status='complete' if complete or i<4 else 'in_progress') for i in range(1,5)],remaining_collection_milestones=0 if complete else 1,completed_collection_milestones=4 if complete else 3)
def stocks(n=500):return [dict(series_id='NSE:S'+str(i).zfill(3),asset_class='equity',has_prices=True) for i in range(n)]
class ReadinessPlanTests(unittest.TestCase):
 def test_collection_gate_never_calls_audits_or_admits_stocks(self):
  r=build_plan(progress(),stocks(),policy());self.assertEqual(r['collection_gate'],'WAITING_FOR_COLLECTION');self.assertFalse(r['backtesting_admitted']);self.assertTrue(all(j['audit_state']=='NOT_RUN' and set(j['checks'].values())=={'NOT_RUN'} for j in r['jobs']))
 def test_completion_only_allows_freezing_not_backtesting(self):
  r=build_plan(progress(True),stocks(),policy());self.assertEqual(r['collection_gate'],'READY_TO_FREEZE_SNAPSHOT');self.assertFalse(r['snapshot_frozen']);self.assertFalse(r['backtesting_admitted'])
 def test_inconsistent_or_missing_completion_records_stay_closed(self):
  p=progress(True);p['remaining_collection_milestones']=1;self.assertEqual(collection_gate(p),'WAITING_FOR_COLLECTION');self.assertEqual(collection_gate({}),'WAITING_FOR_COLLECTION')
 def test_deterministic_balanced_unique_queue(self):
  r=build_plan(progress(),stocks(),policy());self.assertEqual(r['worker_loads'],{0:125,1:125,2:125,3:125});self.assertEqual(r,build_plan(progress(),list(reversed(stocks())),policy()));self.assertEqual(len(queue_csv(r).decode('utf-8-sig').splitlines()),501)
 def test_input_changes_invalidate_plan_identity(self):
  r=build_plan(progress(),stocks(),policy());p=progress();p['evidence']='updated';self.assertNotEqual(r['plan_id'],build_plan(p,stocks(),policy())['plan_id'])
 def test_legacy_empty_and_unpriced_series_rejected(self):
  for s in [[],[dict(series_id='NSE_LEGACY:X:EQ',asset_class='equity_historical_security',has_prices=True)],[dict(series_id='NSE:DUMMY',asset_class='equity',has_prices=False)]]:
   with self.assertRaises(ValueError):build_plan(progress(),s,policy())
 def test_unbounded_workers_and_silent_repair_policies_rejected(self):
  for k,v in [('workers',100),('workers',True),('unknown_is_pass',True),('automatic_price_repairs',True)]:
   p=policy();p[k]=v
   with self.assertRaises(ValueError):build_plan(progress(),stocks(),p)
