"""Stage only the reader application for GitHub Pages."""
from pathlib import Path
import shutil

root=Path(__file__).resolve().parents[1]
target=root/'_site'
if target.exists():shutil.rmtree(target)
shutil.copytree(root/'dist',target)
(target/'.nojekyll').touch()
print('Staged _site/')
