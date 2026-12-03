# Project instructions

Turnpike Unfolded is the sister project to Parkway Unfolded, for everyday New
Jersey drivers. Match Parkway’s appearance and interaction patterns as closely
as possible while using the Turnpike’s verified road data.

- Edit `source/`, rebuild `dist/` with `python3 source/build.py`, and run
  `python3 scripts/check.py` before submitting a change. Checks need Python 3
  and Node.js only.
- Preserve all 182 selected drawings and 9,705 original vertices for interface
  changes. Data changes need reviewed official sources, a documented diff and
  deliberate baseline updates.
- Preserve north-up orientation, every vertex and uniform scaling. Do not
  rotate, smooth, invent bends or generate road geometry.
- Use plain public language. Keep source IDs and formulas in optional notes.
- Preserve the full-corridor opening view, county browsing, gold Top 10s,
  consistent themes and browser-local adoption behavior.
- A selected drawing is not necessarily a complete physical ramp or movement.
  Preserve dates, coverage and uncertainty. New traffic/toll layers require
  verified official sources.
- Do not select a reuse license or claim data rights. Retain `NOTICE.md`.
- Use focused branches and pull requests; never rewrite remote history.
  Verify actual GitHub state before claiming checks, settings or publication.

See `docs/README.md`, `docs/DATA.md` and `docs/MAINTENANCE.md`.
