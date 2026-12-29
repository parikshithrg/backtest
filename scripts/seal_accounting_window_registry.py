"""Seal exact receipt linkage and predecessor capture attribution for registry."""
import sys,json
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
O=R/'outputs/accounting-window-20261216';load=lambda p:json.loads(p.read_text())

def main():
 receipts=load(O/'unit_receipts/receipts.json');cases=load(O/'unit_receipts/cases.json');app=load(O/'applicability/per_case.json');seen=set()
 for r in receipts:
  key=r['case_id'];qty=r['old_units'];assert (key,qty) not in seen;seen.add((key,qty));c=cases[key];a=app[key]
  assert c['canonical_entitlement']==a['canonical_entitlement'] and c['symbol']==r['symbol']==a['symbol']
  assert r['source_hashes']==sorted({e['source_sha256'] for e in c['primary_evidence']})
  assert digest(encoded({k:v for k,v in r.items() if k!='receipt_id'}))==r['receipt_id']
  q=c['canonical_entitlement'];v=r['arithmetic']['total_exact_units'];assert Fraction(v['numerator'],v['denominator'])==qty*Fraction(q['numerator'],q['denominator'])
  assert r['scope']['hypothetical_not_actual_holding'] and not r['scope']['causal_sample_selection_admitted'] and not r['actual_historical_holding_certified'] and not r['execution_admitted'] and not r['backtesting_admitted']
 assert seen=={(cid,q) for cid in cases for q in [0,1,2,7,100]} and len(seen)==70
 chains=[R/'outputs/unit-followup-20261216/coordinator/native_proof.json',R/'outputs/compound-accounting-20261216/coordinator_v2/native_proof.json'];captures={};chainhashes={}
 for i,p in enumerate(chains):
  b=p.read_bytes();immutable_write(O/'coordinator/provenance'/str(i)/p.name,b);chainhashes[str(p.relative_to(R))]=digest(b)
  for h,proof in json.loads(b).items():
   caps=[proof['capture']] if 'capture' in proof else list(proof.get('captures',{}).values())
   for cap in caps:
    assert digest(encoded({k:v for k,v in cap.items() if k!='capture_id'}))==cap['capture_id']
    captures.setdefault(h,{})[cap['capture_id']]=cap
 unitproof=load(O/'unit_receipts/source_proof.json');attribution={}
 for h,p in unitproof.items():
  b=Path(p['native_path']).read_bytes();assert digest(b)==h and h in captures and b.startswith(b'%PDF-')
  for cap in captures[h].values():assert cap['status']==200 and cap['bytes']==len(b) and cap['sha256']==h
  target=O/'coordinator/native'/h[:2]/h;immutable_write(target,b);attribution[h]=dict(frozen_path=str(target),captures=captures[h],bytes=len(b))
 immutable_write(O/'coordinator/unit_source_attribution.json',encoded(attribution))
 evidence=dict(original_registry_manifest_sha256=digest((O/'coordinator/manifest.json').read_bytes()),receipt_sha256=digest((O/'unit_receipts/receipts.json').read_bytes()),registry_sha256=digest((O/'combined/registry.json').read_bytes()),predecessor_proof_hashes=chainhashes,unit_source_attribution_sha256=digest(encoded(attribution)),unit_sources_attributed=len(attribution),exact_receipt_linkage_checks=70,all_declared_profiles_remain_non_executing=True,backtesting_admitted=False)
 evidence['release_id']=digest(encoded(evidence));immutable_write(O/'combined/release_manifest.json',encoded(evidence));print(json.dumps({k:v for k,v in evidence.items() if not k.endswith('sha256')},indent=2))
if __name__=='__main__':main()
