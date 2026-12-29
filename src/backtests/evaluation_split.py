"""Immutable research split reservations and explicit prospective activation gates.

This module reserves dates; it does not certify strategy preregistration, data
availability or historical execution. Existing historical runners are unchanged.
"""
from pathlib import Path
from datetime import date,datetime,timezone
from .data_store import encoded,digest,immutable_write

REQUIRED_ROLES=('hypothesis','qualified_inputs','membership_policy','benchmarks','inference','prospective_logging')

def _day(value):
 if not isinstance(value,str) or date.fromisoformat(value).isoformat()!=value:raise ValueError('Canonical split date required')
 return date.fromisoformat(value)

def validate_contract(v):
 if v.get('schema')!='LOCKED_EVALUATION_SPLIT_V1' or v.get('state')!='LOCKED_RESERVATION_NOT_ACTIVATED':raise ValueError('Locked reservation required')
 created=datetime.fromisoformat(v['locked_at_utc'])
 if created.tzinfo is None:raise ValueError('Timezone-aware lock required')
 parts=v['historical_partitions']+[v['reserved_prospective']];ids=set();last=None
 for p in parts:
  start,end=_day(p['start']),_day(p['end'])
  if start>end or p['id'] in ids or last is not None and start<=last:raise ValueError('Unique ordered nonoverlapping partitions required')
  ids.add(p['id']);last=end
 if any(p.get('pristine_OOS') is not False for p in v['historical_partitions']):raise ValueError('Historical pristine-OOS claim refused')
 future=v['reserved_prospective']
 if _day(future['start'])<=_day(v['client_lock_date']) or future.get('activation_state')!='BLOCKED_PENDING_PREREGISTRATION_AND_QUALIFIED_INPUTS' or future.get('exchange_session_count') is not None:raise ValueError('Future dates and explicit inactive/unknown-calendar state required')
 if v.get('no_strategy_preregistration_claim') is not True or v.get('historical_pristine_OOS') is not False:raise ValueError('No automatic preregistration/OOS claim permitted')
 if set(v['activation_artifact_roles'])!=set(REQUIRED_ROLES):raise ValueError('All activation evidence roles required')
 return v

def lock_contract(path,proposal,*,locked_at_utc):
 v=dict(proposal,schema='LOCKED_EVALUATION_SPLIT_V1',state='LOCKED_RESERVATION_NOT_ACTIVATED',locked_at_utc=locked_at_utc,activation_artifact_roles=list(REQUIRED_ROLES),future_reuse_rule='Changed rule/exposure after reservation begins requires a new future contract; never relabel used history as untouched')
 validate_contract(v);immutable_write(path,encoded(v));return v

def classify_date(contract,session):
 validate_contract(contract);value=_day(session)
 for part in contract['historical_partitions']+[contract['reserved_prospective']]:
  if _day(part['start'])<=value<=_day(part['end']):return dict(partition=part['id'],pristine_OOS=False,prospective_reserved=part is contract['reserved_prospective'],activation_required=part is contract['reserved_prospective'])
 return dict(partition='OUTSIDE_LOCKED_SCOPE',pristine_OOS=False,prospective_reserved=False,activation_required=False)

def validate_activation(contract,receipt,*,root):
 """Verify explicit, pinned pre-window attestations; not proof of their truth."""
 import json,hashlib
 validate_contract(contract);root=Path(root).resolve()
 if receipt.get('state')!='FROZEN_PROSPECTIVE_ACTIVATION' or receipt.get('contract_sha256')!=digest(encoded(contract)):raise ValueError('Exact split binding required')
 when=datetime.fromisoformat(receipt['registered_at_utc'])
 lock=datetime.fromisoformat(contract['locked_at_utc']);deadline=datetime.fromisoformat(contract['reserved_prospective']['start']+'T00:00:00+05:30')
 if when.tzinfo is None or not lock<=when<deadline:raise ValueError('Activation must freeze after reservation lock and before protected calendar window')
 if receipt.get('protected_outcomes_inspected') is not False or receipt.get('prior_strategy_result_exposure')!='DISCLOSED' or not receipt.get('trial_id'):raise ValueError('Explicit exposure/trial record required')
 roles=receipt.get('artifacts',{})
 if set(roles)!=set(REQUIRED_ROLES):raise ValueError('Missing preregistration/input/benchmark/logging evidence')
 paths=[]
 for role,ref in roles.items():
  path=(root/ref['path']).resolve()
  if not path.is_relative_to(root):raise ValueError('Activation evidence outside project')
  paths.append(path)
  if hashlib.sha256(path.read_bytes()).hexdigest()!=ref['sha256']:raise ValueError('Activation artifact changed')
  proof=json.loads(path.read_text())
  if proof.get('state')!='FROZEN' or proof.get('role')!=role or proof.get('contract_sha256')!=receipt['contract_sha256'] or proof.get('trial_id')!=receipt['trial_id']:raise ValueError('Exact scoped frozen evidence required')
 if len(set(paths))!=len(REQUIRED_ROLES):raise ValueError('Distinct activation role records required')
 return dict(state='ACTIVATION_BINDINGS_VERIFIED',trial_id=receipt['trial_id'],historical_truth_certified=False,live_orders_admitted=False)

def authorize_date(contract,session,*,purpose,activation=None,root=None):
 status=classify_date(contract,session)
 if status['partition']=='OUTSIDE_LOCKED_SCOPE':raise ValueError('Date outside locked scope')
 if status['prospective_reserved']:
  if purpose!='prospective_evaluation' or activation is None or root is None:raise ValueError('Protected reservation remains blocked')
  validate_activation(contract,activation,root=root)
 elif purpose not in ('development','retrospective_evaluation'):raise ValueError('Historical dates are not pristine prospective evaluation')
 return dict(status,purpose=purpose,access_admitted=True,pristine_OOS=False,qualification='Calendar/exposure binding only; actual causal input and strategy admission required separately')
