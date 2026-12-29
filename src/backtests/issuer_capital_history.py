"""Collect dated issuer capital evidence; never infer ex-dates or adjustments."""
from datetime import datetime
from decimal import Decimal, InvalidOperation
from html.parser import HTMLParser

class Tables(HTMLParser):
    def __init__(self):
        super().__init__();self.rows=[];self.row=None;self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row=[]
        if tag in ('td','th'):self.cell=[]
    def handle_data(self,text):
        if self.cell is not None:self.cell.append(text)
    def handle_endtag(self,tag):
        if tag in ('td','th') and self.cell is not None:
            if self.row is not None:self.row.append(' '.join(''.join(self.cell).split()))
            self.cell=None
        if tag=='tr' and self.row is not None:self.rows.append(self.row);self.row=None

def numeric(text):
    if text.strip() in ('','—','–','-'):return None
    try:value=Decimal(text.replace(',','').strip())
    except InvalidOperation as error:raise ValueError('Invalid issuer numeric cell') from error
    if not value.is_finite():raise ValueError('Non-finite issuer cell')
    return str(value)

def parse_capital_history(body,source_sha256,*,start='2000-01-01'):
    datetime.strptime(start,'%Y-%m-%d')
    if len(source_sha256)!=64 or any(c not in '0123456789abcdef' for c in source_sha256):raise ValueError('Invalid source hash')
    parser=Tables();parser.feed(body.decode('utf-8-sig'));rows=parser.rows
    allotments=[];dividends=[];section=None;prior=0
    for index,row in enumerate(rows):
        if row and row[0]=='Date of allotment':
            if len(row)!=5:raise ValueError('Allotment schema changed')
            section='allotments';continue
        if row and row[0]=='Year Ended':
            if len(row)!=4:raise ValueError('Dividend schema changed')
            section='dividends';continue
        if section=='allotments' and len(row)==1:continue # narrative is retained in the native source
        if section=='allotments' and row:
            if len(row)!=5:raise ValueError('Incomplete allotment row')
            day=datetime.strptime(row[0],'%B %d, %Y').date().isoformat()
            if day<start:prior+=1;continue
            shares=numeric(row[1]);face=numeric(row[2]);price=numeric(row[3])
            if shares is None or Decimal(shares)!=Decimal(shares).to_integral_value() or face is None or Decimal(face)<=0:raise ValueError('Invalid share-count/face-value row')
            allotments.append(dict(allotment_date=day,shares_change=shares,face_value_inr=face,issue_price_inr=price,nature_as_printed=row[4],ex_date=None,adjustment_factor=None,source_table_row=index+1,source_sha256=source_sha256,raw_cells=row))
        elif section=='dividends' and row:
            if len(row)!=4 or not row[0].isdigit():raise ValueError('Incomplete dividend row')
            if int(row[0])<int(start[:4]):prior+=1;continue
            dividends.append(dict(year_ended=int(row[0]),interim_percent=numeric(row[1]),final_percent=numeric(row[2]),total_percent=numeric(row[3]),ex_date=None,cash_per_share_inr=None,source_table_row=index+1,source_sha256=source_sha256,raw_cells=row))
    if not allotments or not dividends:raise ValueError('Expected issuer capital and dividend tables absent')
    return dict(schema='issuer-capital-history-evidence-v1',symbol='NEULANDLAB',working_start=start,allotments=allotments,annual_dividend_declarations=dividends,pre_scope_table_rows_retained_only_in_raw_source=prior,price_adjustments_applied=False,execution_admitted=False,limitation='Issuer allotment dates and annual dividend percentages are not trading ex-dates or executable corporate-action terms; table completeness is not certified')
