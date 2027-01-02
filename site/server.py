"""Independent local Backtests site. Run: python3 site/server.py (port 8521)."""
import argparse
import hashlib
from dataclasses import asdict
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import re
import secrets
import sys
import threading
from urllib.parse import parse_qs, urlsplit
import uuid
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from backtests.data_store import DatasetStore, atomic_json, immutable_write, utc_now
from backtests.data_pipeline import DataPipeline, PullRequest
from backtests.market_provider import NSEProvider, PublicHTTP
from backtests.study_inputs import StudyRegistry, StudySpec, prepare_study
from backtests.stock_history_scope import STOCK_START
from backtests.collection_reader import read_report,series_page,export_csv


def cutoff():
    return (datetime.now(ZoneInfo('Asia/Kolkata')).date() - timedelta(days=1)).isoformat()


class SiteService:
    def __init__(self, store_root=None, run_root=None, collection_root=None):
        self.store = DatasetStore(store_root or ROOT / 'data/market_store')
        self.run_root = Path(run_root or ROOT / 'outputs/site-runs-v1')
        self.collection_root=Path(collection_root or (ROOT/'data/public_collection' if store_root is None else Path(store_root).parent/'public_collection'))
        self.pull_lock = threading.Lock()
        self.token = secrets.token_urlsafe(32)
        self._backtest_jobs = None
        self._results_reader = None
        self.backtest_job_root = (ROOT/'data/backtest_jobs' if store_root is None else Path(store_root).parent/'backtest_jobs')
        # A process restart does not leave old progress looking live forever.
        for path in (self.store.root / 'site-tasks').glob('*.json'):
            task = json.loads(path.read_text())
            if task['status'] in ('QUEUED', 'RUNNING'):
                task.update(status='INTERRUPTED', finished_at_utc=utc_now(),
                            error='Server stopped during this pull. Submit the same range to resume from cache.')
                atomic_json(path, task)

    def backtest_jobs(self):
        if self._backtest_jobs is None:
            from backtests.job_service import JobQueue
            self._backtest_jobs = JobQueue(self.backtest_job_root)
        return self._backtest_jobs

    def results_reader(self):
        if self._results_reader is None:
            from backtests.results_reader import ResultsReader
            self._results_reader = ResultsReader(self.backtest_jobs())
        return self._results_reader

    def detail(self, dataset_id):
        # Verify sealed files and raw sources on each request; cache never bypasses integrity.
        manifest, files = self.store.load(dataset_id)
        instrument = json.loads(files['instrument.json'])
        validation = json.loads(files['validation.json'])
        metadata = manifest['payload']['metadata']
        captures = {c['capture_id']: c for c in metadata['captures']}
        actions = json.loads(files['actions.json'])
        bars = [json.loads(line) for line in files['bars.jsonl'].splitlines()]
        bars=[b for b in bars if b['session']>=STOCK_START]
        return dict(dataset_id=dataset_id, instrument=instrument, metadata=metadata, working_start=STOCK_START,
                    validation=validation, actions=actions, captures=list(captures.values()),
                    bars=bars, latest_close=bars[-1]['close'] if bars else None,
                    pulled_at=max((c['retrieved_at_utc'] for c in captures.values()), default=None))

    @staticmethod
    def summary(detail):
        v = detail['validation']
        return dict(dataset_id=detail['dataset_id'], instrument=detail['instrument'],
                    rows=len(detail['bars']), first_session=detail['bars'][0]['session'] if detail['bars'] else None, last_session=detail['bars'][-1]['session'] if detail['bars'] else None,
                    status=v['status'], warning_count=len(v['warnings']), error_count=len(v['errors']),
                    conflicts=len(v['known_conflicts']), pulled_at=detail['pulled_at'],
                    latest_close=detail['latest_close'], provider=detail['metadata']['provider'])

    def tasks(self):
        records = []
        for folder in ('site-tasks', 'jobs'):
            for path in (self.store.root / folder).glob('*.json'):
                record = json.loads(path.read_text())
                if folder == 'jobs' and any(r.get('job_id') == record.get('job_id') for r in records):
                    continue
                request = record.get('request', {})
                records.append({k: v for k, v in dict(record,
                    symbol=record.get('symbol') or request.get('symbol'),
                    requested_end=record.get('requested_end') or request.get('end')).items() if k != 'captures'})
        records.sort(key=lambda r: r.get('started_at_utc', ''), reverse=True)
        return records[:30]

    def load_run(self, run_id):
        if not re.fullmatch('[0-9a-f]{32}', run_id):
            raise ValueError('Invalid run identifier')
        return json.loads((self.run_root / (run_id + '.json')).read_text())

    def runs(self):
        records = []
        for path in self.run_root.glob('*.json'):
            record = self.load_run(path.stem)
            records.append({k: v for k, v in record.items() if k != 'packet'})
        return sorted(records, key=lambda r: r['created_at_utc'], reverse=True)

    def catalog(self):
        datasets, errors = [], []
        for path in (self.store.root / 'datasets').glob('*/manifest.json'):
            try:
                datasets.append(self.summary(self.detail(path.parent.name)))
            except (ValueError, OSError, KeyError, TypeError) as error:
                errors.append(dict(dataset_id=path.parent.name, error=str(error)))
        datasets.sort(key=lambda d: (d['pulled_at'] or '', d['dataset_id']), reverse=True)
        latest = {}
        for d in datasets:
            latest.setdefault(d['instrument']['symbol'], d)
        current = list(latest.values())
        return dict(datasets=datasets, integrity_errors=errors, completed_through=cutoff(),
                    summary=dict(stocks=len(current), datasets=len(datasets),
                                 bars=sum(d['rows'] for d in current),
                                 conflicts=sum(d['conflicts'] for d in current),
                                 rejected=sum(d['error_count'] > 0 for d in datasets) + len(errors),
                                 historical_runs=0,
                                 published_backtests=sum(r['publication_complete'] for r in self.backtest_jobs().list())),
                    csrf_token=self.token, tasks=self.tasks(), runs=self.runs(),
                    admission=dict(scope='STRICT_HISTORICAL_EXECUTION_NOT_PRODUCT_MILESTONES',
                                   historical_execution=False, milestones_complete=2, milestones_remaining=4,
                                   blockers=['Corporate-action replay and evidence',
                                             'Historical charges and settlement', 'Relevant source conflicts']))

    def pull(self, values):
        allowed = {'symbol', 'start', 'end', 'refresh'}
        if set(values) - allowed:
            raise ValueError('Unknown pull option')
        symbol = values.get('symbol', '')
        if not isinstance(symbol, str) or not 1 <= len(symbol.strip()) <= 120:
            raise ValueError('Enter an NSE symbol or exact company name')
        end = date.fromisoformat(values.get('end') or cutoff())
        start = max(date.fromisoformat(values['start']) if values.get('start') else date.fromisoformat(STOCK_START),date.fromisoformat(STOCK_START))
        if not isinstance(values.get('refresh', False), bool):
            raise ValueError('Refresh must be true or false')
        request = PullRequest(symbol.strip(), end, date.fromisoformat(cutoff()), start,
                              values.get('refresh', False))
        if not self.pull_lock.acquire(blocking=False):
            raise RuntimeError('A stock pull is already running. Its progress is shown under Data library.')
        task_id = uuid.uuid4().hex
        task = dict(task_id=task_id, symbol=request.symbol, status='QUEUED', phase='queued',
                    started_at_utc=utc_now(), steps_done=0, steps_total=None,
                    requested_start=start.isoformat() if start else 'NSE listing', requested_end=end.isoformat())
        task_path = self.store.root / 'site-tasks' / (task_id + '.json')
        try:
            atomic_json(task_path, task)
        except Exception:
            self.pull_lock.release()
            raise

        def worker():
            try:
                provider = NSEProvider(PublicHTTP(self.store), self.store)

                def progress(event):
                    task.update(event)
                    atomic_json(task_path, task)

                dataset_id = DataPipeline(self.store, provider, progress=progress).pull(request)
                task.update(dataset_id=dataset_id, finished_at_utc=utc_now())
            except Exception as error:
                task.update(status='FAILED', error=str(error), finished_at_utc=utc_now())
            finally:
                try:
                    atomic_json(task_path, task)
                finally:
                    self.pull_lock.release()

        threading.Thread(target=worker, daemon=True).start()
        return dict(task_id=task_id, status='QUEUED')

    def prepare(self, values):
        if set(values) - {'dataset_id', 'profile', 'min_bars', 'strict_calendar'}:
            raise ValueError('Unknown study option')
        dataset_id = values.get('dataset_id', '')
        self.store.check_id(dataset_id)
        profile = values.get('profile', 'close-data-check')
        profiles = {'close-data-check': ('close',), 'ohlcv-data-check': ('open', 'high', 'low', 'close', 'volume')}
        if profile not in profiles:
            raise ValueError('Historical strategy execution is not admitted. Select an available data check.')
        if not isinstance(values.get('strict_calendar', False), bool):
            raise ValueError('Strict calendar must be true or false')
        capabilities = ('daily_ohlcv', 'verified_calendar') if values.get('strict_calendar') else ('daily_ohlcv',)
        spec = StudySpec(profile, values.get('min_bars', 252), profiles[profile], capabilities)
        run_id = uuid.uuid4().hex
        record = dict(run_id=run_id, dataset_id=dataset_id, profile=profile, spec=asdict(spec),
                      kind='data_preparation_diagnostic', created_at_utc=utc_now())
        try:
            registry = StudyRegistry()
            registry.register(spec, lambda p: dict(rows=len(p.records), first_session=p.records[0]['session'],
                                                   last_session=p.records[-1]['session']), version='site-data-check-v1')
            diagnostic = registry.run(self.store, dataset_id, profile)
            prepared = prepare_study(self.store, dataset_id, spec)
            packet = dict(preparation_id=prepared.preparation_id, dataset_id=dataset_id, runner_id=profile,
                          instrument=dict(prepared.instrument), price_basis=prepared.price_basis,
                          data_origin=prepared.data_origin, spec=asdict(spec),
                          records=[dict(r) for r in prepared.records])
            # Source checks are repeated before creating a downloadable packet.
            self.store.load(dataset_id)
            record.update(status='PASSED', symbol=prepared.instrument['symbol'], diagnostic=diagnostic,
                          preparation_id=prepared.preparation_id, packet=packet)
        except (ValueError, KeyError, OSError, TypeError) as error:
            record.update(status='BLOCKED', error=str(error))
        body = (json.dumps(record, default=str, sort_keys=True, indent=2) + '\n').encode()
        immutable_write(self.run_root / (run_id + '.json'), body)
        return {k: v for k, v in record.items() if k != 'packet'}


class Handler(BaseHTTPRequestHandler):
    server_version = 'BacktestsLocal/1.0'
    static = {'/': 'index.html', '/index.html': 'index.html', '/styles.css': 'styles.css', '/app.js': 'app.js',
              '/favicon.svg': 'favicon.svg', '/collection.js':'collection.js', '/results.js':'results.js', '/results.css':'results.css',
              '/four-arm-report.css':'four-arm-report.css',
              '/actions.js':'actions.js', '/actions.css':'actions.css'}

    def log_message(self, fmt, *args):
        pass

    def send(self, status, body, content_type='application/json; charset=utf-8', download=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, default=str).encode()
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'same-origin')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'")
        if download:
            self.send_header('Content-Disposition', 'attachment; filename="' + download + '"')
        self.end_headers()
        self.wfile.write(body)

    def local_request(self):
        host = self.headers.get('Host', '')
        allowed = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        if host not in allowed:
            raise PermissionError('Use the local Backtests address')
        origin = self.headers.get('Origin')
        if origin and origin not in {'http://' + h for h in allowed}:
            raise PermissionError('Cross-origin requests are not allowed')

    def do_GET(self):
        try:
            self.local_request()
            url = urlsplit(self.path)
            path = url.path
            service = self.server.service
            if path.startswith('/api/action-comparison/'):
                name = path.split('/api/action-comparison/', 1)[1]
                if name not in {'dashboard.json', 'portfolio.csv', 'stocks.csv', 'evidence.csv', 'trades.csv', 'claims.csv'}:
                    raise ValueError('Unknown comparison file')
                folder = ROOT / 'outputs' / 'corporate-action-replay-v2'
                pins = json.loads((folder / 'publication.json').read_text())
                body = (folder / name).read_bytes()
                if hashlib.sha256(body).hexdigest() != pins['files'][name]:
                    raise ValueError('Comparison integrity check failed')
                if name == 'dashboard.json':
                    return self.send(200, body)
                return self.send(200, body, 'text/csv; charset=utf-8', download=name)
            research_roots={'/research/four-arm-trend':'outputs/four-arm-trend-20261228',
                            '/research/mean-reversion':'outputs/mean-reversion-20261228',
                            '/research/confirmation':'outputs/research-confirmation-20261228'}
            research_prefix=next((p for p in research_roots if path==p or path.startswith(p+'/')),None)
            if research_prefix:
                folder=ROOT/research_roots[research_prefix]
                name='results.html' if path==research_prefix else path.removeprefix(research_prefix+'/')
                publication=json.loads((folder/'publication.json').read_text())
                if publication.get('status')!='COMPLETE_CONDITIONAL_RESEARCH' or name not in publication['files']:
                    raise ValueError('Unknown published research artifact')
                body=(folder/name).read_bytes()
                if hashlib.sha256(body).hexdigest()!=publication['files'][name]:raise ValueError('Research artifact integrity check failed')
                content_type='text/html; charset=utf-8' if name=='results.html' else 'text/csv; charset=utf-8' if name.endswith('.csv') else 'application/pdf' if name.endswith('.pdf') else 'text/plain; charset=utf-8'
                return self.send(200,body,content_type,download=None if name=='results.html' else name)
            if path in self.static:
                file = Path(__file__).parent / 'static' / self.static[path]
                content_type = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
                return self.send(200, file.read_bytes(), content_type)
            if path == '/api/overview':
                return self.send(200, service.catalog())
            if path == '/api/results/catalog':
                return self.send(200,dict(service.results_reader().catalog(),csrf_token=service.token))
            if path.startswith('/api/results/'):
                pieces=path.split('/');reader=service.results_reader();query=parse_qs(url.query)
                if path == '/api/results/compare':
                    return self.send(200,reader.compare(query.get('left',[''])[0],query.get('right',[''])[0],query.get('symbol',[''])[0]))
                if len(pieces) not in (4,5):raise ValueError('Invalid results route')
                job_id=pieces[3]
                filters=dict(path=query.get('path',[None])[0],search=query.get('search',[''])[0],state=query.get('state',['all'])[0],min_trades=int(query.get('min_trades',['0'])[0]),min_pf=query.get('min_pf',[None])[0],sort=query.get('sort',['symbol'])[0],descending=query.get('descending',['0'])[0]=='1')
                if len(pieces)==4:return self.send(200,reader.table(job_id,**filters,offset=int(query.get('offset',['0'])[0]),limit=int(query.get('limit',['50'])[0])))
                if pieces[4]=='export':return self.send(200,reader.export(job_id,**filters),'text/csv; charset=utf-8','backtests-'+job_id[:8]+'.csv')
                if pieces[4] in ('stock','trades'):
                    symbol=query.get('symbol',[''])[0];selected_path=query.get('path',[''])[0]
                    if pieces[4]=='trades':return self.send(200,reader.trade_export(job_id,symbol,selected_path),'text/csv; charset=utf-8','backtests-'+symbol+'-trades.csv')
                    return self.send(200,reader.detail(job_id,symbol,selected_path,offset=int(query.get('offset',['0'])[0]),limit=int(query.get('limit',['25'])[0])))
                raise ValueError('Unknown result artifact')
            if path == '/api/backtest-jobs':
                queue=service.backtest_jobs()
                jobs=[{k:v for k,v in r.items() if k not in ('tasks','events','attempts')} for r in queue.list()]
                return self.send(200,dict(jobs=jobs,worker=queue.worker_status()))
            if path.startswith('/api/backtest-jobs/'):
                pieces=path.split('/');queue=service.backtest_jobs()
                if len(pieces)==4:return self.send(200,queue.get(pieces[3]))
                if len(pieces)==5 and pieces[4]=='results':
                    query=parse_qs(url.query);offset=int(query.get('offset',['0'])[0]);limit=int(query.get('limit',['100'])[0])
                    if offset<0 or not 1<=limit<=2000:raise ValueError('Invalid result page bounds')
                    rows=queue.results(pieces[3],path=query.get('path',[None])[0],min_trades=int(query.get('min_trades',['0'])[0]),min_pf=query.get('min_pf',[None])[0],sort_by=query.get('sort_by',['symbol'])[0],descending=query.get('descending',['0'])[0]=='1')
                    return self.send(200,dict(rows=rows[offset:offset+limit],total=len(rows),offset=offset))
                raise ValueError('Invalid backtest job path')
            if path == '/api/collection':
                return self.send(200,read_report(service.collection_root))
            if path in ('/api/collection/series','/api/collection/export'):
                query=parse_qs(url.query);series_id=query.get('series_id',[''])[0]
                if path.endswith('/export'):
                    return self.send(200,export_csv(service.collection_root,series_id,include_archived=query.get('archive',['0'])[0]=='1'),'text/csv; charset=utf-8','public-series.csv')
                return self.send(200,series_page(service.collection_root,series_id,
                    int(query.get('limit',['25'])[0]),int(query.get('offset',['0'])[0]),include_archived=query.get('archive',['0'])[0]=='1'))
            if path == '/api/tasks':
                return self.send(200, service.tasks())
            if path == '/api/runs':
                return self.send(200, service.runs())
            if path.startswith('/api/datasets/'):
                pieces = path.split('/')
                if len(pieces) not in (4, 5):
                    raise ValueError('Invalid dataset path')
                dataset_id = pieces[3]
                if len(pieces) == 5 and pieces[4] in DatasetStore.FILES:
                    _, files = service.store.load(dataset_id)
                    return self.send(200, files[pieces[4]], 'application/json', pieces[4])
                if len(pieces) != 4:
                    raise ValueError('Unknown dataset artifact')
                detail = service.detail(dataset_id)
                query = parse_qs(url.query)
                offset = int(query.get('offset', ['0'])[0])
                limit = int(query.get('limit', ['25'])[0])
                if offset < 0 or not 1 <= limit <= 200:
                    raise ValueError('Invalid page bounds')
                bars = detail.pop('bars')
                detail.update(bars=list(reversed(bars))[offset:offset + limit], total_rows=len(bars), offset=offset)
                return self.send(200, detail)
            if path.startswith('/api/runs/'):
                pieces = path.split('/')
                if len(pieces) not in (4, 5):
                    raise ValueError('Invalid run path')
                record = service.load_run(pieces[3])
                if len(pieces) == 5:
                    if pieces[4] != 'packet' or 'packet' not in record:
                        raise ValueError('No prepared packet available')
                    # Never export from a dataset that has since been corrupted or blocked.
                    prepare_study(service.store, record['dataset_id'], StudySpec(**record['spec']))
                    return self.send(200, record['packet'], download='backtests-' + pieces[3][:8] + '.json')
                return self.send(200, {k: v for k, v in record.items() if k != 'packet'})
            return self.send(404, dict(error='Not found'))
        except PermissionError as error:
            self.send(403, dict(error=str(error)))
        except FileNotFoundError:
            self.send(404, dict(error='Requested artifact was not found'))
        except (ValueError, KeyError, TypeError, OSError) as error:
            self.send(400, dict(error=str(error)))

    def do_POST(self):
        try:
            self.local_request()
            if not secrets.compare_digest(self.headers.get('X-Backtests-Token', ''), self.server.service.token):
                raise PermissionError('Reload the page before submitting')
            if self.headers.get_content_type() != 'application/json':
                raise ValueError('JSON request required')
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 8192:
                raise ValueError('Invalid request size')
            body = json.loads(self.rfile.read(length))
            if not isinstance(body, dict):
                raise ValueError('JSON object required')
            if self.path == '/api/pulls':
                return self.send(202, self.server.service.pull(body))
            if self.path == '/api/studies':
                return self.send(200, self.server.service.prepare(body))
            if self.path == '/api/backtest-jobs':
                if set(body)-{'engine','config','workers','dataset_profile','execution_profile'}:raise ValueError('Unknown submission fields')
                queue=self.server.service.backtest_jobs();job=queue.submit(body.get('config',{}),engine=body.get('engine','delivery'),workers=body.get('workers',4),dataset_profile=body.get('dataset_profile'),execution_profile=body.get('execution_profile'));worker=queue.start()
                return self.send(202,dict(job=job,worker=worker))
            if self.path.startswith('/api/backtest-jobs/'):
                pieces=self.path.split('/');queue=self.server.service.backtest_jobs()
                if len(pieces)!=5:raise ValueError('Invalid backtest job action')
                if pieces[4]=='cancel':
                    if body:raise ValueError('Cancel requires an empty object')
                    return self.send(200,queue.cancel(pieces[3]))
                if pieces[4]=='resume':
                    if set(body)-{'workers'}:raise ValueError('Unknown resume fields')
                    job=queue.resume(pieces[3],body.get('workers'));worker=queue.start() if job['state']=='QUEUED' else queue.worker_status()
                    return self.send(200,dict(job=job,worker=worker))
                raise ValueError('Unknown backtest job action')
            self.send(404, dict(error='Not found'))
        except PermissionError as error:
            self.send(403, dict(error=str(error)))
        except RuntimeError as error:
            self.send(409, dict(error=str(error)))
        except (ValueError, KeyError, TypeError, OSError) as error:
            self.send(400, dict(error=str(error)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8521)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    server.service = SiteService()
    print(f'Backtests: http://127.0.0.1:{args.port}/', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
