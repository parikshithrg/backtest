"""Extract a dated NSE press admission without inferring earlier trading status."""
from datetime import datetime
from html.parser import HTMLParser
import re

class PressText(HTMLParser):
    def __init__(self):super().__init__();self.text=[];self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):self.skip+=1
    def handle_endtag(self,tag):
        if tag in ('script','style') and self.skip:self.skip-=1
    def handle_data(self,data):
        if not self.skip:self.text.append(data)

def extract_admission(body,*,symbol,isin):
    p=PressText();p.feed(body.decode('cp1252'));text=' '.join(' '.join(p.text).split())
    header=re.search(r'\b([A-Z][a-z]+ \d{1,2}, \d{4})\b',text)
    if not header:raise ValueError('No dated press header')
    published=datetime.strptime(header[1],'%B %d, %Y').date().isoformat()
    candidates=[]
    for block in re.split(r'Press Release no\.\s*\d+',text)[1:]:
        if not re.search(r'\b'+re.escape(symbol)+r'\b',block):continue
        if not re.search(r'\b'+re.escape(isin)+r'\b',block):continue
        effective=re.search(r'w\.e\.f\.\s*([A-Z][a-z]+ \d{1,2}, \d{4})',block)
        if not effective or 'listed and admitted to dealings' not in block:continue
        day=datetime.strptime(effective[1],'%B %d, %Y').date().isoformat()
        if day<published:raise ValueError('Admission predates its announcement')
        candidates.append(dict(symbol=symbol,isin=isin,document_date=published,admission_effective_date=day,
            normal_market_compulsory_demat='Normal Market segment' in block and 'Compulsory Demat' in block,
            original_ipo_date_certified=False,earlier_trading_status_certified=False,actual_daily_trade_presence_implied=False,execution_admitted=False))
    if len(candidates)!=1:raise ValueError('Admission must resolve to one release with matching symbol and ISIN')
    return candidates[0]
