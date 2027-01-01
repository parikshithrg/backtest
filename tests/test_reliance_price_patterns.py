from pathlib import Path
import sys,unittest
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from explore_reliance_prices import make_segments,matches,drawdowns
class PriceOnlyKnownAnswers(unittest.TestCase):
 def test_bonus_is_not_half_price_crash(self):
  s=make_segments([dict(session=d,close=p) for d,p in [('2009-11-25',100),('2009-11-26',50),('2009-11-27',51)]])[0]
  self.assertEqual(s[1]['daily_return_pct'],0);self.assertAlmostEqual(s[2]['daily_return_pct'],2)
 def test_unknown_event_starts_new_segment(self):
  a=make_segments([dict(session=d,close=p) for d,p in [('2023-07-19',100),('2023-07-20',80),('2023-07-21',84)]])
  self.assertEqual(len(a),2);self.assertIsNone(a[1][0]['daily_return_pct']);self.assertAlmostEqual(a[1][1]['daily_return_pct'],5)
 def test_streak_uses_first_three_only(self):
  ps=[100,101,100,101,100,99,98,97,96];s=make_segments([dict(session=f'2024-01-{i+1:02d}',close=p) for i,p in enumerate(ps)])[0]
  self.assertTrue(matches(s,6,'THREE_DOWN_CLOSES'));self.assertFalse(matches(s,7,'THREE_DOWN_CLOSES'))
 def test_drawdown_recovery(self):
  s=make_segments([dict(session=f'2024-01-{i+1:02d}',close=p) for i,p in enumerate([100,110,55,90,110,100])]);r=drawdowns(s)[0]
  self.assertEqual(r['peak_date'],'2024-01-02');self.assertEqual(r['trough_date'],'2024-01-03');self.assertEqual(r['peak_to_trough_pct'],-50);self.assertEqual(r['recovery_date'],'2024-01-05')
if __name__=='__main__':unittest.main()
