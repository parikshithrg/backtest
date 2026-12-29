from pathlib import Path
from datetime import date,timedelta
from decimal import Decimal as D
import unittest,tempfile
from test_universe_runner import packet_fixture
from backtests.exploratory_runner import prepare_episode,run_episode
from backtests.execution_scenarios import ObservedSessions
from backtests.shared_capital import simulate_instruments


def instrument(prices=None,*,training_pf='2',buy_index=51,exit_index=None,n=70):
    days=ObservedSessions([(date(2016,1,1)+timedelta(days=i)).isoformat() for i in range(n)])
    rows={}
    for i,day in enumerate(days):
        p=(prices or {}).get(i,dict(open='100',high='101',low='99',close='100',volume='1000000'))
        rows[day]=dict(session=day,episode_id='EP1',index=i,dates=days,values=p,action='BUY' if i==buy_index else 'EXIT' if i==exit_index else None,gate=dict(state='BULLISH',source_session=days[max(0,i-1)]),events=[],prior_values=rows[days[i-1]]['values'] if i else None)
    return dict(observations=rows,boundaries=set(),training_pf=training_pf)

class SharedCapitalTests(unittest.TestCase):
    def test_same_open_priority_and_cash_rejection(self):
        a={s:instrument(training_pf=str(6-i)) for i,s in enumerate('ABCDE')}
        r=simulate_instruments(a,'filtered','CENTRAL','STOP_FIRST','DEVELOPMENT_PF_DESC')
        buys=[f['symbol'] for f in r['fills'] if f['side']=='buy']
        self.assertEqual(buys[:3],['A','B','C']);self.assertNotIn('E',buys);self.assertTrue(any(x['reason']=='INSUFFICIENT_SHARED_SPENDABLE_CASH' for x in r['rejections']))
        self.assertTrue(all(D(m['spendable'])>=0 and m['occupied_slots']<=4 for m in r['marks']))
    def test_intraday_sale_cannot_free_slot_at_same_open(self):
        stocks={s:instrument(buy_index=51 if s!='E' else 52) for s in 'ABCDE'}
        # First4 buy one fewer quantity at a largeprice such that fourfit100k.
        for v in stocks.values():
            for r in v['observations'].values():r['values'].update(open='1000',high='1001',low='999',close='1000')
        day=sorted(stocks['A']['observations'])[52];stocks['A']['observations'][day]['values']['high']='1120'
        r=simulate_instruments(stocks,'filtered','LIGHT','TARGET_FIRST','ALPHABETICAL')
        self.assertEqual(len([f for f in r['fills'] if f['side']=='buy']),4)
        self.assertTrue(any(x['symbol']=='E' and x['reason']=='MAX_SHARED_POSITIONS' for x in r['rejections']))
    def test_boundary_locks_claim_without_free_cash_or_reentry(self):
        v=instrument();days=sorted(v['observations']);v['boundaries']={days[55]}
        for i in range(55,len(days)):v['observations'][days[i]]['episode_id']='EP2'
        v['observations'][days[56]]['action']='BUY'
        r=simulate_instruments({'A':v},'filtered','LIGHT','STOP_FIRST','ALPHABETICAL')
        self.assertEqual(len(r['locked_claims']),1);self.assertEqual(len(r['trades']),0);self.assertEqual(len(r['fills']),1)
        self.assertGreater(D(r['ending_locked_claim_mark']),0);self.assertEqual(r['locked_claims'][0]['cash_released'],'0')
    def test_exit_not_blocked_by_regime(self):
        v=instrument(exit_index=55);days=sorted(v['observations'])
        for i in range(52,len(days)):v['observations'][days[i]]['gate']['state']='NOT_BULLISH'
        r=simulate_instruments({'A':v},'filtered','LIGHT','STOP_FIRST','ALPHABETICAL');self.assertEqual(len(r['trades']),1);self.assertEqual(r['trades'][0]['exit']['reason'],'SMA_sticky_exit')
    def test_cash_credit_crosses_episode_on_retained_clock(self):
        v=instrument(exit_index=55);days=sorted(v['observations']);credit=ObservedSessions(days)
        for i,d in enumerate(days):v['observations'][d].update(credit_dates=credit,credit_index=i)
        # Sell before a new episode starts; local oldepisode dateclock ends
        # before its5-credit delay, but concatenated retained clock continues.
        short=ObservedSessions(days[:57]);new=ObservedSessions(days[57:])
        for i,d in enumerate(days):
            if i<57:v['observations'][d]['dates']=short
            else:v['observations'][d].update(episode_id='EP2',dates=new,index=i-57)
        v['boundaries']={days[57]}
        r=simulate_instruments({'A':v},'filtered','CENTRAL','STOP_FIRST','ALPHABETICAL')
        self.assertEqual(r['cash_release_history'][0]['due_session'],days[60]);self.assertEqual(r['marks'][60]['spendable'],r['marks'][60]['cash'])
    def test_reverse_priority_changes_actual_admission(self):
        stocks={s:instrument() for s in 'ABCDE'}
        a=simulate_instruments(stocks,'filtered','CENTRAL','STOP_FIRST','ALPHABETICAL')
        b=simulate_instruments(stocks,'filtered','CENTRAL','STOP_FIRST','REVERSE_ALPHABETICAL')
        self.assertEqual(a['fills'][0]['symbol'],'A');self.assertEqual(b['fills'][0]['symbol'],'E')
        self.assertNotEqual([f['symbol'] for f in a['fills']],[f['symbol'] for f in b['fills']])
    def test_integer_unit_event_preserves_economic_mark(self):
        v=instrument();days=sorted(v['observations'])
        for i in range(55,len(days)):v['observations'][days[i]]['values'].update(open='50',high='50.5',low='49.5',close='50')
        v['observations'][days[55]]['events']=[dict(event_id='S2',multiplier=2)]
        r=simulate_instruments({'A':v},'filtered','LIGHT','STOP_FIRST','ALPHABETICAL')
        self.assertEqual(r['marks'][54]['equity'],r['marks'][55]['equity'])
        self.assertEqual(r['marks'][55]['position_marks']['A']['quantity'],2*r['fills'][0]['quantity']);self.assertEqual(len(r['trades']),0)
    def test_single_stock_matches_kernel_all_bullish(self):
        with tempfile.TemporaryDirectory() as tmp:e=packet_fixture(Path(tmp))|dict(episode_id='X')
        # Move dates to2016 without changing values/actions.
        for i,r in enumerate(e['rows']):r['session']=(date(2016,1,1)+timedelta(days=i)).isoformat()
        e['window']=[e['rows'][0]['session'],e['rows'][-1]['session']];b,a=prepare_episode(e);days=ObservedSessions([r['session'] for r in e['rows']]);obs={}
        for i,row in enumerate(e['rows']):obs[row['session']]=dict(session=row['session'],episode_id='X',index=i,dates=days,values=row['native_values'],action=a[i],gate=dict(state='BULLISH',source_session=days[max(0,i-1)]),events=[],prior_values=e['rows'][i-1]['native_values'] if i else None)
        shared=simulate_instruments({'TEST:X':dict(observations=obs,boundaries=set(),training_pf='2')},'filtered','LIGHT','STOP_FIRST','ALPHABETICAL');old=run_episode('TEST:X',e)['paths']['LIGHT_STOP_FIRST_NATIVE']
        self.assertEqual(shared['trades'][0]['net_pnl'],old['trades'][0]['net_pnl']);self.assertEqual(shared['ending_equity'],str(D(100000)+sum(D(t['net_pnl']) for t in old['trades'])))
