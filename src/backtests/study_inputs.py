"""Validated, versioned handoff to registered study runners; no engine bypass."""
from dataclasses import asdict, dataclass
from datetime import date
import json
from types import MappingProxyType
from pathlib import Path

from .data_store import digest, encoded
from .data_validation import as_market_bar


@dataclass(frozen=True)
class StudySpec:
    runner_id: str
    min_bars: int = 1
    required_fields: tuple[str,...] = ('close',)
    required_capabilities: tuple[str,...] = ('daily_ohlcv',)
    reject_warning_codes: tuple[str,...] = ()
    kind: str = 'research_inputs'
    def __post_init__(self):
        if not isinstance(self.runner_id,str) or not self.runner_id:raise ValueError('runner identity required')
        if isinstance(self.min_bars,bool) or not isinstance(self.min_bars,int) or self.min_bars<1:raise ValueError('positive minimum bars required')
        for field in ('required_fields','required_capabilities','reject_warning_codes'):
            if isinstance(getattr(self,field),str):raise ValueError('study field/capability lists must be arrays')
            object.__setattr__(self,field,tuple(getattr(self,field)))
        if not self.required_fields or set(self.required_fields)-{'open','high','low','close','volume','previous_close'}:
            raise ValueError('unknown/empty required market fields')
        if self.kind not in ('research_inputs','historical_execution'):raise ValueError('unknown study kind')


@dataclass(frozen=True)
class PreparedStudy:
    preparation_id: str
    dataset_id: str
    runner_id: str
    instrument: object
    records: tuple
    price_basis: str
    data_origin: str = 'historical'


def prepare_study(store,dataset_id,spec):
    manifest,files=store.load(dataset_id)
    report=json.loads(files['validation.json'])
    if report['errors']:raise ValueError('dataset quarantined: structural validation failed')
    if spec.kind=='historical_execution':
        raise ValueError('historical execution adapter is not admitted; data validation alone is insufficient')
    for capability in spec.required_capabilities:
        if not report['capabilities'].get(capability,False):raise ValueError('missing required capability: '+capability)
    active_issues=json.loads((Path(__file__).resolve().parents[2]/'data/reference/known_market_data_issues.json').read_text())['issues']
    instrument=json.loads(files['instrument.json']);metadata=manifest['payload']['metadata']
    conflicts=list(report['known_conflicts'])+[issue for issue in active_issues if issue['symbol']==instrument['symbol']
        and issue['exchange']==instrument['exchange'] and metadata['effective_start']<=issue['session']<=metadata['requested_end']]
    for issue in conflicts:
        if set(issue['fields'])&set(spec.required_fields):raise ValueError('unresolved source conflict in required fields: '+issue['session'])
    codes={w['code'] for w in report['warnings']}
    if codes&set(spec.reject_warning_codes):raise ValueError('study rejects data warnings: '+str(sorted(codes&set(spec.reject_warning_codes))))
    rows=[json.loads(line) for line in files['bars.jsonl'].splitlines()]
    if len(rows)<spec.min_bars:raise ValueError('insufficient warm-up/study history')
    records=[]
    for row in rows:
        bar=as_market_bar(row)
        if any(getattr(bar,field) is None for field in spec.required_fields):raise ValueError('required field missing in bar')
        records.append(MappingProxyType(dict(session=bar.session,**{field:getattr(bar,field) for field in spec.required_fields})))
    prep_id=digest(encoded(dict(dataset_id=dataset_id,spec=asdict(spec),active_issues_sha256=digest(encoded(active_issues)))))
    return PreparedStudy(prep_id,dataset_id,spec.runner_id,MappingProxyType(json.loads(files['instrument.json'])),
                         tuple(records),manifest['payload']['metadata']['price_basis'])


class StudyRegistry:
    def __init__(self):self.runners={}
    def register(self,spec,runner,*,version):
        if spec.runner_id in self.runners or not callable(runner) or not isinstance(version,str) or not version:
            raise ValueError('duplicate runner, invalid callable or missing version')
        self.runners[spec.runner_id]=(spec,runner,version)
    def run(self,store,dataset_id,runner_id):
        spec,runner,version=self.runners[runner_id]
        prepared=prepare_study(store,dataset_id,spec)
        # Callback is reached only after integrity and declared requirements pass.
        return dict(dataset_id=dataset_id,preparation_id=prepared.preparation_id,runner_id=runner_id,
                    runner_version=version,result=runner(prepared))
