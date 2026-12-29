"""Evidence triage for collection only; no missing-price inference or admission."""
from collections import Counter,defaultdict
from .data_store import digest,encoded
TASKS={
 'DATED_CROSS_EXCHANGE_IDENTITY':('DATED_IDENTITY_EVIDENCE_REQUIRED','New dated security-code/ISIN continuity evidence; preserve BSE separately'),
 'OLDER_ARCHIVE_OR_LISTING_EVIDENCE':('NO_MATCHING_ROW_UNDER_REVIEWED_IDENTIFIERS','New native archive bytes or dated listing/dealings/suspension evidence'),
 'BSE_QUARANTINE_REVIEW':('SOURCE_CONFLICT_REMAINS_QUARANTINED','Official same-date bhavcopy or explicit publisher correction plus identity evidence'),
 'HISTORICAL_SERIES_DEFINITION':('HISTORICAL_SECURITY_DEFINITION_REQUIRED','Dated period-specific instrument and series definition')}

def consolidate(gaps,clarified_ae_dates):
    clarified=set(clarified_ae_dates);seen=set();groups=defaultdict(list);records=[]
    for raw in gaps:
        key=raw['symbol'],raw['session']
        if key in seen:raise ValueError('Duplicate stock/date absence')
        seen.add(key)
        if raw['task'] not in TASKS:raise ValueError('Unknown collection task')
        status,trigger=TASKS[raw['task']];definition='UNRESOLVED' if raw['task']=='HISTORICAL_SERIES_DEFINITION' else 'NOT_APPLICABLE'
        if key[0]=='TATACOMM' and key[1] in clarified:
            if raw['task']!='HISTORICAL_SERIES_DEFINITION':raise ValueError('Definition clarification on wrong issue type')
            status='SEPARATE_AE_DEFINITION_CLARIFIED_EQ_ABSENCE_RETAINED';definition='CLARIFIED_SEPARATE_AE_ONLY';trigger='New ordinary-equity quote or dated evidence about ordinary-security trading; AE is not an EQ substitute'
        r=dict(**raw,collection_disposition=status,source_definition_status=definition,ordinary_absence_status='UNRESOLVED_OBSERVED_REFERENCE_ABSENCE_NOT_PROVEN_PRICE_DEFECT',ordinary_gap_closed=False,backtest_admitted=False,recovered_prices=0,repeat_unchanged_archive_scan=False,next_evidence_trigger=trigger)
        records.append(r);groups[raw['symbol'],raw['task']].append(r)
    tickets=[]
    for (symbol,task),rows in sorted(groups.items()):
        rows=sorted(rows,key=lambda r:r['session']);statuses=sorted({r['collection_disposition'] for r in rows});nse=sorted({sha for r in rows for sha in r['verified_nse_archive_sha256']});alt=sorted({sha for r in rows for sha in r['alternate_source_sha256']})
        tickets.append(dict(ticket_id=digest(encoded(dict(schema='collection-ticket-v1',symbol=symbol,task=task)))[:24],symbol=symbol,task=task,reference_absences=len(rows),first=rows[0]['session'],last=rows[-1]['session'],dispositions=statuses,ordinary_gaps_closed=0,recovered_prices=0,backtest_admitted=False,verified_archive_count=len(nse),alternate_source_count=len(alt),repeat_unchanged_archive_scan=False,next_evidence_triggers=sorted({r['next_evidence_trigger'] for r in rows}),case_manifest_sha256=digest(encoded(rows))))
    return dict(schema='collection-disposition-ledger-v1',scope='Collection evidence only; observed-reference absence is not proof a price should exist',stock_date_cases=len(records),stock_symbols=len({r['symbol'] for r in records}),stock_tickets=len(tickets),task_case_counts=dict(Counter(r['task'] for r in records)),definition_status_counts=dict(Counter(r['source_definition_status'] for r in records)),disposition_case_counts=dict(Counter(r['collection_disposition'] for r in records)),recovered_prices=0,ordinary_gaps_closed=0,collection_scope_signed_off=False,backtest_admitted=False,tickets=tickets,cases=records)
