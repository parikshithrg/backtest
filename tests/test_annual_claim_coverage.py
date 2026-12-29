"""Synthetic implementation fixtures; no real issuer absence assertion."""
import copy,hashlib,tempfile,unittest
from pathlib import Path
from backtests.annual_claim_coverage import (CLAIM_KINDS,REVIEW_METHOD,HOLDER_SCOPE,SECURITY_CLASS,
 join_annual_claim_coverage,endpoint_evidence_from_annual_join,interval_gaps)
from backtests.endpoint_input_readiness import COVERAGE_KINDS

class AnnualCoverageTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  body=b'%PDF-1.7\nsynthetic source integrity fixture\n';h=hashlib.sha256(body).hexdigest()
  path=Path(self.tmp.name)/'fixture.pdf';path.write_bytes(body)
  self.proof={h:dict(native_path=str(path),bytes=len(body),pdf_pages_count=2,capture=dict(sha256=h,bytes=len(body),status=200,url='https://issuer.invalid/fixture.pdf',retrieved_at_utc='2026-12-17T00:00:00Z'))}
  self.refs=[dict(source_sha256=h,pdf_pages=[1],locator='Synthetic primary section')]
  self.request=dict(actual_from='2007-01-02',actual_to='2019-12-31',series_id='NSE:X',holder_scope=HOLDER_SCOPE,security_class=SECURITY_CLASS,currency='INR',face_value_inr='10',cash_distributions_excluded=True)
  assertion=dict(state='SOURCE_BOUNDED_RECONCILED',review_method=REVIEW_METHOD,references=self.refs,review_rationale='Synthetic manual primary-section and event reconciliation.',unresolved_requirements=[])
  self.years=[dict(year_id=str(y),fiscal_year_end=y,coverage_from=f'{y-1}-04-01',coverage_to=f'{y}-03-31',series_id='NSE:X',security_class=SECURITY_CLASS,currency='INR',face_value_inr='10',source_kind='ISSUER_FULL_ANNUAL_REPORT',full_annual_report_verified=True,references=self.refs,identity_review=copy.deepcopy(assertion),category_reviews={k:copy.deepcopy(assertion) for k in CLAIM_KINDS},events=[]) for y in range(2007,2021)]
 def run_case(self):return join_annual_claim_coverage(self.request,self.years,self.proof)
 def event(self,**kw):
  e=dict(event_id='event',kind='bonus',existing_holder_role='MANDATORY_EXISTING_HOLDER_UNIT_CHANGE',effective_on='2017-09-07',new_units_per_old_unit=dict(numerator=2,denominator=1),implementation_verified=True,references=self.refs,review_rationale='Synthetic positive holder-effect review.');e.update(kw);return e
 def test_all_fourteen_required_and_no_admission(self):
  r=self.run_case();self.assertEqual(r['state'],'SOURCE_BOUNDED_RECONCILED');self.assertEqual(len(r['required_fiscal_year_ends']),14)
  self.assertEqual(set(CLAIM_KINDS),COVERAGE_KINDS)
  for k in ('economic_returns_computed','backtesting_admitted','execution_admitted','total_return_admitted','prices_modified','full_inception_coverage_certified'):self.assertFalse(r[k])
 def test_missing_year_is_review(self):
  del self.years[4];r=self.run_case();self.assertEqual(r['state'],'REVIEW');self.assertIn('MISSING_PRIMARY_FISCAL_YEAR:2011',r['missing_requirements']);self.assertTrue(r['held_claim_coverage_gaps'])
 def test_extended_one_report_cannot_cover_missing_year(self):
  del self.years[4];self.years[3]['coverage_to']='2011-03-31';r=self.run_case();self.assertEqual(r['state'],'REVIEW');self.assertIn('EXACT_FISCAL_YEAR_SCOPE:2010',r['missing_requirements'])
 def test_keyword_only_never_reconciles(self):
  self.years[0]['category_reviews']['demerger']['review_method']='KEYWORD_SEARCH';self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_all_eight_categories_required(self):
  for kind in CLAIM_KINDS:
   original=self.years[0]['category_reviews'].pop(kind);self.assertEqual(self.run_case()['state'],'REVIEW');self.years[0]['category_reviews'][kind]=original
 def test_identity_review_rationale_required(self):
  del self.years[0]['identity_review']['review_rationale'];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_unresolved_even_with_positive_state(self):
  self.years[2]['category_reviews']['rights']['unresolved_requirements']=['entitlement unresolved'];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_capture_required(self):
  del next(iter(self.proof.values()))['capture'];self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_tampered_source_blocked(self):
  Path(next(iter(self.proof.values()))['native_path']).write_bytes(b'%PDF-tampered');self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_bad_capture_blocked(self):
  next(iter(self.proof.values()))['capture']['bytes']=1;self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_page_beyond_native_report_blocked(self):
  self.refs[0]['pdf_pages']=[3];self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_wrong_issuer_blocked(self):
  self.years[0]['series_id']='NSE:OTHER';self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_face_change_review(self):
  self.years[3]['face_value_inr']='5';self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_mandatory_noncash_right_not_ignored(self):
  self.years[3]['events']=[self.event(kind='rights',existing_holder_role='MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE')];r=self.run_case();self.assertEqual(r['state'],'REVIEW');self.assertIn('NONCASH_CLAIM_ACCOUNTING_REQUIRED:event',r['missing_requirements'])
 def test_incoming_allotment_requires_old_holder_resolution(self):
  self.years[3]['events']=[self.event(kind='merger',existing_holder_role='INCOMING_HOLDER_ALLOTMENT')];self.assertEqual(self.run_case()['state'],'REVIEW')
  self.years[3]['events'][0]['public_non_electing_holder_units_unchanged']=True;self.assertEqual(self.run_case()['state'],'SOURCE_BOUNDED_RECONCILED')
 def test_unknown_role_review(self):
  self.years[3]['events']=[self.event(existing_holder_role='UNKNOWN')];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_unknown_event_date_review(self):
  self.years[3]['events']=[self.event(effective_on=None)];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_implemented_bonus_exports_to_existing_contract(self):
  self.years[11]['events']=[self.event()];r=self.run_case();identity,action=endpoint_evidence_from_annual_join(r)
  self.assertEqual(identity['state'],'VERIFIED');self.assertEqual(action['schema'],'endpoint-unit-action-coverage-v1');self.assertTrue(action['events'][0]['implemented']);self.assertFalse(action['noncash_claims_excluded'])
 def test_review_cannot_export_verified(self):
  self.years[0]['unresolved_claims']=['unresolved'];i,a=endpoint_evidence_from_annual_join(self.run_case());self.assertEqual(i['state'],'REVIEW');self.assertFalse(i['historical_economic_identity_supported']);self.assertEqual(a['state'],'REVIEW')
 def test_outside_2020_rights_retained_but_not_applied(self):
  self.years[-1]['events']=[self.event(kind='rights',existing_holder_role='MANDATORY_EXISTING_HOLDER_CLAIM_CHANGE',effective_on='2020-05-14')];r=self.run_case();self.assertEqual(r['state'],'SOURCE_BOUNDED_RECONCILED');self.assertFalse(r['event_inventory'][0]['in_candidate_scope']);self.assertEqual(endpoint_evidence_from_annual_join(r)[1]['events'],[])
 def test_conflicting_event_assertions_blocked(self):
  self.years[3]['events']=[self.event()];self.years[4]['events']=[self.event(new_units_per_old_unit=dict(numerator=3,denominator=1))];self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_duplicate_year_rejected(self):
  self.years.append(copy.deepcopy(self.years[0]));self.assertRaises(ValueError,self.run_case)
 def test_cash_only_exclusion_may_not_be_weakened(self):
  self.request['noncash_claims_excluded']=True;self.assertRaises(ValueError,self.run_case)
 def test_deterministic_replay(self):self.assertEqual(self.run_case(),self.run_case())
 def test_inclusive_gaps(self):self.assertEqual(interval_gaps('2007-01-02','2007-01-05',[('2007-01-02','2007-01-03'),('2007-01-05','2007-01-07')]),[{'from':'2007-01-04','to':'2007-01-04'}])

 def test_repeated_bonus_with_distinct_ids_is_one_event(self):
  self.years[3]['events']=[self.event()];self.years[4]['events']=[self.event(event_id='comparison')]
  r=self.run_case();self.assertEqual(len(r['event_inventory']),1);self.assertEqual(len(endpoint_evidence_from_annual_join(r)[1]['events']),1)
 def test_unresolved_temporal_source_review(self):
  self.years[3]['events']=[self.event(temporal_source_requirement='ex date requires separate source')];self.assertEqual(self.run_case()['state'],'REVIEW')

 def test_page_count_required(self):
  del next(iter(self.proof.values()))['pdf_pages_count'];self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_all_metadata_aliases_verified(self):
  p=next(iter(self.proof.values()));p['original_capture_metadata']=dict(p['capture'],bytes=1);self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_event_rationale_required(self):
  self.years[3]['events']=[self.event()];del self.years[3]['events'][0]['review_rationale'];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_json_exdate_native_row_checked(self):
  import json
  rows=[dict(symbol='X',series='EQ',exDate='07-Sep-2017',subject='Bonus 1:1')]
  body=json.dumps(rows).encode();h=hashlib.sha256(body).hexdigest();path=Path(self.tmp.name)/'native.json';path.write_bytes(body)
  self.proof[h]=dict(native_path=str(path),bytes=len(body),capture=dict(sha256=h,bytes=len(body),status=200,url='https://exchange.invalid',retrieved_at_utc='2026-12-17T00:00:00Z'))
  ref=dict(source_sha256=h,source_format='JSON',source_row_number=1,raw_api_row=rows[0],locator='Exact synthetic native row1')
  self.years[3]['events']=[self.event(references=self.refs+[ref])]
  self.assertEqual(self.run_case()['state'],'SOURCE_BOUNDED_RECONCILED')
  self.years[3]['events'][0]['effective_on']='2017-09-08';self.assertEqual(self.run_case()['state'],'BLOCKED')
  self.years[3]['events'][0]['effective_on']='2017-09-07';ref['source_row_number']=2;self.assertEqual(self.run_case()['state'],'BLOCKED')

 def test_mandatory_units_cannot_assert_unchanged(self):
  self.years[3]['events']=[self.event(public_non_electing_holder_units_unchanged=True)];self.assertEqual(self.run_case()['state'],'REVIEW')
