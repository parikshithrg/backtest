from copy import deepcopy
from datetime import date,timedelta
from decimal import Decimal as D
from pathlib import Path
import json,tempfile,unittest
from test_universe_runner import packet_fixture
from backtests.four_arm_trend import peer_returns,sector_gate,allowed,filter_actions,annual_selection,boundary_claims,calculate_book
from backtests.backtest_runtime import prepare_episode,run_independent

class FourArmTests(unittest.TestCase):
    def data(self):
        dates=[(date(2020,1,1)+timedelta(days=i)).isoformat() for i in range(30)]
        rows=[dict(session=d,research_price=dict(session=d,close=str(100+i))) for i,d in enumerate(dates)]
        return dates,dict(episodes=[dict(episode_id='ONE',rows=rows)])
    def test_exact_endpoints_do_not_cross_episode_or_fill_missing_dates(self):
        dates,p=self.data();self.assertEqual(peer_returns(p,dates)[dates[20]]['start'],dates[0])
        p['episodes'][0]['rows'].pop(0);self.assertNotIn(dates[20],peer_returns(p,dates))
        dates,p=self.data();p['episodes']=[dict(episode_id='A',rows=p['episodes'][0]['rows'][:15]),dict(episode_id='B',rows=p['episodes'][0]['rows'][15:])]
        self.assertEqual(peer_returns(p,dates),{})
    def test_future_prices_do_not_change_previous_features(self):
        dates,p=self.data();old=peer_returns(p,dates);p['episodes'][0]['rows'][-1]['research_price']['close']='999999'
        new=peer_returns(p,dates);self.assertEqual({d:v for d,v in old.items() if d<dates[-1]},{d:v for d,v in new.items() if d<dates[-1]})
    def test_leave_one_out_prevents_own_return_from_creating_sector_leadership(self):
        a=sector_gate('0.41',4,'0.2',4,'0.05');b=sector_gate('9.21',4,'9',4,'0.05')
        self.assertEqual(a['return_mean'],b['return_mean']);self.assertEqual(a['state'],'LEADING');self.assertEqual(a['peers'],3)
    def test_missing_coverage_is_unknown_and_equality_is_not_leadership(self):
        self.assertEqual(sector_gate('1',3,'0',4,'0')['state'],'UNKNOWN')
        self.assertEqual(sector_gate('0.15',3,None,4,'0.05')['state'],'NOT_LEADING')
        self.assertEqual(sector_gate('1',3,None,30,'0')['state'],'UNKNOWN')
    def test_common_coverage_and_four_arm_truth_table(self):
        g=dict(market_state='NOT_BULLISH',sector=dict(state='LEADING'))
        self.assertEqual([allowed(a,g) for a in ['BASELINE','MARKET','SECTOR','BOTH']],[True,False,True,False])
        g['sector']['state']='UNKNOWN';self.assertFalse(any(allowed(a,g) for a in ['BASELINE','MARKET','SECTOR','BOTH']))
    def test_gate_or_deselection_never_suppresses_exit(self):
        g={'a':dict(market_state='UNKNOWN',sector=dict(state='UNKNOWN'))}
        self.assertEqual(filter_actions(['BUY','EXIT',None],['a','b','c'],g,'BOTH',{}),(None,'EXIT',None))
    def test_selection_requires_closed_before_cutoff_and_rejects_known_claim(self):
        policy=dict(first_year=2016,last_year=2017,minimum_closed_trades=20)
        trades=[dict(entry=dict(session='2010-01-01'),exit=dict(session='2015-12-31'),net_pnl='1') for _ in range(20)]
        trades.append(dict(entry=dict(session='2015-01-01'),exit=dict(session='2016-01-01'),net_pnl='-100'))
        rows=annual_selection(trades,[dict(known_on='2016-07-01')],policy)
        self.assertTrue(rows[0]['selected']);self.assertEqual(rows[0]['training_closed_trades'],20)
        self.assertFalse(rows[1]['selected']);self.assertEqual(rows[1]['reason'],'UNRESOLVED_PRIOR_EPISODE_POSITION')
    def test_future_outcomes_cannot_change_earlier_selection(self):
        p=dict(first_year=2016,last_year=2016,minimum_closed_trades=20)
        trades=[dict(entry=dict(session='2010-01-01'),exit=dict(session='2015-12-31'),net_pnl='1') for _ in range(20)]
        old=annual_selection(trades,[],p);trades.append(dict(entry=dict(session='2016-01-01'),exit=dict(session='2016-02-01'),net_pnl='-999999'))
        self.assertEqual(old,annual_selection(trades,[],p))
    def test_boundary_is_not_known_early_and_terminal_open_is_not_a_claim(self):
        position=dict(entry={},quantity=1);path='P'
        eps=[dict(episode_id='A',window=['2010-01-01','2015-12-31'],paths={path:dict(ending_position=position)}),dict(episode_id='B',window=['2016-01-04','2020-01-01'],paths={path:dict(ending_position=position)})]
        self.assertEqual(boundary_claims(eps,{},path,'2015-12-31'),[])
        claims=boundary_claims(eps,{},path,'2020-01-01');self.assertEqual(len(claims),1);self.assertEqual(claims[0]['known_on'],'2016-01-04')
    def test_all_known_gates_match_old_engine_and_selection_actually_resimulates(self):
        with tempfile.TemporaryDirectory() as tmp:ep=packet_fixture(Path(tmp))
        ep['episode_id']='FIXTURE';packet=dict(symbol='ALPHA',episodes=[ep])
        config=dict(start='2000-01-01',end='2026-12-24',fast=20,slow=50,initial_cash='100000',allocation_notional='25000',stop_fraction='0.05',target_fraction='0.1',regime='NONE',costs=['CENTRAL'],branches=['STOP_FIRST'])
        b,a=prepare_episode(ep,config);g={bar.session:dict(source_session=b.market[i-1].session,market_state='BULLISH',sector=dict(state='LEADING')) for i,(bar,action) in enumerate(zip(b.market,a)) if action=='BUY'};prepared=[(ep,b,a,g)]
        new=calculate_book('ALPHA',prepared,packet,'BOTH',config);old=run_independent('ALPHA',packet,config)['episodes']
        json.dumps(new)  # Published metrics must be JSON-safe, like the sealed backend.
        for k,v in old[0]['paths']['CENTRAL_STOP_FIRST_NATIVE'].items():self.assertEqual(new[0]['paths']['CENTRAL_STOP_FIRST_NATIVE'][k],v)
        selected=calculate_book('ALPHA',prepared,packet,'BOTH',config,{'2019':False})
        self.assertEqual(selected[0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['trades'],[]);self.assertEqual(selected[0]['paths']['CENTRAL_STOP_FIRST_NATIVE']['ending_position'],None)

