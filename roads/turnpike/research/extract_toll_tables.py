"""One-time extraction of retained NJTA PDFs; requires pdfplumber.

The normal offline build uses the reviewed JSON and needs only Python's stdlib.
Grid cells preserve blanks. Never flatten the text or infer reverse-trip fares.
"""
from pathlib import Path
import hashlib, json
import pdfplumber

ROOT = Path(__file__).resolve().parent
stops = '1 2 3 4 5 6 6A 7 7A 8 8A 9 10 11 12 13 13A 14 14A 14B 14C 15E 15W 15X 16E 16W 17 18E 18W 19W'.split()
labels = {'Cash': 'cash', 'E-ZPass': 'peak', 'NJ E-ZPass Off-Peak': 'offpeak'}
profiles = [
    ('1', 'Cars · 2 axles', '2026-turnpike-class-1-passenger-cars-2-axles'),
    *[(str(n), f'Trucks · {n} axles', f'2026-turnpike-class-{n}-{n}-axle-trucks') for n in range(2, 7)],
    *[(f'b{n}', f'Buses · {n} axles', f'2026-turnpike-class-b{n}-{n}-axle-buses') for n in (2, 3)],
]
result = dict(year=2026, retrieved='2026-12-14', stops=stops, profiles=[], rates={})
for key, label, slug in profiles:
    path = ROOT / f'tolls-2026-class{key}.pdf'
    matrix = {}; entry = None; entries = []
    with pdfplumber.open(path) as pdf:
        assert len(pdf.pages) == 2
        for page in pdf.pages:
            table = page.extract_tables()[0]
            assert [s.rstrip('*') for s in table[1][2:]] == stops
            for row in table[2:]:
                assert len(row) == 32
                if row[1] == 'Cash':
                    # A stray page-number glyph touches the first entry on page 2.
                    entry = '13' if row[0] == '113' else row[0]
                    assert entry in stops and entry not in entries
                    entries.append(entry); matrix[entry] = {s: {} for s in stops}
                assert row[1] in labels
                for exit_id, cell in zip(stops, row[2:]):
                    assert not cell or cell.replace('.', '', 1).isdigit(), cell
                    matrix[entry][exit_id][labels[row[1]]] = float(cell) if cell else None
    assert entries == stops
    assert all(set(v) == set(labels.values()) for row in matrix.values() for v in row.values())
    result['profiles'].append(dict(id='class'+key, label=label, source_url='https://www.njta.gov/document/'+slug+'/', source_file=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    result['rates']['class'+key] = matrix
(ROOT / 'tolls-2026-tables.json').write_text(json.dumps(result, separators=(',', ':')))
print('Extracted all 30 × 30 cells for each of eight vehicle classes, including blanks.')
