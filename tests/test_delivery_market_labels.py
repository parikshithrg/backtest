import unittest,sys,json
from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal as D
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.delivery_market_labels import build_labels,attach_label,volatility_label
POLICY=json.loads((Path(__file__).resolve().parents[1]/'config/research/delivery_regime_labels_v1.json').read_text())
def rows(values):return [dict(session=(date(2000,1,1)+timedelta(days=i)).isoformat(),close=str(v),all_version_closes_agree=True) for i,v in enumerate(values)]
class MarketLabelTests(unittest.TestCase):
 def test_warmup_requires_current_and_lagged200(self):
  r=rows(range(1,221));x=build_labels(r,POLICY);self.assertEqual(x[r[218]['session']]['trend'],'UNKNOWN');self.assertEqual(x[r[219]['session']]['trend'],'ABOVE_RISING_200');self.assertEqual(D(x[r[219]['session']]['sma200']),D('120.5'));self.assertEqual(D(x[r[219]['session']]['sma200_lag20']),D('100.5'))
 def test_falling_and_flat_equal_conventions(self):
  r=rows(range(300,80,-1));x=build_labels(r,POLICY);self.assertEqual(x[r[-1]['session']]['trend'],'NOT_ABOVE_NONRISING_200');r=rows([100]*220);x=build_labels(r,POLICY);self.assertEqual(x[r[-1]['session']]['trend'],'NOT_ABOVE_NONRISING_200');self.assertEqual(x[r[-1]['session']]['volatility'],'VOL_LE20')
 def test_volatility_cut_is_fixed_and_inclusive(self):
  self.assertEqual(volatility_label(D('.20')),'VOL_LE20');self.assertEqual(volatility_label(D('.20000001')),'VOL_GT20');self.assertEqual(volatility_label(None),'UNKNOWN')
 def test_future_append_cannot_change_past_labels(self):
  a=rows(range(100,350));b=a+rows([1,99999])
  b[-2]['session']='2001-01-01';b[-1]['session']='2001-01-02';x=build_labels(a,POLICY);y=build_labels(b,POLICY);self.assertEqual(x,{d:y[d] for d in x})
 def test_source_strictly_precedes_entry(self):
  with self.assertRaises(ValueError):attach_label('2024-01-01','2024-01-01',{})
  with self.assertRaises(ValueError):attach_label('2024-01-01','2024-01-02',{})
 def test_missing_exact_source_never_asof_fills(self):
  self.assertEqual(attach_label('2024-01-03','2024-01-02',{'2024-01-01':{}})['joint'],'UNKNOWN')
 def test_conflict_blocks_affected_window(self):
  r=rows(range(100,330));r[30]['all_version_closes_agree']=False;x=build_labels(r,POLICY);self.assertEqual(x[r[219]['session']]['trend'],'UNKNOWN')
 def test_invalid_or_duplicate_source_fails(self):
  with self.assertRaises(ValueError):build_labels(rows([100,0]),POLICY)
  r=rows([100,101]);r[1]['session']=r[0]['session']
  with self.assertRaises(ValueError):build_labels(r,POLICY)
 def test_volatile_path_has_high_volatility(self):
  r=rows([100 if i%2 else 110 for i in range(220)]);x=build_labels(r,POLICY);self.assertEqual(x[r[-1]['session']]['volatility'],'VOL_GT20')
if __name__=='__main__':unittest.main()
