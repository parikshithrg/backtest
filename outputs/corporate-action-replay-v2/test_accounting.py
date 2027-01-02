from accounting import Journal,D
import unittest
day='2024-04-23'
def example(kind='dividend',text='Special Dividend - Rs 118 Per Share',proof=None):
 j=Journal({('X',day):[dict(kinds={kind},subject=text,subject_as_returned=text,id='x')]},{'x':proof or {}})
 p=dict(entry=dict(session='2024-04-19'),quantity=47,stop=D(496),target=D(575))
 return j,p
class Checks(unittest.TestCase):
 def test_special(self):
  j,p=example();j.before('X',day,p,1)
  self.assertEqual((p['stop'],p['target'],j.balance),(378,457,5546))
  self.assertEqual(j.release('2026-12-24'),0)
 def test_once(self):
  j,p=example();j.before('X',day,p,1)
  with self.assertRaises(AssertionError):j.before('X',day,p,1)
 def test_payment_after_exit(self):
  j,p=example(proof=dict(source='fixture',eligible=46,paid_on='2024-05-02'));j.before('X',day,p,1)
  self.assertEqual(j.release(day),0);self.assertEqual(j.release('2024-05-02'),5428)
  self.assertEqual(j.release('2024-05-03'),0);self.assertEqual(j.balance,0)
 def test_ex_buy(self):
  j,p=example();j.before('X',day,None,1);self.assertEqual(j.balance,0)
 def test_ordinary(self):
  j,p=example(text='Dividend Rs 5 per share');j.before('X',day,p,1)
  self.assertEqual((p['stop'],p['target'],j.balance),(496,575,235))
 def test_percentage(self):
  j,p=example(text='Dividend 55%');j.before('X',day,p,1)
  self.assertEqual((j.balance,j.log[0]['kind']),(0,'unpriced'))
 def test_split(self):
  j,p=example('split','Face Value Split From Rs 10 To Rs 2');j.before('X',day,p,5)
  self.assertTrue(j.allow_sale(p,'X',day))
 def test_bonus(self):
  j,p=example('bonus','Bonus 4:1',dict(source='fixture',tradable_on='2024-04-25'));j.before('X',day,p,5)
  self.assertFalse(j.allow_sale(p,'X',day));self.assertTrue(j.allow_sale(p,'X','2024-04-25'))
 def test_undated_bonus(self):
  j,p=example('bonus','Bonus 1:1');j.before('X',day,p,2)
  self.assertFalse(j.allow_sale(p,'X','2026-01-05'))
 def test_unsupported(self):
  for kind in ('merger','demerger','rights'):
   j,p=example(kind,kind);j.before('X',day,p,1)
   self.assertFalse(j.allow_sale(p,'X',day));self.assertEqual(j.balance,0)
 def test_invalid_split(self):
  j,p=example('split','Split From Rs 10 To Rs 5');j.before('X',day,p,5)
  self.assertFalse(j.allow_sale(p,'X',day))
 def test_combined(self):
  j,p=example(text='Dividend Rs 5 And Special Dividend Rs 3 Per Share');j.before('X',day,p,1)
  self.assertEqual((p['stop'],p['target'],j.balance),(493,572,376))
 def test_included_special(self):
  j,p=example(text='Dividend-Rs.8.50 Per Share (Including Special Dividend Of Rs.2/- Per Share).')
  j.before('X',day,p,1)
  self.assertEqual((j.balance,p['stop'],p['target']),(D('399.50'),494,573))
