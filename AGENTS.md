# Project instructions

This repository maintains Parkway Unfolded and Turnpike Unfolded together.
Keep each page's current title. Do not put an umbrella project title on the
road pages. The small root page only lets readers choose a road.

- Read the instructions in `roads/parkway/AGENTS.md` or
  `roads/turnpike/AGENTS.md` before changing that reader.
- Common source lives in `shared/reader/`; the switcher is rendered by
  `shared/build_support.py`. Change shared behavior there and review both roads.
- Run `python3 scripts/build.py`, then `python3 scripts/check.py`. Checks need
  Python 3 and Node.js. Both readers remain self-contained and work offline.
- Preserve all retained data, original vertices, north-up orientation, source
  dates, coverage limits, and separate browser-local adoption storage.
- Use direct, concise task labels. Avoid slogans and dramatic lead-ins; omit
  headings that repeat the page title or nearby control labels.
- Review phone layouts at 320px and 390px as well as desktop and both themes.
- Preserve the legacy page redirects and their complete query/fragment.
- Use focused branches and pull requests. Keep both imported repository
  histories; never rewrite them. Verify deployment before moving legacy links.
- GitHub Pages publishes `_site/` from the checked `main` branch. The old
  repositories retain their history and supporting assets; new work belongs here.
- Keep the individual `NOTICE.md` files. Do not select a license for the owner.
