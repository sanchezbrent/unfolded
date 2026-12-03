# UNFOLDED

One maintained GitHub project for two sister pages. Each keeps its own title,
road data, source notes, and browser-local adoption collection.

- **[Parkway Unfolded](https://sanchezbrent.github.io/unfolded/parkway/)**
- **[Turnpike Unfolded](https://sanchezbrent.github.io/unfolded/turnpike/)**
- [Choose a road](https://sanchezbrent.github.io/unfolded/)

The former repositories retain their complete histories and supporting assets.
Their page addresses forward to the corresponding reader here, preserving
saved exit, ramp, comparison, and filter links. Saved adoptions remain on the
same browser origin, with separate storage for each road.

## Work on both pages

Python 3 and Node.js are needed for development checks. The reader pages have
no runtime dependencies or backend and remain usable offline.

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8000 --directory _site
```

The check stages the combined site in `_site/`. Open
`http://localhost:8000/` to review both roads. Publication uses GitHub Actions;
pull requests run both road audits without publishing.

| Location | Purpose |
| --- | --- |
| `roads/parkway/` | Parkway source, retained data, media, documentation, and checks |
| `roads/turnpike/` | Turnpike source, retained data, documentation, and checks |
| `shared/reader/` | Common interface modules and styles |
| `shared/build_support.py` | Road switcher and shared-source resolution |
| `source/` | Small road chooser and legacy redirect template |
| `scripts/` | Combined build, verification, and Pages staging |
| `redirects/` | Generated legacy root pages, preserving query strings and fragments |
| `verification/` | History import and phone review records |

Before editing, read [AGENTS.md](AGENTS.md) and the relevant road's instructions.
Shared changes need review on both roads. Road geometry and data remain
separate; neither page displays an umbrella project title.

## Data and coverage

Parkway retains 359 drawings and 12,877 source vertices. Turnpike retains 182
drawings and 9,705 vertices. These are selected source paths, not complete
inventories of physical ramps or driving movements. Read the respective
[Parkway](roads/parkway/docs/DATA.md) and
[Turnpike](roads/turnpike/docs/DATA.md) methods for dates and coverage limits.
Turnpike traffic and toll layers remain unavailable until sourced.

See [maintenance](docs/MAINTENANCE.md), [security](SECURITY.md), and each road's
[Parkway](roads/parkway/NOTICE.md) / [Turnpike](roads/turnpike/NOTICE.md) reuse
notice. No blanket reuse license has been selected.
