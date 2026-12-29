"""Count stored policy rows through indexed series lookups, including replays."""
from collections import Counter
import json

def policy_source_counts(connection,series_ids,policy_sha):
    counts=Counter()
    for sid in sorted(set(series_ids)):
        for sha,payload in connection.execute('SELECT sha,payload FROM observations WHERE series_id=?',(sid,)):
            if json.loads(payload).get('legacy_policy_sha256')==policy_sha:counts[sha]+=1
    return counts
