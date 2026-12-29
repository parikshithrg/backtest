import json,hashlib,sqlite3,csv,io,zipfile
from pathlib import Path
from decimal import Decimal
from fractions import Fraction
from datetime import datetime
R=Path('/home/parikshith/Documents/Backtests'); O=R/'outputs/unit-followup-20261216'
load=lambda p:json.loads(p.read_text()); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=load(O/'combined/results.json'); b=load(O/'cached_replay/results.json'); assert {x['case_id']:x['result'] for x in a}=={x['case_id']:x['result'] for x in b};assert all(x['cache_hit'] for x in b)
expected={'AVANTIFEED':3,'BAJAJFINSV':10,'BAJFINANCE':10,'CCL':10,'CUPID':20,'JBMA':4,'MINDACORP':10,'TECHM':4,'TITAN':20};fixtures=0;quotes=0
for x in a:
 r=x['result'];assert not r['backtesting_admitted'] and not r['price_factors_applied']
 if x['kind']=='compound':
  if r['symbol']=='GPIL':assert r['canonical_rule'] is None;continue
  rule=r['canonical_rule'];v=rule['declared_total_units_per_old_unit'];assert Fraction(v['numerator'],v['denominator'])==expected[r['symbol']]
  for f in r['whole_old_unit_fixtures']:
   v=f['total_exact_units']; assert Fraction(v['numerator'],v['denominator'])==f['old_units']*expected[r['symbol']]; fixtures+=1
 else:
  for q in r['source_packet']['native_timeline']:
   p=Path(q['source_path']); assert sha(p)==q['source_sha256']
   with zipfile.ZipFile(p) as z: rows=list(csv.DictReader(io.StringIO(z.read(q['source_member']).decode('utf-8-sig'))))
   row=rows[q['source_csv_line']-2];assert row['ISIN']==q['raw_isin'];assert datetime.strptime(row['TIMESTAMP'],'%d-%b-%Y').date().isoformat()==q['session'];assert row['SYMBOL']==q['raw_symbol']
   for f,col in [('open','OPEN'),('high','HIGH'),('low','LOW'),('close','CLOSE'),('previous_close','PREVCLOSE'),('volume','TOTTRDQTY')]: assert Decimal(q[f])==Decimal(row[col])
   quotes+=1
proof=load(O/'coordinator/native_proof.json')
for h,p in proof.items(): assert sha(Path(p['frozen_path']))==h
old=load(R/'outputs/parallel-collection-b6-20261215/central/unchanged_ledger_inputs.json')
for p in old.values(): assert sha(Path(p['path']))==p['sha256']
snapshot=R/'outputs/universe-readiness-20261215/snapshot/market.sqlite3';assert sha(snapshot)=='e6b3d505af9cbd6ec1efad72e08feb648ae4816094c8523d58a71925b9a76e35'
c=sqlite3.connect((R/'data/public_collection/market.sqlite3').as_uri()+'?mode=ro',uri=True)
versions=c.execute('select count(*) from observations').fetchone()[0]; sources=c.execute('select count(*) from sources').fetchone()[0];c.close();assert versions==4834412 and sources==18361
result=dict(passed=True,identical_cached_results=14,declared_rules_independently_checked=9,exact_quantity_fixtures=fixtures,native_quote_rows=quotes,native_numeric_cells=quotes*6,native_date_isin_cells=quotes*2,source_hashes_checked=len(proof),old_ledgers_hash_unchanged=3,frozen_snapshot_unchanged=True,warehouse_observation_versions=versions,warehouse_sources=sources,price_adjustments_applied=0,backtesting_admitted=False)
(O/'independent_verification.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2))
