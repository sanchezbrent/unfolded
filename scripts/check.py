"""Run both retained road audits and verify the combined publication."""
from pathlib import Path
import json, os, re, shutil, subprocess, sys, tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from shared.build_support import BASE_URL, road_navigation

node = os.environ.get('NODE_BIN') or shutil.which('node')
assert node, 'Node.js is required for the retained reader checks.'
os.environ['PATH'] = str(Path(node).parent)+os.pathsep+os.environ.get('PATH','')
os.environ['NODE_BIN'] = node
subprocess.run([node, str(ROOT/'scripts/test_exit_filters.js')], check=True)
for road in ('parkway', 'turnpike'):
    subprocess.run([sys.executable, str(ROOT/'roads'/road/'scripts/check.py')], check=True)
    page = ROOT/'roads'/road/('index.html' if road=='parkway' else 'dist/index.html')
    html = page.read_text()
    assert road_navigation(road) in html
    assert f'<title>{road.title()} Unfolded ·' in html
    assert f'href="{BASE_URL}{road}/" rel="canonical"' in html
    assert 'Roads Unfolded' not in html
    assert html.count('aria-current="page"') == 1
    for name in (ROOT/'shared/reader').iterdir():
        assert not (ROOT/'roads'/road/'source'/name.name).exists(), 'Duplicated common source: '+name.name
assert (ROOT/'dist/index.html').read_bytes() == (ROOT/'source/index.html').read_bytes()
template = (ROOT/'source/legacy_redirect.html').read_text()
for road in ('parkway','turnpike'):
    text = (ROOT/'redirects'/f'{road}.html').read_text()
    assert text == template.replace('@@road@@',road).replace('@@title@@',road.title()+' Unfolded')
    code = re.search(r'<script>(.*?)</script>',text,re.S).group(1)
    # Execute the real redirect against root, exit, comparison, and encoded fragments.
    with tempfile.TemporaryDirectory() as temporary:
        test = Path(temporary)/'redirect.js'
        test.write_text("const vm=require('node:vm'),assert=require('node:assert/strict');\n"+
            "for(const [search,hash] of [['',''],['?from=bookmark','#exit=15X&view=unfolded&ramp=3055'],['','#workspace=compare&ramps=1%2C2']]){let next;vm.runInNewContext("+
            json.dumps(code)+",{location:{search,hash,replace:value=>next=value}});assert.equal(next,"+
            json.dumps(BASE_URL+road+'/')+"+search+hash);}")
        subprocess.run([node,str(test)],check=True)
subprocess.run([sys.executable,str(ROOT/'scripts/stage_pages.py')],check=True)
assert not list((ROOT/'_site').rglob('.git'))
assert not (ROOT/'_site/roads').exists()
assert not (ROOT/'_site/shared').exists()
print('PASS: both road audits, shared navigation, original titles, publication paths, and legacy deep links.')
