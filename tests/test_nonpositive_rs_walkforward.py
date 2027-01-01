from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.nonpositive_rs_walkforward import training_selection,admission_for_book
from backtests.delivery_leadership_study import gate_actions

def trade(p,entry='2018-01-01',exit='2018-03-01'):return {'entry':{'session':entry},'exit':{'session':exit},'net_pnl':str(p)}
def past():return [trade(p) for p in [200,-100,200,-100,200]]
class WalkforwardTests(unittest.TestCase):
 def test_future_exit_cannot_train_even_if_entry_is_earlier(self):
  a=training_selection(past(),[],2020,5);b=training_selection(past()+[trade(999999,'2019-12-01','2020-01-01')],[],2020,5);self.assertEqual(a,b)
 def test_future_outcomes_and_future_claims_cannot_change_selection(self):
  a=training_selection(past(),[],2020,5);b=training_selection(past()+[trade(-99999,'2020-02-01','2021-01-01')],[{'known_on':'2021-01-01'}],2020,5);self.assertEqual(a,b);self.assertTrue(a['selected'])
 def test_known_prior_claim_blocks_only_after_known_date(self):
  self.assertFalse(training_selection(past(),[{'known_on':'2019-12-31'}],2020,5)['selected']);self.assertTrue(training_selection(past(),[{'known_on':'2020-01-01'}],2020,5)['selected'])
 def test_pf_must_be_strictly_greater_than_one(self):
  self.assertFalse(training_selection([trade(x) for x in [100,100,100,-150,-150]],[],2020,5)['selected'])
 def test_strict_reference_does_not_silently_lower_minimum(self):
  self.assertTrue(training_selection(past(),[],2020,5)['selected']);self.assertFalse(training_selection(past(),[],2020,20)['selected'])
 def test_single_best_winner_flag_does_not_reselect(self):
  r=training_selection([trade(x) for x in [1000,-100,-100,-100,-100]],[],2020,5);self.assertTrue(r['selected']);self.assertFalse(r['training_positive_after_best_omitted'])
 def test_no_losses_are_flagged_not_invented_finite_pf(self):
  r=training_selection([trade(100)]*5,[],2020,5);self.assertEqual(r['training_PF'],'INF');self.assertTrue(r['training_no_closed_losses'])
 def test_no_entries_before_first_selection_year(self):
  g=dict(setup=True,source_session='2015-12-30');r=admission_for_book(g,'2015-12-31',{},'SELECTED5');self.assertFalse(r['setup']);self.assertTrue(r['reference'])
 def test_deselection_does_not_create_forced_exit_or_change_existing_exit(self):
  dates=['2020-12-31','2021-01-04','2021-01-05'];g=dict(setup=True,source_session='2020-12-30');record=dict(selected=True,cutoff='2020-01-01',training_closed_trades=5,training_PF='2');ad={dates[0]:admission_for_book(g,dates[0],{2020:record},'SELECTED5')};self.assertEqual(gate_actions(('BUY',None,'EXIT'),dates,ad,'SETUP'),('BUY',None,'EXIT'))
 def test_underlying_setup_cannot_be_relaxed_by_stock_selection(self):
  g=dict(setup=False,source_session='2019-12-31');r=admission_for_book(g,'2020-01-02',{2020:dict(selected=True,cutoff='2020-01-01',training_closed_trades=5,training_PF='2')},'SELECTED5');self.assertFalse(r['setup'])
if __name__=='__main__':unittest.main()
