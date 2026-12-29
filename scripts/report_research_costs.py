import csv,json
from pathlib import Path
from decimal import Decimal as D
p=Path('/home/parikshith/Documents/Backtests/outputs/research-confirmation-20261228/costs')
rows=list(csv.DictReader((p/'primary_stock_results.csv').open()));index={(r['symbol'],r['strategy'],r['book'],r['cost']):r for r in rows}
def passrow(r):return r['pf_screen_eligible']=='True' and int(r['closed_trades'])>=20 and r['individual_stock_profit_factor'] and D(r['individual_stock_profit_factor'])>1
summary=[];paired=[]
for strategy in ['BASELINE','MARKET','SECTOR','BOTH','RSI2_PULLBACK']:
 for book in ['SHADOW','SELECTED']:
  cs=[r for r in rows if r['strategy']==strategy and r['book']==book and r['cost']=='CENTRAL'];hs=[index[(r['symbol'],strategy,book,'HEAVY')] for r in cs]
  summary.append(dict(strategy=strategy,book=book,central_screen=sum(bool(passrow(r)) for r in cs),heavy_screen=sum(bool(passrow(r)) for r in hs),both_screen=sum(bool(passrow(c) and passrow(h)) for c,h in zip(cs,hs)),central_unresolved=sum(int(r['unresolved_boundary_claims'])>0 for r in cs),heavy_unresolved=sum(int(r['unresolved_boundary_claims'])>0 for r in hs)))
  for c,h in zip(cs,hs):
   paired.append(dict(symbol=c['symbol'],strategy=strategy,book=book,central_pf=c['individual_stock_profit_factor'],central_trades=c['closed_trades'],central_pnl=c['closed_net_pnl'],heavy_pf=h['individual_stock_profit_factor'],heavy_trades=h['closed_trades'],heavy_pnl=h['closed_net_pnl'],central_screen=bool(passrow(c)),heavy_screen=bool(passrow(h)),central_status=c['status'],heavy_status=h['status']))
with (p/'paired_stock_cost_comparison.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(paired[0]));w.writeheader();w.writerows(paired)
(p/'cost_screen_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
for r in paired:
 if r['symbol'] in ['AEGISLOG','MUTHOOTFIN','NEULANDLAB'] and r['strategy']=='RSI2_PULLBACK' and r['book']=='SELECTED':print(r)
