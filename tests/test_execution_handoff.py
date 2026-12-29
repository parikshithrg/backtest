import copy
import unittest
from backtests.execution_handoff import prepare_execution_handoff

class ExecutionHandoffTests(unittest.TestCase):
    def setUp(self):
        self.bars=[dict(session='2020-01-02',native_values=dict(open='100',high='101',low='99',close='100',volume='1000'),source_sha256='a'*64,retained_source_conflicts=[]),dict(session='2020-01-03',native_values=dict(open='100',high='101',low='99',close='100',volume='1000'),source_sha256='b'*64,retained_source_conflicts=[dict(status='unresolved',fields=['low'])])]
        self.causal=dict(observations=2,backtesting_admitted=False,execution_admitted=False,rows=[dict(decision_session='2020-01-02',last_source_session=None,conditional_state='NOT_READY'),dict(decision_session='2020-01-03',last_source_session='2020-01-02',conditional_state='CONDITIONAL_READY')])
        self.req=dict(HISTORICAL_FEES_TAXES=dict(state='REVIEW'),LOW_SOURCE_CONFLICT=dict(state='REVIEW'))
    def test_field_scope_and_no_admission(self):
        r=prepare_execution_handoff(self.causal,self.bars,self.req)
        self.assertEqual(r['summary']['NEXT_OPEN_MARKET']['field_scope_unconflicted_rows'],2)
        self.assertEqual(r['summary']['DAILY_BRACKET']['field_scope_unconflicted_rows'],1)
        self.assertEqual(r['actual_fills_computed'],0);self.assertFalse(r['historical_execution_admitted'])
    def test_required_conflict_case_insensitive(self):
        self.bars[1]['retained_source_conflicts'][0]['fields']=['LOW']
        r=prepare_execution_handoff(self.causal,self.bars,self.req);self.assertEqual(r['summary']['DAILY_BRACKET']['field_scope_unconflicted_rows'],1)
    def test_no_source_or_date_substitution(self):
        self.causal['rows'][1]['last_source_session']='2020-01-01'
        with self.assertRaises(ValueError):prepare_execution_handoff(self.causal,self.bars,self.req)
    def test_invalid_ohlc_or_volume_refused(self):
        for key,value in [('low','200'),('volume','1.5'),('open','NaN')]:
            rows=copy.deepcopy(self.bars);rows[0]['native_values'][key]=value
            with self.assertRaises(ValueError):prepare_execution_handoff(self.causal,rows,self.req)
    def test_prior_inputs_not_mutated(self):
        old=copy.deepcopy((self.causal,self.bars,self.req));prepare_execution_handoff(self.causal,self.bars,self.req);self.assertEqual(old,(self.causal,self.bars,self.req))
