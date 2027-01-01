from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.stock_selection_repeatability import eligible,matched_draws

def record(s,y=2020,sec='A',n=5,chosen=False,claims=0):
 return dict(symbol=s,selection_year=y,sector=sec,training_closed_trades=n,known_prior_boundary_claims=claims,selected=chosen)
class RepeatabilityTests(unittest.TestCase):
 def setUp(self):self.rows=[record('a',chosen=True),record('b'),record('c'),record('d',sec='B',chosen=True),record('e',sec='B'),record('f',n=4),record('g',claims=1)]
 def test_eligibility_does_not_require_profitable_pf(self):
  r=record('x');r['training_PF']='0.1';self.assertTrue(eligible(r))
 def test_claim_and_sample_limits(self):
  self.assertFalse(eligible(record('x',n=4)));self.assertFalse(eligible(record('x',claims=1)))
 def test_exact_counts_and_membership_each_cell(self):
  gs,c=matched_draws(self.rows,199,123)
  self.assertEqual(len(gs),199)
  for chosen in gs.values():
   self.assertEqual(len(chosen),2);self.assertEqual(len({s for s,y in chosen}&{'a','b','c'}),1);self.assertEqual(len({s for s,y in chosen}&{'d','e'}),1)
 def test_reproducible_under_reordered_input(self):self.assertEqual(matched_draws(self.rows,199,123),matched_draws(self.rows[::-1],199,123))
 def test_later_results_cannot_affect_draw(self):
  extra=[dict(r,future_PF='999',future_claim='2099',future_return='-999') for r in self.rows];self.assertEqual(matched_draws(self.rows,199,123),matched_draws(extra,199,123))
 def test_selected_stocks_remain_in_random_pool(self):
  gs,_=matched_draws(self.rows,199,123);self.assertTrue(any(('a',2020) in s for s in gs.values()))
 def test_zero_and_saturated_cells(self):
  gs,cs=matched_draws([record('a',chosen=True),record('b',sec='B')],5,1)
  self.assertTrue(all(x=={('a',2020)} for x in gs.values()));self.assertTrue(cs[0]['saturated'])
 def test_sectors_and_years_do_not_cross(self):
  rr=self.rows+[record('a',y=2021,chosen=True),record('h',y=2021)]
  gs,_=matched_draws(rr,10,123)
  self.assertTrue(all(sum(y==2021 for s,y in x)==1 and sum(y==2020 for s,y in x)==2 for x in gs.values()))
if __name__=='__main__':unittest.main()
