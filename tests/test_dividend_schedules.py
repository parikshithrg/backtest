import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from backtests.dividend_evidence import attach_schedule
from backtests.event_evidence import event_blockers


class DividendScheduleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records = json.loads((ROOT/'data/reference/reliance_older_dividend_schedules.json').read_text())['records']

    def event(self, record):
        candidates = {'dividend-fy-1999-2000':'2000-04-06', 'dividend-fy-2000-01':'2001-04-26',
                      'dividend-fy-2001-02':'2002-10-23', 'dividend-fy-2002-03':'2003-05-23',
                      'dividend-fy-2003-04':'2004-05-20'}
        return dict(id=record['event_id'], kind='dividend', fields=dict(
            ex_on=dict(value=None), release_on=dict(value=None), known_on=dict(value=None)),
            observations=[dict(type='unverified_candidate_ex_date',value=candidates[record['event_id']])])

    def test_all_schedules_leave_ex_dates_and_spendable_cash_unresolved(self):
        for record in self.records:
            with self.subTest(event=record['event_id']):
                result = attach_schedule(self.event(record), record)
                self.assertIsNone(result['fields']['ex_on']['value'])
                self.assertIsNone(result['fields']['release_on']['value'])
                self.assertEqual(result['fields']['payment_schedule_on']['value'],record['payment_schedule_on'])
                self.assertIn('missing_or_unverified:ex_on',event_blockers(result))
                self.assertIn('missing_or_unverified:release_on',event_blockers(result))

    def test_later_annual_notices_are_not_backdated(self):
        for record in self.records[:2]:
            result=attach_schedule(self.event(record),record)
            self.assertIsNone(result['fields']['known_on']['value'])
        for record in self.records[2:]:
            result=attach_schedule(self.event(record),record)
            self.assertEqual(result['fields']['known_on']['value'],record['notice_on'])

    def test_source_input_and_earlier_knowledge_are_preserved(self):
        record=self.records[-1]
        event=self.event(record)
        event['fields']['known_on']=dict(value='2004-04-20',status='primary_verified',source_url='prior-fixture')
        before=copy.deepcopy(event)
        result=attach_schedule(event,record)
        self.assertEqual(event,before)
        self.assertEqual(result['fields']['known_on']['value'],'2004-04-20')

    def test_false_knowledge_flags_wrong_identity_and_invalid_intervals_fail(self):
        record=copy.deepcopy(self.records[0])
        record['notice_proves_pre_candidate_knowledge']=True
        with self.assertRaises(ValueError): attach_schedule(self.event(record),record)
        record=copy.deepcopy(self.records[0]); record['book_closure_end']='2000-04-01'
        with self.assertRaises(ValueError): attach_schedule(self.event(record),record)
        record=copy.deepcopy(self.records[0]); record['payment_qualifier']='guaranteed_receipt'
        with self.assertRaises(ValueError): attach_schedule(self.event(record),record)
        record=copy.deepcopy(self.records[0]); record['source_url']=''
        with self.assertRaises(ValueError): attach_schedule(self.event(record),record)
        record=self.records[0]; event=self.event(record); event['id']='other-security'
        with self.assertRaises(ValueError): attach_schedule(event,record)

    def test_2002_notice_qualifier_is_not_lost(self):
        record=self.records[2]
        self.assertEqual(record['payment_schedule_on'],'2002-11-01')
        self.assertEqual(record['payment_qualifier'],'from')
        result=attach_schedule(self.event(record),record)
        self.assertEqual(result['fields']['payment_qualifier']['value'],'from')
        self.assertIsNone(result['fields']['release_on']['value'])

    def test_research_corroboration_does_not_become_primary_ex_or_receipt(self):
        registry=json.loads((ROOT/'data/processed/RELIANCE/event_evidence_registry.json').read_text())
        event=next(e for e in registry['events'] if e['id']=='dividend-fy-2002-03')
        research=next(o for o in event['observations'] if o['type']=='exchange_hosted_research_not_primary_event_record')
        self.assertEqual(research['value']['receipt_on'],'2003-06-17')
        self.assertIsNone(event['fields']['ex_on']['value'])
        self.assertIsNone(event['fields']['release_on']['value'])
        self.assertEqual(event['metadata_status'],'INCOMPLETE')


if __name__=='__main__': unittest.main()
