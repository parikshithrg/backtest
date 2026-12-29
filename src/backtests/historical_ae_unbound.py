"""Literal historical AE securities without invented current/successor mappings."""
import csv,io,zipfile,re,hashlib
from pathlib import Path
from .historical_ae import validate_definition
from .market_provider import source_date
from .public_collection import numeric
from .ae_settlement_annotations import load_review,apply_row
EXPECTED={'USHAINDIA','RELCAPITAL','MORGANSTAN','INDRAYON','INDOGULF','GLOBALTELE','ESSAROIL','ITCBHADRA','KESORAMIND','APTECH','BOMDYEING','HOECHST','JINDVIJSTL','PRISMCEM','UNITEDPHOS','WARTDEISEL','HOCL','RCF'}

def validate_policy(policy,definition):
    validate_definition(definition)
    followup=policy.get('review_batch')=='dated_labels_followup_20261202'
    final=policy.get('review_batch')=='final_labels_20261202'
    later=followup or final
    if policy.get('review_batch') is not None and not later:raise ValueError('Unreviewed label batch')
    expected={'SPIC', 'CADBURY', 'MTNL', 'BPL', 'GNFC', 'KGDENIM', 'NIIT', 'ORCHIDCHEM', 'RHONEPOULN', 'NESTLE', 'USHAISPAT', 'TNPL', 'MASTGROW93', 'UNIONCARBI', 'ESSARGUJ', 'PUNJABTRAC', 'ICI', 'INGERRAND', 'HOTELEELA', 'P&G', 'DIGITALEQP', 'EMERCK', 'PENTSFWARE', 'CASTROL', 'TNPETRO', 'HCL-HP', 'NALCO', 'PFIZER', 'GODREJSOP', 'GLOBLTRUST', 'MANALIPET'} if followup else EXPECTED
    if final:expected={'COCHINREFN','TVSSUZUKI','INDAL'}
    if policy.get('schema')!='literal-historical-ae-anchors-v1' or set(policy['anchors'])!=expected:raise ValueError('Unreviewed literal symbol cohort')
    if (policy.get('scope_start'),policy.get('scope_end'))!=('1998-01-15','1998-12-31'):raise ValueError('Unreviewed historical segment period')
    required={'NSE/CMPT/0534','NSE/CMPT/0646','NSE/CMPT/0688','NSE/CMPT/0721','NSE/CMTR/446'} if followup else {'NSE/CMTR/392','NSE/CMTR/446'}
    if final:required={'NSE/CMPT/1615','NSE/CML/4971','NSE/CMTR/446'}
    if {r['reference'] for r in policy['sources']}!=required:raise ValueError('Missing dated source evidence')
    for r in policy['sources']:
        b=Path(r['path']).read_bytes()
        valid=b.startswith(b'\x31\xbe\x00\x00') if r['format']=='mswrite' else bool(re.match(br'\s*(?:<!doctype\s+html\b[^>]*>\s*)?<html\b',b,re.I)) if r['format']=='html' else False
        if not valid or hashlib.sha256(b).hexdigest()!=r['capture']['sha256']:raise ValueError('Native anchor/definition hash or signature mismatch')
    if policy['definition_source_sha256']!=definition['source_sha256']:raise ValueError('Definition mismatch')
    if any(not isinstance(name,str) or not name.strip() for name in policy['anchors'].values()):raise ValueError('Missing literal issuer name')
    if policy.get('current_security_mapping') is not False:raise ValueError('No current security mapping is established')
    import json
    review_body=Path(policy['anchor_review_path']).read_bytes()
    if hashlib.sha256(review_body).hexdigest()!=policy['anchor_review_sha256']:raise ValueError('Anchor review hash mismatch')
    review=json.loads(review_body)
    labels={s:p['printed_label'] for s,p in review['profiles'].items()} if later else {r['raw_symbol']:r['printed_security_name'] for r in review['records']}
    if labels!=policy['anchors']:raise ValueError('Anchor labels differ from reviewed literals')
    if not later and review['native_source']['capture']['sha256']!=policy['anchor_source_sha256']:raise ValueError('Native label anchor mismatch')
    if later:
        source_index={s['reference']:s['capture']['sha256'] for s in policy['sources']}
        for symbol,meta in policy['label_anchor_metadata'].items():
            a=review['profiles'][symbol]['anchors'][0]
            if (meta['issued_on'],meta['source_reference'],meta['source_sha256'])!=(a['issued_on'],a['source_reference'],source_index[a['source_reference']]):raise ValueError('Altered label anchor lineage')
        settlement=load_review(Path(policy['settlement_review_path']).parent.parent)
        if not settlement or settlement['review_sha256']!=policy['settlement_review_sha256']:raise ValueError('Pinned settlement review mismatch')

def rows(body,policy,expected_sessions):
    seen=set();expected_sessions=set(expected_sessions)
    settlement=load_review(Path(policy['settlement_review_path']).parent.parent) if policy.get('settlement_review_path') else None
    with zipfile.ZipFile(io.BytesIO(body)) as z:
        names=[n for n in z.namelist() if n.lower().endswith('.csv')]
        if len(names)!=1:raise ValueError('Expected one bhavcopy CSV')
        rr=csv.DictReader(io.StringIO(z.read(names[0]).decode('utf-8-sig')))
        if not {'SYMBOL','SERIES','TIMESTAMP','OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY'}<=set(rr.fieldnames or []):raise ValueError('Unreviewed archive schema')
        for line,r in enumerate(rr,2):
            symbol=r['SYMBOL'].strip()
            if symbol not in policy['anchors'] or r['SERIES'].strip()!='AE':continue
            day=source_date(r['TIMESTAMP'].strip())
            if day not in expected_sessions:raise ValueError('Archive/session mismatch')
            if not policy['scope_start']<=day<=policy['scope_end']:continue
            sid='NSE_HISTORICAL_AE:'+symbol;key=sid,day
            if key in seen:raise ValueError('Duplicate historical symbol/date')
            seen.add(key)
            p=dict(open=numeric(r['OPEN']),high=numeric(r['HIGH']),low=numeric(r['LOW']),close=numeric(r['CLOSE']),previous_close=numeric(r['PREVCLOSE']),volume=numeric(r['TOTTRDQTY']),raw_symbol=symbol,raw_isin=r.get('ISIN',r.get('ISINCODE','')).strip(),trading_series='AE',security_name_as_printed=policy['anchors'][symbol],frequency='daily',currency='INR',exchange='NSE',unit='INR per source quoted security unit',price_basis='exchange_reported_unadjusted_historical_depository_segment',settlement_basis='rolling_T_plus_5',market_lot_basis='source_market_lot',volume_unit='Source TOTTRDQTY; no lot/share conversion',source_row=line,identity_status='dated_literal_security_label_no_current_mapping',relationship_type='no_successor_or_current_security_mapping',identity_anchor_source_sha256=policy['anchor_source_sha256'],definition_source_sha256=policy['definition_source_sha256'],quality_flags=['SEPARATE_HISTORICAL_MARKET_SEGMENT','CURRENT_SECURITY_MAPPING_NOT_ESTABLISHED'])
            if policy.get('label_anchor_metadata'):
                a=policy['label_anchor_metadata'][symbol];p.update(identity_anchor_source_sha256=a['source_sha256'],source_label_anchor_date=a['issued_on'],source_label_anchor_type=a['anchor_type'],label_earlier_identity_verified=False)
            if settlement:
                p=apply_row(dict(session=day,**p),settlement);p.pop('session')
            if 'TOTTRDVAL' in r:p['turnover']=numeric(r['TOTTRDVAL'])
            yield sid,day,p['close'],p
