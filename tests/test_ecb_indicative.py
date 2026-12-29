import csv,io,json,sys,tempfile,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from backtests.ecb_indicative import csv_records,rows,verify_xml,EUR,USD,FLAG

def csv_fixture(day='2000-01-13',value='40',comment='Indicative rate',status='A',unit='0'):
    fields=['KEY','FREQ','CURRENCY','CURRENCY_DENOM','EXR_TYPE','EXR_SUFFIX','TIME_PERIOD','OBS_VALUE','OBS_STATUS','OBS_COM','OBS_CONF','UNIT','UNIT_MULT']
    f=io.StringIO();w=csv.writer(f);w.writerow(fields);w.writerow(['EXR.D.INR.EUR.SP00.A','D','INR','EUR','SP00','A',day,value,status,comment,'','INR',unit]);return f.getvalue().encode()
def ref_fixture(inr='N/A',usd='2'):
    f=io.BytesIO()
    with zipfile.ZipFile(f,'w') as z:z.writestr('eurofxref-hist.csv',f'Date,USD,INR\n2000-01-13,{usd},{inr}\n')
    return f.getvalue()
def xml_fixture(value='40',status='A',comment='Indicative rate'):
    return f'''<GenericData xmlns:g="http://www.sdmx.org/resources/sdmxml/schemas/v2_1/data/generic"><g:Series><g:SeriesKey><g:Value id="FREQ" value="D"/><g:Value id="CURRENCY" value="INR"/><g:Value id="CURRENCY_DENOM" value="EUR"/><g:Value id="EXR_TYPE" value="SP00"/><g:Value id="EXR_SUFFIX" value="A"/></g:SeriesKey><g:Attributes><g:Value id="UNIT" value="INR"/><g:Value id="UNIT_MULT" value="0"/></g:Attributes><g:Obs><g:ObsDimension value="2000-01-13"/><g:ObsValue value="{value}"/><g:Attributes><g:Value id="OBS_STATUS" value="{status}"/><g:Value id="OBS_COM" value="{comment}"/></g:Attributes></g:Obs></g:Series></GenericData>'''.encode()

class ECBIndicativeTests(unittest.TestCase):
    def test_known_cross_and_explicit_indicative_separation(self):
        records=csv_records(csv_fixture(),'2026-11-30');r=list(rows(records,ref_fixture(),'2026-11-30'))
        self.assertEqual([(x[0],x[2]) for x in r],[(EUR,'40'),(USD,'20')]);self.assertIn(FLAG,r[0][3]['quality_flags']);self.assertNotIn('close',r[0][3]);self.assertIn('mixed-rate-definition',r[1][3]['rate_definition'])
    def test_missing_same_date_usd_fails_instead_of_forward_fill(self):
        r=csv_records(csv_fixture(),'2026-11-30')
        with self.assertRaises(ValueError):list(rows(r,ref_fixture(usd='N/A'),'2026-11-30'))
    def test_units_identity_negative_and_duplicate_rejected(self):
        for body in [csv_fixture(unit='2'),csv_fixture(value='-1'),csv_fixture().replace(b'INR',b'JPY'),csv_fixture()+csv_fixture().splitlines()[-1]+b'\n']:
            with self.assertRaises(ValueError):csv_records(body,'2026-11-30')
    def test_newer_indicative_or_unknown_early_definition_rejected(self):
        for body in [csv_fixture(day='2010-01-13'),csv_fixture(comment='Unknown rate')]:
            with self.assertRaises(ValueError):list(rows(csv_records(body,'2026-11-30'),ref_fixture(),'2026-11-30'))
    def test_holiday_nan_only_when_holiday_status_matches(self):
        expected=csv_records(csv_fixture(value='',comment='',status='H'),'2026-11-30')
        self.assertEqual(verify_xml(xml_fixture(value='NaN',status='H',comment=''),expected,'2026-11-30'),1)
        with self.assertRaises(ValueError):verify_xml(xml_fixture(value='NaN',status='A',comment=''),expected,'2026-11-30')
    def test_csv_xml_must_match_values_and_comments(self):
        expected=csv_records(csv_fixture(),'2026-11-30');self.assertEqual(verify_xml(xml_fixture(),expected,'2026-11-30'),1)
        for body in [xml_fixture(value='41'),xml_fixture(comment='')]:
            with self.assertRaises(ValueError):verify_xml(body,expected,'2026-11-30')
    def test_formal_rates_compared_but_never_imported_as_indicative(self):
        record=csv_records(csv_fixture(comment=''),'2026-11-30')
        # An earlier unqualified rate must not be silently treated as formal.
        with self.assertRaises(ValueError):list(rows(record,ref_fixture(inr='40'),'2026-11-30'))
    def test_cutoff_excludes_future_data(self):
        r=csv_records(csv_fixture(),'2026-11-30');self.assertEqual(list(rows(r,ref_fixture(),'1999-12-31')),[])
if __name__=='__main__':unittest.main()
