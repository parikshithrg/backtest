"""Working date scope only; never delete or rewrite archived observations."""
import json
from pathlib import Path

STOCK_START = '2000-01-01'
STOCK_CLASSES = frozenset(('equity', 'equity_alternate_exchange',
    'equity_alternate_market_segment', 'historical_market_segment_security',
    'equity_historical_security'))

def load_scope(root):
    path = Path(root) / 'stock_history_scope.json'
    if not path.exists():
        return None
    policy = json.loads(path.read_text())
    if policy.get('stock_start') != STOCK_START or policy.get('preserve_archived_observations') is not True:
        raise ValueError('Unsupported stock-history scope policy')
    return policy

def working_start(root, metadata, include_archived=False):
    if include_archived or metadata.get('asset_class') not in STOCK_CLASSES:
        return ''
    policy = load_scope(root)
    return policy['stock_start'] if policy else ''
