# Data and methods

The collection contains **182 complete selected source features**, **9,705
original vertices** and **25 browsing groups**. A feature can be a ramp, fork
or one branch of a shared connection. It is not every ramp or movement.

## Geometry

Source: NJDOT Roadway Network, retrieved November 30, 2026, in EPSG:3424
(NAD83 / New Jersey, US survey feet). The service describes the 2023 Straight
Line Diagram network. Retrieval does not establish every feature’s mapping date
or reflect all subsequent construction.

All selected drawing coordinates remain unchanged. Display uses translation
and uniform scaling, north up. Shapes are not rotated, smoothed or redrawn.
The corridor uses complete selected route features and a contiguous I-78
suffix starting at an existing vertex beside the airport interchange. No new
point is interpolated.

## Grouping and scope

`source/build_data.py` records NJDOT parent-milepost windows and reviewed
airport-interchange exceptions. These inventory mileposts differ from NJTA’s
signed mileage. Every assignment is in `research/group-crosswalk.json`.

16E–17 is one browsing complex. Exit 6’s mainline connection, northern toll
barriers, service areas and unassigned branches are outside this edition.
County labels describe interchange groups, not every vertex of connections
that cross boundaries. Drawings are unique in the full collection.

## Comparisons

Length follows the supplied line. Derived lengths are rounded to one millionth
of a foot and percentages to nine decimal places for portable builds; source
coordinates are never rounded. Extra distance compares that length with
the straight distance between endpoints, as a percentage above the straight
distance. Rankings describe these selected shapes, not safety, design quality,
congestion or travel time. Drawings are individually enlarged to fit.

## Files and provenance

- `research/njdot-source.json`: retained source response.
- `research/provenance.json`: source URL, date, SHA-256 and coverage.
- `research/group-crosswalk.json`: assignment of every selected feature.
- `dist/data.json`: reader data and all selected original coordinates.
- `verification/source-baseline.json`: original source hash and totals.

Sources:

- https://www.nj.gov/transportation/refdata/gis/data.shtm
- https://services.arcgis.com/HggmsDF7UJsNN1FK/arcgis/rest/services/NJDOT_Roadway_Network/FeatureServer/0
- https://www.ezpassnj.com/en/about/plazas_popup.shtml
- https://www.njta.gov/wp-content/uploads/legacy/1501/njta_traffic_control_manual_in_work-zones_122016.pdf
- https://www.nj.gov/transportation/about/press/2013/091713ta.shtm

Traffic and toll datasets have not been added. Data updates require review;
no automatic refresh is promised.

## Shared sister interface

`data/study-data.json` adapts the same 182 complete source features for the
Parkway-derived reader. Every selected XY array is checked against the retained
source response. No Parkway road, traffic or toll record is imported. The three
ranking categories keep the existing length/direct-distance definitions.

The opening example uses Exit 15X’s four selected branches. The handpicked
collection uses groups 15X, 8A, 11 and 14A. The additional collection takes up to
one A-coded and B-coded source branch at each other exit, falling back to the
first two selected source features. All 182 drawings remain available in All.

County outlines were requested from NJOGIS on December 1, 2026 in EPSG:3424,
with 1,200-foot display generalization. Assignments retain the original
interchange groups; polygon outlines are not legal boundaries or a survey.
The existing Parkway NJ-only coastline is retained as a display mask with its
provenance. Geographic source coordinates support external map links only.
Context lines keep contiguous original vertices; they are not a ramp inventory.

Context sources and hashes are pinned in `verification/context-baseline.json`.
The source module hashes and adaptation record are in
`research/sister-interface-provenance.json`.
