"""Normalise public split evidence without adjusting prices or admitting execution."""
from decimal import Decimal
import re
from .market_provider import source_date

def split_evidence(row,*,symbol,isin):
    if row.get('symbol')!=symbol or row.get('series')!='EQ' or row.get('isin')!=isin:
        raise ValueError('Split evidence identity/series mismatch')
    subject=row.get('subject','')
    match=re.fullmatch(r'Face Value Split From Rs\.([0-9]+(?:\.[0-9]+)?)/- To Re\.([0-9]+(?:\.[0-9]+)?)/-',subject)
    if not match:
        match=re.fullmatch(r'Fv Split Rs\.([0-9]+(?:\.[0-9]+)?)/- To Rs\.([0-9]+(?:\.[0-9]+)?)/(?:Rd Date Revised)?',subject)
    if not match:raise ValueError('Unsupported split declaration; preserve raw text for review')
    old,new=map(Decimal,match.groups())
    if old<=new or new<=0 or old/new!=(old/new).to_integral_value():raise ValueError('Unsupported split ratio')
    ex=source_date(row.get('exDate'));record=source_date(row.get('recDate'))
    if not ex or not record or ex>record:raise ValueError('Invalid split date evidence')
    return dict(kind='split',symbol_as_returned=symbol,isin_as_returned=isin,
        old_face_value_inr=str(old),new_face_value_inr=str(new),new_shares_per_old_share=str(old/new),
        ex_date=ex,record_date=record,announcement_timestamp_as_returned=row.get('caBroadcastDate'),
        historical_known_on=None,price_adjustments_applied=False,execution_admitted=False,
        raw_api_row=row,limitation='A response collected now does not establish historical publication time or certify other corporate-action terms')
