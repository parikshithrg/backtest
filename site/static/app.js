'use strict';
const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const escapeHTML = value => String(value ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const number = (value, digits = 0) => value == null ? '—' : Number(value).toLocaleString('en-IN', {minimumFractionDigits: digits, maximumFractionDigits: digits});
const dateLabel = value => !value ? '—' : new Date(value.length === 10 ? value + 'T12:00:00' : value).toLocaleDateString('en-IN', {day:'2-digit',month:'short',year:'numeric'});
const timeLabel = value => !value ? '—' : new Date(value).toLocaleString('en-IN', {day:'2-digit',month:'short',hour:'2-digit',minute:'2-digit'});
const providerLabel = value => value === 'nse-public-daily-v1' ? 'NSE public history' : value === 'local-declared-raw-csv-v1' ? 'Stored CSV import' : value;
const color = status => ['PASSED','COMPLETE','VALIDATED'].includes(status) ? 'green' : ['FAILED','REJECTED','BLOCKED','QUARANTINED'].includes(status) ? 'red' : ['RUNNING','QUEUED'].includes(status) ? 'blue' : 'amber';
const statusLabel = status => ({VALIDATED_WITH_REVIEW:'Review required',VALIDATED:'Validated',REJECTED:'Quarantined',COMPLETE:'Complete',PASSED:'Passed',BLOCKED:'Blocked',FAILED:'Failed',RUNNING:'Running',QUEUED:'Queued',INTERRUPTED:'Interrupted',QUARANTINED:'Quarantined'}[status] || status);
const pill = status => `<span class="state-pill ${color(status)}">${escapeHTML(statusLabel(status))}</span>`;
const empty = (title, description, action = '') => `<div class="empty-state"><strong>${escapeHTML(title)}</strong>${escapeHTML(description)}${action}</div>`;
const state = {catalog:null, view:'collection', detail:null, tab:'prices', offset:0, token:'', poll:null, validationId:null, requestId:0};
const titles = {actions:'Original vs corrected',results:'Stock-wise backtests',collection:'Public data collection',dashboard:'Backtest research overview',library:'Stock data library',validation:'Validation & source coverage',lab:'Study lab',history:'Study run history'};

async function api(path, options = {}) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 35000);
  try {
    const response = await fetch(path, {...options, signal:controller.signal, headers:{'Content-Type':'application/json','X-Backtests-Token':state.token, ...options.headers}});
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || `Request failed (${response.status})`);
    return data;
  } catch (error) {
    if (error.name === 'AbortError') throw new Error('Request timed out. The data pull may still be running; refresh the view to check.');
    throw error;
  } finally { clearTimeout(timer); }
}

function toast(message) {
  $('#toast').textContent = message; $('#toast').hidden = false;
  clearTimeout(toast.timer); toast.timer = setTimeout(() => { $('#toast').hidden = true; }, 6500);
}

function latestDatasets() {
  const seen = new Set();
  return (state.catalog?.datasets || []).filter(d => !seen.has(d.instrument.symbol) && seen.add(d.instrument.symbol));
}

function navigate(view, push = true) {
  state.view = view in titles ? view : 'dashboard';
  if (push) history.pushState({}, '', `/?view=${state.view}`);
  $$('[data-page]').forEach(el => { el.hidden = el.dataset.page !== state.view; });
  $$('[data-view]').forEach(el => {
    el.classList.toggle('active', el.dataset.view === state.view);
    if (el.dataset.view === state.view) el.setAttribute('aria-current','page'); else el.removeAttribute('aria-current');
  });
  $('#breadcrumb').textContent = `RESEARCH WORKSPACE / ${state.view === 'lab' ? 'STUDY LAB' : state.view.toUpperCase()}`;
  $('#pageTitle').textContent = titles[state.view];
  document.title = `${titles[state.view]} · Backtests`;
  $('#summary').hidden = ['collection','results','actions'].includes(state.view);
  $('.topbar-actions .primary-button').textContent = state.view==='results'?'＋ New backtest':'＋ Load stock';
  $('.heading-meta span').textContent = state.view === 'collection' ? 'Current priority' : 'Historical execution';
  $('.heading-meta strong').textContent = state.view === 'collection' ? 'Collection only' : 'Admission pending';
  if (state.view === 'results') { window.BacktestResults?.open(); $('.heading-meta span').textContent='Saved experiments'; $('.heading-meta strong').textContent='Conditional research'; }
  if (state.view === 'actions') {
    $('.heading-meta span').textContent='Corporate actions · v2';
    $('.heading-meta strong').textContent='Conditional replay';
    window.loadActionComparison();
  }
  if (state.view === 'collection') window.renderCollection?.();
  if (state.view === 'validation' && state.catalog) loadValidation();
  if (state.view === 'lab') renderCoverage();
  if (state.view !== 'results' && !state.catalog) refresh();
}

function renderSummary() {
  const s = state.catalog.summary;
  const cards = [['Stocks loaded',s.stocks,'Local input-store symbols'],['Dataset versions',s.datasets,'Immutable input snapshots'],['Daily observations',s.bars,'Latest input-store versions'],['Source conflicts',s.conflicts,'Unresolved · field-specific'],['Published backtests',s.published_backtests ?? 0,'Conditional research · see results']];
  $('#summary').innerHTML = cards.map(([label,value,note]) => `<article><span>${label}</span><strong class="${label === 'Source conflicts' && value ? 'amber' : ''}">${number(value)}</strong><small>${note}</small></article>`).join('');
  const last = state.catalog.datasets.map(d => d.last_session).filter(Boolean).sort().at(-1);
  $('#sessionDate').textContent = last ? `Stored through ${dateLabel(last)}` : 'No daily data loaded';
  $('#readiness').innerHTML = [
    ['Versioned source inputs','Stored',true],['Durable execution','Available',true],['Published backtests',s.published_backtests ? String(s.published_backtests) : 'None',Boolean(s.published_backtests)],['Historical data qualification','Conditional',false],['Historical execution','Uncertified',false],['Prospective observation','Inactive',false]
  ].map(([label,status,done]) => `<div class="readiness-row"><span><i class="status-dot ${done?'':'amber'}"></i>${label}</span><strong class="${done?'green':'muted'}">${status}</strong></div>`).join('');
}

function libraryTable(datasets) {
  if (!datasets.length) return empty('No matching datasets', 'Load a stock or change your search.', '<button class="primary-button" data-action="load">＋ Load stock</button>');
  return `<div class="table-scroll"><table><thead><tr><th>Stock</th><th>Daily history</th><th class="num">Sessions</th><th class="num">Last close · ₹</th><th>Validation</th><th>Latest pull</th><th>Actions</th></tr></thead><tbody>${datasets.map(d => `<tr><td class="symbol-info"><button class="symbol-button" data-dataset="${d.dataset_id}">${escapeHTML(d.instrument.symbol)}</button><small class="company" title="${escapeHTML(d.instrument.name)}">${escapeHTML(d.instrument.name)}</small><small>NSE · ${escapeHTML(d.instrument.series)} · ${d.dataset_id.slice(0,8)}</small></td><td class="nowrap">${dateLabel(d.first_session)}<small>to ${dateLabel(d.last_session)}</small></td><td class="num">${number(d.rows)}</td><td class="num nowrap">${number(d.latest_close,2)}<small>Raw exchange close</small></td><td>${pill(d.status)}<small>${d.error_count ? `${number(d.error_count)} errors · ` : ''}${number(d.warning_count)} ${d.warning_count===1?'warning':'warnings'}${d.conflicts ? ` · ${d.conflicts} conflict` : ''}</small></td><td class="nowrap">${dateLabel(d.pulled_at)}<small>${escapeHTML(providerLabel(d.provider))}</small></td><td><div class="table-actions"><button class="secondary-button" data-dataset="${d.dataset_id}">Open data</button><button class="text-button" data-study="${d.dataset_id}">Study ↗</button></div></td></tr>`).join('')}</tbody></table></div><div class="table-foot"><span>${number(datasets.length)} datasets · Daily, unadjusted prices</span><span>Click a symbol for evidence</span></div>`;
}

function renderLibrary() {
  $('#dashboardLibrary').innerHTML = libraryTable(latestDatasets());
  const query = $('#librarySearch').value.trim().toLowerCase();
  const rows = ($('#showVersions').checked ? state.catalog.datasets : latestDatasets()).filter(d => `${d.instrument.symbol} ${d.instrument.name}`.toLowerCase().includes(query));
  $('#fullLibrary').innerHTML = libraryTable(rows);
  $('#libraryCount').textContent = `${rows.length} ${$('#showVersions').checked ? 'versions' : 'stocks'}`;
}

function taskList(tasks) {
  if (!tasks.length) return empty('No data pulls yet', 'Load a stock to start collecting daily history.');
  return tasks.slice(0,6).map(task => {
    const progress = task.steps_total ? Math.min(100,Math.round(100 * task.steps_done / task.steps_total)) : 0;
    return `<div class="task-card"><div><strong>${escapeHTML(task.symbol || 'Stock pull')}</strong><small>${escapeHTML((task.phase || 'queued').replaceAll('_',' '))} · Through ${dateLabel(task.requested_end)}</small>${task.error ? `<div class="task-error">${escapeHTML(task.error)}</div>` : ''}</div><div class="right">${pill(task.status)}${['RUNNING','QUEUED'].includes(task.status) ? `<small>${task.steps_total ? `${task.steps_done} / ${task.steps_total} steps · ${progress}%` : 'Resolving stock'}</small><progress class="task-progress" value="${progress}" max="100" aria-label="Data pull progress"></progress>` : `<small>${timeLabel(task.finished_at_utc || task.started_at_utc)}</small>`}</div></div>`;
  }).join('');
}

function renderTasks(tasks = state.catalog.tasks) {
  state.catalog.tasks = tasks;
  $('#taskCount').textContent = `${tasks.length} recorded`;
  $('#dashboardTasks').innerHTML = taskList(tasks.slice(0,3));
  $('#libraryTasks').innerHTML = taskList(tasks);
  const active = tasks.some(t => ['RUNNING','QUEUED'].includes(t.status));
  $('#pullSubmit').disabled = active;
  $('#pullSubmit').innerHTML = active ? '<span class="spinner"></span> Pull in progress' : 'Load & validate →';
  if (active && !state.poll) state.poll = setInterval(pollTasks,2000);
  if (!active && state.poll) { clearInterval(state.poll); state.poll = null; }
}

async function pollTasks() {
  try {
    const hadActive = state.catalog.tasks.some(t => ['RUNNING','QUEUED'].includes(t.status));
    const tasks = await api('/api/tasks'); renderTasks(tasks);
    if (hadActive && !tasks.some(t => ['RUNNING','QUEUED'].includes(t.status))) {
      await refresh(); toast('Data pull finished. Review the recorded status and validation.');
    }
  } catch (error) { clearInterval(state.poll); state.poll = null; toast(error.message); }
}

function runLabel(run) { return run.profile === 'close-data-check' ? 'Close-price data check' : 'Full OHLCV data check'; }
function runSymbol(run) { return run.symbol || state.catalog.datasets.find(d => d.dataset_id === run.dataset_id)?.instrument.symbol || run.dataset_id.slice(0,8); }
function renderRuns() {
  const runs = state.catalog.runs;
  $('#runCount').textContent = runs.length || '';
  $('#historyCount').textContent = `${runs.length} attempts`;
  $('#recentRuns').innerHTML = runs.length ? runs.slice(0,3).map(r => `<div class="task-card"><div><button class="symbol-button" data-run="${r.run_id}">${escapeHTML(runSymbol(r))}</button><small>${runLabel(r)}</small><small>${timeLabel(r.created_at_utc)}</small></div>${pill(r.status)}</div>`).join('') : empty('No study checks yet','Choose a dataset and prepare study inputs.','<button class="text-button" data-nav="lab">Open Study lab ↗</button>');
  $('#historyTable').innerHTML = runs.length ? `<div class="table-scroll"><table><thead><tr><th>Run / stock</th><th>Study</th><th>Created</th><th>Status</th><th>Evidence</th><th>Actions</th></tr></thead><tbody>${runs.map(r => `<tr><td><button class="symbol-button" data-run="${r.run_id}">${escapeHTML(runSymbol(r))}</button><small class="mono">${r.run_id.slice(0,8)}</small></td><td>${runLabel(r)}<small>Preparation diagnostic</small></td><td>${timeLabel(r.created_at_utc)}</td><td>${pill(r.status)}</td><td>${r.diagnostic ? `${number(r.diagnostic.result.rows)} sessions<small>Inputs checked · No strategy executed</small>` : `<span class="task-error">${escapeHTML(r.error)}</span>`}</td><td><div class="table-actions"><button class="secondary-button" data-run="${r.run_id}">Details</button>${r.status === 'PASSED' ? `<a class="text-button" href="/api/runs/${r.run_id}/packet" download>Export inputs ↓</a>` : ''}</div></td></tr>`).join('')}</tbody></table></div>` : empty('Your research history starts here','Completed checks and blocked attempts will appear here.','<button class="primary-button" data-nav="lab">Prepare first study →</button>');
}

function populateSelectors() {
  const rows = state.catalog.datasets;
  for (const id of ['studyDataset','validationDataset']) {
    const select = $('#' + id), previous = select.value;
    select.innerHTML = rows.length ? rows.map(d => `<option value="${d.dataset_id}">${escapeHTML(d.instrument.symbol)} · ${number(d.rows)} sessions · ${d.dataset_id.slice(0,8)}</option>`).join('') : '<option value="">No dataset loaded</option>';
    if (rows.some(d => d.dataset_id === previous)) select.value = previous;
  }
  $('#studySubmit').disabled = !rows.length;
}

function renderCoverage() {
  const d = state.catalog?.datasets.find(d => d.dataset_id === $('#studyDataset').value);
  if (!d) { $('#studyCoverage').innerHTML = empty('No stock selected','Load a stock in Data library first.'); return; }
  $('#studyDataStatus').outerHTML = `<span id="studyDataStatus" class="state-pill ${color(d.status)}">${escapeHTML(statusLabel(d.status))}</span>`;
  const facts = [['Stock',d.instrument.symbol],['First session',dateLabel(d.first_session)],['Last session',dateLabel(d.last_session)],['Available sessions',number(d.rows)],['Price basis','Raw · unadjusted'],['Warnings',number(d.warning_count)],['Known conflicts',number(d.conflicts)]];
  $('#studyCoverage').innerHTML = factsHTML(facts) + `<p class="card-note">Dataset <span class="mono">${d.dataset_id.slice(0,16)}</span></p>`;
}

function factsHTML(facts) { return `<dl class="result-list">${facts.map(([key,value]) => `<div><dt>${escapeHTML(key)}</dt><dd>${escapeHTML(value)}</dd></div>`).join('')}</dl>`; }

const warningNames = {CALENDAR_NOT_AUTHORITATIVELY_VERIFIED:'Exchange calendar not fully verified',LARGE_OVERNIGHT_MOVE_REVIEW_ACTIONS:'Large overnight move · review corporate actions',KNOWN_SOURCE_CONFLICT:'Unresolved source conflict',PREVIOUS_CLOSE_MISSING:'Previous close missing',PREVIOUS_CLOSE_DISCONTINUITY:'Previous close discontinuity',ZERO_VOLUME:'Zero reported volume',MISSING_REFERENCE_SESSIONS:'Reference sessions missing',EXTRA_SESSIONS_REQUIRE_REVIEW:'Additional sessions require review',INVALID_BAR:'Invalid daily bar',CONFLICTING_DUPLICATE:'Conflicting duplicate',NO_BARS:'No daily observations'};
function validationHTML(detail) {
  const v = detail.validation;
  const grouped = new Map();
  for (const w of [...v.errors,...v.warnings]) {
    const item = grouped.get(w.code) || {count:0, dates:[], notes:[]}; item.count++;
    if (w.session) item.dates.push(w.session);
    if (w.sessions) item.dates.push(...w.sessions);
    if (w.fields) item.notes.push('Fields: ' + w.fields.join(', '));
    if (w.detail) item.notes.push(w.detail);
    grouped.set(w.code,item);
  }
  const metrics = [['Structural errors',number(v.errors.length),v.errors.length ? 'Quarantined' : 'OHLCV checks passed',v.errors.length?'red':'green'],['Source integrity','Verified','Sealed files & source hashes','green'],['Calendar',v.capabilities.verified_calendar?'Verified':'Review','Reference coverage only',v.capabilities.verified_calendar?'green':'amber'],['Historical replay','Not admitted','Events, costs & settlement','amber']];
  return `<div class="validation-metrics">${metrics.map(([label,value,note,c])=>`<div class="metric"><span>${label}</span><strong class="${c}">${value}</strong><small>${note}</small></div>`).join('')}</div><div class="validation-header"><h3>Checks requiring attention</h3>${pill(v.status)}</div>${grouped.size ? `<div class="table-scroll"><table><thead><tr><th>Check</th><th class="num">Occurrences</th><th>Sessions / details</th></tr></thead><tbody>${[...grouped].map(([code,w]) => `<tr><td>${escapeHTML(warningNames[code] || code)}<small class="mono">${escapeHTML(code)}</small></td><td class="num">${number(w.count)}</td><td>${escapeHTML(w.dates.slice(0,6).map(dateLabel).join(' · ') || 'Dataset-wide')}${w.dates.length>6?` +${w.dates.length-6} more`:''}<small>${escapeHTML([...new Set(w.notes)].slice(0,3).join(' · '))}</small></td></tr>`).join('')}</tbody></table></div>` : '<div class="notice">No structural errors or recorded warnings.</div>'}<div class="validation-header"><h3>Study input capabilities</h3><button class="text-button" data-study="${detail.dataset_id}">Use in Study lab ↗</button></div>${factsHTML([['Daily OHLCV',v.capabilities.daily_ohlcv?'Available':'Blocked'],['Verified exchange calendar',v.capabilities.verified_calendar?'Available':'Not available'],['Corporate-action replay','Not admitted'],['Historical execution','Blocked']])}<p class="card-note">Warnings remain attached to the dataset. Each study checks its own required fields and history.</p>`;
}

async function loadValidation() {
  const id = $('#validationDataset').value;
  if (!id) { $('#validationBody').innerHTML = empty('No datasets to validate','Load a stock to see its data checks.'); return; }
  state.validationId = id;
  $('#validationBody').innerHTML = '<div class="loading-state"><span class="spinner"></span> Verifying source fingerprints…</div>';
  try { const detail = await api(`/api/datasets/${id}`); if (state.validationId === id) $('#validationBody').innerHTML = validationHTML(detail); }
  catch(error) { if (state.validationId === id) $('#validationBody').innerHTML = `<div class="notice error">${escapeHTML(error.message)}</div>`; }
}

async function openDataset(id, offset = 0) {
  const request = ++state.requestId;
  if (!$('#datasetDialog').open) { state.tab = 'prices'; $('#datasetDialog').showModal(); }
  $('#detailBody').innerHTML = '<div class="loading-state"><span class="spinner"></span> Verifying and loading dataset…</div>';
  try {
    const detail = await api(`/api/datasets/${id}?offset=${offset}&limit=25`);
    if (request !== state.requestId) return;
    state.detail = detail; state.offset = offset;
    $('#detailTitle').textContent = `${detail.instrument.symbol} · Daily evidence`;
    $('#detailSubtitle').textContent = `${detail.instrument.name} · NSE · ${detail.instrument.isin}`;
    $('#detailStats').innerHTML = [['Sessions',number(detail.validation.rows_stored)],['Coverage',`${dateLabel(detail.validation.first_session)} → ${dateLabel(detail.validation.last_session)}`],['Last close · ₹',number(detail.latest_close,2)],['Price basis','Raw · unadjusted']].map(([label,value])=>`<div><small>${label}</small><strong>${escapeHTML(value)}</strong></div>`).join('');
    $('#detailId').textContent = `Dataset ${id.slice(0,16)}`;
    $('#detailId').title = id;
    $('#validationDownload').href = `/api/datasets/${id}/validation.json`;
    $('#detailUse').dataset.study = id;
    renderDetail();
  } catch(error) { $('#detailBody').innerHTML = `<div class="notice error">${escapeHTML(error.message)}</div>`; }
}

function renderDetail() {
  const d = state.detail; if (!d) return;
  $$('[data-tab]').forEach(el => { const active = el.dataset.tab === state.tab; el.setAttribute('aria-selected',String(active)); el.tabIndex = active ? 0 : -1; });
  if (state.tab === 'validation') $('#detailBody').innerHTML = validationHTML(d);
  else if (state.tab === 'sources') $('#detailBody').innerHTML = `<div class="table-scroll"><table><thead><tr><th>Source request</th><th>Captured</th><th class="num">Bytes</th><th>Fingerprint</th></tr></thead><tbody>${d.captures.map(c=>`<tr><td><strong>${c.url.startsWith('local-import:')?'Declared local snapshot':'NSE public endpoint'}</strong><span class="source-url">${escapeHTML(c.url)}</span></td><td class="nowrap">${dateLabel(c.retrieved_at_utc)}<small>${c.status} · ${escapeHTML(c.content_type)}</small></td><td class="num">${number(c.bytes)}</td><td><span class="hash" title="${escapeHTML(c.sha256)}">${c.sha256.slice(0,16)}</span><small class="green">SHA256 verified</small></td></tr>`).join('')}</tbody></table></div>`;
  else if (state.tab === 'actions') $('#detailBody').innerHTML = d.actions.length ? `<div class="notice">Source observations only. These are not fully admitted replay terms.</div><div class="table-scroll"><table><thead><tr><th>Ex-date</th><th>Record date</th><th>Observation</th></tr></thead><tbody>${d.actions.map(a=>`<tr><td class="nowrap">${dateLabel(a.ex_date)}</td><td class="nowrap">${dateLabel(a.record_date)}</td><td>${escapeHTML(a.purpose)}<small>Replay terms unverified</small></td></tr>`).join('')}</tbody></table></div>` : empty('No action observations in this snapshot','An empty or absent action source does not establish an action-free history.');
  else $('#detailBody').innerHTML = `<div class="table-scroll"><table><thead><tr><th>Session</th><th class="num">Open</th><th class="num">High</th><th class="num">Low</th><th class="num">Close</th><th class="num">Volume</th></tr></thead><tbody>${d.bars.map(b=>`<tr><td class="nowrap">${dateLabel(b.session)}</td>${['open','high','low','close'].map(k=>`<td class="num">${number(b[k],2)}</td>`).join('')}<td class="num">${number(b.volume)}</td></tr>`).join('')}</tbody></table></div><div class="pager"><span>${number(state.offset + 1)}–${number(Math.min(state.offset+25,d.total_rows))} of ${number(d.total_rows)} · Latest first</span><div><button class="secondary-button" data-page-offset="${Math.max(0,state.offset-25)}" ${state.offset===0?'disabled':''}>Previous</button><button class="secondary-button" data-page-offset="${state.offset+25}" ${state.offset+25>=d.total_rows?'disabled':''}>Next</button></div></div>`;
}

function showStudyResult(run, target = '#studyResult') {
  const data = run.diagnostic?.result;
  const link = run.status === 'PASSED' ? `<a class="primary-button" href="/api/runs/${run.run_id}/packet" download>Export study inputs ↓</a>` : '';
  $(target).innerHTML = `<div class="result-banner"><div><strong class="${color(run.status)}">${run.status==='PASSED'?'Study inputs prepared':'Preparation blocked'}</strong><p>${escapeHTML(run.error || 'Required input checks passed. No trading strategy was executed.')}</p></div>${link}</div>${factsHTML([['Stock',runSymbol(run)],['Profile',runLabel(run)],['Dataset',run.dataset_id.slice(0,16)],['Run ID',run.run_id.slice(0,16)],...(data?[['Sessions',number(data.rows)],['First session',dateLabel(data.first_session)],['Last session',dateLabel(data.last_session)],['Preparation ID',run.preparation_id.slice(0,16)]]:[])])}`;
}

async function refresh() {
  if (state.view === 'actions' && state.catalog) return window.loadActionComparison();
  if (state.view === 'results') { await window.BacktestResults?.refresh(); return; }
  $('#refreshButton').disabled = true;
  try {
    const catalog = await api('/api/overview'); state.catalog = catalog; state.token = catalog.csrf_token;
    $('#connection').className = `source-state${catalog.integrity_errors.length?' error':''}`;
    $('#connection span').textContent = catalog.integrity_errors.length ? 'Integrity issue detected' : 'Data engine ready';
    $('#pageError').hidden = !catalog.integrity_errors.length;
    if (catalog.integrity_errors.length) $('#pageError').textContent = catalog.integrity_errors.map(e=>`Dataset ${e.dataset_id.slice(0,8)}: ${e.error}`).join(' · ');
    const end = $('#pullForm [name=end]'); end.max = catalog.completed_through; if (!end.value) end.value = catalog.completed_through;
    $('#pullForm [name=start]').max = catalog.completed_through;
    renderSummary(); renderLibrary(); populateSelectors(); renderTasks(); renderRuns(); renderCoverage();
    if (state.view === 'collection') window.renderCollection?.();
    if (state.view === 'validation') loadValidation();
    $('#loading').hidden = true; $('#content').hidden = false;
    $('#updatedAt').textContent = `View updated ${timeLabel(new Date().toISOString())}`;
  } catch(error) {
    $('#connection').className = 'source-state error'; $('#connection span').textContent = 'Connection unavailable';
    $('#pageError').hidden = false; $('#pageError').textContent = error.message; $('#loading').hidden = true;
  } finally { $('#refreshButton').disabled = false; }
}

document.addEventListener('click', async event => {
  const target = event.target.closest('button,a'); if (!target) return;
  if (target.dataset.view || target.dataset.nav) { event.preventDefault(); navigate(target.dataset.view || target.dataset.nav); window.scrollTo({top:0}); }
  if (target.dataset.action === 'load' && state.view === 'results') { window.BacktestResults?.launch(); return; }
  if (target.dataset.action === 'load') { navigate('dashboard'); $('#stockSymbol').focus(); $('#loadCard').scrollIntoView({block:'center'}); }
  if (target.dataset.action === 'close-dialog') $('#datasetDialog').close();
  if (target.dataset.action === 'close-run') $('#runDialog').close();
  if (target.dataset.dataset) await openDataset(target.dataset.dataset);
  if (target.dataset.study) { $('#datasetDialog').close(); navigate('lab'); $('#studyDataset').value = target.dataset.study; renderCoverage(); }
  if (target.dataset.tab) { state.tab = target.dataset.tab; renderDetail(); }
  if (target.dataset.pageOffset) await openDataset(state.detail.dataset_id,Number(target.dataset.pageOffset));
  if (target.dataset.run) {
    $('#runDialog').showModal(); $('#runBody').textContent = 'Loading run evidence…';
    try { showStudyResult(await api(`/api/runs/${target.dataset.run}`),'#runBody'); }
    catch(error) { $('#runBody').textContent = error.message; }
  }
});

$('#pullForm').addEventListener('submit',async event => {
  event.preventDefault(); const form = new FormData(event.target);
  $('#pullSubmit').disabled = true;
  try {
    await api('/api/pulls',{method:'POST',body:JSON.stringify({symbol:form.get('symbol').trim(),start:form.get('start') || null,end:form.get('end'),refresh:form.has('refresh')})});
    toast('Stock pull started. Progress will update below.'); await refresh();
  } catch(error) { toast(error.message); $('#pullSubmit').disabled = false; }
});

$('#studyForm').addEventListener('submit',async event => {
  event.preventDefault(); const form = new FormData(event.target); $('#studySubmit').disabled = true;
  try {
    const run = await api('/api/studies',{method:'POST',body:JSON.stringify({dataset_id:form.get('dataset_id'),profile:form.get('profile'),min_bars:Number(form.get('min_bars')),strict_calendar:form.has('strict_calendar')})});
    $('#studyResultCard').hidden = false;
    $('#studyResultState').className = `state-pill ${color(run.status)}`; $('#studyResultState').textContent = statusLabel(run.status);
    showStudyResult(run); await refresh(); $('#studyResultCard').scrollIntoView({block:'center'});
  } catch(error) { toast(error.message); }
  finally { $('#studySubmit').disabled = !state.catalog?.datasets.length; }
});

$('#librarySearch').addEventListener('input',renderLibrary);
$('#showVersions').addEventListener('change',renderLibrary);
$('#validationDataset').addEventListener('change',loadValidation);
$('#studyDataset').addEventListener('change',renderCoverage);
$('#refreshButton').addEventListener('click',refresh);
function theme(value) {
  document.documentElement.dataset.theme = value;
  $('#themeToggle').textContent = value === 'light' ? '☾' : '☼';
  $('#themeToggle').setAttribute('aria-label',`Switch to ${value==='light'?'dark':'light'} theme`);
}
$('#themeToggle').addEventListener('click',()=>{ const value = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light'; theme(value); try {localStorage.setItem('backtests-theme',value);} catch {} });
try { theme(localStorage.getItem('backtests-theme') || 'light'); } catch { theme('light'); }
$('.tab-list').addEventListener('keydown', event => {
  if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
  const buttons = $$('[data-tab]'), index = buttons.findIndex(b=>b.dataset.tab===state.tab);
  const next = buttons[(index + (event.key==='ArrowRight'?1:3)) % buttons.length];
  state.tab = next.dataset.tab; renderDetail(); next.focus(); event.preventDefault();
});
for (const dialog of $$('dialog')) dialog.addEventListener('click', event => { if (event.target === dialog) { const rect=dialog.getBoundingClientRect(); if (event.clientX<rect.left || event.clientX>rect.right || event.clientY<rect.top || event.clientY>rect.bottom) dialog.close(); } });
window.addEventListener('popstate',()=>navigate(new URLSearchParams(location.search).get('view'),false));
navigate(new URLSearchParams(location.search).get('view') || 'results',false);
