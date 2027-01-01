from pathlib import Path
import sys,unittest
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'))
from explore_reliance_price_patterns_v2 import event

def ss(closes):
 out=[]
 for i,c in enumerate(closes):
  p=out[-1] if out else None;out.append(dict(session=f'2024-01-{i+1:02d}',open=c,high=c+1,low=c-1,close=c,ohlc_valid=True,low_reliable=True,up_run=p['up_run']+1 if p and c>p['close'] else 0,down_run=p['down_run']+1 if p and c<p['close'] else 0))
 return out
class RawPriceEvents(unittest.TestCase):
 def test_gap_down_recovery_does_not_require_full_gap_fill(self):
  x=ss([100,98]);x[1]['open']=97;self.assertTrue(event(x,1,'GAP_DOWN_2_RECOVERED'));self.assertLess(x[1]['close'],x[0]['close'])
 def test_gap_up_fade(self):
  x=ss([100,101]);x[1]['open']=103;self.assertTrue(event(x,1,'GAP_UP_2_FADED'))
 def test_upper_quarter_close(self):
  x=ss([103]);x[0].update(open=100,high=104,low=99);self.assertTrue(event(x,0,'UP_BODY_2_UPPER_QUARTER'))
 def test_low_conflict_blocks_range_not_gap(self):
  x=ss([100,97]);x[1].update(open=97,low_reliable=False);self.assertIsNone(event(x,1,'DOWN_BODY_2_LOWER_QUARTER'));self.assertTrue(event(x,1,'GAP_DOWN_2'))
 def test_fresh_high_needs_prior_twenty_and_not_continuing_break(self):
  x=ss([100]*21+[105,106]);self.assertTrue(event(x,21,'FRESH_20_CLOSE_HIGH'));self.assertFalse(event(x,22,'FRESH_20_CLOSE_HIGH'));self.assertIsNone(event(x,20,'FRESH_20_CLOSE_HIGH'))
 def test_failed_high_open_below_close_back_inside(self):
  x=ss([100]*21);x[20].update(open=100,high=104,close=100.5);self.assertTrue(event(x,20,'FAILED_20_HIGH'));x[20]['close']=102;self.assertFalse(event(x,20,'FAILED_20_HIGH'))
 def test_five_streak_first_completion_only(self):
  x=ss([100,101,102,103,104,105,106]);self.assertTrue(event(x,5,'FIRST_5_UP'));self.assertFalse(event(x,6,'FIRST_5_UP'))
 def test_inside_direction_belongs_to_previous_day(self):
  x=ss([99,101,100]);x[1].update(high=104,low=98);self.assertTrue(event(x,2,'INSIDE_AFTER_UP'));self.assertFalse(event(x,2,'INSIDE_AFTER_DOWN'))
if __name__=='__main__':unittest.main()
