"""Build isolated copies of the frozen kernels with explicit pre-open and sale hooks."""
from pathlib import Path
root=Path.home()/'Documents/Backtests'
def replace(a,b):
 global text
 assert text.count(a)==1,a
 text=text.replace(a,b)
text=(root/'src/backtests/verified_fee_kernel.py').read_text().replace('from .','from backtests.')
replace('def simulate(bundle','def run(bundle')
replace('*,rules,','*,journal,symbol,rules,')
replace("  q=position['quantity'];entry=", """  if not journal.allow_sale(position,symbol,dates[i]):
   if 'stop' in reason:pending_stop=True
   return False
  q=position['quantity'];entry=""")
replace('  today_factor=1',"""  journal.before(symbol,bar.session,position,__import__('math').prod(e['multiplier'] for e in bundle.events if e['effective_on']==bar.session))
  released=journal.release(bar.session);cash+=released;spendable+=released
  today_factor=1""")
replace('immediate_bonus_sellability_hypothesis=True','immediate_bonus_sellability_hypothesis=False')
replace('units=units,raw_close=cl','units=units,receivable=journal.balance,raw_close=cl')
Path('independent.py').write_text(text)
text=(root/'scripts/zerodha_shared_cash_adapter.py').read_text()
replace('def simulate_instruments(','def run(')
replace('*,config,','*,journal,config,')
replace("            p=positions[symbol];q=", """            if not journal.allow_sale(positions[symbol],symbol,row['session']):
                if 'stop' in reason:states[symbol]['pending_stop']=True
                return False
            p=positions[symbol];q=""")
replace('            # Apply same',"""            for symbol,p in positions.items():
                row=available.get(symbol,{})
                journal.before(symbol,day,p,__import__('math').prod(e['multiplier'] for e in row.get('events',())))
                if p.get('blocked'):freeze(symbol,day,p['blocked'])
            released=journal.release(day);cash+=released;spendable+=released
            # Apply same""")
replace('marks.append(dict(session=day,cash=cash','marks.append(dict(session=day,receivable=journal.balance,conditional_equity=cash+active_value+frozen_value+journal.balance,cash=cash')
replace("replay=D(SPEC['initial_cash'])","replay=D(SPEC['initial_cash'])+journal.paid")
Path('shared.py').write_text(text)
