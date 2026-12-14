"""Check the reviewed traffic joins, missingness and toll matrix boundaries."""
from pathlib import Path
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
def read(name): return json.loads((ROOT / name).read_text())
baseline = read('verification/layers-baseline.json')
for name, digest in baseline['files'].items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, 'Unreviewed layer source change: '+name
traffic = read('data/traffic-data.json'); raw = read('research/traffic-hpms-2024.json')
assert traffic['coverage'] == baseline['traffic_coverage']
source = {f['attributes']['OBJECTID']: f['attributes'] for f in raw['features']}
study = {r['fid']: r for r in read('data/study-data.json')['records']}
assert {m['selection_id'] for m in traffic['matches']} == set(study)
for m in traffic['matches']:
    r = study[m['selection_id']]; a = r['source_attributes']
    if m['status'] == 'matched':
        assert m['aadt'] > 0 and m['source_object_ids']
        for id in m['source_object_ids']:
            f = source[id]
            assert f['ROUTE_ID'] == r['sri'] and f['AADT'] == m['aadt']
            assert min(a['MP_END'], f['END_POINT']) > max(a['MP_START'], f['BEGIN_POINT'])
    else:
        assert m['aadt'] is None and not m['source_object_ids']
assert next(m for m in traffic['matches'] if m['sri'] == '00000700__X102630')['aadt'] == 5537
tolls = read('data/toll-data.json'); retained = read('research/tolls-2026-tables.json')
assert len(tolls['profiles']) == baseline['toll_profiles'] == 8
assert len(tolls['stops']) == baseline['toll_stops'] == 30
assert tolls['rates'] == retained['rates']
for matrix in tolls['rates'].values():
    assert set(matrix) == set(tolls['stops'])
    for entry, row in matrix.items():
        assert set(row) == set(tolls['stops'])
        for exit_id, rates in row.items():
            assert set(rates) == {'cash','peak','offpeak'}
            assert all(v is None or v > 0 for v in rates.values())
        if entry not in ['6A','17','19W']:
            assert all(v is None for v in row[entry].values())
car = tolls['rates']['class1']
assert car['1']['2'] == {'cash':2.35,'peak':2.17,'offpeak':1.63}
assert car['1']['9']['cash'] == 10.40
assert car['1']['18E'] == {'cash':22.00,'peak':21.88,'offpeak':16.41}
assert car['6A']['6A'] == {'cash':4.85,'peak':4.78,'offpeak':3.59}
assert car['17']['17'] == {'cash':4.50,'peak':4.37,'offpeak':3.28}
assert car['19W']['19W'] == {'cash':None,'peak':2.29,'offpeak':1.72}
assert all(v is None for v in car['1']['6A'].values())
assert all(v is None for v in car['15X']['16W'].values())
assert tolls['rates']['class2']['1']['2']['cash'] == 3.40
sup = read('data/superlatives-data.json')
assert {r['fid']:r['metrics']['aadt'] for r in sup['records']} == {m['selection_id']:m['aadt'] for m in traffic['matches']}
assert {c['id'] for c in sup['categories'] if c['family']=='traffic'} == {'busiest','quietest'}
print('PASS: 120 exact-road traffic matches, 62 unavailable counts, eight source-pinned toll matrices, barrier charges and blank trip cells.')
