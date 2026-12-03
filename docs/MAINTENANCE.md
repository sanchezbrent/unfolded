# Maintenance

Make all new changes in this repository. Both original histories were imported
as merge parents without rewriting commits. `verification/imports.json`
records the exact original tips. Keep those ancestors reachable.

1. Use a focused branch, edit the road-specific or shared source, and build.
2. Run the combined check; it runs both original geometry/media audits.
3. Review both roads on desktop and at 320px/390px, in both themes. Check
   search, unfolding, selecting, comparing, dialogs, and saved adoptions.
4. Open a pull request and review passing `check` and `CodeQL` results.
5. Merge and verify the Pages deployment and the actual published pages.

Review Actions failures, security alerts, and Dependabot updates regularly.
Retain read-only default Actions permission, protected main, administrator
coverage, required current checks, resolved conversations, and blocked force
pushes/deletion. Keep auto-merge off. No new credentials are needed for Pages.

The old repository roots forward to the published readers. Their original
source and media stay in history and their supporting published asset paths
remain available. If changing the new paths, update the shared switcher,
canonical metadata, redirect template, and both legacy root files together.
Test preservation of URL query strings and fragments before publishing.

For recovery, make a reviewed revert pull request. Do not rewrite history.
Keep independent backups. A passing build verifies the retained snapshots,
not current road construction, traffic, or toll rates. Follow each road's
source-update procedure for intentional data changes.
