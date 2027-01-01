import unittest,sys
from pathlib import Path
from datetime import date,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.sector_index_study import build_sector_states,sector_admission

def rows(values):return [dict(session=(date(2000,1,1)+timedelta(days=i)).isoformat(),close=str(v),conflicted=False) for i,v in enumerate(values)]
def gate(state='ABOVE200',ret='.05'):
 return {'2024-01-31':dict(source_session='2024-01-31',state=state,reason='EXACT_SOURCE_OBSERVED_WINDOW',close='110',sma200='100',slope_state='RISING',return_start='2024-01-01',sector_return20=ret)}
def stock(a=100,b=110):return {'2024-01-01':{'research_price':{'close':str(a)}},'2024-01-31':{'research_price':{'close':str(b)}}}
class SectorIndexTests(unittest.TestCase):
 def test_200_warmup_and_exact_above(self):
  rs=rows(range(1,221));x=build_sector_states(rs);self.assertEqual(x[rs[198]['session']]['state'],'UNKNOWN');self.assertEqual(x[rs[199]['session']]['state'],'ABOVE200');self.assertEqual(x[rs[219]['session']]['slope_state'],'RISING')
 def test_equal_is_not_above(self):
  rs=rows([100]*200);x=build_sector_states(rs);self.assertEqual(x[rs[-1]['session']]['state'],'NOT_ABOVE200')
 def test_conflict_blocks_entire_200window(self):
  rs=rows(range(1,221));rs[100]['conflicted']=True;x=build_sector_states(rs);self.assertEqual(x[rs[-1]['session']]['state'],'UNKNOWN')
 def test_future_append_does_not_change_prior_state(self):
  rs=rows(range(1,241));x=build_sector_states(rs[:220]);y=build_sector_states(rs);self.assertEqual(x,{k:y[k] for k in x})
 def test_sector_gate_not_nifty_gate(self):
  r=sector_admission('2024-01-31',stock(),gate(),'NIFTY IT','Information Technology');self.assertTrue(r['setup']);self.assertTrue(r['reference']);self.assertNotIn('market_state',r)
 def test_below_sector_allows_control_only(self):
  r=sector_admission('2024-01-31',stock(),gate('NOT_ABOVE200'),'NIFTY IT','Information Technology');self.assertTrue(r['reference']);self.assertFalse(r['setup'])
 def test_leadership_equality_does_not_qualify(self):
  r=sector_admission('2024-01-31',stock(),gate(ret='.10'),'NIFTY IT','Information Technology');self.assertFalse(r['reference']);self.assertFalse(r['setup'])
 def test_no_asof_or_cross_episode_stock_endpoint(self):
  r=sector_admission('2024-02-01',stock(),gate(),'NIFTY IT','Information Technology');self.assertFalse(r['setup']);self.assertEqual(r['reason'],'EXACT_SECTOR_SESSION_MISSING');r=sector_admission('2024-01-31',{},gate(),'NIFTY IT','Information Technology');self.assertEqual(r['reason'],'STOCK_SECTOR_ENDPOINTS_NOT_IN_SAME_EPISODE')
 def test_unmapped_never_falls_back_to_market(self):
  r=sector_admission('2024-01-31',stock(),gate(),None,'Textiles');self.assertFalse(r['setup']);self.assertEqual(r['reason'],'UNMAPPED_INDUSTRY')
if __name__=='__main__':unittest.main()
