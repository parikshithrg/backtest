"""Replay captured Neuland issuer evidence without network or price changes."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.data_store import DatasetStore,encoded,immutable_write,atomic_json,digest
from backtests.public_collection import Warehouse
from backtests.issuer_capital_history import parse_capital_history

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--captures',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 store=DatasetStore(ROOT/'data/public_collection/identity_research');captures=json.loads(a.captures.read_text());items={c['name']:c for c in captures if 'capture' in c}
 html=items['equity_history']['capture'];pdf=items['annual2017']['capture']
 data=parse_capital_history(store.read_capture(html),html['sha256'])
 pdfbody=store.read_capture(pdf)
 if not pdfbody.startswith(b'%PDF-') or digest(pdfbody)!='6f279a0524c412c5768dcd1dfb457c78f4fa2ca0c29c01a20bf13e544686d603':raise ValueError('Report differs from the visually reviewed identity evidence')
 data['identity_anchor']=dict(document='Issuer annual report 2016-2017',pdf_page=49,printed_page=47,period_basis='2016-17 share-price table and 2017-18 listing fees; later dated anchor only',bse_code='524558',nse_symbol='NEULANDLAB',isin='INE794A01010',source_sha256=pdf['sha256'],earlier_2017_merger_document_code='532406',earlier_source_sha256='2493c6e44341d96f3d2962fa241d1e084dcee849a2832c57af455b891b659dc5',earlier_conflicting_source_retained=True,pre_2012_identity_continuity_verified=False)
 data['evidence_id']=digest(encoded(data));immutable_write(a.output/'evidence.json',encoded(data))
 # Register native bytes as sources, not price observations. Prior warehouse content is immutable.
 w=Warehouse(ROOT/'data/public_collection')
 try:
  before=w.db.execute('select count(*) from observations').fetchone()[0]
  with w.db:
   for cap in (html,pdf):w.source(cap,path=store.object_path(cap['sha256']))
  assert w.db.execute('select count(*) from observations').fetchone()[0]==before
  atomic_json(w.root/'coverage.json',w.summary())
  immutable_write(w.root/'identity_evidence/neuland_capital_history_20261203.json',encoded(data))
 finally:w.db.close()
 print(json.dumps(dict(evidence_id=data['evidence_id'],allotments=len(data['allotments']),dividend_years=len(data['annual_dividend_declarations']),new_prices=0),indent=2))
if __name__=='__main__':main()
