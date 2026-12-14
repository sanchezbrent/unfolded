# Turnpike Unfolded

**[Open Turnpike Unfolded](https://sanchezbrent.github.io/unfolded/turnpike/)**

An interactive look at the New Jersey Turnpike through the shapes of its ramps
and connecting roads. Find an exit, unfold its ramps, explore the Top 5s, or
adopt a favorite little road.

A sister project to **[Parkway Unfolded](https://sanchezbrent.github.io/unfolded/parkway/)**.

![Turnpike Unfolded](assets/branding/Turnpike_Unfolded_Wordmark.svg)

[![Project checks](https://github.com/sanchezbrent/unfolded/actions/workflows/check.yml/badge.svg)](https://github.com/sanchezbrent/unfolded/actions/workflows/check.yml)
[![Code security](https://github.com/sanchezbrent/unfolded/actions/workflows/codeql.yml/badge.svg)](https://github.com/sanchezbrent/unfolded/actions/workflows/codeql.yml)
[![Pages deployment](https://github.com/sanchezbrent/unfolded/actions/workflows/pages.yml/badge.svg)](https://github.com/sanchezbrent/unfolded/actions/workflows/pages.yml)

## Find your way around

| Location | Contents |
| --- | --- |
| [`dist/`](dist/) | Generated reader application and geometry data |
| [`source/`](source/) | Shared sister interface, styles, modules and build scripts |
| [`data/`](data/) | Adapted reader data, retaining all original road coordinates |
| [`research/`](research/) | Retained NJDOT response, provenance and exit crosswalk |
| [`assets/branding/`](assets/branding/) | Turnpike wordmark and dated reader preview |
| [`docs/`](docs/README.md) | Development, data, editorial and maintenance guides |
| [`scripts/`](scripts/) | Build/data checks and GitHub Pages staging |
| [`verification/`](verification/) | Retained source baseline |
| [`.github/`](.github/) | Actions, Dependabot, issue forms, PR template and ownership |

## Run locally

```sh
python3 -m http.server 8000 --directory dist
```

Open `http://localhost:8000/`, or open `dist/index.html` directly for offline
use. The shared reader embeds its data and needs no installation, API key,
external font or backend.

## Included

- Parkway’s shared layout, animated opening example, map, search and county browsing.
- 182 selected drawings in 25 browsing groups, including both spurs and the
  Newark Bay Extension. Every original source vertex is retained, north up.
- Exit unfolding, related-shape suggestions, two-ramp comparison, selectable
  road details and five Top 5 categories.
- Browser-local adoptions, nicknames, My ramps, PNG ramp portraits, SVG shapes and adoption papers.
- Editable source, inspectable data, provenance, checks and Pages deployment.

The interface is adapted from Parkway’s current source modules, with the
Turnpike’s own verified data and source notes. The traffic layer has 2024 FHWA
estimates for 120 of 182 drawings; missing counts remain unavailable. The toll
layer uses NJTA’s 2026 entry/exit tables for eight vehicle classes, with
separate barrier rates and links to discount rules.

## Work on the project

Python 3 and Node.js are needed for checks; the website needs neither.

```sh
python3 source/build.py
python3 scripts/check.py
```

Start with the [project guides](docs/README.md). See [Development](docs/DEVELOPMENT.md),
[Data and methods](docs/DATA.md), [editorial conventions](docs/editorial-conventions.txt),
[maintenance](docs/MAINTENANCE.md), [security](SECURITY.md),
[contributing](CONTRIBUTING.md) and [reuse terms](NOTICE.md).

## Source and coverage

Coordinates were retrieved from NJDOT’s Roadway Network service on November
30, 2026. The service describes the 2023 Straight Line Diagram network;
retrieval does not establish the mapping date of every road or reflect every
construction change. All 9,705 original vertices of the 182 selected features
are retained. The collection does not inventory every physical ramp or movement.

Exit 6’s mainline connection, northern toll barriers, service areas and
unassigned branches are outside the drawing collection. Toll schedules
include additional entry and exit points beyond those drawings. The 16E–17 complex is grouped
together. See [Data and methods](docs/DATA.md) and [provenance](research/provenance.json).

## Project safeguards

Checks rebuild the page, verify byte-for-byte reproducibility, compare every
selected drawing with its complete source feature, check all coordinates and
groups, and validate JavaScript syntax. Pull requests check without publishing.

The combined repository publishes the checked road pages from `_site/` on `main`. CodeQL scans
JavaScript and Dependabot proposes reviewed workflow updates. Protections and
security options are separate GitHub settings; files alone do not establish
that they are enabled. No blanket reuse license has been selected.
