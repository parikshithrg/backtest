#!/usr/bin/env python3
"""Independent annual reconciliation against original unmodified source shards."""
from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal as D,localcontext
import csv,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from backtests.backtest_service import verify_pins,atomic_json
from backtests.execution_terms import context
SRC=ROOT/'outputs/top10-marketcap-strategies-v1';OUT=ROOT/'outputs/top10-yearly-results-v1'
def load(p):
 p=Path(p);return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_text())
def read(p):return list(csv.DictReader(Path(p).open()))
def main():
 counts=Counter();pins=load(OUT/'preservation_pins.json');verify_pins(pins);manifest=load(SRC/'manifest.json');verify_pins(manifest['pins']);source=read(SRC/'published_stock_wise_results.csv');expected={};pending={}
 for symbol in manifest['symbols']:
  d=load(SRC/'daily'/f'{symbol}.json.gz')
  for row in [r for r in source if r['symbol']==symbol and r['timeframe']=='DAILY']:
   k=symbol,row['strategy'],row['book'],row['cost'];es=d['details'][row['strategy']+'_'+row['cost']];path=row['cost']+'_STOP_FIRST_NATIVE'
   expected[k]=[(t['entry']['session'],t['exit']['session'],D(t['net_pnl'])) for e in es for t in e['paths'][path]['trades']]
   claims={c['episode_id']:c for c in d['claims'] if c['strategy']==row['strategy'] and c['cost']==row['cost'] and c['path']==path};pp=[]
   for e in es:
    p=e['paths'][path]['ending_position']
    if p:pp.append((p['entry']['session'],claims[e['episode_id']]['known_on'] if e['episode_id'] in claims else None))
   pending[k]=pp
   assert len(pp)==int(row['unresolved_boundary_claims'])+int(row['terminal_open_entries'])
  with gzip.open(SRC/'intraday'/symbol/'trades.jsonl.gz','rt') as f:
   for line in f:
    t=json.loads(line);k=symbol,t['strategy'],t['book'],t['cost'];expected.setdefault(k,[]).append((t['entry']['timestamp'][:10],t['exit']['timestamp'][:10],D(t['net_pnl'])))
  for row in [r for r in source if r['symbol']==symbol and r['timeframe']=='5MIN']:
   k=symbol,row['strategy'],row['book'],row['cost'];expected.setdefault(k,[]);summary=load(SRC/'intraday'/symbol/'summary.json');p=next(r['unresolved_claim'] for r in summary['results'] if (r['strategy'],r['book'],r['cost'])==k[1:]);pending[k]=[(p['entry']['timestamp'][:10],p['timestamp'][:10])] if p else []
 assert len(expected)==260
 with localcontext(context()):
  for basis,column in [('exit',1),('entry',0)]:
   rows=read(OUT/f'yearly_{basis}_long.csv');wide=read(OUT/f'yearly_{basis}_both_costs.csv');assert len(rows)==5742;assert len(wide)==2871
   assert len({(r['symbol'],r['strategy'],r['book'],r['cost'],r['year']) for r in rows})==len(rows)
   rr={(r['symbol'],r['strategy'],r['book'],r['cost'],r['year']):r for r in rows};grouped=defaultdict(list)
   for r in rows:
    if r['symbol']=='JIO_PLATFORMS_UNAVAILABLE':
     assert all(r[k]=='' for k in ['closed_trades','profit_factor','net_profit_INR','open_positions_at_period_end','unresolved_positions_at_period_end']);assert r['coverage_state']=='MISSING_FROZEN_DATASET_NOT_JIOFIN';counts['missing_year_slots_not_zero']+=1;continue
    k=r['symbol'],r['strategy'],r['book'],r['cost'];ts=expected[k];year=r['year'];tt=[t for t in ts if t[column][:4]==year];cutoff=r['period_end'];gain=sum((max(t[2],D(0)) for t in tt),D(0));loss=sum((max(-t[2],D(0)) for t in tt),D(0));net=gain-loss
    if r['closed_trades']=='':
     assert not tt;assert r['net_profit_INR']=='' and r['profit_factor']=='';assert r['performance_state']=='NO_PERFORMANCE_ESTIMATE';counts['unestimated_coverage_rows']+=1
    else:
     assert int(r['closed_trades'])==len(tt);assert D(r['net_profit_INR'])==net;assert D(r['closed_gains_INR'])==gain and D(r['closed_losses_INR'])==loss
     pf=str(gain/loss) if loss else 'INF' if gain else '';assert r['profit_factor']==pf
     if 0<len(tt)<20:assert 'SMALL_SAMPLE_LT20' in r['flags'];counts['small_sample_flags']+=1
     if not tt:assert 'NO_CLOSED_TRADES' in r['flags']
    open_n=sum(e<=cutoff<x for e,x,n in ts);unresolved=0
    for e,known in pending[k]:
     if e<=cutoff:
      if known is not None and known<=cutoff:unresolved+=1
      else:open_n+=1
    assert int(r['open_positions_at_period_end'])==open_n;assert int(r['unresolved_positions_at_period_end'])==unresolved
    assert int(r['new_unresolved_positions_in_year'])==sum(known is not None and known[:4]==year for e,known in pending[k]);assert int(r['unclosed_entries_from_this_entry_year_at_snapshot'])==sum(e[:4]==year for e,known in pending[k])
    assert r['period_end']==('2026-12-24' if year=='2026' else year+'-12-31')
    if year=='2026':assert 'PARTIAL_2026' in r['flags'];counts['partial_2026_flags']+=1
    grouped[k].append(r);counts['annual_metric_and_position_rows']+=1
   for base in source:
    k=base['symbol'],base['strategy'],base['book'],base['cost'];rs=grouped[k];assert sum(int(r['closed_trades'] or 0) for r in rs)==int(base['closed_trades']);assert sum((D(r['net_profit_INR'] or 0) for r in rs),D(0))==D(base['closed_net_pnl']);g=sum((D(r['closed_gains_INR'] or 0) for r in rs),D(0));l=sum((D(r['closed_losses_INR'] or 0) for r in rs),D(0));assert (str(g/l) if l else 'INF' if g else '')==base['individual_stock_profit_factor'];counts['full_history_reconciliations']+=1
   for w in wide:
    for cost in ['CENTRAL','HEAVY']:
     r=rr[w['symbol'],w['strategy'],w['book'],cost,w['year']]
     for field in ['profit_factor','closed_trades','net_profit_INR','open_positions_at_period_end','unresolved_positions_at_period_end','flags','coverage_state']:assert w[cost.lower()+'_'+field]==r[field]
    counts['side_by_side_rows']+=1
  ledger=read(OUT/'closed_trade_attribution.csv');assert len(ledger)==sum(len(ts) for ts in expected.values())==28125
  attribution=Counter((r['symbol'],r['strategy'],r['book'],r['cost'],r['entry_date'],r['exit_date'],D(r['net_pnl'])) for r in ledger);raw=Counter((*key,e,x,n) for key,ts in expected.items() for e,x,n in ts);assert attribution==raw
  counts['unaltered_source_trade_attributions']=len(ledger)
  assert len(read(OUT/'pending_positions.csv'))==sum(len(pp) for pp in pending.values())==280;counts['pending_positions']=280
 verify_pins(pins);verify_pins(manifest['pins']);result=dict(status='PASS',counts=dict(counts),prior_release_artifact_pins=len(pins),original_source_core_pins=len(manifest['pins']),engine_rerun=False,rules_changed=False,validated_edge=False);atomic_json(OUT/'independent_verification.json',result);print(json.dumps(result))
if __name__=='__main__':main()
