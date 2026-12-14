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

Traffic and toll snapshots are described below. Data updates require review;
no automatic refresh is promised.

## Shared sister interface

`data/study-data.json` adapts the same 182 complete source features for the
Parkway-derived reader. Every selected XY array is checked against the retained
source response. No Parkway road, traffic or toll record is imported. The three shape
ranking categories keep the existing length/direct-distance definitions.
Turnpike lists show the first five results, including ties within those five.
Parkway lists retain ten results.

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

## Traffic: 2024

FHWA’s HPMS National 2024 Full Join supplies annual average daily traffic
(AADT), in vehicles per day. The retained response was retrieved December 14,
2026 in EPSG:3424. Its 3,103 sections cover the exact source-road identifiers
needed for the selected drawings and mainline references. All returned object
IDs were retrieved; `research/traffic-hpms-2024.json` records the query and IDs.

Each drawing must match the same SRI/ROUTE_ID and have positive overlapping
inventory mileage. Positive overlapping sections agree on the count in this
snapshot. The build stops for review if they disagree in a later snapshot.
There are **120 matched drawings**, **28 without an overlapping route match**,
and **34 with overlap but no positive count**. The latter 62 remain unavailable,
not zero. No nearest-road count is substituted. Counts may describe only the
matching portion of a drawing, and several drawings can refer to one count.
Do not sum the rows or overlapping mainline sections. They are not unique
travelers, trips, current congestion or live traffic.

The overview displays separate FHWA mainline reference lines; I-78 sections
west of inventory mile 59.5 are omitted to keep its western highway outside
this Turnpike view. Mainline mileposts are source inventory measures, rather
than signed Turnpike mileage. The original selected geometry is unchanged.
Busiest and Quietest compare the 120 drawings with positive estimates, with
county and movement filters. Repeated values share a rank.

Source: https://services.arcgis.com/xOi1kZaI0eWDREZv/ArcGIS/rest/services/HPMS_National_2024_FullJoin_FHWA/FeatureServer/0

## Tolls: 2026

NJTA’s retained schedules provide cash, standard E-ZPass and NJ E-ZPass
off-peak fares for eight vehicle classes: cars with two axles, trucks with
two through six axles, and buses with two or three axles. Each PDF has a
30-by-30 schedule. The reader selects an entry and exit for the ticketed
Turnpike; it does not assign one flat toll to every ramp drawing.

The PDF grid cells were extracted with pdfplumber, preserving blank cells.
A stray page-number glyph touching the first row label on page two was
reviewed visually and corrected from “113” to “13” during extraction.
`research/extract_toll_tables.py` documents extraction; normal builds use
`research/tolls-2026-tables.json` and require no PDF dependency or network.
The eight retained PDFs, extracted cells and traffic response are pinned in
`verification/layers-baseline.json`. This is an intentional addition of dated
layers: no original road dataset, selected feature, vertex or grouping changed.

Blank fares remain unavailable; they are never made zero or copied from the
reverse direction. The diagonal entries at 6A, 17 and 19W are separate barrier
charges, displayed outside the trip picker. Cash is not listed at 19W. A trip
through multiple toll areas can require additional charges. The 18W/19W
E-ZPass exit waiver within 20 minutes is stated beside the rates. Patterson
Plank Road at 18E has a separate official schedule, linked in the dialog.
Bridge and tunnel tolls are not included. Green Pass, senior and trailer
plans have separate rates and eligibility; the reader links to NJTA’s rules.

Peak hours depend on entry time: weekdays 7–9 a.m. and 4:30–6:30 p.m., and
all day on weekends. Off-peak discounts require an NJ E-ZPass account.
Exit-area map markers use existing drawing-group centers; they are browsing
references, not surveyed toll-booth locations. The full-road view uses small
reference dots; county views offer clickable exit markers to avoid crowded
hit areas. The trip picker also opens directly from the toll control.
Opening an exit preselects
that entry or exit in the trip dialog. The combined 16E–17 browsing group
uses 16E for trip selection; 17’s barrier charge remains separately listed.

Official schedule URLs and SHA-256 hashes are recorded for each vehicle in
the extracted JSON and `data/toll-data.json`.

- https://www.njta.gov/travel-resources/toll-calculator/toll-schedules-new-jersey-turnpike/
- https://www.njta.gov/toll-discounts/
- https://www.njta.gov/document/2026-turnpike-exit-18e-patterson-plank-road/
