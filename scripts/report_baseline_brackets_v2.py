"""Summarize every sealed path without selection or parameter search."""
from pathlib import Path
from decimal import Decimal as D,localcontext,Context
from datetime import date
from collections import Counter
import json,csv,hashlib
R=Path(__file__).resolve().parents[1];O=R/'outputs/baseline-brackets-20261220';result=json.loads((O/'results/result.json').read_text())
def put(p,v):
 with p.open('x') as f:json.dump(v,f,indent=2);f.write('\n')
def writecsv(p,rows):
 with p.open('x',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
metrics=[]
with localcontext(Context(prec=60)):
 for key,r in result['results'].items():
  pnls=[D(t['net_pnl']) for t in r['trades']];wins=[p for p in pnls if p>0];losses=[p for p in pnls if p<0];marks=r['marks'];ending=D(marks[-1]['equity']);peak=D(100000);mdd=D(0)
  for m in marks:
   eq=D(m['equity']);peak=max(peak,eq);mdd=max(mdd,(peak-eq)/peak)
  days=(date.fromisoformat(marks[-1]['session'])-date.fromisoformat(marks[0]['session'])).days
  charges=sum(D(f['costs']['total']) for f in r['fills']);closed=sum(pnls,D(0));change=ending-D(100000)
  row=dict(path=key,closed_trades=len(pnls),wins=len(wins),losses=len(losses),win_rate_pct=str(D(len(wins))/len(pnls)*100 if pnls else 0),net_profit_factor=str(sum(wins)/-sum(losses)) if losses else None,closed_net_pnl=str(closed),ending_equity=str(ending),equity_change=str(change),account_return_pct=str(change/1000),ACT365_fixed_CAGR_pct=str(((ending/D(100000))**(D(365)/days)-1)*100),max_drawdown_pct=str(mdd*100),model_costs=str(charges),net_expectancy=str(closed/len(pnls)) if pnls else None,exposure_pct=str(D(sum(m['units']>0 for m in marks))/len(marks)*100),same_day_exits=sum(t['same_day_exit'] for t in r['trades']),ambiguous_sessions=len(r['ambiguous_sessions']),opening_gap_budget_rejections=sum(d['reason']=='OPENING_GAP_ALLOCATION_CAP' for d in r['decisions']),ending_units=marks[-1]['units'],pending_cash=marks[-1]['pending_cash'],exit_counts=dict(Counter(t['exit']['reason'] for t in r['trades'])),rejection_counts=dict(Counter(d['reason'] for d in r['decisions'])),worst_trade_net_return_pct=str(min(D(t['net_return']) for t in r['trades'])*100) if pnls else None)
  metrics.append(row)
  trades=[dict(entry=t['entry']['session'],exit=t['exit']['session'],entry_quantity=t['entry']['quantity'],exit_quantity=t['exit']['quantity'],entry_price=t['entry']['price'],exit_price=t['exit']['price'],exit_reason=t['exit']['reason'],entry_notional=t['entry_notional'],gross_pnl=t['gross_pnl'],model_costs=t['model_costs'],net_pnl=t['net_pnl'],net_return=t['net_return'],holding_observations=t['holding_observations'],holding_calendar_days=t['holding_calendar_days'],same_day_exit=t['same_day_exit'],bonus_events='|'.join(t['bonus_events'])) for t in r['trades']]
  if trades:writecsv(O/'results'/f'{key}_trades.csv',trades)
  writecsv(O/'results'/f'{key}_equity.csv',marks)
 put(O/'results/metrics.json',dict(initial_cash='100000',allocation='25000',first_session=marks[0]['session'],last_session=marks[-1]['session'],observations=len(marks),elapsed_calendar_days=days,primary_path=result['spec']['primary_path'],paths=metrics))
 writecsv(O/'results/metrics.csv',[{k:(json.dumps(v,sort_keys=True) if isinstance(v,dict) else v) for k,v in row.items()} for row in metrics])
print(json.dumps(metrics,indent=2))
# Standard standalone figure: all scenarios on equal, predeclared STOP_FIRST_NATIVE branch.
try:
 import matplotlib;matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,(ax,dd)=plt.subplots(2,1,figsize=(11,6),sharex=True,gridspec_kw={'height_ratios':[3,1]})
 for scenario,color in [('LIGHT','#16846a'),('CENTRAL','#1475c8'),('HEAVY','#bc4966')]:
  r=result['results'][scenario+'_STOP_FIRST_NATIVE'];xs=[date.fromisoformat(m['session']) for m in r['marks']];ys=[float(m['equity']) for m in r['marks']];peak=100000;draw=[]
  for y in ys:peak=max(peak,y);draw.append((y/peak-1)*100)
  ax.plot(xs,ys,label=scenario,color=color,linewidth=1.5);dd.plot(xs,draw,color=color,linewidth=1)
 ax.axhline(100000,color='#8793a0',linestyle='--',linewidth=.8);ax.legend();ax.set_ylabel('Model account equity (INR)');ax.set_title('RELIANCE 20/50 SMA · INR25,000 entry cap · 5% stop / 10% target\nPredeclared STOP_FIRST / native LOW paths; dividends excluded')
 dd.set_ylabel('Drawdown %');ax.grid(alpha=.18);dd.grid(alpha=.18);fig.tight_layout();fig.savefig(O/'results/equity.png',dpi=160);plt.close(fig)
except ImportError:pass
