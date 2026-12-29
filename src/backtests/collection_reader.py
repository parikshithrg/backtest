"""Read-only inspection/export of the public-data warehouse."""
import csv
import io
import json
from pathlib import Path
import sqlite3
from .stock_history_scope import load_scope, working_start
from .ae_settlement_annotations import load_review,apply_row,apply_metadata


def read_report(root):
    root=Path(root)
    report=json.loads((root/'coverage.json').read_text()) if (root/'coverage.json').exists() else dict(series=[],total_observations=0,source_count=0)
    report['collection_status']=json.loads((root/'collection_status.json').read_text()) if (root/'collection_status.json').exists() else dict(status='NOT_STARTED')
    review=load_review(root)
    if review:
        report['series']=[apply_metadata(m,review) for m in report.get('series',[])]
        report['settlement_annotation_review_sha256']=review['review_sha256']
    policy=load_scope(root)
    if policy:
        report['working_scope']=policy
        report['archived_total_observations']=report['total_observations']
        c=connect(root)
        try:
            stats={sid:(first,last,n,versions) for sid,first,last,n,versions in c.execute(
                'SELECT series_id,MIN(session),MAX(session),COUNT(DISTINCT session),COUNT(*) FROM observations WHERE session>=? GROUP BY series_id', (policy['stock_start'],))}
        finally:c.close()
        for m in report.get('series',[]):
            if not working_start(root,m):continue
            for k in ('first','last','observations','stored_versions'):m['archived_'+k]=m.get(k)
            m['first'],m['last'],m['observations'],m['stored_versions']=stats.get(m['series_id'],(None,None,0,0))
            m['working_start']=policy['stock_start']
            m['working_scope_status']='IN_SCOPE' if m['observations'] else 'NO_OBSERVATIONS_IN_WORKING_SCOPE'
        report['total_observations']=sum(m.get('observations',0) for m in report.get('series',[]))
        report['history_policy']='Stocks: 2000-01-01 onward or later first observation. Older raw archives retained; macro ranges unchanged.'
    return report


def connect(root):
    path=(Path(root)/'market.sqlite3').resolve()
    return sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=30)


def series_page(root,series_id,limit=25,offset=0,*,include_archived=False):
    if not isinstance(series_id,str) or len(series_id)>120:raise ValueError('Invalid series ID')
    if not 1<=limit<=200 or offset<0:raise ValueError('Invalid page bounds')
    c=connect(root)
    try:
        metadata=c.execute('SELECT metadata FROM series WHERE id=?',(series_id,)).fetchone()
        if not metadata:raise ValueError('Unknown collection series')
        start=working_start(root,json.loads(metadata[0]),include_archived)
        total=c.execute('SELECT COUNT(*) FROM observations WHERE series_id=? AND session>=?',(series_id,start)).fetchone()[0]
        rows=[{**json.loads(payload),'session':d,'source_sha256':sha}
              for d,sha,value,payload in c.execute('SELECT session,sha,value,payload FROM observations WHERE series_id=? AND session>=? ORDER BY session DESC,sha LIMIT ? OFFSET ?',
                                                   (series_id,start,limit,offset))]
        review=load_review(root);rows=[apply_row(r,review) for r in rows]
        return dict(series_id=series_id,metadata=apply_metadata(json.loads(metadata[0]),review),total_versions=total,rows=rows,offset=offset,
                    working_start=start or None, include_archived=include_archived,
                    note='Source versions within the requested date scope; older raw archives retained. No continuous adjusted series inferred.')
    finally:c.close()


def export_csv(root,series_id,*,include_archived=False):
    c=connect(root)
    try:
        metadata=c.execute('SELECT metadata FROM series WHERE id=?',(series_id,)).fetchone()
        if not metadata:raise ValueError('Unknown collection series')
        metadata=json.loads(metadata[0]);review=load_review(root)
        start=working_start(root,metadata,include_archived)
        out=io.StringIO();fields=['session','value','open','high','low','close','volume','previous_close','frequency','currency','unit',
                                  'source_observation_status','source_observation_comment','source_confidentiality_status',
                                  'input_inr_per_eur','input_usd_per_eur','exchange','bse_code','bse_code_basis','related_nse_series','raw_symbol','raw_marker','old_unlabelled_source_sha256','old_row_marker_status','marker_interpretation','marker_historical_definition_certified','source_csv_line','raw_header_cells','raw_row_cells','marker_definition_sha256','raw_symbol_basis','raw_isin','trading_series','identity_status','security_name_as_printed','identity_anchor_source_sha256','instrument_type_status','source_label_anchor_date','source_label_anchor_type','label_earlier_identity_verified','relationship_type','legacy_policy_sha256','identity_match_basis','settlement_basis','stored_settlement_basis','settlement_review_sha256','settlement_confirmation_status','published_settlement_date','published_trade_period_from','published_trade_period_to','published_settlement_number','settlement_schedule_source_sha256','market_lot_basis','volume_unit','definition_source_sha256','definition_policy_sha256','identity_bindings_sha256','source_row','price_basis','rate_definition','formula',
                                  'definition_id','quotation_type','quotation_bound','quoted_range_lower','quoted_range_upper','range_definition',
                                  'quote_side','source_daily_high','source_daily_low','unit_status','observation_time',
                                  'source_pdf_page','source_printed_page','source_table','raw_cell_text','transcription_method',
                                  'original_source_sha256','original_source_url','source_timestamp','date_resolution_basis','aggregation_status','source_year','source_sheet','source_cell','period_definition','inflation_basis','quality_flags','source_sha256','source_url']
        writer=csv.DictWriter(out,fieldnames=fields);writer.writeheader()
        for session,sha,value,payload,source_meta in c.execute('''SELECT o.session,o.sha,o.value,o.payload,s.metadata
                FROM observations o JOIN sources s ON s.sha=o.sha WHERE series_id=? AND o.session>=? ORDER BY session,o.sha''',(series_id,start)):
            row=apply_row({**json.loads(payload),'session':session},review);record={k:row.get(k,metadata.get(k,'')) for k in fields}
            record.update(session=session,value=value,source_sha256=sha,source_url=json.loads(source_meta).get('url',''))
            record['quality_flags']=';'.join(row.get('quality_flags',[]))
            for key in ('raw_header_cells','raw_row_cells'):
                if isinstance(record.get(key),list):record[key]=json.dumps(record[key],ensure_ascii=False)
            writer.writerow(record)
        return out.getvalue().encode('utf-8-sig')
    finally:c.close()
