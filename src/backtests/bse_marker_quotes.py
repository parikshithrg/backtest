"""Literal BSE marker-row collection, without selecting an ordinary daily quote."""
import csv,io,re
from datetime import datetime
from .public_collection import numeric
from .stock_history_scope import STOCK_START
HEADER=['Date','Open Price','High Price','Low Price','Close Price','WAP','No.of Shares','No. of Trades','Total Turnover (Rs.)','Deliverable Quantity','% Deli. Qty to Traded Qty','Spread High-Low','Spread Close-Open','']

def marker_rows(body,code,sessions,definition_sha):
    if not re.fullmatch(r'\d{6}',code):raise ValueError('Invalid BSE code')
    wanted=set(sessions)
    if any(s<STOCK_START for s in wanted):raise ValueError('Pre-2000 request outside working stock scope')
    reader=csv.reader(io.StringIO(body.decode('utf-8-sig')));header=next(reader,None)
    if header!=HEADER:raise ValueError('Unexpected BSE marker CSV schema')
    result=[];seen=set()
    for line,cells in enumerate(reader,2):
        if not cells:continue
        if len(cells)!=14:raise ValueError('Ambiguous BSE CSV field count')
        day=datetime.strptime(cells[0],'%d-%B-%Y').date().isoformat()
        if day not in wanted:continue
        marker=cells[13]
        if marker not in ('','@'):raise ValueError('Unreviewed marker')
        tag='AT' if marker=='@' else 'UNMARKED';key=day,tag
        if key in seen:raise ValueError('Multiple same-marker rows require review, no preferred quote')
        seen.add(key)
        payload=dict(open=numeric(cells[1]),high=numeric(cells[2]),low=numeric(cells[3]),close=numeric(cells[4]),wap=numeric(cells[5]),volume=numeric(cells[6]),trades=numeric(cells[7]),turnover=numeric(cells[8]),
            exchange='BSE',bse_code=code,raw_symbol=None,raw_isin=None,raw_marker=marker,
            raw_header_cells=header,raw_row_cells=cells,source_csv_line=line,price_basis='BSE_reported_unadjusted_literal_marker_row',unit='INR per quoted unit; historical equity identity unverified',
            identity_status='historical_code_security_isin_continuity_unverified',marker_definition_sha256=definition_sha,
            marker_interpretation='physical_form_per_current_publisher_legend' if marker else 'unmarked_form_unverified',marker_historical_definition_certified=False,
            ordinary_bse_admitted=False,preferred_quote=False)
        if any(payload[k] is None for k in ('open','high','low','close','volume')):raise ValueError('Missing required quote cells')
        result.append((f'BSE_MARKER:{code}:{tag}',day,payload['close'],payload))
    if not result:raise ValueError('No requested raw marker rows')
    return result
