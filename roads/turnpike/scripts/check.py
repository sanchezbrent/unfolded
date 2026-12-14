"""Check source-coordinate fidelity, complete selections and deploy assets."""
import hashlib, json, math, re, subprocess, os, shutil, tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
tracked_build_files=['dist/index.html','dist/data.json','data/study-data.json','data/county-data.json','data/superlatives-data.json','data/traffic-data.json','data/toll-data.json','research/group-crosswalk.json','research/provenance.json']
expected={name:(root/name).read_bytes() for name in tracked_build_files}
subprocess.run([__import__('sys').executable,str(root/'source/build.py')],check=True)
changed=[name for name,content in expected.items() if (root/name).read_bytes()!=content]
assert not changed, 'Generated files differ; rebuild and commit: '+', '.join(changed)
data=json.loads((root/'dist/data.json').read_text())
baseline=json.loads((root/'verification/source-baseline.json').read_text())
for key in ['source_sha256','record_count','vertex_count','group_count']:
 assert data['meta'][key]==baseline[key], f'Unexpected source-baseline change: {key}'
raw=(root/'research/njdot-source.json').read_bytes()
source={str(f['attributes']['OBJECTID']):f for f in json.loads(raw)['features']}
assert data['meta']['source_sha256']==hashlib.sha256(raw).hexdigest()
ids=set()
for r in data['records']:
 assert r['id'] not in ids
 ids.add(r['id'])
 original=[[[p[0],p[1]] for p in path] for path in source[r['id']]['geometry']['paths']]
 assert r['paths']==original, f"Altered geometry: {r['id']}"
 assert r['vertices']==sum(map(len,original))
 assert all(math.isfinite(c) for path in r['paths'] for p in path for c in p)
 assert source[r['id']]['attributes']['ACTIVE']=='Y'
assert len(ids)==182 and sum(r['vertices'] for r in data['records'])==9705
assert len(data['groups'])==25
group_ids=[id for g in data['groups'] for id in g['records']]
assert len(group_ids)==len(set(group_ids))==len(ids)
assert set(group_ids)==ids
html=(root/'dist/index.html').read_text()
for name in re.findall(r'(?:src|href)="([^"#]+)"',html):
 if ':' not in name: assert (root/'dist'/name).is_file(),name
node=os.environ.get('NODE_BIN') or shutil.which('node')
assert node, 'Node.js is required for JavaScript syntax checks; install Node.js or set NODE_BIN.'
for name,digest in json.loads((root/'verification/context-baseline.json').read_text()).items():
 assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest, 'Unreviewed context-source change: '+name
study=json.loads((root/'data/study-data.json').read_text())
assert {str(r['fid']) for r in study['records']}==ids
for r in study['records']:
 assert r['source_xy']==source[str(r['fid'])]['geometry']['paths'][0], 'Shared reader altered source coordinates'
for key,name in [('study-data','study-data.json'),('county-data','county-data.json'),('superlatives-data','superlatives-data.json'),('traffic-data','traffic-data.json'),('toll-data','toll-data.json')]:
 match=re.search(r'<script[^>]*id="'+key+r'"[^>]*>(.*?)</script>',html,re.S)
 assert match and json.loads(match.group(1))==json.loads((root/'data'/name).read_text()), 'Embedded data mismatch: '+key
with tempfile.TemporaryDirectory() as temporary:
 for index,(attrs,code) in enumerate(re.findall(r'<script([^>]*)>(.*?)</script>',html,re.S)):
  if 'application/json' in attrs or 'src=' in attrs:continue
  js=Path(temporary)/('script-'+str(index)+'.js');js.write_text(code)
  subprocess.run([node,'--check',str(js)],check=True)
subprocess.run([__import__('sys').executable,str(root/'scripts/test_layers.py')],check=True)
subprocess.run([node,str(root/'scripts/test_simple.js')],check=True)
subprocess.run([node,str(root/'scripts/test_portraits.js')],check=True)
subprocess.run([node,str(root/'scripts/test_family.js')],check=True)
print('PASS: 182 complete source features; all 9,705 original vertices; 25 unique groups; active source roads; matching build assets; JS syntax.')
