"""Dataset-bound benchmark loading; sealed research loader stays unchanged."""
from pathlib import Path
from datetime import date
from collections import Counter
import json
from .regime_filter import build_benchmark,sha,load_benchmark as legacy_load

def load_benchmark(project_root,profile_path=None):
 if profile_path is None:return legacy_load(project_root)
 root=Path(project_root).resolve();path=(root/profile_path).resolve()
 if not path.is_relative_to(root):raise ValueError('Benchmark profile outside project')
 profile=json.loads(path.read_text());candidate_path=(root/profile['candidate_path']).resolve()
 if not candidate_path.is_relative_to(root):raise ValueError('Benchmark candidate outside project')
 if sha(candidate_path)!=profile['candidate_sha256']:raise ValueError('Benchmark candidate does not match selected profile')
 candidate=json.loads(candidate_path.read_text())
 if candidate.get('schema')!='SOURCE_BOUND_NIFTY50_CLOSE_CANDIDATES_V1':raise ValueError('Unexpected benchmark source schema')
 result=build_benchmark(candidate['rows'])
 if result['summary']['source_dates']!=profile['distinct_dates']:raise ValueError('Benchmark source-date count mismatch')
 for session in profile.get('blocked_regime_dates',[]):
  if date.fromisoformat(session).isoformat()!=session:raise ValueError('Invalid benchmark conflict date')
  result['by_session'][session]=dict(state='UNKNOWN',allowed=False,reason='CONFLICTED_BENCHMARK_WINDOW',source_refs=[],close=None,observations=0,sma200_numerator=None,sma200_denominator=None)
 result['summary']['states']=dict(Counter(v['state'] for v in result['by_session'].values()));result['summary']['conflict_blocked_dates']=len(profile.get('blocked_regime_dates',[]))
 result['provenance']=dict(profile_path=str(path.relative_to(root)),profile_sha256=sha(path),candidate_path=str(candidate_path.relative_to(root)),candidate_sha256=sha(candidate_path),price_basis=profile['price_basis'],historical_publication_certified=False,strict_execution_admitted=False,interpolation_or_forward_fill=False,source_refs_retained_per_observation=True)
 return result
