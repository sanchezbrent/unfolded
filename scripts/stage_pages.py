"""Publish only the reader pages and their existing supporting media."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT/'_site'
if DEST.exists():
    shutil.rmtree(DEST)
DEST.mkdir()
shutil.copy2(ROOT/'dist/index.html', DEST/'index.html')
(DEST/'.nojekyll').touch()
p = ROOT/'roads/parkway'
(DEST/'parkway').mkdir()
shutil.copy2(p/'index.html', DEST/'parkway/index.html')
for name in ('assets', 'media', 'previews'):
    shutil.copytree(p/name, DEST/'parkway'/name)
shutil.copytree(ROOT/'roads/turnpike/dist', DEST/'turnpike')
print('Staged _site/ with separate Parkway and Turnpike pages.')
