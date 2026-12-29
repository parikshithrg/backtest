'use strict';
let collectionReport=null,collectionTimer=null;
function periodLabel(value) {
  if (!value) return '—';
  if (/^\d{4}$/.test(value)) return value;
  return value.length===7 ? new Date(value+'-15T12:00:00').toLocaleDateString('en-IN',{month:'short',year:'numeric'}) : dateLabel(value);
}
function collectionTable(rows,stock=false) {
  if (!rows.length) return empty('No observations collected yet','The collection status above shows the current progress.');
  return `<div class="table-scroll${stock?' collection-stock-scroll':''}"><table><thead><tr><th>Instrument / series</th><th>Frequency</th><th>First available</th><th>Latest observation</th><th class="num">Observations</th><th>Source</th><th>Data</th></tr></thead><tbody>${rows.map(r=>`<tr><td><strong>${escapeHTML(r.symbol || r.name)}</strong><small class="company">${escapeHTML(r.symbol ? r.name : r.unit)}</small><small class="mono">${escapeHTML(r.series_id)}</small></td><td>${r.frequency==='annual'?'Annual':r.frequency==='monthly'?'Monthly average':'Daily'}<small>${escapeHTML(r.currency || '')}</small></td><td class="nowrap">${periodLabel(r.first)}</td><td class="nowrap">${periodLabel(r.last)}</td><td class="num">${number(r.observations)}</td><td>${escapeHTML(r.provider)}<small>${r.observations?'Raw values retained':'No published prices collected'}</small></td><td>${r.observations?`<a class="text-button" download href="/api/collection/export?series_id=${encodeURIComponent(r.series_id)}">CSV ↓</a>`:'<span class="state-pill amber">No prices</span>'}</td></tr>`).join('')}</tbody></table></div>`;
}
function renderCollectionStocks() {
  if (!collectionReport) return;
  const q=$('#collectionSearch').value.toLowerCase().trim();
  const rows=collectionReport.series.filter(r=>r.asset_class==='equity' && r.current_constituent!==false && `${r.symbol} ${r.name}`.toLowerCase().includes(q));
  $('#collectionStocks').innerHTML=collectionTable(rows,true);
}
window.renderCollection=async function() {
  if(state.view!=='collection')return;
  clearTimeout(collectionTimer);
  try {
    const report=await api('/api/collection');collectionReport=report;
    if(state.view!=='collection')return;
    const stocks=report.series.filter(r=>r.asset_class==='equity' && r.current_constituent!==false);
    const commodities=report.series.filter(r=>r.asset_class==='commodity');
    const fx=report.series.filter(r=>r.asset_class==='forex');
    const indices=report.series.filter(r=>r.asset_class==='index');
    const bse=report.series.filter(r=>r.asset_class==='equity_alternate_exchange' && r.exchange==='BSE');
    const loaded=stocks.filter(r=>r.observations>0).length;
    $('#collectionMetrics').innerHTML=[['Constituents with data',`${loaded} / ${stocks.length}`,'Official snapshot retained'],['Commodity series',commodities.length,'Daily futures + monthly benchmarks'],['Forex series',fx.length,'Direct references + labelled crosses'],['Working observations',number(report.total_observations),'Older raw archives preserved'],['Source payloads',number(report.source_count),'Original bytes & fingerprints']].map(([label,value,note])=>`<article><span>${label}</span><strong>${value}</strong><small>${note}</small></article>`).join('');
    const progress=report.collection_status || {};
    const running=progress.status==='RUNNING';
    $('#collectionStatus').className=`state-pill ${running?'blue':progress.status==='FAILED'?'red':'green'}`;
    $('#collectionStatus').textContent=running?'Collecting':progress.status==='FAILED'?'Collection failed':'Stored · coverage review';
    $('#collectionProgress').textContent=running ? `Collecting: ${(progress.phase||'sources').replaceAll('_',' ')}${progress.window_start?' · '+progress.window_start+' → '+progress.window_end:''}. Latest completed coverage is shown below.` : `Stocks from 1 Jan 2000 or later first observation · Macro ranges unchanged · Updated ${timeLabel(report.generated_at_utc)}. Frequencies, source definitions and unavailable history stay explicit.`;
    $('#collectionUniverse').textContent=`${loaded} with prices · ${stocks.length} official constituent records`;
    $('#collectionMacro').innerHTML=`<div class="validation-header"><h3>Global commodities</h3><span class="micro-copy">USD benchmarks · No spot/futures splicing</span></div>${collectionTable(commodities)}<div class="validation-header"><h3>USD/INR & EUR/INR</h3><span class="micro-copy">Same-date reference crosses labelled separately</span></div>${collectionTable(fx)}<div class="validation-header"><h3>NIFTY 500 index</h3><span class="micro-copy">Provider histories kept separately</span></div>${collectionTable(indices)}`;
    if(bse.length) $('#collectionMacro').innerHTML+=`<div class="validation-header"><h3>BSE stock histories</h3><span class="micro-copy">${bse.filter(r=>r.observations>0).length} collected · Separate exchange</span></div>${collectionTable(bse,true)}<p class="card-note">Exact current ISIN links. BSE quotes remain separate from NSE; historical identity and full inception coverage remain unverified.</p>`;
    renderCollectionStocks();
    if (running) collectionTimer=setTimeout(window.renderCollection,5000);
  } catch(error) {$('#collectionProgress').textContent=error.message;$('#collectionStatus').textContent='Unavailable';}
};
$('#collectionSearch').addEventListener('input',renderCollectionStocks);
if(state.view==='collection')window.renderCollection();
