import json,unittest
from backtests.bulk_identity_evidence import isin_status,analyze_identity,transition_bridge
from backtests.data_store import digest

def record(day,isin='INE002A01018',symbol='RELIANCE',series='EQ',basis='exchange_reported_unadjusted'):
 p=json.dumps(dict(raw_symbol=symbol,raw_isin=isin,trading_series=series,price_basis=basis),sort_keys=True,separators=(',',':'))
 return dict(session=day,sha='a'*64,payload=p,payload_hash=digest(p.encode()))

class BulkIdentityTests(unittest.TestCase):
 def test_known_valid_invalid_checkdigit_and_syntax(self):
  self.assertEqual(isin_status('INE002A01018'),'VALID_CHECK_DIGIT')
  self.assertEqual(isin_status('INE002A01019'),'INVALID_CHECK_DIGIT')
  self.assertEqual(isin_status('ine002a01018'),'INVALID_SYNTAX');self.assertEqual(isin_status(''),'MISSING')
 def test_missing_isin_is_not_backward_filled_from_member(self):
  r=analyze_identity('RELIANCE',[record('2000-01-03',isin=''),record('2000-01-04')],dict(isin='INE002A01018'))
  self.assertEqual(r['missing_isin_observations'],1);self.assertEqual(r['segments'][0]['raw_isin'],'');self.assertEqual(r['first_valid_native_label_date'],'2000-01-04');self.assertEqual(r['identity_state'],'REVIEW');self.assertFalse(r['economic_continuity_certified'])
 def test_exact_effective_date_bracket_required_for_symbol_bridge(self):
  b=[dict(old_symbol='OLD',new_symbol='NEW',effective_on='2020-01-06')]
  self.assertEqual(transition_bridge('OLD','NEW','2020-01-03','2020-01-06',b),b)
  self.assertFalse(transition_bridge('OLD','NEW','2020-01-06','2020-01-07',b));self.assertFalse(transition_bridge('NEW','OLD','2020-01-03','2020-01-06',b))
 def test_series_and_basis_transitions_split_segments(self):
  r=analyze_identity('RELIANCE',[record('2020-01-02'),record('2020-01-03',series='BE'),record('2020-01-06',series='BE',basis='different')],dict(isin='INE002A01018'))
  self.assertEqual(r['segment_count'],3);self.assertEqual(r['known_identity_boundary_dates'],['2020-01-03','2020-01-06']);self.assertFalse(r['price_unit_continuity_certified'])
 def test_last_native_isin_match_does_not_certify_history(self):
  r=analyze_identity('RELIANCE',[record('2020-01-02')],dict(isin='INE002A01018'))
  self.assertTrue(r['last_native_isin_matches_current_member']);self.assertEqual(r['segments'][0]['native_label_state'],'PASS');self.assertEqual(r['identity_state'],'REVIEW');self.assertFalse(r['backtesting_admitted'])
 def test_conflicting_same_date_labels_block_without_preferred_choice(self):
  a=record('2020-01-02');b=record('2020-01-02',series='BE');b['sha']='b'*64
  r=analyze_identity('RELIANCE',[a,b],dict(isin='INE002A01018'));self.assertEqual(r['identity_state'],'BLOCKED');self.assertEqual(r['selected_label_sessions'],0)
 def test_corrupt_payload_is_reported(self):
  a=record('2020-01-02');a['payload_hash']='c'*64;r=analyze_identity('RELIANCE',[a],dict(isin='INE002A01018'));self.assertEqual(r['identity_state'],'BLOCKED');self.assertEqual(len(r['payload_errors']),1);self.assertEqual(r['valid_native_label_observations'],0)

 def test_nontext_identifier_never_becomes_a_pass_label(self):
  a=record('2020-01-02');a['payload']=json.dumps(dict(raw_symbol='RELIANCE',raw_isin=123,trading_series='EQ',price_basis='raw'));a['payload_hash']=digest(a['payload'].encode())
  r=analyze_identity('RELIANCE',[a],dict(isin='INE002A01018'));self.assertEqual(r['identity_state'],'BLOCKED');self.assertEqual(r['valid_native_label_observations'],0)
