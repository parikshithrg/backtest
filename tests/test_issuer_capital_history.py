import unittest
from backtests.issuer_capital_history import parse_capital_history
HTML='''<table><tr><th>Date of allotment</th><th>Number</th><th>Face</th><th>Price</th><th>Nature</th></tr>
<tr><td>June 14, 1994</td><td>18,67,660</td><td>10</td><td>45</td><td>Cash</td></tr>
<tr><td>January 28, 2000</td><td>2,70,000</td><td>10</td><td>217.6</td><td>Cash</td></tr>
<tr><td>October 25, 2005</td><td>-1,03,276</td><td>10</td><td>—</td><td>Forfeited Shares</td></tr></table>
<table><tr><th>Year Ended</th><th>Interim (%)</th><th>Final (%)</th><th>Total (%)</th></tr>
<tr><td>2021</td><td>20</td><td>30</td><td>50</td></tr><tr><td>2022</td><td>—</td><td>—</td><td>—</td></tr></table>'''
class IssuerEvidenceTests(unittest.TestCase):
 def test_signed_capital_dates_and_missing_percentages_are_not_adjustments(self):
  r=parse_capital_history(HTML.encode(),'a'*64);a=r['allotments'];d=r['annual_dividend_declarations']
  self.assertEqual([x['allotment_date'] for x in a],['2000-01-28','2005-10-25']);self.assertEqual(a[1]['shares_change'],'-103276');self.assertEqual(a[0]['issue_price_inr'],'217.6')
  self.assertIsNone(a[1]['issue_price_inr']);self.assertIsNone(d[1]['total_percent']);self.assertEqual(d[0]['total_percent'],'50')
  self.assertTrue(all(x['ex_date'] is None for x in a+d));self.assertFalse(r['price_adjustments_applied']);self.assertEqual(r['pre_scope_table_rows_retained_only_in_raw_source'],1)
 def test_incomplete_or_nonfinite_cells_rejected(self):
  for body in [HTML.replace('<td>217.6</td>',''),HTML.replace('217.6','NaN'),'<table></table>']:
   with self.assertRaises(ValueError):parse_capital_history(body.encode(),'a'*64)
 def test_year_start_does_not_backdate_later_events(self):
  r=parse_capital_history(HTML.encode(),'a'*64,start='2001-01-01');self.assertEqual(len(r['allotments']),1);self.assertEqual(r['allotments'][0]['allotment_date'],'2005-10-25')
