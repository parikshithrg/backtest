"""Dated exchange notices for collection requests, not a simulation calendar."""
from datetime import date
import hashlib
import json
import re
from pathlib import Path


def load_notices(path):
    record=json.loads(Path(path).read_text())
    if (record.get('schema'),record.get('exchange'),record.get('segment'))!=('collection-calendar-notices-v1','NSE','CM'):
        raise ValueError('Unsupported collection calendar scope')
    year=record['year']
    if type(year) is not int:raise ValueError('Calendar year must be an integer')
    documents=record['source_documents'];events={}
    for key,document in documents.items():
        body=Path(document['path']).read_bytes()
        kind=document.get('format','pdf')
        signatures={
            'pdf':body.startswith(b'%PDF-'),
            'html':bool(re.match(br'\s*(?:<!doctype\s+html\b[^>]*>\s*)?<html\b',body,re.I)),
            'mswrite':body.startswith(b'\x31\xbe\x00\x00'),
            'word_ole':body.startswith(b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1') and 'WordDocument'.encode('utf-16le') in body,
        }
        signature=signatures.get(kind,False)
        if not signature or hashlib.sha256(body).hexdigest()!=document['sha256']:
            raise ValueError('Calendar source checksum mismatch: '+key)
        date.fromisoformat(document['issued_on'])
    for event in record['events']:
        day=event['date'];parsed=date.fromisoformat(day)
        if parsed.year!=year or event['status'] not in ('CLOSED','SPECIAL_OPEN'):
            raise ValueError('Invalid calendar date or status')
        if day in events:raise ValueError('Conflicting or duplicate calendar date')
        refs=event.get('source_references',[])
        if not refs or any(ref not in documents for ref in refs):raise ValueError('Missing calendar event provenance')
        events[day]=event
    return events


def request_candidates(candidates,start,end,evidence_dir,observed=()):
    """Keep old-year heuristics; suppress only documented closes and add opens.

    A weekday outside these notices remains only a request candidate. Existing
    observed dates contradicting a closure stop collection for source review.
    """
    start=date.fromisoformat(str(start));end=date.fromisoformat(str(end))
    if end<start:raise ValueError('Invalid collection date range')
    result=set(candidates);observed=set(observed);events={};sources=[]
    for path in sorted(Path(evidence_dir).glob('nse_cm_*.json')):
        for day,event in load_notices(path).items():
            if day in events:raise ValueError('Duplicate calendar date across evidence files')
            events[day]=event
        sources.append(str(path.resolve()))
    suppressed=[];opened=[]
    for day,event in sorted(events.items()):
        if not start.isoformat()<=day<=end.isoformat():continue
        if event['status']=='CLOSED':
            if day in observed:raise ValueError('Observed archive conflicts with calendar closure: '+day)
            if day in result:result.remove(day);suppressed.append(day)
        else:
            result.add(day);opened.append(day)
    return result,dict(source_registry_files=sources,suppressed_confirmed_closures=suppressed,
        confirmed_special_sessions=opened,uncovered_years_policy='Existing request heuristics, not a certified exchange calendar')
