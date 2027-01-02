(() => {
 const base='/api/action-comparison/';
 const E=id=>document.getElementById(id);
 const fmt=v=>number(+v,2), money=v=>'₹'+fmt(v), pct=v=>fmt(v)+'%';
 const diff=(v,u='')=>'<strong class="'+(v<0?'neg':v>0?'pos':'')+'">'+(v>0?'+':'')+fmt(v)+u+'</strong>';
 const table=(head,body,cls='')=>'<div class="wrap '+cls+'"><table><thead><tr>'+head.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+body+'</tbody></table></div>';
 const row=(cells,on=false)=>'<tr class="'+(on?'selected':'')+'">'+cells.map(c=>'<td>'+c+'</td>').join('')+'</tr>';
 const dl=(file,label)=>'<a download href="'+base+file+'.csv">'+label+' ↓</a>';
 const bookName=b=>b==='NONPOSITIVE_RS'?'Candidate':'Reference';
 const pretty=c=>c.includes('HEAVY')?'Heavy':'Central';
 const label=c=>pretty(c)+' · '+c.slice(-4).replace('_','');
 const pick=(v,t)=>'<button class="pick" data-key="'+escapeHTML(v)+'">'+escapeHTML(t)+'</button>';
 function bars(a,b){
  const bar=(n,y,color)=>'<rect x="'+(112*Math.min(0,n)/75+56)+'" y="'+y+'" width="'+112*Math.abs(n)/75+'" height="8" rx="2" fill="'+color+'"/>';
  return '<svg aria-hidden="true" class="mini" viewBox="0 0 112 24"><path d="M56 0V24" stroke="#94a3b8"/>'+bar(a,2,'#9baabd')+bar(b,14,'#2388d6')+'</svg>';
 }
 let book='NONPOSITIVE_RS',test='HEAVY_SYMBOL_ASC',query='',filter='all',data;
 function render(){
  const independent=test.startsWith('independent');
  const current=independent?'independent':'ALL_IN_25K_'+book+'_'+test;
  const cost=test.includes('HEAVY')?'HEAVY':'CENTRAL';
  const chosen=x=>x.case===current&&x.book===book&&x.cost===cost;
  const summary=data.comparison.find(chosen);
  let lines='';
  for(const r of data.portfolio.filter(x=>x.mode==='conditional'&&x.case.includes(book))){
   const o=data.portfolio.find(y=>y.case===r.case&&y.mode==='control');
   lines+=row([pick(r.case.split(book+'_')[1],label(r.case)),bars(o.return_pct,r.return_pct),pct(o.return_pct),'<b>'+pct(r.return_pct)+'</b>',diff(r.return_pct-o.return_pct,' pp'),money(r.accrual),pct(o.drawdown_pct)+' → '+pct(r.drawdown_pct),o.closes+' → '+r.closes],current===r.case);
  }
  E('caTotals').innerHTML=table(['Execution','Return','Original','Corrected*','Change','Receivables','Max drawdown','Closed trades'],lines);
  E('caCase').innerHTML=data.comparison.filter(x=>x.book===book).map(x=>{
   const v=x.case==='independent'?'independent_'+x.cost:x.case.split(book+'_')[1];
   return '<option value="'+v+'" '+(v===test?'selected':'')+'>'+(x.case==='independent'?'Independent · '+pretty(x.cost):'Shared · '+label(x.case))+'</option>';
  }).join('');
  E('caRange').textContent=(independent?'Independent episodes · Available history from 2000 · Sums across separate accounts':'Shared account · From 1 Jan 2024 · Open marks excluded')+' · Closed net '+money(summary.original)+' → '+money(summary.conditional);
  list();
  function list(){
   const visible=data.stocks.filter(x=>chosen(x)&&x.symbol.includes(query.toUpperCase().trim())&&(filter==='all'||(filter==='changed'?+x.original!==+x.conditional:filter==='pending'?+x.pending>0:+x.closes>0)));
   visible.sort((a,b)=>Math.abs(b.conditional-b.original)-Math.abs(a.conditional-a.original)||a.symbol.localeCompare(b.symbol));
   E('caCount').textContent=visible.length+' of 500 stocks';
   const pf=v=>v==='INF'?'∞':v?fmt(v):'—';
   E('caRows').innerHTML=table(['Stock','Closes','Original net','Corrected net*','Change ₹','Dividends','Profit factor','Pending'],visible.map(x=>row([pick(x.symbol,x.symbol),x.original_count+' → '+x.closes,money(x.original),money(x.conditional),diff(x.conditional-x.original),money(x.closed_accrual),pf(x.original_PF)+' → '+pf(x.conditional_PF),x.pending])).join('')||'<tr><td colspan="8">No matches. Try another symbol or filter.</td></tr>','stocklist');
   E('caDetail').innerHTML='';
  }
  E('caSearch').oninput=e=>{query=e.target.value;list()};
  E('caFilter').onchange=e=>{filter=e.target.value;list()};
  E('caRows').onclick=e=>{
   const sym=e.target.closest('[data-key]')?.dataset.key;if(!sym)return;
   const changed=data.changes.filter(r=>chosen(r)&&r.symbol===sym);
   const ev=data.claims.filter(r=>chosen(r)&&r.symbol===sym);
   const net=v=>v===''?'—':money(v);
   E('caDetail').innerHTML='<h2>'+escapeHTML(sym)+' · Changed trades</h2>'+(changed.length?table(['Entry','Original exit','Replay exit','Original net','Replay before dividend','Claim'],changed.map(r=>row([r.entry,r.control_exit||'—',r.conditional_exit||'—',net(r.control_net),net(r.conditional_net),net(r.receivable)])).join('')):'<p class="hint">No closed-trade changes for this case.</p>')+ev.map(v=>'<p class="hint">'+v.day+' · '+escapeHTML(v.kind==='unit'?v.terms:v.units+' shares × ₹'+v.rate+' = '+money(v.amount)+(v.new_stop?' · Stop '+v.old_stop+' → '+v.new_stop:''))+'</p>').join('');
  };
 }
 window.loadActionComparison=async()=>{
  const root=E('ca');
  try{
   const r=await fetch(base+'dashboard.json');if(!r.ok)throw Error('Comparison unavailable or integrity check failed.');
   data=await r.json();
   root.innerHTML='<article><header><div><div class="caption">SHARED CAPITAL · 1 JAN 2024 – 24 DEC 2026</div><h2>Portfolio returns</h2></div><select id="caBook" aria-label="Strategy"><option value="NONPOSITIVE_RS">Candidate · Nonpositive RS</option><option value="SECTOR200_LEADER">Reference · Sector leader</option></select></header>'+
   '<div class="tools hint">₹1 lakh initial cash · Four positions · ₹25,000 entry cap <span class="right"><i class="legend"></i>Original<i class="legend blue"></i>Corrected*</span></div><div id="caTotals"></div>'+
   '<div class="noticebox">* Conditional replay. Returns include open marks and gross dividend claims. Unconfirmed payments stay out of buying power. Bonus shares use NSE trading dates. Special dividends reduce existing brackets. Strategy rules are unchanged.</div>'+
   '<div class="tools hint">Select a row to inspect stocks. ASC and DESC set alphabetical priority. Change in percentage points. '+dl('portfolio','Portfolio CSV')+'</div></article>'+
   '<article><header><div><div class="caption">CLOSED TRADES · AFTER COSTS</div><h2>Stock comparison</h2></div><span id="caCount" class="hint"></span></header><div class="tools"><label>Account and costs<select id="caCase"></select></label><label>Symbol<input type="search" placeholder="Search 500 stocks" id="caSearch"></label><label>Show<select id="caFilter"><option value="all">All stocks</option><option value="changed">Changed results</option><option value="active">Closed trades</option><option value="pending">Pending positions</option></select></label></div>'+
   '<div class="hint" id="caRange"></div><div class="hint">Select a symbol to see changed trades. Sorted by absolute change. Zero closes means no realized evidence.</div><div id="caDetail"></div><div id="caRows"></div><div class="downloads">'+dl('stocks','All stock cases')+dl('trades','Paired trades')+dl('claims','Action ledger')+'</div></article>'+
   '<article><details><summary>Evidence · 11 dividend decisions and 5 bonus trading dates</summary><p class="hint">Historical holdings are eligibility proxies. Payment schedules and exchange admission do not prove broker credits. Data gaps and unresolved positions remain.</p>'+table(['Stock','Ex-date','Rate ₹','Tradable from','Source'],data.evidence.map(x=>row([x.symbol,x.ex,x.amount||'—',x.tradable_on||'—','<a target="_blank" rel="noopener noreferrer" href="'+escapeHTML(x.url)+'">Source ↗</a>'])).join(''))+dl('evidence','Evidence notes')+'</details></article>';
   E('caBook').value=book;E('caSearch').value=query;E('caFilter').value=filter;
   E('caBook').onchange=e=>{book=e.target.value;render()};
   E('caCase').onchange=e=>{test=e.target.value;render()};
   E('caTotals').onclick=e=>{const k=e.target.closest('[data-key]')?.dataset.key;if(k){test=k;render()}};
   render();
  }catch(err){root.textContent=err.message;}
 };
})();
