"""Verify broker-owned pages; preserve limited account/date scope."""
import sys,json,re
from pathlib import Path
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/historical-execution-20261220/brokerage'
class Text(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style'):self.skip+=1
 def handle_endtag(self,tag):
  if tag in ('script','style'):self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if not self.skip:self.parts.append(data)
def main():
 captures=json.loads((O/'captures.json').read_text());proof={};texts=[];checks={}
 for i,cap in enumerate(captures):
  h=cap['sha256'];p=O/'store/objects'/h[:2]/h;b=p.read_bytes();assert digest(b)==h and len(b)==cap['bytes'] and cap['status']==200 and cap['bytes']>0
  assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
  parser=Text();parser.feed(b.decode());t=' '.join(' '.join(parser.parts).split());texts.append(t)
  proof[h]=dict(native_path=str(p),bytes=len(b),capture=cap,source_role='BROKER_OWNED_HISTORICAL_ANNOUNCEMENT_OR_RETROSPECTIVE_CORROBORATION')
  checks['native_hash_capture_'+str(i)]=True
  checks['publication_metadata_'+str(i)]=bool(re.search('article:published_time',b.decode()))
 checks.update(explicit_december_2015_start='starting 1st Dec 2015' in texts[0],retail_individual_scope='applicable only to retail, individual investors' in texts[0],nonindividual_different_rate='0.1% or Rs. 20 per executed order, whichever is lower' in texts[0],later_continuity_corroboration='continue offering Zero brokerage' in texts[1],prior_rate_not_applied_to_2007='Until then, we charged the lower of 0.1% or Rs 20' in texts[1],broker_2010_origin_not_2007='When we started in 2010' in texts[2])
 assert all(checks.values()),checks
 refs=[dict(source_sha256=captures[0]['sha256'],locator='2015-11-30 announcement main body: Dec1 effective start and retail-individual limitation'),dict(source_sha256=captures[1]['sha256'],locator='2025-03-21 main body: retrospective continuation of delivery waiver sinceDec2015')]
 term=dict(id='ZERODHA_RETAIL_DELIVERY_BROKERAGE_20151201_20191231',kind='COST_COMPONENT',component='BROKERAGE',state='SOURCE_SUPPORTED_REFERENCE',scope='ZERODHA_RETAIL_INDIVIDUAL_EQUITY_ACTUAL_DELIVERY',valid_from='2015-12-01',valid_through='2019-12-31',basis='TURNOVER',rate_fraction='0',sides=['buy','sell'],references=refs)
 result=dict(schema='historical-brokerage-reference-v1',state='PASS',check_count=len(checks),checks=checks,reference_term=term,brokerage_before_20151201='REVIEW_NOT_INFERRED_FOR_2007',nonindividual_and_intraday_scope='NOT_COVERED_BY_ZERO_COMPONENT',other_costs_zero=False,all_in_cost_certified=False,historical_first_publication_version_certified=False,limitations=['Current native2015post contains a later modification timestamp; cited announcement date and latercorroboration support retrospective rule, not historical-vintage content availability.','Prior lower-of0.1percent/Rs20 recollection retained withoutinventing an exact brokerinception or pre2015 effectiveinterval.','Broker-owned2022post placesbusinessstart in2010; do not projectZerodharates into2007.'])
 immutable_write(O/'source_proof.json',encoded(proof));immutable_write(O/'report.json',encoded(result));print(json.dumps(dict(state=result['state'],checks=len(checks),source_bodies=len(proof))))
if __name__=='__main__':main()
