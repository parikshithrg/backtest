"""Official dated symbol links for raw-data collection, not return adjustments."""
from collections import defaultdict
import csv
from datetime import date,timedelta
import io
import re

from .data_store import digest,encoded
from .market_provider import SourceError,source_date

URL='https://nsearchives.nseindia.com/content/equities/symbolchange.csv'


def parse_changes(body):
    reader=csv.DictReader(io.StringIO(body.decode('utf-8-sig')))
    required={'NAME OF THE COMPANY','OLD SYMBOL','NEW SYMBOL','EFFECTIVE DATE'}
    if not required<={k.strip().upper() for k in reader.fieldnames or ()}:
        raise SourceError('Unknown NSE symbol-change schema')
    changes={};issues=[]
    for line,raw in enumerate(reader,2):
        row={k.strip().upper():v.strip() for k,v in raw.items() if k and v is not None}
        try:
            old,new=row['OLD SYMBOL'],row['NEW SYMBOL']
            if any(not re.fullmatch(r'[A-Z0-9][A-Z0-9&._-]{0,39}',s) for s in (old,new)):
                raise ValueError('Invalid symbol')
            day=source_date(row['EFFECTIVE DATE'])
            if not day:raise ValueError('Missing effective date')
            if old==new:raise ValueError('Unchanged symbol')
            identity=dict(old=old,new=new,effective=day)
            change=dict(identity,change_id=digest(encoded(identity)),company=row['NAME OF THE COMPANY'])
            changes[change['change_id']]=change
        except (ValueError,KeyError) as error:
            issues.append(dict(line=line,error=str(error),row=row))
    return sorted(changes.values(),key=lambda c:(c['effective'],c['old'],c['new'])),issues


def build_links(changes,universe,as_of):
    date.fromisoformat(as_of)
    incoming=defaultdict(list);outgoing=defaultdict(set)
    for c in changes:
        if c['effective']<=as_of:
            incoming[c['new']].append(c);outgoing[c['old']].add(c['new'])
    links=[];reviews=[]
    for member in universe:
        current=member['symbol'];node=current;before=(date.fromisoformat(as_of)+timedelta(days=1)).isoformat()
        path=[]
        for depth in range(len(changes)+1):
            candidates=[c for c in incoming[node] if c['effective']<before]
            if not candidates:break
            latest=max(c['effective'] for c in candidates)
            selected=[c for c in candidates if c['effective']==latest]
            if len({c['old'] for c in selected})!=1:
                reviews.append(dict(current=current,node=node,code='AMBIGUOUS_DATED_SYMBOL_LINK',changes=selected));break
            change=selected[0];old=change['old'];path=path+[change['change_id']]
            if len(outgoing[old])>1:
                reviews.append(dict(current=current,node=old,code='REUSED_SYMBOL_REQUIRES_REVIEW',changes=sorted(outgoing[old])));break
            earlier=[c for c in incoming[old] if c['effective']<change['effective']]
            start=max((c['effective'] for c in earlier),default=None)
            link=dict(current=current,old=old,valid_from=start,valid_before=change['effective'],change_ids=list(path),
                      current_isin=member['isin'],series=member.get('series','EQ'),
                      status='official_symbol_link_economic_continuity_unverified')
            links.append(link);node=old;before=change['effective']
        else:raise ValueError('Symbol history did not terminate')
    links=sorted(links,key=lambda r:(r['old'],r['valid_from'] or '',r['valid_before'],r['current']))
    return links,reviews


def resolve_alias(links,raw_symbol,session,raw_isin,current_isins):
    candidates=[l for l in links if l['old']==raw_symbol and (not l['valid_from'] or l['valid_from']<=session)
                and session<l['valid_before']]
    targets={l['current'] for l in candidates}
    if len(targets)>1:return None,'AMBIGUOUS_ALIAS_TARGET'
    if not candidates:return None,None
    link=candidates[0]
    if raw_isin and raw_isin in current_isins and current_isins[raw_isin]!=link['current']:
        return None,'ALIAS_ISIN_CONFLICT'
    return link,None
