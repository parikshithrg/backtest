"""Literal historical securities before documented restructurings; no price splice."""
from pathlib import Path
from datetime import date
import json,hashlib,csv,io,re,zipfile
from .market_provider import source_date
from .public_collection import numeric

def validate_policy(p):
    if p.get('schema')!='legacy-nse-security-boundaries-v1' or p.get('collection_start')!='1994-01-01':raise ValueError('Unreviewed legacy policy')
    expected={'L&T':('2004-05-21','2004-06-23','INE018A01030'),'GESHIPPING':('2006-11-07','2006-11-27','INE017A01032')}
    if set(p['profiles'])!=set(expected):raise ValueError('Unreviewed legacy symbols')
    for symbol,values in expected.items():
        r=p['profiles'][symbol]
        if tuple(r[k] for k in ('last_old_eq_date','new_listing_date','new_listing_isin'))!=values:raise ValueError('Unreviewed security boundary')
    required={'NSE/CMTR/392','NSE/CMTR/446','NSE/CML/5096','NSE/CML/5175','NSE/CML/8034','NSE/CML/8128'}
    if {r['reference'] for r in p['sources']}!=required:raise ValueError('Missing boundary evidence')
    for r in p['sources']:
        b=Path(r['path']).read_bytes();valid=b.startswith(b'\x31\xbe\x00\x00') if r['format']=='mswrite' else bool(re.match(br'\s*(?:<!doctype\s+html\b[^>]*>\s*)?<html\b',b,re.I)) if r['format']=='html' else False
        if not valid or hashlib.sha256(b).hexdigest()!=r['capture']['sha256']:raise ValueError('Boundary source checksum/signature mismatch')
    if (p.get('ae_scope_start'),p.get('ae_scope_end'))!=('1998-01-15','1998-12-31'):raise ValueError('Unreviewed AE period')

def anchored_source_date(value,expected_sessions):
    """Resolve a two-digit source year only against explicit archive date anchors."""
    try:return source_date(value)
    except ValueError:
        if not re.fullmatch(r'\d{1,2}-[A-Za-z]{3}-\d{2}',value):raise
        wanted=value.lower().lstrip('0')
        matches=[d for d in set(expected_sessions) if date.fromisoformat(d).strftime('%d-%b-%y').lower().lstrip('0')==wanted]
        if len(matches)!=1:raise ValueError('Ambiguous or mismatched short source date')
        return matches[0]

def rows(body,policy,expected_sessions):
    profiles=policy['profiles'];seen=set();expected_sessions=set(expected_sessions)
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        names=[n for n in z.namelist() if n.lower().endswith('.csv')]
        if len(names)!=1:raise ValueError('Expected one bhavcopy CSV')
        reader=csv.DictReader(io.StringIO(z.read(names[0]).decode('utf-8-sig')))
        if not {'SYMBOL','SERIES','TIMESTAMP','OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY'}<=set(reader.fieldnames or []):raise ValueError('Legacy archive schema changed')
        for line,r in enumerate(reader,2):
            symbol=r['SYMBOL'].strip();series=r['SERIES'].strip()
            if symbol not in profiles or series not in ('EQ','AE'):continue
            day=anchored_source_date(r['TIMESTAMP'].strip(),expected_sessions)
            if day not in expected_sessions:raise ValueError('Legacy archive/session mismatch')
            profile=profiles[symbol]
            if not policy['collection_start']<=day<=profile['last_old_eq_date']:continue
            if series=='AE' and not policy['ae_scope_start']<=day<=policy['ae_scope_end']:continue
            rawisin=r.get('ISIN',r.get('ISINCODE','')).strip()
            if rawisin and rawisin==profile.get('new_listing_isin'):raise ValueError('New-security ISIN appears before documented listing; source review required')
            sid='NSE_LEGACY:'+symbol+':'+series;key=sid,day
            if key in seen:raise ValueError('Duplicate legacy security/date within source')
            seen.add(key)
            payload=dict(open=numeric(r['OPEN']),high=numeric(r['HIGH']),low=numeric(r['LOW']),close=numeric(r['CLOSE']),previous_close=numeric(r['PREVCLOSE']),volume=numeric(r['TOTTRDQTY']),
                currency='INR',frequency='daily',unit='INR per source quoted security unit',exchange='NSE',raw_symbol=symbol,raw_isin=rawisin,trading_series=series,
                related_nse_series=profile['related_current_series'],relationship_type=profile.get('relationship_type','same_issuer_restructured_security_not_price_continuity'),identity_status=profile.get('identity_status','dated_issuer_anchor_earlier_symbol_and_isin_continuity_unverified'),
                price_basis='exchange_reported_unadjusted_legacy_security',source_row=line,settlement_basis='rolling_T_plus_5' if series=='AE' else 'legacy_EQ_settlement_not_reconstructed',
                market_lot_basis='source_market_lot',volume_unit='Source TOTTRDQTY; no lot/share conversion',quality_flags=['SEPARATE_PRE_RESTRUCTURING_SECURITY','NO_SYNTHETIC_PRICE_CONTINUITY'])
            if re.fullmatch(r'\d{1,2}-[A-Za-z]{3}-\d{2}',r['TIMESTAMP'].strip()):
                payload.update(source_timestamp=r['TIMESTAMP'].strip(),date_resolution_basis='explicit_archive_session_anchor')
            if 'TOTTRDVAL' in r:payload['turnover']=numeric(r['TOTTRDVAL'])
            yield sid,day,payload['close'],payload
