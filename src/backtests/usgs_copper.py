"""USGS annual US producer copper unit values; not daily spot or futures data."""
import io,re,zipfile
from xml.etree import ElementTree as E
from decimal import Decimal
from .public_collection import xlsx_sheets,numeric
from .data_store import DatasetStore
from .market_provider import PublicHTTP

URL='https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/ds140-copper-2020.xlsx'

def rows(body,end):
 sheets=list(xlsx_sheets(body))
 if len(sheets)!=1 or sheets[0][0]!='Copper':raise ValueError('Expected the reviewed Copper worksheet')
 data=sheets[0][1]
 if data[0].get('A')!='COPPER STATISTICS1' or data[1].get('A')!='U.S. GEOLOGICAL SURVEY':raise ValueError('Wrong workbook identity')
 headers=[r for r in data if r.get('A')=='Year']
 if len(headers)!=1 or headers[0].get('K')!='Unit value ($/t)' or headers[0].get('L')!='Unit value (98$/t)':raise ValueError('Changed copper unit-value schema')
 ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 with zipfile.ZipFile(io.BytesIO(body)) as z:
  sheet=E.fromstring(z.read('xl/worksheets/sheet1.xml'))
  formula_cells={c.attrib['r'] for c in sheet.findall('m:sheetData/m:row/m:c',ns) if c.find('m:f',ns) is not None}
  year_cells={int(c.find('m:v',ns).text):c.attrib['r'][1:] for c in sheet.findall('m:sheetData/m:row/m:c',ns) if c.attrib['r'].startswith('A') and c.attrib.get('t') not in ('s','inlineStr') and c.find('m:v',ns) is not None and re.fullmatch(r'\d{4}',c.find('m:v',ns).text or '')}
 seen=set()
 for r in data:
  year=r.get('A','')
  if not re.fullmatch(r'\d{4}',year):continue
  if year in seen:raise ValueError('Duplicate annual copper year')
  seen.add(year)
  if not 1800<=int(year)<=2020:raise ValueError('Outside reviewed workbook coverage')
  if year+'-12-31'>end:continue
  for column,basis,unit in [('K','NOMINAL','USD per metric tonne'),('L','CONSTANT_1998_USD','1998 USD per metric tonne')]:
   cell=column+year_cells[int(year)]
   if cell in formula_cells:raise ValueError('Selected value is a formula; not an observed numeric source cell')
   value=numeric(r.get(column))
   if value is None:continue
   sid='ANNUAL:COPPER:USGS:'+basis
   yield sid,year,value,dict(frequency='annual',currency='USD',unit=unit,source_year=year,source_sheet='Copper',source_cell=cell,
    price_basis='USGS_annual_average_US_producer_copper_price' if basis=='NOMINAL' else 'USGS_producer_price_constant_1998_USD',
    period_definition='Calendar year; not a market session date',inflation_basis='Nominal source value' if basis=='NOMINAL' else 'USGS source CPI conversion to constant 1998 USD',
    quality_flags=['NONPOSITIVE_SOURCE_UNIT_VALUE'] if Decimal(value)<=0 else [])
 if not seen:raise ValueError('No annual copper years found')

def collect(warehouse,end,refresh=False):
 store=DatasetStore(warehouse.root/'metals_research');http=PublicHTTP(store)
 try:
  cap=http.get(URL,refresh=refresh);body=store.read_capture(cap);parsed=list(rows(body,end))
  if not parsed:raise ValueError('No annual unit values through cutoff')
  warehouse.source(cap,path=store.object_path(cap['sha256']))
  for sid in sorted({r[0] for r in parsed}):
   p=next(r for r in parsed if r[0]==sid)[3]
   warehouse.register(sid,name='USGS copper annual '+sid.split(':')[-1],asset_class='commodity',frequency='annual',currency='USD',unit=p['unit'],price_basis=p['price_basis'],provider='U.S. Geological Survey',instrument_type='annual_producer_unit_value',period_definition=p['period_definition'],inflation_basis=p['inflation_basis'])
  count=0;parser='usgs-copper-annual-v1-'+end
  if not warehouse.done(cap['sha256'],parser):
   for sid,year,value,payload in parsed:count+=warehouse.add(sid,year,cap['sha256'],value,**payload)
   warehouse.receipt(cap['sha256'],parser,count)
  warehouse.db.commit()
  return dict(status='PASSED_SOURCE_REPRODUCTION_ONLY',capture=cap,inserted=count,priced_cells=len(parsed),first=min(r[1] for r in parsed),last=max(r[1] for r in parsed))
 except Exception as e:
  warehouse.db.rollback();warehouse.issue(URL,'USGS_COPPER_SOURCE_REVIEW',dict(error=str(e)));warehouse.db.commit()
  return dict(status='SOURCE_REVIEW',error=str(e))
