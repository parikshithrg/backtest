"""Separate historical symbol slices with explicitly different rename/merger evidence."""
from pathlib import Path
import hashlib,re
from .legacy_securities import rows as parse_rows
RENAME='old_symbol_before_documented_rename_no_price_continuity_certification'
MERGER='merged_predecessor_not_current_security_price_continuity'

def validate_policy(p):
    if (p.get('schema'),p.get('collection_start'))!=('reviewed-historical-symbol-slices-v1','1994-01-01'):raise ValueError('Unreviewed symbol policy')
    expected={'ARVINDMILL':('2008-07-04','NSE:ARVIND',RENAME),'RANBAXY':('2015-04-01','NSE:SUNPHARMA',MERGER),'CORPBANK':('2020-03-19','NSE:UNIONBANK',MERGER)}
    batch=p.get('review_batch','arvind_ranbaxy_corpbank_20261202')
    if batch=='bses_hdfc_orientbank_20261202':
        expected={'BSES':('2004-03-11','NSE:RELINFRA',RENAME),'HDFC':('2023-07-12','NSE:HDFCBANK',MERGER),'ORIENTBANK':('2020-03-20','NSE:PNB',MERGER)}
    elif batch!='arvind_ranbaxy_corpbank_20261202':raise ValueError('Unreviewed batch')
    if set(p['profiles'])!=set(expected):raise ValueError('Unreviewed symbol set')
    for s,values in expected.items():
        r=p['profiles'][s]
        if tuple(r[k] for k in ('last_old_eq_date','related_current_series','relationship_type'))!=values:raise ValueError('Unreviewed boundary or relationship')
        if r.get('identity_status')!='dated_symbol_or_merger_boundary_earlier_security_continuity_unverified' or 'new_listing_isin' in r:raise ValueError('Unreviewed identity continuity claim')
    required={'NSE/CML/10895','NSE/CML/29253','NSE/CML/43832','CORPBANK/ISD/374/2019-20','NSE/CMTR/446'}
    if batch=='bses_hdfc_orientbank_20261202':
        required={'NSE/CML/4834','NSE/CML/57423','NSE/CML/43819','ORIENTBANK/HO/MBD/2020/2020-03-05','HDFCBANK/PRESS/2023-06-30','NSE/SYMBOL_CHANGE_REGISTER','NSE/CMTR/446'}
        chain=p['profiles']['BSES'].get('registered_ticker_chain',[])
        if [(r.get('old'),r.get('new'),r.get('effective')) for r in chain]!=[('BSES','REL','2004-03-12'),('REL','RELINFRA','2008-05-16')]:raise ValueError('Unreviewed multistep ticker association')
    if {r['reference'] for r in p['sources']}!=required:raise ValueError('Missing reviewed native sources')
    for r in p['sources']:
        b=Path(r['path']).read_bytes();fmt=r['format']
        valid=b.startswith(b'%PDF-') if fmt=='pdf' else b.startswith(b'\x31\xbe\x00\x00') if fmt=='mswrite' else b.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1') if fmt=='word_ole' else bool(re.match(br'\s*(?:<!doctype\s+html\b[^>]*>\s*)?<html\b',b,re.I)) if fmt=='html' else False
        if fmt=='csv':valid=b.decode('utf-8-sig').splitlines()[0].strip()=='NAME OF THE COMPANY,OLD SYMBOL,NEW SYMBOL,EFFECTIVE DATE'
        if not valid or hashlib.sha256(b).hexdigest()!=r['capture']['sha256']:raise ValueError('Native source signature/hash mismatch')
    if (p.get('ae_scope_start'),p.get('ae_scope_end'))!=('1998-01-15','1998-12-31'):raise ValueError('Unreviewed AE period')

def rows(body,policy,expected_sessions):
    for sid,day,value,p in parse_rows(body,policy,expected_sessions):
        flag='SEPARATE_OLD_SYMBOL_SLICE' if p['relationship_type']==RENAME else 'SEPARATE_MERGER_PREDECESSOR_SECURITY'
        p['quality_flags']=[flag,'NO_SYNTHETIC_PRICE_CONTINUITY']
        yield sid,day,value,p
