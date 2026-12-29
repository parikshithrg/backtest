import json,tempfile,unittest
from pathlib import Path
from backtests.readiness_evidence import build_evidence_inventory

class EvidenceInventoryTests(unittest.TestCase):
 def fixture(self,root):
  base=root/'data/public_collection';(base/'identity_evidence').mkdir(parents=True);(base/'calendar_evidence').mkdir()
  active=[dict(symbol='AAA',session='2001-01-03',status='OPEN')];explained=[dict(symbol='BBB',session='2001-02-01',collection_disposition='QUALIFIED_WITHDRAWAL')]
  q=base/'queue.json';q.write_text(json.dumps(dict(gaps=active)))
  l=base/'ledger.json';l.write_text(json.dumps(dict(all_cases=active+explained,active_cases=active,explained_cases=explained)))
  p=dict(stock_history_working_scope=dict(stock_start='2000-01-01',active_gap_worklist=str(q),working_case_ledger=str(l),active_reference_absences=1,explained_exchange_availability_cases=1,total_working_reference_cases_retained=2,active_symbols=1,archived_pre2000_reference_absences=5,active_calendar_questions=[dict(date='2008-11-27')]))
  (base/'collection_progress.json').write_text(json.dumps(p));return p
 def test_every_case_preserved_and_unknowns_review_even_with_partial_event_claim(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r);f=r/'data/public_collection/identity_evidence/aaa_split.json';f.write_text(json.dumps(dict(symbol='AAA',kind='split',complete=True,execution_admitted=True)))
   v=build_evidence_inventory(r,['AAA','BBB'],p);a=v['contexts']['AAA'];b=v['contexts']['BBB']
   self.assertEqual(a['active_gap_dates'],['2001-01-03']);self.assertEqual(b['explained_gap_dates'],['2001-02-01']);self.assertEqual(v['shared']['retained_working_cases'],2)
   for x in (a,b):self.assertEqual(x['identity_status'],'REVIEW');self.assertEqual(x['corporate_actions_status'],'REVIEW');self.assertFalse(x['backtesting_admitted']);self.assertIn('2008-11-27',x['unresolved_calendar_dates'])
   self.assertTrue(a['action_evidence_files']);self.assertEqual(b['action_evidence_files'],[])
 def test_modified_evidence_changes_inventory_id_without_changing_case_counts(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r);f=r/'data/public_collection/identity_evidence/aaa.json';f.write_text('{"symbol":"AAA","note":"one"}')
   a=build_evidence_inventory(r,['BBB','AAA'],p);self.assertEqual(a,build_evidence_inventory(r,['AAA','BBB'],p));f.write_text('{"symbol":"AAA","note":"two"}');b=build_evidence_inventory(r,['AAA','BBB'],p)
   self.assertNotEqual(a['inventory_id'],b['inventory_id']);self.assertEqual(a['shared']['retained_working_cases'],b['shared']['retained_working_cases'])
 def test_queue_drop_or_unknown_stock_is_rejected(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r)
   with self.assertRaises(ValueError):build_evidence_inventory(r,['AAA'],p)
   Path(p['stock_history_working_scope']['active_gap_worklist']).write_text('{"gaps":[]}')
   with self.assertRaises(ValueError):build_evidence_inventory(r,['AAA','BBB'],p)
 def test_calendar_notice_not_promoted_to_complete_and_pre2000_is_archived(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r);d=r/'data/public_collection/calendar_evidence';(d/'nse_cm_2000.json').write_text(json.dumps(dict(exchange='NSE',segment='CM',year=2000,events=[dict(date='2000-01-26',status='CLOSED',source_references=['PRIMARY'])])))
   (d/'nse_cm_1999.json').write_text(json.dumps(dict(exchange='NSE',segment='CM',year=1999,events=[dict(date='1999-01-26',status='CLOSED')])))
   v=build_evidence_inventory(r,['AAA','BBB'],p);self.assertEqual(v['shared']['calendar_registry_count'],1);self.assertFalse(v['shared']['calendar_coverage_certified']);self.assertEqual(v['shared']['archived_pre2000_cases'],5);self.assertFalse(v['shared']['archived_pre2000_cases_resolved']);self.assertNotIn('1999-01-26',v['shared']['calendar_events'])
 def test_duplicate_partition_and_bad_count_rejected(self):
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r);p['stock_history_working_scope']['active_reference_absences']=0
   with self.assertRaises(ValueError):build_evidence_inventory(r,['AAA','BBB'],p)

 def test_explicit_evidence_hash_array_and_separate_native_store_are_frozen(self):
  import hashlib
  with tempfile.TemporaryDirectory() as tmp:
   r=Path(tmp);p=self.fixture(r);body=b'primary source bytes';sha=hashlib.sha256(body).hexdigest();store=r/'data/separate_store/objects'/sha[:2];store.mkdir(parents=True);(store/sha).write_bytes(body)
   f=r/'data/public_collection/identity_evidence/aaa.json';f.write_text(json.dumps(dict(symbol='AAA',evidence_hashes=[sha,'a'*64])))
   v=build_evidence_inventory(r,['AAA','BBB'],p);self.assertEqual(v['shared']['native_source_locations'][sha],str(store/sha));self.assertIn('a'*64,v['shared']['native_source_missing_sha256']);self.assertEqual(v['contexts']['AAA']['native_evidence_missing_sha256'],['a'*64]);self.assertFalse(v['shared']['backtesting_admitted'])
