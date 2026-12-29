"""Versioned read-time AE metadata; original stored price payloads stay unchanged."""
from pathlib import Path
from datetime import date
import hashlib,json

def load_review(root):
    path=Path(root)/'series_evidence/ae_settlement_annotations_1998.json'
    if not path.exists():return None
    body=path.read_bytes();p=json.loads(body)
    if (p.get('schema'),p.get('scope_start'),p.get('scope_end'),p.get('wednesday_change_effective'))!=('ae-settlement-annotations-v1','1998-01-15','1998-12-31','1998-10-07'):raise ValueError('Unreviewed AE settlement annotation policy')
    for s in p['sources']:
        b=Path(s['path']).read_bytes()
        if not b.startswith(b'\x31\xbe\x00\x00') or hashlib.sha256(b).hexdigest()!=s['capture']['sha256']:raise ValueError('AE settlement source integrity failure')
    if {s['reference'] for s in p['sources']}!={'NSE/CMTR/446','NSE/CMPT/634','NSE/CMPT/732'}:raise ValueError('Missing reviewed settlement sources')
    periods=sorted(p['published_periods'],key=lambda r:r['trade_from'])
    for i,r in enumerate(periods):
        if r['trade_from']>r['trade_to'] or r['trade_to']>=r['published_settlement_date']:raise ValueError('Invalid published settlement interval')
        if i and periods[i-1]['trade_to']>=r['trade_from']:raise ValueError('Overlapping published intervals')
    p['review_sha256']=hashlib.sha256(body).hexdigest()
    return p

def apply_row(row,review):
    if not review or row.get('trading_series')!='AE' or not review['scope_start']<=row['session']<=review['scope_end']:return row
    r=dict(row);day=r['session'];weekday=date.fromisoformat(day).weekday();r.setdefault('stored_settlement_basis',r.get('settlement_basis',''))
    if weekday>=5:r['settlement_basis']='special_session_settlement_rule_unverified'
    elif day>=review['wednesday_change_effective'] and weekday==2:r['settlement_basis']='rolling_T_plus_3_Wednesday_market_lot'
    else:r['settlement_basis']='rolling_T_plus_5_regular_market_lot'
    r['settlement_review_sha256']=review['review_sha256'];r['settlement_confirmation_status']='published_rules_and_prospective_schedule_not_actual_settlement_certification'
    matches=[p for p in review['published_periods'] if p['trade_from']<=day<=p['trade_to']]
    if len(matches)>1:raise ValueError('Overlapping settlement schedule matches')
    if matches:
        p=matches[0];r.update(published_settlement_date=p['published_settlement_date'],published_trade_period_from=p['trade_from'],published_trade_period_to=p['trade_to'],published_settlement_number=p['settlement_number'],settlement_schedule_source_sha256=p['source_sha256'])
    return r

def apply_metadata(metadata,review):
    if not review or metadata.get('trading_series')!='AE':return metadata
    r=dict(metadata)
    if 'settlement_basis' in r:r['stored_settlement_basis']=r['settlement_basis']
    r.update(settlement_basis='reviewed_date_specific_AE_rules_1998',settlement_review_sha256=review['review_sha256'],settlement_annotation_scope='1998-01-15..1998-12-31',settlement_confirmation_status='published_rules_and_prospective_schedule_not_actual_settlement_certification')
    return r
