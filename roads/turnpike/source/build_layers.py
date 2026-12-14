"""Build dated traffic and trip-toll layers from retained official sources."""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
def read(name): return json.loads((ROOT / name).read_text())
def write(name, data): (ROOT / name).write_text(json.dumps(data, separators=(',', ':')))

study = read('data/study-data.json')
raw_path = ROOT / 'research/traffic-hpms-2024.json'
raw = json.loads(raw_path.read_text())
by_route = defaultdict(list)
assert raw['pagination_complete']
assert sorted(f['attributes']['OBJECTID'] for f in raw['features']) == raw['objectIds']
for feature in raw['features']:
    a = feature['attributes']
    assert a['DATA_YEAR'] == 2024 and a['STATE_ID'] == 34
    by_route[a['ROUTE_ID']].append(feature)
matches = []
for r in study['records']:
    a = r['source_attributes']; lo, hi = a['MP_START'], a['MP_END']
    overlapping = [f['attributes'] for f in by_route[r['sri']] if min(hi, f['attributes']['END_POINT']) - max(lo, f['attributes']['BEGIN_POINT']) > 1e-8]
    positive = [f for f in overlapping if (f['AADT'] or 0) > 0]
    # This snapshot has one distinct positive count per matching ramp route.
    # Fail closed if a future source introduces conflicting section counts.
    values = {f['AADT'] for f in positive}
    assert len(values) <= 1, f"Review differing counts on {r['sri']}"
    status = 'matched' if positive else 'no_positive_aadt' if overlapping else 'no_route_match'
    matches.append(dict(selection_id=r['fid'], number=r['number'], group=r['group'], direction=r['direction'], kind=r['kind'], road=r['road'], sri=r['sri'], status=status, aadt=next(iter(values), None), data_year=2024, source_mp_start=lo, source_mp_end=hi, source_object_ids=[f['OBJECTID'] for f in positive]))
statuses = Counter(m['status'] for m in matches)
mainline_routes = set(raw['route_ids']) - {r['sri'] for r in study['records']}
segments = []
for f in raw['features']:
    a = f['attributes']
    if a['ROUTE_ID'] not in mainline_routes or not (a['AADT'] or 0) > 0: continue
    # Only the Newark Bay / airport end of I-78 belongs to this reader.
    if a['ROUTE_ID'] == '00000078__' and a['BEGIN_POINT'] < 59.5: continue
    segments.append(dict(object_id=a['OBJECTID'], sri=a['ROUTE_ID'], mp_start=a['BEGIN_POINT'], mp_end=a['END_POINT'], aadt=a['AADT'], xy=f['geometry']['paths']))
traffic = dict(schema_version=1, data_year=2024, provenance=dict(provider='U.S. DOT / FHWA', dataset='HPMS National 2024 Full Join', source_url=raw['source_url'], retrieved_at=raw['source_date'], source_features=len(raw['features']), pagination_complete=True, traffic_crs='EPSG:3424', measure='Annual average daily traffic (AADT), vehicles per day, for the reported road section.', match_rule='Exact SRI/ROUTE_ID with positive overlapping source mileage. Matching sections must agree on the positive AADT; no nearest-road substitution.', missing_rule='Missing, null and nonpositive AADT remain unavailable, never zero-filled.', aggregation_rule='Repeated road counts and overlapping mainline sections must not be added. Values do not count unique drivers or trips.', geometry_note='2024 traffic reference lines are displayed only as a separate layer; the 9,705 original selected road vertices are unchanged.', raw_sha256=hashlib.sha256(raw_path.read_bytes()).hexdigest()), coverage=dict(selected_paths=len(matches), matched_paths=statuses['matched'], no_route_match=statuses['no_route_match'], no_positive_aadt=statuses['no_positive_aadt']), matches=matches, mainline_segments=segments)
write('data/traffic-data.json', traffic)
sup = read('data/superlatives-data.json')
counts = {str(m['selection_id']): m['aadt'] for m in matches}
for r in sup['records']: r['metrics']['aadt'] = counts[str(r['fid'])]
sup['traffic_year'] = 2024; sup['sources']['traffic'] = raw['source_url']
for id, title, ascending in [('busiest', 'Busiest ramps', False), ('quietest', 'Quietest ramps', True)]:
    sup['categories'].append(dict(id=id, title=title, short='Busiest' if not ascending else 'Quietest', icon='traffic', color='#176f86', soft='#e3f0f4', night='#83bed4', metric='aadt', unit='aadt', ascending=ascending, family='traffic', intro='Average daily traffic on the roads matched to these drawings in 2024.', definition='Reported annual average daily traffic for the same source road and overlapping mileage.', note='Missing counts are left out. Several drawings can share one road count; do not add them together. These counts do not show current congestion.'))
write('data/superlatives-data.json', sup)

tolls = read('research/tolls-2026-tables.json')
for profile in tolls['profiles']:
    assert hashlib.sha256((ROOT / 'research' / profile['source_file']).read_bytes()).hexdigest() == profile['sha256']
markers = []
for group in study['group_order']:
    markers.append(dict(id=group, name='Exit '+group, group=group, anchor_xy=study['groups'][group]['center'], counties=read('data/county-data.json')['by_group'][group]['counties']))
tolls.update(schema_version=1, markers=markers, plazas=[], pricing={'profiles':tolls['profiles']}, provenance=dict(provider='New Jersey Turnpike Authority', schedule_index_url='https://www.njta.gov/travel-resources/toll-calculator/toll-schedules-new-jersey-turnpike/', discounts_url='https://www.njta.gov/toll-discounts/', position_policy='Exit-area centers from existing selected drawings; reference markers, not surveyed toll-booth positions.', extraction_rule='Retained PDF grid cells, by entry row and exit column. Blank cells remain null. Barrier charges at 6A, 17 and 19W are the diagonal schedule cells.'))
write('data/toll-data.json', tolls)
print(f"Added 2024 counts for {statuses['matched']} of {len(matches)} drawings and 2026 toll tables for eight vehicle classes.")
