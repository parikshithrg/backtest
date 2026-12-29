import csv,hashlib,io,json,tempfile,unittest,zipfile
from pathlib import Path
from backtests.endpoint_input_readiness import PROFILE,COVERAGE_KINDS,prepare_endpoint_inputs

class EndpointInputReadinessTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name);self.proof={}
  self.ref=self.source(b'synthetic primary evidence assertion used only in fixtures')
  self.request=dict(profile=PROFILE,series_id='NSE:X',requested_from='2007-01-01',requested_through='2019-12-31',endpoint_sessions=['2007-01-02','2019-12-31'],endpoint_selection='EXPLICIT_FROZEN_OBSERVATIONS',retrospective_only=True,required_fields=['close'])
  self.endpoints=[self.quote('02-Jan-2007','10',''),self.quote('31-Dec-2019','15','ISIN')]
  common=dict(series_id='NSE:X',security_class='ORDINARY_FULLY_PAID_EQUITY',valid_from='2007-01-01',valid_to='2019-12-31',state='VERIFIED',references=[dict(source_sha256=self.ref,locator='synthetic fixture page1')])
  self.identity=dict(common,schema='endpoint-economic-identity-evidence-v1',currency='INR',historical_economic_identity_supported=True)
  self.actions=dict(common,schema='endpoint-unit-action-coverage-v1',coverage_completeness='PRIMARY_SOURCE_BOUNDED_RECONCILIATION',coverage_kinds=sorted(COVERAGE_KINDS),events=[self.event()])
 def source(self,b):
  h=hashlib.sha256(b).hexdigest();p=self.root/h;p.write_bytes(b);self.proof[h]=dict(native_path=str(p),bytes=len(b));return h
 def quote(self,stamp,close,isin):
  f=io.StringIO();w=csv.DictWriter(f,fieldnames=['SYMBOL','SERIES','TIMESTAMP','ISIN','CLOSE']);w.writeheader();w.writerow(dict(SYMBOL='X',SERIES='EQ',TIMESTAMP=stamp,ISIN=isin,CLOSE=close))
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:z.writestr('quote.csv',f.getvalue())
  h=self.source(b.getvalue());from datetime import datetime
  return dict(series_id='NSE:X',session=datetime.strptime(stamp,'%d-%b-%Y').date().isoformat(),close=close,raw_symbol='X',trading_series='EQ',raw_isin=isin,source_sha256=h,source_member='quote.csv',source_csv_line=2)
 def event(self,**kw):
  return dict(event_id='bonus',kind='bonus',effective_on='2009-11-27',implemented=True,new_units_per_old_unit=dict(numerator=2,denominator=1),references=[dict(source_sha256=self.ref,locator='synthetic implemented terms')],**kw)
 def run_case(self,**kw):
  args=dict(request=self.request,endpoints=self.endpoints,identity_evidence=self.identity,action_evidence=self.actions,source_proof=self.proof);args.update(kw);return prepare_endpoint_inputs(**args)
 def test_bounded_inputs_ready_no_return(self):
  r=self.run_case();self.assertEqual(r['state'],'INPUTS_READY');self.assertEqual(r['actual_endpoint_from'],'2007-01-02');self.assertFalse(r['economic_returns_computed']);self.assertFalse(r['backtesting_admitted']);self.assertFalse(r['cash_distributions_included']);self.assertFalse(r['exhaustive_session_calendar_certified'])
 def test_blank_native_isin_needs_separate_identity(self):
  self.identity['state']='REVIEW';r=self.run_case();self.assertEqual(r['state'],'REVIEW');self.assertIn('BOUNDED_PRIMARY_ECONOMIC_IDENTITY',r['missing_requirements'])
 def test_scope_does_not_extrapolate(self):
  self.identity['valid_from']='2008-01-01';self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_current_isin_label_not_identity(self):
  self.identity.pop('historical_economic_identity_supported');self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_api_absence_not_complete_coverage(self):
  self.actions['coverage_completeness']='API_ROWS_ONLY';self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_cash_only_scope_cannot_ignore_demerger(self):
  e=self.actions['events'][0];e['kind']='demerger';r=self.run_case();self.assertEqual(r['state'],'BLOCKED');self.assertTrue(any('UNSUPPORTED_HELD_UNIT_OR_CLAIM_EVENT' in s for s in r['blockers']))
 def test_source_tamper_blocks(self):
  Path(self.proof[self.ref]['native_path']).write_bytes(b'changed');self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_native_close_mismatch_blocks(self):
  self.endpoints[0]['close']='11';self.assertEqual(self.run_case()['state'],'BLOCKED')
 def test_low_conflict_retained_not_promoted(self):
  c=dict(exchange='NSE',symbol='X',session='2017-07-10',fields=['low'],status='unresolved');r=self.run_case(conflicts=[c]);self.assertEqual(r['state'],'INPUTS_READY');self.assertEqual(r['retained_nonblocking_conflicts'][0]['status'],'unresolved')
 def test_endpoint_close_conflict_blocks(self):
  c=dict(exchange='NSE',symbol='X',session='2007-01-02',fields=['close'],status='unresolved');self.assertEqual(self.run_case(conflicts=[c])['state'],'BLOCKED')
 def test_internal_close_not_used_for_endpoint_metric(self):
  c=dict(exchange='NSE',symbol='X',session='2017-07-10',fields=['close'],status='unresolved');r=self.run_case(conflicts=[c]);self.assertEqual(r['state'],'INPUTS_READY');self.assertEqual(r['retained_nonblocking_conflicts'][0]['endpoint_scope_disposition'],'NOT_A_REQUIRED_ENDPOINT_FIELD_OR_OBSERVATION')
 def test_unit_conflict_inside_span_blocks(self):
  c=dict(exchange='NSE',symbol='X',session='2010-01-01',fields=['unit_basis'],status='unresolved');self.assertEqual(self.run_case(conflicts=[c])['state'],'BLOCKED')
 def test_right_outside_actual_range_not_crossing(self):
  self.actions['events'][0]['kind']='rights';self.actions['events'][0]['effective_on']='2020-05-14';self.assertEqual(self.run_case()['state'],'INPUTS_READY')
 def test_no_event_reference_cannot_pass(self):
  self.actions['events'][0]['references']=[];self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_allotment_not_implementation(self):
  self.actions['events'][0]['implemented']=False;self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_unknown_effective_date_review(self):
  self.actions['events'][0].pop('effective_on');self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_same_day_compound_needs_combined_basis(self):
  other=dict(self.actions['events'][0],event_id='split',kind='split');self.actions['events'].append(other);self.assertEqual(self.run_case()['state'],'REVIEW')
 def test_no_total_return_or_execution_scope(self):
  for key in ['total_return_requested','execution_admitted','causal_sample_selection_admitted']:
   with self.assertRaises(ValueError):self.run_case(request=dict(self.request,**{key:True}))
 def test_bad_locator_rejected(self):
  self.identity['references'][0]['locator']=''
  with self.assertRaises(ValueError):self.run_case()
 def test_endpoint_attribution_rejected(self):
  self.endpoints[0]['series_id']='NSE:Y'
  with self.assertRaises(ValueError):self.run_case()
 def test_duplicate_event_rejected(self):
  self.actions['events'].append(self.actions['events'][0])
  with self.assertRaises(ValueError):self.run_case()
 def test_actual_endpoint_never_auto_selected(self):
  self.request['endpoint_sessions'][0]='2007-01-03'
  with self.assertRaises(ValueError):self.run_case()
 def test_ids_bind_request_and_conflicts(self):
  a=self.run_case();b=self.run_case(conflicts=[dict(symbol='X',session='2017-07-10',fields=['low'])]);self.assertNotEqual(a['preparation_id'],b['preparation_id']);self.assertEqual(a['preparation_id'],self.run_case()['preparation_id'])

 def test_matching_other_stock_native_source_cannot_impersonate_request(self):
  p=dict(self.endpoints[0]);p['raw_symbol']='Y'
  with self.assertRaises(ValueError):self.run_case(endpoints=[p,self.endpoints[1]])
 def test_wrong_trading_series_rejected(self):
  p=dict(self.endpoints[0]);p['trading_series']='BE'
  with self.assertRaises(ValueError):self.run_case(endpoints=[p,self.endpoints[1]])
