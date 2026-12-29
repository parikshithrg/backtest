from copy import deepcopy
from datetime import date,timedelta
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path
import gzip,json,tempfile,unittest
from backtests.baseline_admission import FeatureBar
from backtests.mean_reversion import rsi_values,signal_actions,prepared_episodes,calculate_book,worker,expectancy
from backtests.backtest_service import gzip_write,sha

ROOT=Path(__file__).resolve().parents[1]
def policy():return json.loads((ROOT/'config/research/mean_reversion_rsi2_v1.json').read_text())
def features(closes):return tuple(FeatureBar((date(2019,1,1)+timedelta(days=i)).isoformat(),Fraction(D(str(p)))) for i,p in enumerate(closes))
def packet():
    closes=list(range(100,301))+[290,300]+[300]*8;fs=features(closes);rows=[]
    for i,(b,c) in enumerate(zip(fs,closes)):
        op=D(290) if i==202 else D(c)
        rows.append(dict(session=b.session,source_sha256=f'{i+1:064x}',native_values=dict(open=str(op),high=str(max(op,D(c))*D('1.002')),low=str(min(op,D(c))*D('.998')),close=str(c),volume='1000000')))
    ep=dict(episode_id='SYNTHETIC',rows=rows,events=[],low_variants={'NATIVE':{}})
    return dict(symbol='ALPHA',status='SYNTHETIC',flags=['SYNTHETIC_IMPLEMENTATION_TEST'],episodes=[ep])

class MeanReversionTests(unittest.TestCase):
    def test_wilder_seed_and_smoothing_known_values(self):
        r=rsi_values([100,110,100,90,100]);self.assertEqual(r[:2],(None,None));self.assertEqual(r[2:],(D(50),D(25),D('62.5')))
    def test_flat_and_unidirectional_prices_are_defined(self):
        self.assertEqual(rsi_values([100]*5)[2:],(D(50),)*3)
        self.assertEqual(rsi_values([1,2,3,4])[2:],(D(100),D(100)))
        self.assertEqual(rsi_values([4,3,2,1])[2:],(D(0),D(0)))
    def test_invalid_inputs_and_unapproved_period_refused(self):
        for prices in ([1,0,2],[1,'NaN',2],[1,-2,3]):
            with self.assertRaises(ValueError):rsi_values(prices)
        with self.assertRaises(ValueError):rsi_values([1,2,3],3)
    def test_next_session_entry_and_mean_exit(self):
        p=packet();b,s=prepared_episodes(p,policy());actions=b[0][2]
        self.assertEqual(actions[201], 'EXIT')  # Previous rising close gives exit, no position yet.
        self.assertEqual(actions[202],'BUY');self.assertEqual(actions[203],'EXIT')
        buy=next(r for r in s if r['action']=='BUY');self.assertLess(buy['source_session'],buy['order_session']);self.assertEqual(buy['completed_closes'],202)
    def test_warmup_and_downtrend_block_entries(self):
        a,_=signal_actions(features(range(100,300)),policy()['strategy']);self.assertTrue(all(x is None for x in a))
        a,_=signal_actions(features(list(range(100,301))+[50,40,40]),policy()['strategy']);self.assertNotIn('BUY',a)
    def test_future_prices_do_not_change_earlier_decisions(self):
        fs=list(features(list(range(100,301))+[290,300]+[300]*8));a,_=signal_actions(fs,policy()['strategy']);fs[-1]=FeatureBar(fs[-1].session,Fraction(999999));b,_=signal_actions(fs,policy()['strategy']);self.assertEqual(a[:-1],b[:-1])
    def test_episode_reset_does_not_borrow_prior_indicator_history(self):
        p=packet();ep=p['episodes'][0];p['episodes']=[dict(ep,episode_id='A',rows=ep['rows'][:150]),dict(ep,episode_id='B',rows=ep['rows'][150:])]
        prepared,_=prepared_episodes(p,policy());self.assertTrue(all(action is None for _,_,aa in prepared for action in aa))
    def test_selected_book_is_resimulated_and_exits_have_strategy_provenance(self):
        p=packet();prepared,_=prepared_episodes(p,policy());shadow=calculate_book('ALPHA',prepared,policy());selected=calculate_book('ALPHA',prepared,policy(),{'2019':False});path='CENTRAL_STOP_FIRST_NATIVE'
        self.assertEqual(len(shadow[0]['paths'][path]['trades']),1)
        trade=shadow[0]['paths'][path]['trades'][0];self.assertEqual(trade['exit']['reason'],'MEAN_REVERSION_STICKY_EXIT');self.assertEqual(trade['exit']['execution_adapter_reason'],'SMA_sticky_exit')
        self.assertEqual(selected[0]['paths'][path]['trades'],[]);self.assertIsNone(selected[0]['paths'][path]['ending_position']);json.dumps(shadow)
    def test_worker_publishes_json_safe_metrics_and_is_reusable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);p=packet();gzip_write(root/'packet.gz',p);entry=dict(path='packet.gz',sha256=sha(root/'packet.gz'));r=worker(root,root/'run','ALPHA',entry,policy(),'a'*64);self.assertEqual(r['state'],'COMPLETE');again=worker(root,root/'run','ALPHA',entry,policy(),'a'*64);self.assertEqual(r,again)
            result=json.loads(gzip.decompress((root/'run/stocks/ALPHA.json.gz').read_bytes()));self.assertEqual(result['stock_rows'][0]['closed_trades'],1);self.assertEqual(len(result['selection_rows']),11)
    def test_expectancy_uses_initial_rupee_stop_risk(self):
        t=dict(net_pnl='50',entry=dict(quantity=10,price='100',stop='95'),holding_observations=2)
        self.assertEqual(expectancy([t])['net_expectancy_R'],'1');self.assertEqual(expectancy([])['net_expectancy_R'],'')
