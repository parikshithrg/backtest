import unittest
from backtests.boundary_alias_evidence import dated_alias_paths,reconcile_alias

class BoundaryAliasTests(unittest.TestCase):
 def edge(self,a,b,d):return dict(old_symbol=a,new_symbol=b,effective_on=d,source_sha256='a'*64,source_csv_line=2)
 def case(self):return dict(symbol='NEW',old_isin='OLDISIN',new_isin='NEWISIN',previous_native_date='2015-01-05',new_native_date='2015-01-06')
 def segments(self):return [dict(observed_from='2014-01-01',observed_to='2015-01-05',raw_isin='OLDISIN'),dict(observed_from='2015-01-06',observed_to='2020-01-01',raw_isin='NEWISIN')]
 def event(self,day):return dict(raw_symbol='OLD',ex_date=day,unit_kinds=['split'],source_sha256='b'*64,source_row_number=7,raw_api_row=dict(subject='Split'))
 def test_dated_alias_chain_preserves_exact_provenance(self):
  edges=[self.edge('OLD','MID','2016-01-01'),self.edge('MID','NEW','2018-01-01')];p=dated_alias_paths(edges,'OLD','NEW','2015-01-06');self.assertEqual(len(p),1);self.assertEqual([e['source_csv_line'] for e in p[0]],[2,2])
 def test_old_label_on_or_after_effective_date_is_not_assigned(self):
  self.assertEqual(dated_alias_paths([self.edge('OLD','NEW','2015-01-06')],'OLD','NEW','2015-01-06'),[])
  self.assertEqual(dated_alias_paths([self.edge('OLD','NEW','2015-01-06')],'OLD','NEW','2015-01-07'),[])
 def test_cycles_and_backwards_dated_paths_do_not_qualify(self):
  edges=[self.edge('OLD','MID','2016-01-01'),self.edge('MID','OLD','2017-01-01')];self.assertEqual(dated_alias_paths(edges,'OLD','NEW','2015-01-06'),[])
  edges=[self.edge('OLD','MID','2018-01-01'),self.edge('MID','NEW','2016-01-01')];self.assertEqual(dated_alias_paths(edges,'OLD','NEW','2015-01-06'),[])
 def test_exact_interval_and_last_old_native_date_are_separate(self):
  r=reconcile_alias(self.case(),[self.event('2015-01-05'),self.event('2015-01-06')],[self.edge('OLD','NEW','2017-01-01')],self.segments());self.assertEqual(len(r['exact_interval_alias_candidates']),1);self.assertEqual(len(r['last_old_native_date_alias_candidates']),1);self.assertFalse(r['unit_relation_certified']);self.assertFalse(r['backtesting_admitted'])
 def test_dividend_does_not_prove_unit_boundary_and_mismatch_blocks_claim(self):
  e=self.event('2015-01-06');e['unit_kinds']=[];r=reconcile_alias(self.case(),[e],[self.edge('OLD','NEW','2017-01-01')],self.segments());self.assertEqual(r['classification'],'NO_QUALIFIED_DATED_ALIAS_EVENT')
  bad=self.segments();bad[0]['raw_isin']='WRONG';r=reconcile_alias(self.case(),[self.event('2015-01-06')],[self.edge('OLD','NEW','2017-01-01')],bad);self.assertFalse(r['native_boundary_context_matches']);self.assertEqual(r['classification'],'NO_QUALIFIED_DATED_ALIAS_EVENT')
 def test_reappearance_and_sidecar_mentions_remain_context_not_certification(self):
  seg=[dict(observed_from='2013-01-01',observed_to='2013-12-31',raw_isin='NEWISIN')]+self.segments();f=dict(symbols=['NEW'],body=b'OLDISIN NEWISIN',sha256='c'*64,frozen_path='/fixed',kind='identity_sidecar');r=reconcile_alias(self.case(),[],[],seg,[f]);self.assertTrue(r['new_isin_seen_in_earlier_native_segment']);self.assertEqual(len(r['existing_evidence_mentions']),1);self.assertFalse(r['unit_relation_certified'])

 def test_recycled_ticker_cannot_use_future_edge_before_reactivation(self):
  edges=[self.edge('OLD','OTHER','2010-01-01'),self.edge('OTHER','OLD','2019-01-01'),self.edge('OLD','NEW','2025-01-01')]
  self.assertEqual(dated_alias_paths(edges,'OLD','NEW','2015-01-06'),[])
  self.assertEqual(len(dated_alias_paths(edges,'OLD','NEW','2020-01-06')),1)

 def test_chain_cannot_skip_an_intervening_ticker_replacement(self):
  edges=[self.edge('OLD','MID','2016-01-01'),self.edge('MID','OTHER','2017-01-01'),self.edge('MID','NEW','2018-01-01')]
  self.assertEqual(dated_alias_paths(edges,'OLD','NEW','2015-01-06'),[])
