"""Shared reader sources and road navigation; neither road gets an umbrella title."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = 'https://sanchezbrent.github.io/unfolded/'


def source_file(road_root, name):
    local = road_root / 'source' / name
    return local if local.is_file() else ROOT / 'shared' / 'reader' / name


def road_navigation(current):
    assert current in ('parkway', 'turnpike')
    links = ''.join(
        f'<a href="{BASE_URL}{road}/"'
        + (' aria-current="page"' if road == current else '')
        + f'>{road.title()}</a>'
        for road in ('parkway', 'turnpike')
    )
    return ('<nav class="road-switcher wrap" aria-label="Choose a road">'
            '<span class="road-switcher-label">Explore</span>'
            f'<div class="road-switcher-links">{links}</div></nav>')
