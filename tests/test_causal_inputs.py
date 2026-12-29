"""Synthetic availability/leakage fixtures; no trading signals."""
import copy
from datetime import date,timedelta
import unittest
from backtests.causal_inputs import POLICY,prepare_causal_inputs,event_fingerprint

class CausalInputTests(unittest.TestCase):
    def setUp(self):
        start=date(2020,1,1)
        self.rows=[dict(session=(start+timedelta(days=i)).isoformat(),close=str(100+i),source_sha256=f'{i+1:064x}') for i in range(65)]
        self.events=[dict(event_id='bonus',effective_on=self.rows[30]['session'],new_units_per_old_unit=dict(numerator=2,denominator=1))]
        self.price={r['session']:self.proof('PRICE_SOURCE_VERSION',r['source_sha256'],r['session']) for r in self.rows}
        self.action={'bonus':self.proof('UNIT_EVENT_TERMS',event_fingerprint(self.events[0]),self.rows[29]['session'])}

    def proof(self,kind,target,known):
        return dict(kind=kind,target_sha256=target,known_on=known,historically_verified=True,references=[dict(source_sha256='a'*64,locator='synthetic publication proof')])

    def run_case(self,rows=None,events=None,price=None,action=None):
        return prepare_causal_inputs(copy.deepcopy(self.rows if rows is None else rows),copy.deepcopy(self.events if events is None else events),price_availability=copy.deepcopy(self.price if price is None else price),event_availability=copy.deepcopy(self.action if action is None else action),policy=copy.deepcopy(POLICY))

    def test_known_readiness_and_warmup(self):
        r=self.run_case();self.assertEqual(r['strict_ready'],15);self.assertEqual(r['conditional_ready'],15)
        self.assertEqual(r['rows'][50]['last_source_index'],49);self.assertEqual(r['rows'][50]['usable_prior_observations'],50)
        self.assertEqual(r['rows'][50]['strict_last_forward_close'],dict(numerator=298,denominator=1))

    def test_unknown_remains_conditional(self):
        r=self.run_case(price={},action={});self.assertEqual(r['strict_ready'],0);self.assertEqual(r['conditional_ready'],15)
        self.assertFalse(r['historical_information_certified']);self.assertIsNone(r['rows'][50]['strict_last_forward_close'])

    def test_no_same_decision_bar(self):
        rows=copy.deepcopy(self.rows);rows[50]['close']='999999'
        self.assertEqual(self.run_case()['rows'][:51],self.run_case(rows=rows)['rows'][:51])
        self.assertNotEqual(self.run_case()['rows'][51],self.run_case(rows=rows)['rows'][51])

    def test_future_prices_do_not_change_prefix(self):
        rows=copy.deepcopy(self.rows)
        for row in rows[55:]:row['close']='1'
        self.assertEqual(self.run_case()['rows'][:56],self.run_case(rows=rows)['rows'][:56])

    def test_future_event_never_back_adjusts_prefix(self):
        future=dict(event_id='later',effective_on=self.rows[60]['session'],new_units_per_old_unit=dict(numerator=3,denominator=1))
        action=copy.deepcopy(self.action);action['later']=self.proof('UNIT_EVENT_TERMS',event_fingerprint(future),self.rows[59]['session'])
        self.assertEqual(self.run_case()['rows'][:61],self.run_case(events=self.events+[future],action=action)['rows'][:61])

    def test_exact_prefix_truncation(self):
        for n in [20,31,50,51,60]:
            rows=self.rows[:n];es=[e for e in self.events if e['effective_on']<=rows[-1]['session']]
            p={r['session']:self.price[r['session']] for r in rows};a={e['event_id']:self.action[e['event_id']] for e in es}
            self.assertEqual(self.run_case(rows=rows,events=es,price=p,action=a)['rows'],self.run_case()['rows'][:n])

    def test_weekends_and_irregular_dates_not_padded(self):
        rows=copy.deepcopy(self.rows)
        for i,row in enumerate(rows):row['session']=(date(2020,1,1)+timedelta(days=i*3)).isoformat()
        r=self.run_case(rows=rows,events=[],price={},action={})
        self.assertEqual(r['conditional_ready'],15);self.assertEqual(r['rows'][50]['source_window_start'],rows[0]['session'])

    def test_same_day_price_publication_refused_preopen(self):
        p=copy.deepcopy(self.price);p[self.rows[49]['session']]['known_on']=self.rows[50]['session']
        r=self.run_case(price=p);self.assertEqual(r['rows'][50]['strict_state'],'REVIEW');self.assertEqual(r['rows'][50]['conditional_state'],'NOT_READY')
        self.assertEqual(r['rows'][51]['strict_state'],'READY')

    def test_later_action_blocks_model_too(self):
        a=copy.deepcopy(self.action);a['bonus']['known_on']=self.rows[60]['session'];r=self.run_case(action=a)
        self.assertEqual(r['rows'][59]['conditional_state'],'NOT_READY');self.assertEqual(r['rows'][60]['strict_state'],'REVIEW');self.assertEqual(r['rows'][61]['strict_state'],'READY')

    def test_unknown_action_never_assumed_strict(self):
        r=self.run_case(action={});self.assertEqual(r['strict_ready'],0);self.assertEqual(r['conditional_ready'],15)

    def test_mismatched_price_source_refused(self):
        p=copy.deepcopy(self.price);p[self.rows[0]['session']]['target_sha256']='f'*64
        with self.assertRaises(ValueError):self.run_case(price=p)

    def test_changed_action_terms_require_matching_receipt(self):
        es=copy.deepcopy(self.events);es[0]['new_units_per_old_unit']['numerator']=3
        with self.assertRaises(ValueError):self.run_case(events=es)

    def test_price_known_before_observation_refused(self):
        p=copy.deepcopy(self.price);p[self.rows[2]['session']]['known_on']=self.rows[1]['session']
        with self.assertRaises(ValueError):self.run_case(price=p)

    def test_unverified_or_unreferenced_availability_refused(self):
        for field,value in [('historically_verified',False),('references',[])]:
            p=copy.deepcopy(self.price);p[self.rows[0]['session']][field]=value
            with self.assertRaises(ValueError):self.run_case(price=p)

    def test_missing_effective_event_bar_refused(self):
        rows=self.rows[:30]+self.rows[31:];p={r['session']:self.price[r['session']] for r in rows}
        with self.assertRaises(ValueError):self.run_case(rows=rows,price=p)

    def test_duplicate_dates_events_refused(self):
        with self.assertRaises(ValueError):self.run_case(rows=[self.rows[0],self.rows[0]],price={},events=[],action={})
        with self.assertRaises(ValueError):self.run_case(events=self.events+self.events)

    def test_events_at_initial_close_refused(self):
        es=copy.deepcopy(self.events);es[0]['effective_on']=self.rows[0]['session']
        with self.assertRaises(ValueError):self.run_case(events=es,action={})

    def test_unknown_availability_target_refused(self):
        with self.assertRaises(ValueError):self.run_case(price={'1900-01-01':self.price[self.rows[0]['session']]})
        with self.assertRaises(ValueError):self.run_case(action={'unknown':self.action['bonus']})

    def test_inputs_unchanged_and_no_execution(self):
        before=copy.deepcopy((self.rows,self.events,self.price,self.action));r=self.run_case()
        self.assertEqual(before,(self.rows,self.events,self.price,self.action));self.assertFalse(r['execution_admitted']);self.assertFalse(r['actual_strategy_signals_computed']);self.assertFalse(r['point_in_time_universe_certified'])

if __name__=='__main__':unittest.main()
