"""Append one source-bounded endpoint input profile without modifying old profiles."""
import sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/continuity-claims-20261216';load=lambda p:json.loads(p.read_text())
parent=R/'outputs/accounting-window-20261216/combined/registry.json';candidate=O/'combined_v2/candidate_result.json';verification=O/'independent_verification_v2.json';seal=O/'combined_v2/audit_seal.json'
registry=load(parent);r=load(candidate);assert r['state']=='INPUTS_READY' and not r['missing_requirements'] and load(verification)['passed']
assert not r['economic_returns_computed'] and not r['daily_path_certified'] and not r['backtesting_admitted']
name=r['profile'];assert name not in registry
registry[name]=dict(profile=name,state='INPUTS_AVAILABLE_SOURCE_BOUNDED',ready_windows=1,ready_stocks=1,series_id=r['series_id'],actual_from=r['actual_endpoint_from'],actual_through=r['actual_endpoint_through'],verified_endpoint_observations=2,implemented_unit_events=2,prepared_input_path=str(candidate),prepared_input_sha256=digest(candidate.read_bytes()),verification_path=str(verification),verification_sha256=digest(verification.read_bytes()),source_bounded_not_absolute_undisclosed_event_absence=True,holder_scope='ELIGIBLE_PUBLIC_FULLY_PAID_ORDINARY_NON_TREASURY_NO_VOLUNTARY_ELECTIONS',cash_distributions_excluded=True,noncash_claims_excluded=False,input_scope_only=True,daily_path_certified=False,economic_returns_computed=False,total_return_admitted=False,causal_sample_selection_certified=False,execution_admitted=False,backtesting_admitted=False)
assert all(registry[k]==v for k,v in load(parent).items());immutable_write(O/'combined_v2/input_registry.json',encoded(registry))
manifest=dict(schema='endpoint-profile-registry-extension-v1',parent_registry_sha256=digest(parent.read_bytes()),candidate_sha256=digest(candidate.read_bytes()),audit_seal_sha256=digest(seal.read_bytes()),verification_sha256=digest(verification.read_bytes()),registry_sha256=digest(encoded(registry)),code_sha256=digest(Path(__file__).read_bytes()),added_profile=name,old_profiles_unchanged=True,backtesting_admitted=False);manifest['registry_extension_id']=digest(encoded(manifest));immutable_write(O/'combined_v2/registry_extension_manifest.json',encoded(manifest));print('Registered one bounded endpoint input; existing '+str(len(registry)-1)+' profiles unchanged.')
