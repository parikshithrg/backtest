"""Dated merger predecessors; issuer relationship never implies a price splice."""
from pathlib import Path
import hashlib,re
from .legacy_securities import rows as parse_legacy_rows

def validate_policy(p):
    if p.get('schema')!='legacy-nse-merger-boundaries-v1' or p.get('collection_start')!='1994-01-01':raise ValueError('Unreviewed merger policy')
    expected={'ICICI':('2002-05-30','NSE:ICICIBANK'),'IPCL':('2007-10-04','NSE:RELIANCE'),'RELPETRO':('2002-10-09','NSE:RELIANCE')}
    if set(p['profiles'])!=set(expected):raise ValueError('Unreviewed predecessor symbols')
    for s,(end,current) in expected.items():
        r=p['profiles'][s]
        if (r['last_old_eq_date'],r['related_current_series'])!=(end,current):raise ValueError('Unreviewed merger boundary')
        if r.get('relationship_type')!='merged_predecessor_not_current_security_price_continuity' or r.get('identity_status')!='dated_merger_boundary_earlier_security_and_isin_continuity_unverified':raise ValueError('Unreviewed continuity assertion')
        if 'new_listing_isin' in r:raise ValueError('Merger successor is not a new listing of predecessor')
    if {r['reference'] for r in p['sources']}!={'NSE/CML/3390','NSE/CML/3625','NSE/CML/9471','NSE/CMTR/446'}:raise ValueError('Missing dated merger sources')
    for r in p['sources']:
        b=Path(r['path']).read_bytes();fmt=r['format']
        valid=b.startswith(b'\x31\xbe\x00\x00') if fmt=='mswrite' else b.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1') if fmt=='word_ole' else bool(re.match(br'\s*(?:<!doctype\s+html\b[^>]*>\s*)?<html\b',b,re.I)) if fmt=='html' else False
        if not valid or hashlib.sha256(b).hexdigest()!=r['capture']['sha256']:raise ValueError('Merger source signature/hash mismatch')
    if (p.get('ae_scope_start'),p.get('ae_scope_end'))!=('1998-01-15','1998-12-31'):raise ValueError('Unreviewed AE period')

def rows(body,policy,expected_sessions):
    for sid,day,value,payload in parse_legacy_rows(body,policy,expected_sessions):
        payload['quality_flags']=['SEPARATE_MERGER_PREDECESSOR_SECURITY','NO_SYNTHETIC_PRICE_CONTINUITY']
        yield sid,day,value,payload
