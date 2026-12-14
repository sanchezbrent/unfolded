# Maintenance and recovery

Review Actions failures, security alerts and Dependabot pull requests. Read
release notes before merging workflow updates. There are no runtime package
dependencies. CodeQL scans weekly; action updates require review.

A passing build verifies the retained source snapshot, not current roads or
a complete inventory. Check official source dates and coverage before updates.

## Updating the project

1. Create a focused branch.
2. Retain official sources, dates and the original response for data updates.
3. Review changed/missing records, group assignments and totals.
4. Rebuild, run `python3 scripts/check.py`, and inspect affected desktop/phone
   views in both themes. Update source baselines deliberately after review.
5. Open a pull request, review its diff and passing checks, then merge.
6. Verify Pages succeeds and inspect the published result.

## Repository settings

Follow Parkway: public repository, read-only default Actions token, private
vulnerability reporting, dependency alerts, secret scanning and push protection
when available. Only the Pages deployment job gets write access. PRs do not
publish.

Protect `main` with PRs, up-to-date `check` and `CodeQL` statuses, conversation
resolution, blocked force pushes and blocked deletion. Apply protection to
administrators. With one maintainer, require zero approving reviewers. Keep
auto-merge off and delete merged topic branches.

These are GitHub settings, separate from source files. Verify actual API/UI
state before claiming they are enabled.

## Recovery

Use a reviewed revert pull request for a bad release; do not rewrite `main`.
The normal Pages workflow republishes after merging. Revoke leaked credentials
first, then follow GitHub’s sensitive-data removal process. File deletion does
not erase history. Keep independent backups and original source material.

## Traffic and toll updates

`source/build_layers.py` builds the dated layers from retained official data.
Review source coverage, missing traffic counts, trip matrix blanks and barrier
charges before deliberately updating `verification/layers-baseline.json`.
For new toll PDFs, run `research/extract_toll_tables.py` with pdfplumber,
then visually inspect all relevant PDF pages and compare representative fares,
including 6A, 17, 19W and unlisted trips. Do not infer fares or refresh sources
during the normal build. Run the complete repository checks and verify the
trip picker, vehicle changes, CSV exports, traffic coverage and Top 5 filters.
