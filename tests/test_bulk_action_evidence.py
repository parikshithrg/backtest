import unittest
from backtests.bulk_action_evidence import parse_api_rows,group_events,subject_kinds
class BulkActionEvidenceTests(unittest.TestCase):
 def row(self,**kwargs):return dict(symbol='TEST',exDate='02-Jan-2020',recDate='03-Jan-2020',isin='INE002A01018',subject='Dividend Rs 5',series='EQ',**kwargs)
 def test_empty_response_never_certifies_no_action(self):
  r=parse_api_rows([],'a'*64,{'TEST'});self.assertEqual(r['accepted'],[]);self.assertNotIn('complete',r)
 def test_missing_and_bad_dates_retained_as_rejections(self):
  a=self.row();a['exDate']=None;b=self.row();b['exDate']='32-Jan-2020'
  r=parse_api_rows([a,b],'a'*64,{'TEST'});self.assertEqual([x['reason'] for x in r['rejected']],['MISSING_EX_DATE','INVALID_DATE'])
 def test_foreign_symbol_never_guessed_as_current_alias(self):
  row=self.row();row['symbol']='OLDTEST';r=parse_api_rows([row],'a'*64,{'TEST'});self.assertEqual(len(r['outside']),1);self.assertEqual(r['accepted'],[])
 def test_duplicate_native_rows_keep_source_versions(self):
  a=parse_api_rows([self.row()],'a'*64,{'TEST'})['accepted'];b=parse_api_rows([self.row()],'b'*64,{'TEST'})['accepted'];r=group_events(a+b);self.assertEqual(len(r),1);self.assertEqual(len(r[0]['source_references']),2)
 def test_different_same_date_terms_preserved_not_selected(self):
  a=self.row();b=self.row();b['subject']='Dividend Rs 6';r=group_events(parse_api_rows([a,b],'a'*64,{'TEST'})['accepted']);self.assertEqual(len(r),2);self.assertTrue(all(x['multiple_variants_need_review'] for x in r))
 def test_current_facevalue_does_not_certify_period_units_or_known_on(self):
  a=self.row();a['faceVal']='1';r=parse_api_rows([a],'a'*64,{'TEST'})['accepted'][0];self.assertIsNone(r['historical_known_on']);self.assertTrue(r['current_face_value_not_period_unit_proof']);self.assertFalse(r['corporate_action_completeness_certified']);self.assertFalse(r['execution_admitted'])
 def test_subject_types_preserve_unknowns_and_multiple_terms(self):
  self.assertEqual(subject_kinds('Board update'),['unknown']);self.assertEqual(subject_kinds('Bonus and Dividend'),['bonus','dividend'])
 def test_invalid_isin_not_silently_normalized(self):
  a=self.row();a['isin']='bad';r=parse_api_rows([a],'a'*64,{'TEST'});self.assertEqual(r['rejected'][0]['reason'],'INVALID_ISIN_FORMAT')

 def test_demerger_is_not_merger_unless_explicitly_both(self):
  self.assertEqual(subject_kinds('Demerger'),['demerger'])
  self.assertEqual(subject_kinds('Scheme of Arrangement - Demerger'),['demerger'])
  self.assertEqual(subject_kinds('Demerger and merger'),['demerger','merger'])
  self.assertEqual(subject_kinds('Scheme of Amalgamation'),['merger'])
