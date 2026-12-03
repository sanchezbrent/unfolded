"""Rebuild both readers and the small road chooser."""
from pathlib import Path
import subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
for road in ('parkway', 'turnpike'):
    subprocess.run([sys.executable, str(ROOT/'roads'/road/'source/build.py')], check=True)
(ROOT/'dist').mkdir(exist_ok=True)
(ROOT/'dist/index.html').write_bytes((ROOT/'source/index.html').read_bytes())
(ROOT/'redirects').mkdir(exist_ok=True)
template = (ROOT/'source/legacy_redirect.html').read_text()
for road in ('parkway', 'turnpike'):
    (ROOT/'redirects'/f'{road}.html').write_text(template.replace('@@road@@', road).replace('@@title@@', road.title()+' Unfolded'))
print('Built both roads, the chooser, and fragment-preserving legacy redirects.')
