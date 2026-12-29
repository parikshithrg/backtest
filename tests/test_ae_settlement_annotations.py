import unittest,json,sys,tempfile,sqlite3,io,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.ae_settlement_annotations import load_review,apply_row
from backtests.collection_reader import series_page,export_csv,read_report
ROOT=Path(__file__).resolve().parents[1]
def review():return load_review(ROOT/'data/public_collection')
def bar(day,seg='AE'):return dict(session=day,trading_series=seg,close='100',settlement_basis='rolling_T_plus_5')
class SettlementAnnotationTests(unittest.TestCase):
 def test_dated_wednesday_rule(self):
  self.assertEqual(apply_row(bar('1998-10-06'),review())['settlement_basis'],'rolling_T_plus_5_regular_market_lot');self.assertEqual(apply_row(bar('1998-10-07'),review())['settlement_basis'],'rolling_T_plus_3_Wednesday_market_lot');self.assertEqual(apply_row(bar('1998-10-08'),review())['settlement_basis'],'rolling_T_plus_5_regular_market_lot')
 def test_published_multiday_period_is_not_replaced_by_weekday_arithmetic(self):
  r=apply_row(bar('1998-10-22'),review());self.assertEqual(r['published_settlement_date'],'1998-10-29');self.assertEqual(r['published_trade_period_from'],'1998-10-20');self.assertEqual(r['published_trade_period_to'],'1998-10-22')
 def test_year_end_published_date(self):self.assertEqual(apply_row(bar('1998-12-30'),review())['published_settlement_date'],'1999-01-04')
 def test_special_saturday_has_no_guessed_lag_or_date(self):
  r=apply_row(bar('1998-10-31'),review());self.assertEqual(r['settlement_basis'],'special_session_settlement_rule_unverified');self.assertNotIn('published_settlement_date',r)
 def test_eq_and_outside_scope_unchanged(self):
  for r in [bar('1998-10-07','EQ'),bar('1999-01-06')]:self.assertEqual(apply_row(r,review()),r)
 def test_original_metadata_preserved_and_application_idempotent(self):
  r=bar('1998-10-07');new=apply_row(r,review());self.assertEqual(r['settlement_basis'],'rolling_T_plus_5');self.assertEqual(new['stored_settlement_basis'],'rolling_T_plus_5');self.assertEqual(new['close'],'100');self.assertEqual(apply_row(new,review()),new)
 def test_published_holiday_row_not_actual_settlement_certification(self):
  r=apply_row(bar('1998-11-25'),review());self.assertEqual(r['published_settlement_date'],'1998-11-30');self.assertIn('not_actual_settlement_certification',r['settlement_confirmation_status'])
 def test_reader_and_csv_expose_correction_without_mutating_database(self):
  with tempfile.TemporaryDirectory() as t:
   root=Path(t);(root/'series_evidence').mkdir();(root/'series_evidence/ae_settlement_annotations_1998.json').write_bytes((ROOT/'data/public_collection/series_evidence/ae_settlement_annotations_1998.json').read_bytes());c=sqlite3.connect(root/'market.sqlite3');c.executescript('create table series(id text,metadata text);create table sources(sha text,metadata text);create table observations(series_id text,session text,sha text,value text,payload text);');m=dict(trading_series='AE',settlement_basis='rolling_T_plus_5');c.execute('insert into series values(?,?)',('S',json.dumps(m)));c.execute('insert into sources values(?,?)',('fixture',json.dumps({'url':'fixture://source'})));raw=json.dumps(bar('1998-10-07'));c.execute('insert into observations values(?,?,?,?,?)',('S','1998-10-07','fixture','100',raw));c.commit();(root/'coverage.json').write_text(json.dumps({'series':[m]}))
   self.assertEqual(series_page(root,'S')['rows'][0]['settlement_basis'],'rolling_T_plus_3_Wednesday_market_lot');r=list(csv.DictReader(io.StringIO(export_csv(root,'S').decode('utf-8-sig'))))[0];self.assertEqual(r['stored_settlement_basis'],'rolling_T_plus_5');self.assertEqual(r['published_settlement_date'],'1998-10-12');self.assertEqual(c.execute('select payload from observations').fetchone()[0],raw);self.assertEqual(read_report(root)['series'][0]['settlement_basis'],'reviewed_date_specific_AE_rules_1998');c.close()
