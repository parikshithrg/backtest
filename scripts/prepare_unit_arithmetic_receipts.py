"""Prepare exact, explicitly hypothetical entitlement receipts; no price studies."""
import sys,json
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'src'))
from backtests.data_store import digest,encoded,immutable_write
from backtests.compound_unit_rules import entitlement_for_units
O=R/'outputs/accounting-window-20261216/unit_receipts';load=lambda p:json.loads(p.read_text())

def main():
 paths=[R/'outputs/unit-followup-20261216/combined/results.json',R/'outputs/compound-accounting-20261216/combined_v2/case_results.json',R/'outputs/compound-accounting-20261216/combined_v2/event_catalog.json']
 for p in paths:immutable_write(O/'inputs'/p.name,p.read_bytes())
 prior=load(paths[0]);latest=load(paths[1]);catalog={e['case_id']:e for e in load(paths[2])};cases={}
 for item in prior:
  p=item['result'];rule=p.get('canonical_rule')
  if rule:cases[p['case_id']]=dict(case_id=p['case_id'],symbol=p['symbol'],canonical_rule=rule,canonical_entitlement=rule['declared_total_units_per_old_unit'],primary_evidence=p['source_packet']['primary_evidence'])
 for p in latest.values():
  if p.get('canonical_entitlement') is not None:cases[p['case_id']]=dict(case_id=p['case_id'],symbol=p['symbol'],canonical_rule=p.get('canonical_rule'),canonical_entitlement=p['canonical_entitlement'],primary_evidence=p['primary_evidence'])
 assert len(cases)==14
 known={'AVANTIFEED':3,'BAJAJFINSV':10,'BAJFINANCE':10,'CCL':10,'CUPID':20,'JBMA':4,'MINDACORP':10,'TECHM':4,'TITAN':20,'360ONE':4,'CGCL':4,'GPIL':4,'VBL':Fraction(5,2)}
 scope=dict(profile='retrospective_conditional_entitlement_arithmetic',hypothetical_not_actual_holding=True,eligible_fully_paid_whole_old_units=True,quantity_inputs=[0,1,2,7,100],no_holder_receipt_or_tradability_assumed=True,fractional_claims_kept_exact=True,price_adjustments_applied=False,causal_sample_selection_admitted=False,economic_return_study_admitted=False,execution_admitted=False,backtesting_admitted=False)
 proof={};receipts=[]
 for cid,p in sorted(cases.items()):
  q=p['canonical_entitlement'];factor=Fraction(q['numerator'],q['denominator']);assert factor==known[p['symbol']];assert catalog[cid]['canonical_entitlement']==q
  for e in p['primary_evidence']:
   path=Path(e['native_path']);body=path.read_bytes();h=e['source_sha256'];assert digest(body)==h
   proof[h]=dict(native_path=str(path),bytes=len(body))
  for units in scope['quantity_inputs']:
   exact=units*factor
   if p['canonical_rule']:
    arithmetic=entitlement_for_units(units,p['canonical_rule']);assert Fraction(**arithmetic['total_exact_units'])==exact
   else:
    whole=exact.numerator//exact.denominator;frac=exact-whole;arithmetic=dict(old_units=units,total_exact_units={'numerator':exact.numerator,'denominator':exact.denominator},whole_units=whole,fractional_units={'numerator':frac.numerator,'denominator':frac.denominator},fractional_intermediate_stages=[],fractional_settlement_required=bool(frac),rounding_applied=False,cash_in_lieu_assumed=False,prices_adjusted=False,backtesting_admitted=False)
   receipt=dict(case_id=cid,symbol=p['symbol'],profile=scope['profile'],scope=scope,old_units=units,arithmetic=arithmetic,source_hashes=sorted({e['source_sha256'] for e in p['primary_evidence']}),arithmetic_ready=True,actual_historical_holding_certified=False,economic_return_study_admitted=False,execution_admitted=False,backtesting_admitted=False)
   receipt['receipt_id']=digest(encoded(receipt));receipts.append(receipt)
 summary=dict(cases=14,stocks=len({p['symbol'] for p in cases.values()}),hypothetical_receipts=len(receipts),quantities_per_case=5,receipts_with_fractional_settlement_required=sum(r['arithmetic']['fractional_settlement_required'] for r in receipts),price_factors_applied=0,actual_holdings_certified=0,economic_return_studies_admitted=0,backtesting_admitted=False)
 for name,data in [('scope.json',scope),('cases.json',cases),('receipts.json',receipts),('source_proof.json',proof),('summary.json',summary)]:immutable_write(O/name,encoded(data))
 code={str(p.relative_to(R)):digest(p.read_bytes()) for p in [Path(__file__),R/'src/backtests/compound_unit_rules.py']};manifest=dict(inputs={str(p.relative_to(R)):digest(p.read_bytes()) for p in paths},code_hashes=code,scope_hash=digest(encoded(scope)),receipt_hash=digest(encoded(receipts)),backtesting_admitted=False);manifest['preparation_id']=digest(encoded(manifest));immutable_write(O/'manifest.json',encoded(manifest));print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
