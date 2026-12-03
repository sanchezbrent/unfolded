"""Build the shared sister interface using the retained Turnpike geometry."""
from pathlib import Path
import re,subprocess,sys

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root.parents[1]))
from shared.build_support import road_navigation, source_file
for script in ['build_data.py','build_sister_data.py']:
 subprocess.run([sys.executable,str(root/'source'/script)],check=True)
html=(root/'source/template.html').read_text().replace('@@road-switcher@@',road_navigation('turnpike'))
data={'study-data':'study-data.json','county-data':'county-data.json','traffic-data':'traffic-data.json','superlatives-data':'superlatives-data.json'}
for key,name in data.items():html=html.replace('@@'+key+'@@',(root/'data'/name).read_text())
html=html.replace('@@toll-data@@','{"plazas":[],"matches":[],"pricing":{"profiles":[]}}')
for key in set(re.findall(r'@@([\w-]+)@@',html)):
 suffix='.css' if key.endswith('styles') else '.js'
 name=key.replace('-','_')+suffix
 html=html.replace('@@'+key+'@@',source_file(root,name).read_text())
assert not re.search(r'@@[\w-]+@@',html)
(root/'dist/index.html').write_text(html)
print('Built the Turnpike sister reader in dist/index.html')
