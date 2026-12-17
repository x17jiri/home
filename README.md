# House drawing helpers

## CAD export

`cad_export.py` creates a separate QCAD-compatible SVG from an issued sheet.
It resolves CSS and font fallback lists, places text runs at explicit baselines,
and expands hatch patterns, marker arrows and `use` instances into geometry.
It retains editable text. It does not change the issued SVG/PDF or run Blender.

```bash
python cad_export.py 'path/to/src/drawing.svg' build/cad/drawing.svg
python cad_export.py 'path/to/src/drawing.svg' build/cad/drawing.dwg \
  --qcad /path/to/qcad-installation-directory

# Publish a DWG next to every issued SVG, without rebuilding the IFC or PDFs:
python house2.py cad
python house2.py cad --dry-run
```

Optional Python dependencies: `pip install -r requirements-cad.txt`.
Fontconfig (`fc-match`/`fc-list`), Inkscape and QCAD Professional are external
requirements. Inkscape rasterises the logo to PNG; no Blender/IFC rebuild is
needed. The licensed QCAD installation is
`~/sw/qcad-27.1.0-pro-linux-qt6-x86_64`; override it with `--qcad`.
The CAD Python environment is `build/cad-venv/bin/python`, selected automatically
by `house2.py cad`. This command refreshes changed drawings after their SVGs
have been regenerated; `house2.py all` continues to regenerate SVGs and PDFs.

Batch publication selects the 39 standalone sheets with a matching PDF,
excluding logos and illustrations embedded in reports. Only the complete
DWG and its referenced `cad_assets` PNGs go into each official `src/` folder.
Intermediates, logs and verification manifests stay in `build/cad-publication/`.
Up-to-date outputs are skipped; use `--force` to rebuild or `--retry-failed`
to retain successful unchanged exports when resolving failures.
The first licensed batch is checked in `build/cad-publication/verification.json`:
39 sheets, 401 native dimensions and 57 label backgrounds; three mixed-scale
sheets retain paper coordinates. Source SVGs are unchanged and all relative
image assets are included next to the published drawings.

The CAD command writes two drawings when the SVG declares a single scale:

- `drawing.dwg`: the complete sheet in real millimetres (1:1), with native
  dimensions, tables and title block. The entire sheet is scaled together.
- `drawing-model.dwg`: the plan in real millimetres (1:1), without the title,
  legends or title block. Native linear dimensions use the source baselines
  and labels. They have editable definition points; they are not associated
  with wall objects. Special labels can retain explicit text overrides.

Use `--no-model` for just the complete sheet (the batch publisher does this),
or `--model-scale 100` to supply a scale explicitly for a 1:100 drawing.
Scale comes from SVG metadata or an exact printed scale label. Mixed scales
and qualified overview-map scales retain paper coordinates and graphical
dimensions; the manifest records this instead of assigning an incorrect
global scale. All dimension definition points remain independently editable.
Highlighted dimension labels retain their background clearing through native
dimension fill settings and an editable background mask for QCAD. The mask
can be adjusted separately when moving a label.

Semantic CAD layers are recovered from the original IFC/SVG classes before
CSS flattening. Dash arrays generally become native CAD linetypes with normal
linework; QCAD otherwise renders its imported constant-width polyline strokes
as solid bands. Section-marker strokes use editable blocks of explicit dashes
and dots to retain the source spacing independently of a viewer's automatic
linetype scaling by lineweight. SDK hatch diagonals use a fine 0.05 mm stroke
in the CAD preparation. Wide dashed strokes use the nearest standard CAD
lineweight. Consecutive siblings with identical semantic metadata share a
temporary transport layer without changing paint order. Plain
black paint becomes adaptive foreground colour, opaque white fills/stroke
bands become background WIPEOUTs, and material RGB colours are retained.
Dark neutral text (including the maps' `#222` labels) also uses adaptive
foreground colour; coloured labels and material fills retain their RGB values.
SVG fill/stroke opacity is recovered as native entity transparency after
QCAD import, keeping solid outlines independent of translucent fills.
Translucent white stays painted white; only opaque white becomes a WIPEOUT.
Plain white sheet, legend-panel, table and title-block backgrounds are omitted
from CAD exports; their border strokes remain. Material swatches, symbols,
opening masks and dimension backgrounds are preserved. Both physical entity
order and the standard redraw table preserve mask placement. Opening views
fit their contents.
Stroke-only rounded rectangles use short straight segments (maximum 0.005 mm
chord error on the sheet) to avoid QCAD filling rotated car roofs incorrectly.

`drawing-cad.zip` contains the DWG/DXF files, a README and the referenced
`cad_assets` PNGs with relative paths. Send the ZIP to keep the logo with the
files. DejaVu Sans / DejaVu Sans Condensed should be installed for consistent
lettering. Material stripe/curved hatching remains editable vector linework,
rather than native parameterised CAD hatching.

Intermediate `.cad.svg`, `.import.dxf`, `.paper.dxf`, `.cad.dxf` and JSON manifests are
retained beside the result for inspection. SVG-only preparation resolves
styles, fonts, hatch graphics and markers; automatic DXF/DWG postprocessing
adds the CAD layers, linetypes, masks, portable assets and model export.
Explicit user-space clipping of fill-only hatch patterns is intersected with
the hatch region before expansion (including holes in roof-tile hatches).
Map frames are also clipped into vector geometry. Text stays editable when
wholly visible; labels crossing a frame become clipped glyph outlines.
Other unsupported masks, clipping and paint servers fail explicitly.
Dangling marker references already absent from the source SVG are omitted and
recorded in the export manifest; their ordinary strokes are retained.

The licensed ground-floor complete-sheet sample is `build/cad/ground/ground.dwg`.
The earlier trial samples are `ground-fixed.dwg`, `ground-fixed-model.dwg`
and `ground-fixed-cad.zip` under `build/qcad-evaluation/prepared/`. Earlier
exports and the user-edited `ground2.dwg` are retained. The ground floor,
B–B section and an electrical plan have been converted and checked. SVG
preparation was also checked for A–A, C–C and a ceiling plan. Other drawings
should be checked during their first export.
`house2.py all` does not start QCAD or generate DWGs.

## Regenerate published PDFs

```bash
python house2.py all
```

This builds the IFC once and regenerates all 39 drawing sheets, including
the ČOV sections and both fire drawings. It then finds every Markdown file
under `official/` and exports its PDF into the document folder, retaining
the special formatting of the structural reports. Root-level working notes,
TODOs and archives are excluded. Existing drawing targets and the capital
`C` shortcut keep their meaning.

For a quick output inventory without rendering or changing files:

```bash
python house2.py all --dry-run
```

To export only the existing report text without running Blender:

```bash
python house2.py reports
```

Install the full publication dependencies into the same Python environment:

```bash
python -m pip install -r requirements-all.txt
```

This includes the cadastral packages `pyproj`, `pyshp` and `ezdgn`. The `all`
command checks drawing dependencies before building the IFC. Alternatively,
use the configured project interpreter: `.venv-pdf/bin/python house2.py all`.

**Publication does not recalculate report contents.** The current Markdown
is rendered as-is, preserving manual edits. Separate generators exist for
the foundations, roof, ring beam, lintels, heating calculations and parts of
PBŘ; those can replace text or generated tables and must be run deliberately
after checking their inputs. Rebuilding the PDFs alone does not make old
calculated numbers current. PBŘ drawing generation recalculates its graphical
radiation envelope, but in `all` mode does not rewrite either fire report.

The command reports failures with a nonzero exit status. Publication summaries
are saved in `build/house2/all-publication.json` or `report-publication.json`.

## Preliminary fire separation study

Run `.venv-pdf/bin/python pbr_distances.py` to generate the preliminary
radiation calculation **D.3-02** and north-up situation **D.3-03** in
`official/SO01/D.3. Požárně bezpečnostní řešení/`. Editable Markdown and SVG
are saved in `src`; numerical results are in `build/house2/pbr_odstupy.json`.
It reads current construction openings from `house2.ifc`, checks that the
IFC is no older than `house2.py`, and does not run Blender. The study sums
simultaneous radiation from all exterior openings, including multiple
floors, with 40/45/55 kg/m² sensitivity and a 100 mm numerical allowance.
It is conditional on closed wall/roof surfaces and is **not the final PNP**;
roof performance and reverse exposure from neighbours remain
for the PBŘ specialist. See `pbr_zdroje.md` and the focused K1–K4 review list in
the editable **D.3-01** draft. Numerical checks:
`.venv-pdf/bin/python -m unittest test_pbr_distances`.

Run `.venv-pdf/bin/python pbr_plans.py` to assemble **D.3-04**, an A3 sheet
with the three proposed fire layouts, escape arrows, extinguishers, smoke
alarms and main electrical isolation. It reuses the existing architectural
SVGs in `build/house2`; regenerate those first after floor-plan changes.
It does not regenerate IFC or determine fire ratings or escape widths.
The source SVG is retained next to the PDF in `src`.

Ceiling HEBs now have concrete only between their flanges, using the R30
insulation detail in EN 1994-1-2:2005, 4.2.2(10), Table 4.3. Steel positions
and ceiling depth are unchanged. `test_heb_infill` checks geometry and volume.
Run `.venv-pdf/bin/python pbr_landing_posts.py` for the separate conservative
C22 landing-post axial fire check; results are saved in
`build/house2/pbr_landing_posts.json`. It includes buckling and four-sided
charring, but does not check connections or overall lateral stability.

## Current roof assembly (9 December 2026)

`house2.py` now uses SOLITEX MENTO 3000 (0.45 mm), 24 mm timber boarding,
200 mm wool between rafters +200 mm below, INTELLO (0.25 mm), an **empty
40 mm installation cavity formed by 40×60 mm timber battens**, and three separately modelled 10 mm Fermacell
layers. The former MDF and OSB layers are removed. Tiles, battens and the
ventilated counter-batten cavity retain their dimensions.

`ROOF_SUPPORT_VERTICAL_ADJUSTMENT` lowers the wall plates and purlins by
about 10.44 mm to preserve the tile planes, ridge, eave clipping and floor
levels. Lowest finished-ceiling clearance becomes about **1222 mm**, following the change from a 30 to a 40 mm cavity. The historical `GYPSUM_PLASTERBOARD_*` geometry names remain
for the restricted ceiling-profile readers; the roof material is gypsum
fibreboard, not plasterboard. The three sections share the revised SK1. Each board layer is specified as fixed directly to the battens with Fermacell Ø3.9 mm screws, lengths 30/40/55 mm, at ≤200 mm centres and initial timber embedment ≥20 mm. Batten centres are ≤400 mm; their mechanical attachment to the rafters through the under-rafter insulation remains part of the fire/structural detailing. These are specifications, not individually modelled battens or screws and not an assigned REI classification.

`test_house2_roof_assembly.py` checks the exterior profile, three physical
lining layers, membrane/boarding thicknesses, empty cavity and input-reader
agreement. `planovane_zmeny.md` records the implemented revision and the
remaining specialist coordination. Earlier HAMOPY runs used different wool
distributions; no new moisture simulation is implied by this model revision.

Run `.venv-pdf/bin/python pbr_roof_lining.py` for the separate lining-batten
check and connection actions, using the actual 1005 mm maximum rafter gap.
See [the calculation scope and results](pbr_roof_lining_check.md) and
[the prepared, unsent manufacturer query](pbr_fermacell_dotaz.md).
This checks the batten section; it does not certify the suspension or complete
roof R15. No unverified suspension detail has been added to the house model.

## Outdoor heat-pump placement

`HEAT_PUMP_CENTER = (-1.0, -1.35)` in `house2.py` places the outdoor LG
unit east and streetward of the outside masonry corner. Its casing bottom
is `HEAT_PUMP_GROUND_CLEARANCE = .10` above `TERRAIN_STREET_EAST_ELEVATION`;
the IFC height is converted from this survey datum, independently of the
basement floor. Electrical feed, heating arrow and street-view fan symbol
follow the furniture placement. This matches the position assessed in VYT-01.
Street-view cameras also stay at least 0.5 m in front of the casing so the
unit remains fully visible in elevations and the neighbour comparison.

## Current documentation folders

Published documents are under `official`: shared A, B and C; house technical
parts under `SO01`; and the reserved ČOV object under `IS01`. Document folders
contain PDFs, with editable Markdown/SVG and supporting assets in their `src`
subfolders. Existing document numbers are unchanged.

Working SVG, dimension reports and rendering caches are under `build/house2`.
The shared title-block configuration is `drawings/house2-title-block.json`.
The IFC stays at `house2.ifc`. Commands such as `python house2.py ground` and
`python house2.py C` keep their existing meaning and use the new paths.

The ČOV text draft is
`official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.1. Technická zpráva.md`.
Export it with `.venv-pdf/bin/python pdf_utils.py` followed by that quoted path;
its PDF is written to the parent document folder. Internal references and
outstanding siting/installation coordination are in `cov_zdroje.md`.

Generate the ČOV installation section with `.venv-pdf/bin/python cov_section.py`.
It publishes `IS01-D.2-01. Příčný řez osazením ČOV.pdf` in the same IS01
document folder and an editable SVG in `src`. The shared tank centre and
K/PB casing dimensions used by this section and C.3 are in `cov_design.py`.
The pipe crosses below the lowered footing; its level is derived from the
footing underside with 100 mm clearance to the DN160 crown. The ČOV base
is 150 mm thick and the cover is pedestrian-only.

The wastewater calculation is
`official/IS01/D. Dokumentace domovní ČOV/src/IS01-D.3-01. Výpočet množství odpadních vod.md`.
Export it with the same `pdf_utils.py` command used for the technical report.

Generate the longitudinal sewer profile with `.venv-pdf/bin/python cov_profile.py`.
It publishes `IS01-D.2-02. Podélný profil kanalizace.pdf` with an editable SVG
in `src`. The pipe run begins at the front-footing sewer marker in S.04;
its diagonal length and the tank levels are shared with `cov_section.py`.
Downstream route assumptions and their cadastral registration are recorded in
`drawings/data/cov-route-reference.json`; the receiving level of 412.860 m Bpv
is adopted from the approved previous project on the investor's instruction.
Regenerate both ČOV drawings after changing shared route geometry.

The pre-migration files and checksums are preserved under
`archive/official-migration-20261207-062900/`. The `projekt2` directory is no
longer an active output tree.


`house_drawing.py` provides a small Matplotlib-based API for plans measured in
millimetres. Coordinates increase rightwards and downwards, like positions on a
sheet of paper.

```python
from house_drawing import Drawing

drawing = Drawing(-100, -100, 800, 1400)
drawing.add_wall(10, 10, 30, 200)
drawing.save("house_plan.svg")
```

`add_wall()` takes two opposite corners and draws a filled rectangle with a
diagonal hatch by default. The fill, outline and pattern can be changed:

```python
drawing.add_wall(
    100, 100, 125, 500,
    facecolor="#dbeafe",
    edgecolor="navy",
    hatch="xx",
)
```

The module also has `add_line()`, `add_box()`, `add_polygon()`, `add_ellipse()`,
`add_text()` and `add_dimension()` helpers. Use `drawing.ax` and `drawing.fig`
when direct access to Matplotlib is useful.

Ceiling sections are placed from left to right. `Beam`, `Wide`, and `Narrow`
have widths of 125 mm, 500 mm, and 375 mm respectively:

```python
from house_drawing import Beam, Narrow, Wide

drawing.add_ceiling(
    x=10,
    y=300,
    height=1200,
    objects=[Beam(), Wide(), Beam(), Narrow()],
)
```

`Beam` uses zero top and bottom offsets. `Wide` and `Narrow` are inset by
400 mm from both ends by default. Offsets can be overridden per object:

```python
Beam(top_offset=50, bottom_offset=-100)
Wide(top_offset=0, bottom_offset=0)
```

Every ceiling object is visible by default. Set `visible=False` to leave its
horizontal space empty without drawing the object:

```python
drawing.add_ceiling(
    x=10,
    y=300,
    height=1200,
    objects=[Beam(), Wide(visible=False), Beam(), Narrow()],
)
```

Brick walls are generated directly by `Drawing` and clipped to a polygon:

```python
drawing.add_brick_wall(
    polygon=[(0, 3000), (0, 0), (6000, 0), (6000, 3000)],
    brick_width=250,
    brick_height=250,
    half_rows=[0, 4, -2],
)
```

Row 0 is immediately above the pattern anchor, positive indexes continue
upward, and row -1 is immediately below it. Rows listed in `half_rows` use half
the normal brick height.

Run the example with:

```shell
python example_house.py
```

It creates both `house_plan.svg` and `house_plan.png`.

## Alternative house

`house2.py` is an independent model using the shared `ifc_utils` helpers.
Run `.venv-pdf/bin/python house2.py C` (capital `C`) to regenerate every drawing
in `official/C. Situační výkresy/`: C.1–C.2, C.3 and C.4-01. The situation plan
is generated before the overview sheet that reads it. The PDF virtual environment
includes the mapping dependencies needed by these drawings. Individual targets
such as `python house2.py ground upper` continue to select only those drawings.

Its `Basement` storey duplicates the selected `basement_source_walls`, including
partitions, as solid `ztracene bedneni` walls. Every basement wall and the
formwork sections below the base plate use the same 300 mm white-hatched
`basement_wall_type`, controlled by `BASEMENT_WALL_THICKNESS`.
The two SDK walls forming
room 3's narrow end and the bathroom/hallway SDK partition are excluded,
together with their strip footings and
basement-ceiling ring beams. The new walls are centred beneath
the physical ground-floor wall bodies, accounting for face-based reference
lines. Their ends extend to fill junctions; the front wall reaches the
outside faces of the thicker side walls so corner slivers do not become rooms.
Ground-floor doors, windows and the Liapor base course are not copied.
`basement_ceiling_layout_bounds` contains `(xmin, ymin, xmax, ymax)` rectangles
between the physical wall centrelines, derived with `wall_body_centreline_point()`.
S.01/S.02 use these rectangles to centre their layouts and size their spans.
`BASEMENT_GARDEN_CEILING_MIN_CENTER_BEARING = 0.0` is the minimum beam extension
past each supporting wall centre before rounding up the length to 250 mm.
Their 4250 mm beams currently end at the supporting wall centres. S.04 also uses
the centre-based X reference; S.03/S.05 use actual
internal wall faces with 125 mm bearing. Their Y grid is controlled separately
below. Blocks and dimensioned bearings
follow the actual current room faces.
The basement ceilings belong to the `Basement ceiling` storey and are
organised by `basement_ceilings_by_room`. S.01 and S.02 each use six
4250 mm beams along X, supported by the east/west exterior wall and the
S.01–S.02 divider, with 150 mm bearing at each end. Each editable structure
has three wide bays and two narrow bays, with 5 mm spaces at every
beam/block junction. The symmetric spacing sequence is 625/500/625/500/625 mm.
Its 3035 mm width is centred in the 3170 mm clear room depth, leaving 67.5 mm
at both the garden exterior and transverse wall faces.
Both room grids align along Y; opposing beam ends meet at the divider centre.

S.03 has an independent `basement_ceiling_s03` specification. Edit
`basement_s03_ceiling_structure` to change its garden-to-street rows; the layout
automatically recentres along Y when its width changes. Its nine 3500 mm beams
run along X, with `BASEMENT_S03_BEARING = 0.15 m` at both actual room faces.
The 4910 mm layout is centred in the 4980 mm room depth, leaving 35 mm at
both parallel wall faces. Its spacing sequence is
625/500/625/625/625/625/500/625 mm: each side starts with a wide bay, followed
by a narrow bay, then the remaining wide bays. S.03 no longer follows the
S.04/S.05 or upstairs beam grid.

S.04 has its own `basement_ceiling_s04` specification with a literal
`structure=[...]` list. Its first beam's street face follows the garden edge
of `chimney_ceiling_opening_region`, leaving 30 mm clear from the chimney's
garden face. Of its 160 mm width, 145 mm lies over the garden-room wall.
The second beam sits on the street side of the chimney, with 35 mm clear.
`trim_first_miako_block_row()` cuts the first wide bay and topping around the
chimney with 30 mm clearance, retaining blocks on both sides along X.
Nine beams and eight wide bays continue towards the street at
625 mm centres, with the last beam extending 35 mm onto the front wall.
There is no concrete infill between the chimney and garden-room wall in this
basement layout. The first beam position follows chimney movements and is
independent of S.03, S.05 and the upstairs ceiling. Appending
`space, wide, space, beam` extends the ceiling 625 mm towards the street.

The number and placement of later rows follow each independent list.
`BASEMENT_S03_BEAM_LENGTH` is derived from the clear span plus the two equal
bearings, currently 3750 mm.
`BASEMENT_S04_BEAM_LENGTH` / `BASEMENT_S04_MIDDLE_CENTER_BEARING` set the 2250 mm
S.04 span. The centre bearing is 0 mm, so the beam ends meet both supporting
wall centres, giving actual 150 mm bearings at each end and leaving 25 mm
clear to the S.05 beam ends. S.04's MIAKO concrete
cover follows the beam/block footprint; the floor and ceiling finish layers
retain their separate 30 mm chimney opening.

S.05 has one editable `basement_ceiling_storey.miako_slab()` specification,
`basement_ceiling_s05`, on the garden side of the HEB. Its layout matches
`ceiling_stairway` one floor higher: four beams, one wide bay and two narrow
bays, 1785 mm wide. The separate `basement_s05_garden_structure` list remains
editable independently. Its footprint runs from Y = 3.470 to 5.255 m.
`BASEMENT_S05_BEAM_LENGTH = 2.50 m` and
`BASEMENT_S05_STAIRWAY_BEARING = 0.125 m` retain the actual 125/175 mm
internal/west wall bearings. The garden MIAKO starts 50 mm beyond the HEB.
There is no street-side MIAKO section; the beam schedule counts only the
four remaining S.05 beams.

The native I-section `basement_s05_edge_heb` (HEB160) now aligns in plan with
`ceiling_stairway_edge_heb`: its street flange edge is Y = 3.240 m, its garden
edge Y = 3.420 m. This is 3000 mm from the ground-floor front wall's inside
face, or 2970 mm from the basement wall's. The basement HEB retains its
120 mm middle-wall and 150 mm west-wall bearings, 2470 mm total length, and
is vertically centred in the 210 mm ceiling. Both basement ceiling drawings
show the HEB position and the single 50 mm garden-side clearance.

`basement_stair_opening_length` follows the HEB's street edge. The ground
hallway floor build-up is explicitly cut back to this opening, including
when its edge extends gardenward beyond the bathroom partition. The former
SK7 closure remains removed. The basement stairs retain seven lower and
eight upper risers; their upper arrival is 30 mm before the HEB. Coordination
of the HEB bearing above the S.04–S.05 door lintel, the stair end connections,
are tracked in TODO.md. The former hallway FCU has moved below the basement upper flight.

There are five basement slab assemblies, grouped by room; all have explicit
editable structures. Finish coverage uses the basement floor polygons
independently of these assemblies.

The S.03–S.04 passage and S.04–S.05 door opening share
`basement_s04_side_door_start_y`, measured from the garden divider using
`BASEMENT_S04_S05_DIVIDER_CLEARANCE`. Their rough Y interval is
3.220–4.220 m, centres Y = 3.720 m. S.03–S.04 is now the unfilled
`basement_garage_opening`: the 1000 mm aperture and lintel remain, with no
IfcDoor, frame, swing symbol or door-size annotation. S.04–S.05 retains its
insulated door. The garage switch and proposed fire-escape route follow
the passage. Previous casing/swing clearance figures in pbr_zdroje.md are
historical; chimney cleaning access remains a design requirement.

The S.04 water-meter placeholder is 600 x 550 x 500 mm, centred at
(5.4575, 1.545) m, approximately 605 mm gardenward of its previous position.
Its rear is 50 mm from the finished lining; its street edge clears the
front-door plan swing by 150 mm. Its 800 mm mounting height is unchanged.
The S.04 width dimension is moved gardenward to keep the symbol readable.

A heating screen for moving the hallway SL600 to S.05 is reproducible with
`.venv-pdf/bin/python heating_stairwell_check.py`; results are in
`build/house2/stairwell_heating_check.json`. On 10 December 2026 the current
IFC gave 545 W for S.05, 431 W for 0.04 and 276 W for 1.03, 1251 W total,
at indoor 20 C / outdoor -15 C / unheated basement 5 C / ground 0 C.
The screen treats all buried exterior wall area as exposed to outdoor air,
counts only the continuous 100 mm wool rather than the additional framed
50 mm, assumes sealed internal doors U=1.2, and ignores equipment/bathroom
heat gains. Cold-floor loss above warm S.05 is excluded to avoid double
counting. Delta-U=0.05 and operational infiltration 0.10 ACH are allowances,
not measured thermal bridges or leakage. The result is a steady-state
screen, not EN 12831, ISO 13370 or a proof of natural air circulation.

At water 40/35 C and room 20 C the existing SL600 reference gives estimated
low/medium/maximum output 0.93/1.68/2.34 kW. Medium remains at 1.42 kW with
the existing additional 15% derating. An adverse case with doubled bridge
and infiltration allowances plus U=2.0 internal doors reaches 1.67 kW,
requiring higher speed if the 15% output allowance is retained. The normal
1251 W load requires about 215 l/h at 5 K water difference, versus the old
hallway branch setting of 135 l/h. The emitter now sits under the basement upper flight in S.05, 50 mm from
the S.04 wall and 50 mm streetward of the flight garden end. Its circuit
remains shared with the other FCUs, with a matching basement riser; the
condensate route goes through the wall into S.04. A new `vytapeni_basement`
plan is D.1.2.2-VYT-03. The 215 l/h figure applies to a 5 K water drop;
hydraulic balancing is separate from this steady-state heat-loss check. Fan-speed references remain estimates derived from
INNOVA data and LMTD scaling, not newly certified IVAR 40/35 performance.
The basement ceiling bottom is Z = −0.210 m and its top is Z = 0.
With the current settings:

| Element | Bottom Z | Top Z |
| --- | ---: | ---: |
| Basement walls, 2370 mm | −2.580 m | −0.210 m |
| Basement ceiling, 210 mm | −0.210 m | 0.000 m |
| Foundation slab, 150 mm | −2.730 m | −2.580 m |
| East/west and S.03–S.04 / S.04–S.05 strip footings, 900 × 600 mm | −3.330 m | −2.730 m |
| Back strip footing, 800 × 600 mm | −3.330 m | −2.730 m |
| Lowered front strip footing, 800 × 600 mm | −3.730 m | −3.130 m |
| Garden-room dividing wall footing, 700 × 600 mm | −3.330 m | −2.730 m |
| S.01–S.02 dividing wall footing, 600 × 600 mm | −3.330 m | −2.730 m |
| Default strip footing (unless overridden), 740 × 500 mm | −3.230 m | −2.730 m |

Ring beams occupy the 210 mm ceiling bands above all basement walls and
all ground-floor load-bearing walls. Their widths and centrelines follow
the physical wall bodies. The 240 mm load-bearing VPC 10-1,4 wall between
Pokoj 1 and 2 has a centred ground-floor ceiling ring beam and a 300 mm
basement support with its own centred basement-ceiling ring beam.
The basement support endpoints are retained. These beams belong to the corresponding ceiling
storeys, so hiding a ceiling hides its ring beams as well.

The basement ceiling reserves 15 mm below the MIAKO underside for plaster,
controlled by `BASEMENT_CEILING_PLASTER_ALLOWANCE`. Plaster is not modelled;
there is no insulation layer beneath the MIAKO. `BASEMENT_FINISHED_CEILING_Z`
is the plastered ceiling level. Only the stair opening has a separate
12.5 mm plasterboard panel, with its bottom aligned to this finished level.
The detailed structural ceiling plan excludes the panel so the MIAKO layout
remains visible.

The single `Base plate concrete` slab covers the outer footprint of the
thicker basement walls. Every basement wall has a centred concrete strip
footing, with returns at its ends. Footings belong to the separate
`Foundation` storey. Configure these elements with `BASEMENT_WALL_THICKNESS`,
`BASEMENT_SLAB_THICKNESS`, `FOUNDATION_FOOTING_WIDTH` and
`FOUNDATION_FOOTING_HEIGHT`; all lower elevations follow automatically.

AA and BB include drawing-only `Hydroizolace` linework and a matching line
legend. It follows the foundation slab's top beneath the basement walls,
then rises along both exterior wall faces to `PERIMETER_TOP_HEIGHT`, behind
the perimeter XPS. `HYDROIZOLACE_LINE_WIDTH = 0.7` sets its printed width in
millimetres; the `hydroizolace` CSS class uses 4 mm dashes and 1.5 mm gaps.
AA, BB and CC dimension the basement clear height to the plastered ceiling,
including the 15 mm reserved plaster space once. The height follows the
configured floor and ceiling finishes.
BB and CC place their basement and ground-floor clear-height dimensions 500 mm from
the respective garden wall's inside face. The basement dimension ends at the
insulation underside; the ground-floor dimension allows 15 mm for plaster.
AA's ground-floor clear height still allows 15 mm for plaster, controlled
by `CEILING_PLASTER_THICKNESS`.
AA also uses `add_aa_elevation_marks()` for nine signed level marks, in
millimetres relative to the finished ground floor (`±0`). They cover the
finished floors, the ground-floor and basement plastered ceilings,
lowest roof-tile edge, ridge, and slab
and footing undersides. Closely spaced levels use opposite sides of the
section; their X positions and names are grouped in that helper.
Marks on the left use `add_elevation_dimension(..., side="left")`, putting
their shelf and readable, right-aligned text to the left of the arrow.

`add_section_ground()` adds soil and gravel only to AA/BB as background
polygons. Terrain heights interpolate the same four corner elevations as the
exterior views. The basement interior is excluded from the hatching; the
foundation remains visible in front. `earth-section` uses groups of three
diagonal lines, while `gravel` uses small angular aggregate marks. Both are
included in the section material legends.
Projected footings in elevations/sections have transparent fills and thin
dashed edges so they do not hide soil between the cut footings. Cut footings
retain their cross hatch; the foundation plan keeps its existing appearance.
`SECTION_SOIL_EXTENT` and `SECTION_SOIL_DEPTH` control the displayed soil
extent beside the walls and below the footings. Gravel starts at the footing
tops, outside the perimeter insulation and finish. Its initial bottom width
is 0.30 m (`SECTION_GRAVEL_BOTTOM_WIDTH`), widening by 0.50 m per metre of
height (`SECTION_GRAVEL_SLOPE`). These are adjustable drawing settings.
BB and CC also mirror this gravel profile inside the short street foundation
wall, between its footing top and the underside of the base plate. The inner
backfill replaces the natural-soil hatch there and uses the existing
"Zhutněná zemina" material entry.

Run `python3 house2.py basement found` to generate the basement and foundation
plans. Their PDFs are `D.1.1.2-01. Půdorys 1.PP.pdf` (`PDF_BASEMENT`) and
`D.2.3-01. Základy – půdorys a řez Z–Z.pdf` (`PDF_FOUND`) in the architectural folder; SVGs are
`build/house2/basement.svg` and `build/house2/found.svg`. The basement cut passes
through the middle of the basement walls.
Run `python3 house2.py basement_ceiling` for the separate basement-ceiling
plan, `build/house2/basement_ceiling.svg`, and
`D.2.3-02. Strop nad 1.PP.pdf` (`PDF_BASEMENT_CEILING`). This simplified
layout shows thin solid black load-bearing wall outlines and
one red dash-dot centreline for each beam (half the roof-rafter dash and gap lengths),
centre-to-centre spacing dimensions at midspan, and bearing dimensions
at both beam ends for each of the five ceilings. Separate dimensions beside
the spacing chains measure the inner wall faces to the first and last beam axes;
these show the actual distance even if an outer beam axis lies inside a wall.
The bearing dimensions use the
actual beam end and supporting inner wall face, retaining the individual
start/end bearing offsets. The chimney is included for orientation.
A right-side `SPECIFIKACE MIAKO NOSNÍKŮ` schedule lists beam lengths and
counts for all five rooms; both ceiling formats share `basement_ceiling_schedule_rows`.
Both basement and ground-floor schedules use `miako_schedule_rows_by_length()`
to derive rows from the individual room assemblies. It groups equal displayed
millimetre lengths across rooms, combines counts, and lists only rooms supplying
that length. A room with different beam lengths contributes to separate rows.
This keeps all four ceiling schedules in sync when wall positions change.
The previous detailed format is preserved as `basement_ceiling2`:
`python3 house2.py basement_ceiling2` produces `build/house2/basement_ceiling2.svg`
and `D.2.3-03. Strop nad 1.PP – kladečský plán MIAKO.pdf`
(`PDF_BASEMENT_CEILING2`). It keeps the modelled MIAKO blocks, beams, ring
beams, perimeter insulation, dimensions, schedule, notes and AA/BB markers.
Both targets can be generated in one command. The existing `ceiling` target
remains the ceiling above 1.NP; other drawing PDF numbers are unchanged.
The door between S.01 and S.03 leaves 1.00 m to the S.03–S.04 wall's east face and
opens into S.01. It uses the other basement door's 900 mm leaf and 1000 mm
construction opening, with opening dimensions and a lintel tag in the plan.
The S.01–S.02 opening is 1.00 m from the garden/street room divider's garden face; the
S.02–S.05 opening is 0.50 m from the inner west wall face. These clearances
are measured to the nearest construction jamb.
The S.04–S.05 opening leaves 1.00 m to the garden/street room divider's street face;
the S.03–S.04 door starts 1.00 m from the inner front wall face. All five positions follow their
named `BASEMENT_Sxx_Sxx_*_CLEARANCE` settings in `house2.py`.
The garage opening is 2.30 m wide (`GARAGE_FRONT_OPENING_WIDTH`), with
0.45 m to the inner east wall face and 0.475 m to the inner west room wall.
S.04 also has a front-wall door with its nearest opening jamb 750 mm from the
garage dividing wall's S.04 face (`BASEMENT_FRONT_DOOR_GARAGE_WALL_CLEARANCE`),
with the same leaf/opening
widths, finished-floor sill and 250 mm masonry band below the ceiling.
It opens inward. The water meter remains in S.04, 50 mm from its side wall.
The exterior heat pump retains its configured position. The street elevation
shows a drawing-only three-blade fan on its front instead of a text label;
the basement plan retains the automatic furniture label.
In the street view, both the garage and S.05 entrance have separate terrain
pockets lowered to the basement finished floor, following their construction
openings. Both use the same 300 mm stone side walls up to elevation 416.0 m,
controlled by `GARAGE_RETAINING_WALL_WIDTH` and `GARAGE_RETAINING_WALL_TOP_ELEVATION`.
The basement stairs are installed: seven lower and eight upper risers, with
980 mm flights and a 240 mm centre gap. S.05 is part of the warm enclosure.
The ground hallway floor stops at the actual stair opening. The former SK7
board, wool and plasterboard closure has been removed; SK7 stays reserved.
S.05 has a PIR80 + dry-floor20 build-up above the common waterproofing.
The cold rooms have EPS20 + screed60, and the garage concrete70.
See `s05_tepelna_obalka.md` for the thermal screen and unimplemented fallbacks.
`INSULATION_LAMBDA_D_MAX` defines the maximum declared conductivities in
W/(m K) printed with the insulation layers in the shared SK1–SK7 list:
roof, facade and floor wool / EPS / perimeter XPS currently 0.040.
The separate S.05 floor uses PIR with declared conductivity at most 0.023. These are product requirements; PENB calculations
must use the appropriate design values and account for timber and other
thermal bridges. Current specifications and manufacturer references are in
`vrstvy.md`; its former PIR and 350 mm roof notes have been superseded.
The former under-stairs closure parameters no longer exist. CC labels the
washing machine; the ventilation unit is now in S.05.
The bathroom SDK's hallway face aligns
with the front edge of the opening in the 300 mm Ytong stairway wall; the concrete
ceiling grid stays fixed independently of this partition movement.

The basement plan labels the five clear rooms `S.01`–`S.05` and includes a
room legend with areas and a width/depth dimension for every room. Names are
`Garáž` below room 3 and `Skladovací prostor` for the remaining rooms,
including S.05. The reserved future stair coordinates and S.05-specific
dimension placement use the stable `S.05` identifier, independent of its
display name. Its beam-schedule row is labelled `S.05` without a stair-room
designation. Their boundaries and dimensions follow the actual
basement walls, with the configured cement floor buildup.

The foundation cut passes through
the middle of the strip footings, at
`BASEMENT_SLAB_BOTTOM_Z - min(actual footing heights)/2` (currently
Z = −3.030 m). The foundation plan includes black dashed outlines of the
basement walls and blue dashed outlines of the ground-floor load-bearing walls above,
plus a green dashed outline of the chimney above its pad, with matching
line-legend entries. Both plans show overall dimensions and wall/footing thickness.
`foundation` is also accepted as an alias for `found`.
`found` is an A3 portrait sheet: the foundation plan sits above section ZZ.
The Z–Z marker runs through the east footing and looks west (+X).
ZZ shows foundations, the base plate and the bottom of the basement walls.
It uses the same perimeter-insulation helper as AA/BB/CC, showing the 100 mm
XPS down to the lowered front footing top and the normal garden footing top.
Its right-hand vertical dimension chain shows the footing height, the step
height and the base plate thickness (currently 600, 400 and 150 mm).
The 150 mm label uses `add_dimension(center_label=False)` to sit beyond its
endpoint and avoid touching the adjacent 400 mm label.
Its camera top is set 500 mm above the finished basement floor. The rectangular camera
uses `add_drawing(height=...)`; omitted heights keep the existing square views.
The east and west outside walls each share a centreline across the basement,
ground and upper floors. Both basement walls remain 300 mm thick. Their footings
are 900 × 600 mm. The two middle basement walls, S.03–S.04 and S.04–S.05,
are 300 mm thick, centred under their ground-floor walls, with matching
900 × 600 mm footings and 300 mm formwork returns below the base plate.
The front wall stack shares Y = 0.120 m, with a 300 mm
basement wall and 240 mm walls above. Its footing is 800 × 600 mm.
The garden-room dividing basement wall is 300 mm thick, with a centred
700 × 600 mm footing. The S.01–S.02 basement wall is 300 mm thick beneath
the wall between rooms 1 and 2, with a centred 600 × 600 mm footing.
The back basement wall remains 300 mm thick, with a centred 800 × 600 mm footing.
The default strip size is 740 × 500 mm; the existing street-side steps are retained.
`FOUNDATION_HEIGHT_MAP` gives bottom levels at the default height.
`step_strip_footings(..., reference_height=FOUNDATION_FOOTING_HEIGHT)` adjusts
each strip's bottom for its actual height, holding the normal top at the base
plate underside and the street top 400 mm lower. Increasing a per-wall height
therefore extends the footing downward. Depth marks and soil extents use the
actual footing bottoms; under-plate formwork uses the actual footing tops.
The front/back strip ends reach the outside faces of the east/west strips,
whose ends reach the front/back strips' outside faces, forming square corners.
These extensions follow the neighbouring footprint bounds. Widths, centrelines
and stepped levels are retained. Individual projected footing edges are hidden
in plans; the merged footprint annotation provides the visible outline.
`found` marks the level change at `FOUNDATION_STREET_STEP_Y` with 0.30 mm
black lines across the four affected strips. The line legend and note identify
the 400 mm lowering of the street-side footings.
An outside dimension locates this step from the front edge of the footings.
The material table lists the 300 mm white lost-formwork type.
At the front footing, two service lines sit 200 mm either side
of S.04's clear-space centre: orange dashed arrows lead sewer out on the right,
and blue dashed arrows bring water in on the left. The water line has a blue
100 mm-wide sleeve outline, following the old house foundation-plan style.
These are drawing annotations; pipe and sleeve styles appear in the line legend.
`foundation_footing_dimensions` holds the per-wall overrides. The foundation
plan dimensions both side strips, both middle strips, the front/back strips and the
two garden-room dividing strips and includes
the reinforcement and actual footing-height notes (currently 600 mm).
At Y = 2.0 m, one dimension chain shows the east, S.03–S.04, S.04–S.05 and
west footing widths and the clear gaps between them, all with the same offset.
At Y = HOUSE_DEPTH − 2.5 m, another chain aligns the east, S.01–S.02 and west
footing widths with the two clear gaps between them, using the same offset.
A vertical chain at X = 1.6 m (offset 0.35 m) shows the front, garden-room
divider and back footing widths and the two clear gaps. It sits left of the
S.03 horizontal gap label; the outside front/back width dimensions remain.
`foundation_walls_below_base_plate` contains the front formwork wall and four
short returns below the east, west and two middle basement walls. They fill
the 400 mm gap from the lowered footing tops to the underside of the base
plate, using the same 300 mm basement wall type. Returns meet the
front wall's inside face and stop at the footing step without overlapping
each other. Sections exclude buried walls whose footprints they do not cross,
so their projections cannot mask the cut soil.
The foundation plan includes a red dashed `Zemnící pásovina FeZn 30/35`
ring through the four exterior wall centrelines. Each corner has a diagonal
lead extending `GROUNDING_LEAD_LENGTH = 1.0 m` beyond the masonry corner.
Perpendicular leads exit on both sides at the garden-room dividing wall's
centreline and at the middle of the garden exterior wall, extending 1 m
beyond the masonry face. These positions follow the wall geometry. These are drawing
annotations, rather than 3D grounding hardware.
An additional red dashed lead leaves the front footing at the centreline of
the wall shared by room 0.03 and the bathroom, extending 1 m beyond the footing
edge and labelled `FeZn – koupelna`. `bathroom_grounding_layout()` aligns it
with the ground electrical plan's shower-bonding route. That plan uses the old
house's green dashed `Pospojování a uzemnění` style and three-line caption
`Připojení / k FeZn / v základech` outside the front wall.

Run `python3 house2.py aa bb` for the two full-height sections, from the
footings through the roof. AA cuts at `Y = HOUSE_DEPTH/2 - 0.2` and looks
towards -Y; BB cuts at `X = HOUSE_WIDTH/2 + 0.35` and looks towards +X. Their shared
`CutDefinition` instances also place matching symbols on the ground, upper,
ceiling, roof, basement and foundation plans. PDFs are
`D.1.1.2-04. Řez A–A.pdf` (`PDF_AA`) and `D.1.1.2-05. Řez B–B.pdf` (`PDF_BB`)
in the architectural folder, with SVGs in `build/house2/aa.svg` and
`build/house2/bb.svg`. Regenerate the corresponding plans to update their symbols.

Run `python3 house2.py cc` for the additional longitudinal section at `cc_cut`,
currently `X = HOUSE_WIDTH - 1.0`, looking towards -X. It shares BB's dimensions,
labels and cut-rafter insulation, but omits the horizontal ceiling batting near
the ridge because the roof hides it in this view. The outputs are
`build/house2/cc.svg` and `D.1.1.2-06. Řez C–C.pdf` (`PDF_CC`). Its C markers are included
when the corresponding plans are next regenerated.

All exterior finishes belong to the separate `Facades` visibility storey.
`add_house_facades()` adds a grey perimeter band from `PERIMETER_BOTTOM_Z`
(the footing tops) to `PERIMETER_TOP_HEIGHT` (the finished ground-floor level),
and white finishes above it through both
storeys, including the gables and low upper walls. Each white side is one
continuous 5 mm covering, with openings projected from the ground and upper
walls and its top cut at the roof's rafter undersides. The panels sit outside
the 200 mm facade-insulation allowance. The recessed perimeter finish sits
outside `EXTERIOR_XPS_INSULATION_THICKNESS = 0.12` m of insulation on the
thicker basement walls. Pink hexagonal XPS hatching appears in the basement
plan and sections; section wool starts above the perimeter and continues
as one strip across the ceiling up to the wall-plate top at the eaves.
Openings on both storeys remain clear. Front/back panels cover the side-panel
ends at the corners. `FACADE_THICKNESS` controls the finish thickness.

`add_roof_edge_facades()` adds four equal-width timber strips along each
front/back slope and two eave boards. Their solid `Wood siding solid` colour
is `ROOF_WOOD_SIDING_COLOR = "#f2d08b"`, without a board-joint pattern; the
projected fill uses the same yellow in `plan.css`. The 20 mm boards fill
`ROOF_EAVE_SETBACK`, running from the plasterboard underside to the tile underside
and respecting the horizontal eave cut. A separate red trim on each front/back
slope runs from the tile-batten bottom to the tile top. It starts at the tile's
Y edge and extends outward by `ROOF_EDGE_TRIM_THICKNESS` (20 mm), matching the
tiles' 3D and drawing colours without a tile pattern. Rafters stop at the inside of the
eave boards. The upper plan explicitly includes the continuous white panels
despite their ground-floor host, while their separate storey allows all
facades and roof-edge boards to be toggled together in 3D.

`add_roof_gutters(gutter_diameter=GUTTER_DIAMETER, color=GUTTER_COLOR)` adds
two half-round, capped gutters without downpipes. They belong to the separate
`Rainwater drainage` storey and appear in exterior views, sections and the roof
plan. Positions and lengths follow the actual clipped tile geometry, including
the horizontal eave cut. `GUTTER_EDGE_GAP` sets horizontal clearance outside
the tile edge (5 mm); `GUTTER_DROP_BELOW_TILES` places the open rim below its
underside (20 mm). `GUTTER_DIAMETER` and `GUTTER_WALL_THICKNESS` initially use
150 mm and 1 mm. The default 3D colour and drawing fill are dark grey.
For another model, use `storey.gutter(name, start=(x0, y0, z), end=(x1, y1, z),
diameter=0.15, wall_thickness=0.001, end_caps=True, color="#666666")`.
The endpoints are world-coordinate centres of the open rim; the shell lies
below them. The IFC element is an `IfcPipeSegment` of type `GUTTER`, with
true circular arcs and persisted dimensions in `BBIM_Gutter`.

Roof extents are configured separately: `ROOF_EAVE_OVERHANG` measures the
east/west X overhang from the outside structural walls, while
`ROOF_GABLE_OVERHANG` measures the front/back Y overhang.
`ROOF_EAVE_DROP_BELOW_WALL_PLATE` sets the horizontal eave cut, and
`ROOF_EAVE_SETBACK` recesses the outer layers below the tiles by 20 mm.

Run `python3 house2.py pohledy` for all four exterior views on one A3 landscape
sheet at 1:130. `build/house2/pohledy.svg` and the architectural folder's
`D.1.1.2-07. Pohledy.pdf` replace the four separate elevation PDFs. The new
house uses stable document identifiers from `project_documents.py`; the old
house keeps its original `pdf_utils.PDFFolder` numbering.
`POHLEDY_SCALE` sets
the shared scale denominator; each view has its own title and scale label.
The four `pohledy_sheet.add(...)` placements use normalized centre coordinates
in a 2×2 layout. The shared
`add_exterior_view()` helper includes the basement, ceilings, roof and
facades, closes doors for rendering, and suppresses plan annotations.

Run `python house2.py sousede` for a separate A3 landscape comparison at 1:150,
looking perpendicular to the proposed house's front façade. It renders only
one new elevation and writes `build/house2/sousede.svg` and
`D.1.1.2-08. Začlenění stavby do okolní zástavby.pdf` in the architectural folder.
`neighbour_comparison.py` sets the neighbour widths (16.8 m overall on the left,
including the open carport, and approximately 7 m on the right) and the
reference corners in the two editable neighbour SVGs.
The left house's bottom right corner is anchored at survey point 94, with
its ridge 9 m above that point; the right house's bottom left corner is at
point 13, with its ridge at 422.87 m Bpv. Positions are projected onto the
proposed façade direction from `points.txt` and `HOUSE_PLACEMENT`.
The comparison reuses the street view's stone retaining walls and access
recesses, extending the uphill terrain line from the wall top to point 94.
`LEFT_ROOF_FILL` controls the grey highlight on the left neighbour's roof.

The four corner constants in `house2.py` define terrain heights above sea level:
`TERRAIN_STREET_EAST_ELEVATION`, `TERRAIN_STREET_WEST_ELEVATION`,
`TERRAIN_GARDEN_EAST_ELEVATION` and `TERRAIN_GARDEN_WEST_ELEVATION`.
East is global X = 0, west is X = `HOUSE_WIDTH`; street is Y = 0 and garden
is Y = `HOUSE_DEPTH`. `TERRAIN_PROFILES` derives each view's profile from its
two corner heights through `terrain_edge_profile()`: a straight slope along
the house and flat terrain beyond each end. Adjacent views share the same
corner heights, and the cameras handle their orientation on the page.
Profile positions use global X for street/garden and global Y for east/west.
`earth_to_z()` converts the heights using `GROUND_FINISHED_FLOOR_ELEVATION`
and the ground-floor build-up. Terrain is a drawing overlay with earth
hatching and a mask below the profile, rather than a 3D earth solid.

The east view replaces its terrain overlay with a foreground `stone-wall`
polygon. On the page, garden is left and street is right. The wall extends
`EAST_VIEW_STONE_WALL_OVERHANG` (2 m) beyond each facade outline. Its top is
flat at `EAST_VIEW_STONE_WALL_LEFT_ELEVATION` (418.8 m) up to the left house
outline, then falls to `EAST_VIEW_STONE_WALL_RIGHT_ELEVATION` (417.8 m) at the
right end. The bottom extends 100 mm below the footings. All profile heights
use `earth_to_z()`; no earth line or hatch is added in this view.

It starts with a ground-floor storey at Z = 0, enclosing the
`HOUSE_WIDTH × HOUSE_DEPTH` footprint. The ground-floor front and back walls use
240 mm VPC (`FRONT_WALL_THICKNESS` / `BACK_WALL_THICKNESS`), described as
`VPC Cihla 240 mm (20-2,0)` in the ground material legend. All four upper-floor
outer walls use `VPC Cihla 240 mm (10-1,8)`, 240 mm thick, with solid pale-blue
fill (`#e6f3ff`) and no hatch, halfway between the grade 1,4 blue and white
(rounded RGB). The material's SVG classes have explicit cut styles.
Their outside faces remain fixed, while floors,
wall-side fixtures and dimensions follow their inside faces. Ground-floor
240 mm VPC uses plain white. All four ground-floor outer walls use
the `(20-2,0)` specification and share one material-legend entry.
On both above-ground floors, east and west walls span the full house depth;
front and back walls fit between their inner faces. The exterior footprint,
opening positions and basement supports stay fixed when changing these joints.
The ground-floor transverse garden-room divider uses 240 mm
`VPC Cihla 240 mm (10-1,4)` (`GARDEN_ROOMS_WALL_MATERIAL`), with the original
solid-blue fill (`#cce6ff`). `GARDEN_ROOMS_WALL_THICKNESS` controls its width.
The wall directly above it uses the same 240 mm VPC 10-1,4 and solid-blue
fill. `UPPER_BEARING_WALL_THICKNESS` follows the ground-floor divider thickness.
Both retain the shared `GARDEN_ROOMS_WALL_CENTER_Y`.
Its centreline and the back wall's outside face retain their positions;
the room polygons, dimensions and ceiling bearings use the new inside faces.
The room polygons measure the clear garden-room depth from the actual wall faces.
Basement supports and foundation footings keep their previous geometry,
independently of these above-ground thicknesses.
The purlin posts and stair-edge HEB keep their positions. Floors and
front-wall fixtures follow the new inside face; the stair-edge HEB is now
3065 mm clear of that face.
The two ground-floor walls on either side of the bathroom use 300 mm Ytong
Klasik (`MID_WALL_THICKNESS`). Their original
centrelines remain fixed at X = 3.620 m and 6.130 m. Room polygons, wall-side
fixtures and ceiling bearings follow the new faces. Other upper-floor VPC walls
retain their original positions and thicknesses. The adjacent stair flight
and landing edge follow the wider ground wall; the 1150/1000 mm flight widths
remain fixed and the remaining gap is 80 mm. Landing posts clear both levels'
walls, while the basement walls and foundation footings retain their geometry.
Two 100 mm SDK partitions define room 3's narrowed garden-side end, without
a Liapor base course or a ground-ceiling ring beam above them.
Pokoj 3 has `THIRD_ROOM_WIDTH = 3.230 m` clear below its garden-side end;
the top `THIRD_ROOM_NARROW_DEPTH` is only
`THIRD_ROOM_NARROW_WIDTH` wide, currently 2.735 m. Its hallway-facing SDK
surface is 50 mm clear of the near jamb of the Pokoj 1 opening, controlled
by `THIRD_ROOM_DRYWALL_DOOR_CLEARANCE`; the position follows the actual
garden-door centre offset and opening width.
The return's hallway-facing surface aligns with the street-side end of the
two side-wall openings. Its room-facing surface is `THIRD_ROOM_STEP_Y`;
the recess depth follows this position independently of the bathroom partition.
The floor polygons and dimensions follow the step. Its 1.50 m street window
starts 1.26 m from the inside face of the east wall.
The stairs occupy the west/right side, enclosed by the 300 mm Ytong wall from
the front wall to the garden-room wall, with `STAIRWAY_WIDTH = 2.230 m`
clear beside the west exterior wall. The bathroom sits to their
left, next to room 3. A 100 mm SDK partition splits that area into hallway at
the garden end and bathroom at the front. `BATHROOM_DEPTH` is the
clear bathroom depth. The stairway wall is load-bearing Ytong with a Liapor base
course; the bathroom/hallway partition is non-load-bearing SDK without a base
course or a ground-ceiling ring beam above it. Its room-facing surface and
door opening position along X follow the same bathroom dimensions.
A matching unfilled opening spans each bathroom side wall across the hallway,
running 1.755 m from the garden-room wall towards the street, controlled by
`HALLWAY_OPENING_LENGTH` and `THIRD_ROOM_OPENING_LENGTH`. Their street-side
ends set the bathroom's horizontal SDK partition and room 3's return: the clear
bathroom depth is 3.030 m and room 3's narrow section is 1.855 m deep.
Both openings stop `HALLWAY_OPENING_TOP_GAP = 0.25 m` below the ceiling
underside. The left wall continues above its opening and its basement wall
and footing follow the full extended wall length. The hallway's
continuous floor extends through it into the stair approach, follows room
3's stepped wall and continues beneath both flights up to the S.05 ceiling edge. Its room area
and legend update from that same outline. Floor build-up still reaches the
bathroom partition and excludes the new solid side-wall segment below the opening.
The bathroom keeps the shower at the lower-left/street corner. Along the stairway
wall, garden to street, the WC, basin, hydrobox and hot-water tank are centred in
their assigned vertical zones. The WC occupies the top 1000 mm, the basin the
next 800 mm, and TUV the bottom 800 mm. The hydrobox occupies the remaining
space between the basin and TUV zones (currently 675 mm), centred in that space.
`BATHROOM_TOILET_ZONE_DEPTH`, `BATHROOM_BASIN_ZONE_DEPTH` and
`BATHROOM_TUV_ZONE_DEPTH` control the fixed zones. The 900 mm door leaf
has a 1000 mm opening 125 mm from room 3's wall and swings into the
bathroom. The WC and basin face inward from the stairway wall. The shower is
900 × 900 mm. The selected QUANTUM Q7-400-WWM hot-water tank is represented
by a 710 × 710 × 1670 mm envelope, set by `DHW_TANK_SIZE`. It retains its
previous centre in the bottom zone, leaving 95 mm to the inner stairway wall
face. `BATHROOM_TUV_REFERENCE_DIAMETER` retains the former 700 mm placement
reference. The 400 l DHW cylinder has a 4.7 m² coil and a declared standing
heat loss of 66 W (class B); it is separate from any heating buffer. The
LG THERMA V Split uses outdoor HU071MR U44 (950 × 330 × 834 mm)
and indoor HN091MR NK5 (490 × 850 × 315 mm width/height/depth).
`HYDROBOX_SIZE` stores depth/width/height in the unit's local axes. Placement
and feeds derive from the casing geometry, preserving the hallway arrangement
and the outdoor unit's 300 mm rear and garage-opening clearances.
The house supply is 3×32 A. Outdoor/auxiliaries use L3, the separately supplied
6 kW backup is limited to 3 kW on L2, and the separate 2.5 kW DHW element uses L1.
LG CN_EXT handles source admission without switching compressor mains;
VYT-05 and ELE specify priorities and delayed reconnection.
`heating_equipment.py` shares LG capacity, flow, expansion and electrical inputs.
`heating_noise.py` distinguishes rated 60 dB(A)/quiet 58 dB(A) from design
allowances: 63 by day, 61 at night with quiet mode, each including 3 dB
source uncertainty. These are not verified all-mode manufacturer maxima.
The hydraulic circuit retains the 51 l buffer and adds 8 l expansion to LG's
internal 8 l. LG PHLTA/PHRSTA0 replaces the Mitsubishi tank interface;
PHDPC provides hydrobox condensate collection. Historical manufacturer files
are retained as references, not active equipment selections.
IVAR SL 600 / 400 / 1000 consoles use casing widths
1135 / 935 / 1535 mm, 129 mm depth and 579 mm casing height; the shared
`FAN_COIL_FOOT_HEIGHT = .080 m` gives 659 mm overall height. The
`Storey.fan_coil(console_foot_height=...)` parameter controls the supports
without changing the requested overall envelope. The preliminary hydraulic
layout, pipe sizing, compatible accessories and outstanding checks are in
the main VYT Markdown source, sections 4.2, 8 and 9. Proposed buffer/valves/expansion vessels
are documented there. The 51 l Regulus PS 50 ZC buffer is now represented
under the upper stair flight, between the landing post and hallway FCU,
200 mm above the finished floor. The FCU end aligns with the stairway wall
end at the hallway opening; the buffer has 320 mm of clear wall on either
side. Its two return connections pass through the bathroom wall; detailed
pipes, valves and the potable-water expansion vessel are not yet modeled.
The 600 × 550 × 900 mm water-meter box is in the basement, at its former
ground-floor X/Y position and on the basement finished floor. Fixtures start at the
finished floor, with the basin rim at 850 mm above it.
The entrance has a 900 mm leaf; `ENTRANCE_OPENING_WIDTH` controls its
construction opening. `ENTRANCE_OPENING_AT = 0.01+4.875-1.125` gives 3.760 m,
measured along the west wall from its start at Y = `BWT`, the front wall's
inside face. The ground plan dimensions this clearance to the street-side
opening jamb. Its opening dimension and inward entrance
arrow follow that wall. Its threshold and opening dimension use the finished-floor level,
`GROUND_FLOOR_THICKNESS`, preserving the door's 2.125 m overall height and
2.1 m clear height.
`add_entrance_stairs()` adds a ground-storey timber flight and landing outside
this west door, with the lower end toward the garden. `ENTRANCE_STAIR_RISERS`
and `ENTRANCE_STAIR_TREAD_LENGTH` control its steps; their rise follows the
actual door threshold and the west terrain interpolated at the flight's foot.
`ENTRANCE_STAIR_WIDTH` follows the opening width, and
`ENTRANCE_LANDING_LENGTH = 2.0 m` extends the landing from the opening's street
edge towards the garden; `ENTRANCE_LANDING_DEPTH` keeps its projection from the
facade, and `ENTRANCE_LANDING_THICKNESS` sets its thickness. The current flight
has eight risers and seven 300 mm treads (2.10 m run), with the rise calculated
at its foot. The current terrain gives approximately 155.5 mm per riser and
`2h + b = 611.1 mm`, within the chosen 600–650 mm range.
The outer railing continues around the landing's street edge. The ground plan
shows the stair symbols, uphill walking arrow and combined stair notes.

A centred 300 mm load-bearing Porfix P2-440 PDK wall along Y splits the garden
section into equal rooms. Their clear width follows
`(HOUSE_WIDTH-2*BWT-GARDEN_PARTITION_THICKNESS)/2`; their clear depth is
`GARDEN_ROOMS_DEPTH = 3.23 m`. Its cuts use the `ytong-klasik` hatch on white.
The common masonry finishing pass retains the existing base course below the Porfix.
The transverse divider and its corresponding basement and upper-floor walls
keep their physical centres aligned at `GARDEN_ROOMS_WALL_CENTER_Y`.
The shared centre is derived from the garden rooms' clear depth and divider
thickness, keeping the garden face fixed at Y = 5.52 m and all three levels
centred at Y = 5.37 m. The upper middle wall uses the same 300 mm Porfix;
the basement divider remains 300 mm formwork. The room-to-room divider
remains centred over its basement support at X = HOUSE_WIDTH/2.
Pokoj 1 and 2 have inward-opening 900 mm doors in 1000 mm construction
openings through the garden-room dividing wall. Their nearest opening edges
are controlled by `GARDEN_DOOR_CENTER_CLEARANCE` from the house centreline
(`HOUSE_WIDTH/2`). The clear gap to each face of the room-to-room divider is
`GARDEN_DOOR_CENTER_CLEARANCE-GARDEN_PARTITION_THICKNESS/2`.
Dimensions on the garden-room wall show the distances from the outer opening
jambs to the inside faces of the east and west exterior walls.
`rozvadec` is a white 360 × 150 × 500 mm cabinet on the hallway face of
the 1000 mm pier, centred at `HOUSE_WIDTH/2`. `ROZVADEC_SIZE` stores width,
depth and height; `ROZVADEC_BOTTOM_ABOVE_FLOOR = 1.20` sets its mounting level
above the finished ground floor, and `ROZVADEC_WALL_GAP = 0.01` clears the wall.
Pokoj 3 also has a 900 mm inward-opening door in a 1000 mm construction
opening at its narrow garden-side end. The opening's garden-side jamb is
50 mm from the street-facing surface of the garden-room dividing wall,
controlled by `THIRD_ROOM_DOOR_GARDEN_CLEARANCE`. Its position is calculated
from the actual length of the vertical SDK host wall.
Opening dimensions are placed inside the rooms.
Five room floors (`0.01–0.05`: Pokoj 1, Pokoj 2, Pokoj 3, Chodba, Koupelna)
use 120 mm insulation and 65 mm screed/finish,
starting at Z = 0. The stairway room has no floor build-up. Floor polygons
follow the clear room boundaries, and their measured areas supply the plan
labels and room legend from the same `ground_room_floors` collection.
Wall height is
`GROUND_WALL_BASE_COURSE_HEIGHT + 2.625 m` (currently 2.825 m), including the
200 mm Liapor base course.

The stairway has a 1.15 m first/lower flight and a 1.00 m second/upper flight,
controlled by `STAIR_LOWER_FLIGHT_WIDTH` and `STAIR_UPPER_FLIGHT_WIDTH`.
Each has **eight risers and seven
treads**, all with 270 mm treads.
The lower flight runs toward the front wall (−Y); the upper returns toward
the garden (+Y), with its left edge touching the stairway/bathroom wall.
The landing is against the front wall and measures 2.23 × 1.05 m.
Both runs are 1.89 m. Each flight touches its adjacent wall;
`STAIR_FLIGHT_GAP` is the remaining clear width after subtracting both
flight widths, currently 0.08 m. The stairway notes list each flight's width.
`add_stairway_plan_dimensions()` dimensions the landing width and depth and both
flight widths inside the landing in `ground` and `upper`. The labels use white
backgrounds to remain readable over the stair linework.
The reserved future basement layout keeps its independent
`BASEMENT_STAIR_FLIGHT_GAP = 0.24 m` and divides the remaining clear stairwell
width equally; these flights are not built in the current model.
`INTERNAL_STAIR_CONSTRUCTION` controls the retained stairway's construction;
there is no general floor build-up in the stairway room.
The ground-floor plan shows one dashed quarter-circle entrance-clearance curve
of radius `STAIR_LOWER_FLIGHT_WIDTH`, centred on the first flight's inner corner.
This is a drawing annotation only.
Both floor plans dimension any clear gap from the stairway's west edge to
the inside west wall. The terminal prints the plasterboard inner-face
height above the finished upper floor at the west corner of the upper
stair arrival, including that point's X/Y coordinates.

Two independent MIAKO assemblies, `ceiling_pokoj1` and `ceiling_pokoj2`, cover
Pokoj 1 and Pokoj 2 in the `Ceiling` storey; `ceiling_garden_rooms` is their
collection. Each has an editable `structure` list with seven beams along Y,
six wide bays and 5 mm joints. Each 3910 mm layout is centred in its room's
4010 mm clear width, leaving 50 mm along each parallel wall face.
The existing 240 mm ring beam above `wall_garden_partition_g` runs between
the two assemblies, without either topping covering it.
`ground_garden_ceiling_layout_bounds` derives placement from the physical
wall centres; `ground_garden_ceiling_support_bounds` uses the actual room
polygons for block ends and bearing dimensions. The span therefore follows
the current walls instead of the legacy `GARDEN_ROOMS_DEPTH` setting.
The current 3230 mm clear depth uses 3500 mm beams, centred along Y with
135 mm bearing at each end. Together the assemblies contribute 14 beams to
the length-grouped schedule; their layouts remain independently editable.
The basement S.03/S.04/S.05 layouts are independently editable.
The stairway ceiling has its own `ceiling_stairway_structure`: four 2500 mm
beams with wide/narrow/wide bays. `STAIRWAY_CEILING_HEB_CLEARANCE = 0.05 m`
anchors its street edge beyond the HEB's garden face; its garden edge
extends 100 mm onto the garden-room wall. The unchanged room-2 beams remain
5 mm clear of this layout. Its 1910 mm width leaves the full 3000 mm stair
opening on the street side of the HEB; there is no street-side MIAKO section.
Both levels retain independent HEB160 positions. `ceiling_stairway_edge_heb`
spans between this level's wall faces with `STAIRWAY_HEB_BEARING = 0.10 m`
at each end. Its front flange edge is 3000 mm from the ground-floor front
wall's inside face, controlled by `STAIRWAY_HEB_FRONT_WALL_DISTANCE`.
The basement HEB retains its alignment with the stair arrival. Both ceiling
plans label the HEB, its front-edge position and the 50 mm MIAKO clearance.
Layouts keep directly editable `structure` lists, so
later basement edits do not propagate upstairs. Edit `ceiling_pokoj1`, `ceiling_pokoj2`,
`room3_ceiling_garden_structure`, `ceiling_room3_front`, `ceiling_bathroom`,
`ceiling_bathroom_front` and `ceiling_stairway_structure` directly. `ceiling_wall_bounds` holds this level's actual
inner wall faces for dimensions. The garden-room layouts use the shared
placement helper with their own specifications; the other assemblies and both
drawing blocks remain independent of the basement. Dimensions use each level's actual wall thickness.
`CEILING_ROOM3_SPLIT_Y`
now remains only as the old bathroom reference used by upstairs fixtures.
Rooms 0.03 and 0.05 have separate spans on either side of their middle
load-bearing wall. `ceiling_room3` and `ceiling_room3_front` use 3500 mm
beams centred along X, with equal bearing at both wall faces.
`ROOM3_CEILING_*` derives these equal bearings from the current clear span.
`ceiling_bathroom` and `ceiling_bathroom_front` have 150 mm bearing at each
end (`BATHROOM_CEILING_BEARING`); their length follows the clear span plus
300 mm. All endpoints follow the physical supporting wall faces.
The gap between opposing beam ends follows the wall thickness and bearings, and block
offsets stop the ceramic bays at each wall's room-facing surface.
Each of the four slabs has its own editable `structure` list. Room 3 follows
its HEB faces, while room 0.05 follows the chimney and HEB independently,
as described below. Both plans dimension the
separate spans and bearings. Schedule rows merge only equal beam lengths;
room labels and counts are derived from the current room assemblies.
The basement S.03/S.04 layouts have independent specifications, as described above.
`purlin_support_girders` adds two separate HEB160 steel beams with concrete infill at each
distinct Y coordinate of the timber posts, without concrete wrapping.
The room-3 span runs between the east wall and the middle wall; the bathroom
span runs between the middle wall and the stairway wall.
`PURLIN_SUPPORT_GIRDER_BEARING = 0.10 m` sets every support bearing.
At the current wall positions, the spans are X = 0.140…3.570 m (3430 mm)
and X = 3.670…6.080 m (2410 mm), leaving 100 mm between opposing ends
on the 300 mm middle wall. They belong to the `Ceiling` storey. All four
ceiling HEBs, including the ground-floor and basement stair-opening beams,
use `add_ceiling_heb()` to centre the steel in the 210 mm MIAKO depth, leaving
15 mm above and below the 180 mm profile. The stair-opening beams rise 15 mm;
the formerly wrapped steel retains its existing centre height.
`PURLIN_SUPPORT_GIRDER_HEB` sets the profile and `PURLIN_SUPPORT_GIRDER_BEARING`
sets the common bearing. Plan outlines use the bare 180 mm steel width.
Both ceiling plans show each girder's outline, HEB label, length and end
bearings; the MIAKO rows around them remain independently editable.

Room 3 has two X-spanning sections around its unchanged HEB. Each has five
3500 mm beams and wide/narrow/narrow/wide bays (2410 mm layout width).
`ROOM3_CEILING_HEB_CLEARANCE = 0.05 m` anchors both layouts 50 mm from their
respective steel faces. The garden section extends 10 mm onto the garden-room
wall, while the street section extends 50 mm onto the front wall. Its
`room3_ceiling_garden_structure` and the street section's own `structure`
list can be edited independently without a shared basement grid.

The bathroom/hallway ceiling (0.05) has two independent X-spanning sections,
`ceiling_bathroom` and `ceiling_bathroom_front`, separated by its unchanged HEB.
The garden section uses the same chimney arrangement as S.04: the first beam
is on the garden side with 30 mm clearance, the next beam is 35 mm clear on
the street side, and the first wide bay and topping are cut around the stack.
There is no separate concrete infill. Room 1/2 beams retain their model
positions, including the agreed 5 mm clash with this transverse beam.
Each section has five beams. The garden-to-street bay sequence is
wide/narrow/wide/wide for the chimney section, and wide/narrow/narrow/wide
for the street section. Their widths are 2535 and 2410 mm respectively.
The standard 625/500 mm modules leave a 25 mm garden-side HEB gap; the street
section anchors 50 mm beyond the steel's street face using
`BATHROOM_CEILING_HEB_CLEARANCE`. It finishes 50 mm onto the front wall.
Both plans dimension the actual 25/50 mm gaps. The bathroom's spacing chains
are placed around the garden section centre; aligned street rows share room 3's outside chain.
Both sections use 150 mm end bearings, with lengths derived from the walls.
Their schedule row shares room 0.04 only when the beam lengths match.

Both ground-floor ceiling plans place beam-spacing chains outside the
house: the separate Pokoj 1/2 assemblies beyond the garden wall, Pokoj 3
on the left and the stairway on the right; the bathroom garden chain sits inside its section. `CEILING_BEAM_SPACING_OUTSIDE_OFFSETS` sets two
distances beyond the exterior wall faces (1000 and 1500 mm). Consecutive
dimensions alternate between them across each complete slab layout so
short adjacent spacings remain readable.
The stairway ceiling's span follows the physical stairway-facing surfaces
of `wall_stairway_g` and `wall_west_g`, including their material offsets.
`STAIRWAY_CEILING_BEAM_LENGTH` keeps the beams 2500 mm long.
Both stairway bearings are half the beam length remaining beyond the clear
span, currently 135 mm each. The resulting centred span is
X = 6.135…8.635 m. Block end offsets match the respective bearings so blocks
stop at the clear wall faces. The separate first-beam slab is removed
from the model, both plans, spacing chains and schedules.

`design_miako_structure()` starts and ends each layout with a 160 mm beam,
alternating beams and 455 mm wide or 330 mm narrow block rows. It accepts
a total width difference of up to `CEILING_LAYOUT_TOLERANCE = 0.07 m`,
first trying all-wide blocks and otherwise minimising the number of narrow
rows. Narrow rows are grouped in the middle; among layouts with the same
number of narrow rows, the closest width wins. `add_miako_ceiling()` still
uses these fitting rules for basement layouts without an explicit list.
`add_miako_ceiling()` uses the wall-centre rectangle and adds
`min_center_bearing` beyond each supporting centre before rounding the full
beam length up in `CEILING_BEAM_LENGTH_STEP = 0.25 m` increments.
`support_bounds` supplies the actual inside wall faces for physical bearing
calculations and block offsets. Blocks stop at those wall faces.
The terminal reports beam counts/lengths, block-row
counts, fitted/target widths, signed width differences and end bearings.
The ceiling plan dimensions and beam schedule use the same assemblies.
All four use 150 mm blocks and 60 mm topping, extending from the ground
wall top to `UPPER_FLOOR_START`, in a separate `Ceiling` storey that can be
hidden in the 3D viewer.
Both ground and ceiling plans show 200 mm Rockwool around all four exterior
walls (`FACADE_INSULATION_THICKNESS`). The shared `add_facade_insulation`
helper uses opening-aware drawing annotations, closing the corners without
adding insulation solids or changing the 3D wall construction.

`CEILING_THICKNESS = 0.21` and
`UPPER_FLOOR_THICKNESS = 0.03 + CEMFLOW_AND_FINISH_THICKNESS` define the
levels; no upper-floor slab is created. The total stair
rise is `ground_floor_height + CEILING_THICKNESS + UPPER_FLOOR_THICKNESS -
GROUND_FLOOR_THICKNESS`, shared equally between 16 risers. With the current
parameters the rise is 2.945 m (184.0625 mm per riser), the middle landing
is at Z = 1.6575 m and the upper finished level at Z = 3.130 m. The drawing
shows both flights, one continuous ascent arrow, and a stair configuration note.
`INTERNAL_STAIR_CONSTRUCTION = "timber"` selects open-riser wooden treads
and side stringers for the ground-to-upper stairway, with a wooden middle landing.
Set it to `"monolithic"` to restore the sloped concrete flights and landings.

The former six timber landing posts are removed. Two transverse HEB180
support the ground-to-upper middle landing, with 200 mm end bearings and
four-sided 15 mm PROMATECT-200 protection. The basement middle landing
and stair connections still require the structural detailing recorded in TODO.

Wooden banisters run along the inner edges of both retained flights.
Each `railing_path("right", inset=STAIR_RAILING_INSET)`
sets the slope and seats posts and balusters on the actual treads. The shared
`STAIR_RAILING_INSET` controls the centreline inset onto each flight and
onto the middle landing for the short railing across the flight gap.
`STAIR_RAILING_HEIGHT = 1.0` controls the vertical handrail height.
The middle landing has a normal-height railing across the calculated flight gap.
A separate railing guards the edge from the upper stair arrival to the west wall.
The ground-floor railings are explicitly included in the
upper-floor plan; it is visible in both floor drawings and the 3D model.
The living-room layout is retained. The relocated stairs are to its right
and no longer overlap its floor. The technical room occupies the space
between the stairs and the living-room wall, with the hallway beyond the
stair arrival.
The living-room door follows the stair-exit centre while keeping its opening
inside the drywall segment, clear of the adjoining VPC return.

Pokoj 1 and 2 have 1.50 m back-wall windows, with their nearest opening jambs
1.00 m either side of the house centreline (`GARDEN_WINDOW_CENTER_CLEARANCE`).
Their opening gap is 2.00 m and each opening is 1.63 m from its outer room wall.
Pokoj 3 has a 1.50 m front-wall window starting 1.26 m from the inside east
wall face (`THIRD_ROOM_WINDOW_EAST_CLEARANCE`), leaving 0.50 m to the middle wall.
Internal jamb dimensions sit closer to the windows than the room-width dimensions.
The bathroom has a
0.75 m wide front-wall window with a 380 mm gap to the inside stairway-wall face
(`BATHROOM_WINDOW_STAIRWAY_CLEARANCE`). All ground-floor window heads follow
`GROUND_WINDOW_TOP_HEIGHT`, currently 2375 mm above the finished floor.
Rooms 1 and 2 use `GARDEN_WINDOW_SILL_HEIGHT` (300 mm above the floor);
room 3 uses `GROUND_WINDOW_SILL_HEIGHT` (925 mm). The bathroom sill is
1675 mm above the floor. The sills retain their original levels while all
four heads are 50 mm lower, leaving 250 mm below the structural ceiling.
Their opening heights are now 2075 / 2075 / 1450 / 700 mm for rooms 1, 2, 3
and the bathroom respectively; X/Y positions are retained.
All window frames use white in 3D.

The entrance construction-opening head is controlled separately by
`ENTRANCE_OPENING_TOP_HEIGHT = ROOM_DOOR_HEIGHT + 0.125 m`: it is currently
2300 mm above the finished ground floor, versus 2175 mm for the internal door
openings. `ENTRANCE_DOOR_HEIGHT` and the 2100 mm clear door height are retained;
`opening_height` sets the larger construction opening and its casing.
Exterior views fill visible window glazing light cyan (`#d9f4f7`), with
white frames. The colour is in `bonsai_scripts/assets/plan.css`; the renderer
identifies glazing using the native surface ray hit and its IFC aspect style,
preserving Bonsai's occlusion. Plan drawings and 3D colours are unchanged.
All four windows have construction-opening dimensions outside their host
walls: width above the line and height/sill below, relative to the finished
floor. The room legend includes summed nominal window area (modelled width
times height) and its percentage of each room's floor area.
`ground_room_windows` assigns windows to the three remaining room IDs;
the right panel is 60 mm wide to keep the extra column readable.

Run `python3 house2.py` to export `house2.ifc`. Run
`python3 house2.py ground` to also render `build/house2/ground.svg` and
`official/SO01/D.1.1. Architektonicko-stavební řešení/D.1.1.2-02. Půdorys 1.NP.pdf`
(A4 landscape, 1:100).
Run `python3 house2.py kanal` for the drainage schematic and three plans, or select
`kanal_basement`, `kanal_ground`, and `kanal_upper` individually. Their numbered
PDFs use the stable `D.1.2.2-ZTI-xx` document catalog in
`official/SO01/D.1.2. Technologické řešení/ZTI. Zdravotně technické instalace`:
basement 01, ground 02, upper 03, schematic 04, followed by water plans 05–07.
`python3 house2.py kanal_schematic` creates the schematic,
`build/house2/kanal.svg` and `D.1.2.2-ZTI-04. Kanalizace – rozvinuté schéma.pdf`. Its black horizontal lines
mark the finished floors and ceilings of the basement, ground floor and attic,
plus the roof-tile top at the ridge. Floor and roof labels show millimetres
relative to the finished ground floor; the attic ceiling line follows its
horizontal plasterboard. The central orange DN100 stack starts 100 mm below
the finished basement ceiling and ends 300 mm above the roof. An upward
triangle and `Odvětrání` label mark the stack's top.
A branch starts 100 mm below the finished ground-floor ceiling and rises to
the right at 3%. Its washing-machine connector is 3.0 m from the stack, and
its basin is 4.0 m away, measured horizontally. Both symbols sit 650 mm above
the attic floor and connect vertically to the branch; the basin's 100 mm
outlet stub completes its connection.
A second 3% branch runs left from 100 mm below the finished attic floor:
toilet at 0.5 m, dishwasher connector at 1.0 m, sink at 1.7 m. The dishwasher
connector and sink bottom are both 650 mm above the attic floor. The sink
graphic is offset 250 mm left of its pipe; its fixed outlet meets the flat
bottom, preserving the 1.7 m pipe offset and all connection heights.
The dishwasher caption is offset
horizontally for readability. The five
attic fixture connections carry nominal pipe sizes: DN100 for the toilet and
DN50 for the washer, basin, dishwasher and sink. On the ground floor, 0.5 m
branches connect a toilet to the left and a basin to the right of the stack,
starting 100 mm below the finished ground floor and rising outward at 3%.
They join before the shared stack penetrates the basement ceiling.
Their symbol bottoms are 200 mm and 650 mm above the ground floor. The shower
is centred 4.0 m right of the stack, starts 30 mm above the ground floor, and
has a separate vertical drain to 100 mm below the finished basement ceiling.
The new connections carry DN100 for the toilet and DN50 for basin and shower.
Below the basement ceiling, the shared WC/basin stack and separate shower
drop each start a collector 100 mm below the finished ceiling. Both collectors
fall at 3% towards their midpoint, 2.0 m from each drop. At the junction they
join a DN160 vertical outlet ending 500 mm below the finished basement floor.
These plans show room IDs, furniture labels, the chimney symbol, orange drainage
routes and black floor-change arrows, plus a room legend with names and areas.
Facade cladding is excluded consistently at every level, so the contours follow
the bare walls without the detached outline beyond the omitted insulation.
Only IDs are printed in the
rooms (`add_room_annotation(show_area=False)`); there are no dimensions.
`sewer_plan_layout()` shares the drop
coordinates across floors; `SEWER_WALL_CLEARANCE` is 100 mm.
The ground bathroom collector stops at the basin; its basement drop is halfway
between basin and toilet. In the basement it runs to the street-side corner,
meets the shower branch and ends in a DN160 `to down` symbol instead of
continuing outside through the street wall. The upstairs toilet has a short
branch to the kitchen/bathroom collector.
The dishwasher's DN50 branch runs straight gardenward through the bathroom's
street-side wall to that collector. Its connection is offset inside the
appliance to pass 50 mm left of the west purlin post, controlled by
`DISHWASHER_PIPE_POST_CLEARANCE` and `dishwasher_plan_connection()`. The
sink's kitchen collector stops at its bathroom junction without an unused
extension towards the dishwasher.
The upstairs hallway basin and washer have branches to a collector 100 mm
inside the west wall. It turns left 100 mm beyond the hallway's street end,
following that edge outside room 1.03,
enters the upper bathroom and joins the same drop to the ground floor.
Fixture branches are labelled DN100 for toilets and DN50 for other fixtures.
Basement labels distinguish the DN50 shower branch, DN100 bathroom collector
and DN160 downward outlet. The upper toilet junction also has a `to up` arrow
for roof venting. Each `*_pipe_labels` list in `sewer_plan_layout()` contains
the route, segment, diameter and editable text offset. Fixture labels are
anchored beside their connection points; basement labels use segment midpoints.
Riser arrows always point away from their circles. A connection received from
above uses the up-right (`to up`) symbol: it shows continuation, not water flow.
Routes are drawing annotations; they do not create physical pipes or openings.
Run `python3 house2.py voda_ground` for the ground-floor water plan,
`build/house2/voda_ground.svg` and
`official/SO01/D.1.2. Technologické řešení/ZTI. Zdravotně technické instalace/D.1.2.2-ZTI-06. Vodovod – půdorys 1.NP.pdf`.
The blue cold-water route follows the bathroom's bottom and right walls,
100 mm inside their room-facing surfaces, from bottom left via bottom right
to top right. Black floor-change symbols mark the basement supply 500 mm along
Y from the drawn bottom-right corner (`from down`) and continuation upstairs
at top right (`to up`).
The red hot-water route follows the same bottom and right walls, 100 mm farther
into the room. Its top-right riser ends at the same Y as the cold-water riser,
keeping their arrows separate. Hot water has only a `to up` symbol, with no
basement supply symbol. The plan includes room labels, furniture, a room legend
and a hot/cold-water line legend.
Run `python3 house2.py voda_upper` for `build/house2/voda_upper.svg` and
`official/SO01/D.1.2. Technologické řešení/ZTI. Zdravotně technické instalace/D.1.2.2-ZTI-07. Vodovod – půdorys 2.NP.pdf`.
Both supplies are received from below at the shared `water_riser_positions()`
coordinates. Red and blue branches run right then up to the hallway basin,
and left then up to the kitchen sink. A cold-water-only branch runs directly
from that shared horizontal supply through the bathroom's street-side wall,
using the same post-clearing connection as its sewer branch. Routes follow the modelled fixture
centres, with 100 mm separation between hot and cold lines.
Run `python3 house2.py voda_basement` for `build/house2/voda_basement.svg` and
`official/SO01/D.1.2. Technologické řešení/ZTI. Zdravotně technické instalace/D.1.2.2-ZTI-05. Vodovod – půdorys 1.PP.pdf`.
The blue supply is received from below at the bottom-right corner of S.04,
continues 500 mm along positive Y, then rises to the ground floor. The route
aligns with the ground-floor cold-water line; `water_basement_layout()` shares
the corner and riser coordinates between both drawings. The basement's thicker
walls leave 70 mm between the route and their inner faces. `voda` generates
all three floor plans.
Run `python3 house2.py vetrani_ground` for the ground-floor
ventilation plan, `build/house2/vetrani_ground.svg` and
`official/SO01/D.1.2. Technologické řešení/VZT. Vzduchotechnika/D.1.2.2-VZT-01. Řízené větrání – půdorys 1.NP.pdf`.
Its symbol legend has a red dot with four inward arrows (`ventilation_extract`,
Odvod vzduchu) and a blue dot with four outward arrows (`ventilation_supply`,
Přívod vzduchu). Both are supported by `Drawing.add_symbol_legend()`.
Rooms 0.01 and 0.02 have blue supply terminals 400 mm from the inside faces
of the garden wall and their shared partition, each labelled `+40`.
`Drawing.add_ventilation_symbol()` reuses the legend geometry in the plan.
Room 0.03 has a `+40` supply in its top-left corner; the
bathroom has a red `-60` extraction in its top-left corner, clear of the FCU.
Run `python3 house2.py vetrani_upper` for `build/house2/vetrani_upper.svg` and
`official/SO01/D.1.2. Technologické řešení/VZT. Vzduchotechnika/D.1.2.2-VZT-02. Řízené větrání – půdorys 2.NP.pdf`.
The upper plan has two `-40` extractions along the front wall, three `+40`
supplies on the garden side of the middle VPC wall, `-60` above the washing
machine and `-40` in the bathroom. The combined design totals are 240 supply
and 240 extraction (ground: 120/60; upper: 120/180).
`vetrani_basement` generates D.1.2.2-VZT-03 with the HERU unit and its service
space in S.05. `vetrani` generates all three ventilation plans.

`ventilation_schematic.py` adds drawing-only connections to all three plans:
blue supply, red extract, separate DN200 risers S1/S2, floor distributors
R1-P/O and R2-P/O, and dashed garden-side intake/exhaust ducts through the
basement. Each pair of adjacent floors shares its penetration coordinates.
The risers align vertically through all three floors, with no offset in
the ground-floor hallway. The upper R2 distributors remain near the WC;
R2-O sits directly below R2-P in plan. Garden-side
intake is at S.01 and exhaust at S.02, retaining the unit connections. The 11 terminal
connections represent 13 Ø90 pipes: one for each 40 m³/h outlet and two for
each 60 m³/h outlet. Curves indicate connectivity and approximate corridors;
they do not create physical ducts or holes in the IFC. Installation heights,
local bulkheads, transitions, silencers and penetrations remain coordinated
with the structure during detailed design. The VZT report describes the
same distributors and flow split (240/240 below ground floor, 120/180 above).

Check their supply flows against room volumes with
`.venv-pdf/bin/python ventilation_airflow.py 0.01=40 0.02=40 0.03=40 1.01=120`.
The checker reads the room-floor polygons from `house2.ifc` and finished ceiling
levels from `house2.py`; it rejects an IFC older than the source. Upstairs volume
is integrated under both sloping SDK faces and the flat ceiling. Results include
area, volume, the required flow at 0.5 air changes/hour and the achieved rate.
Supply flows are explicit inputs; the checker does not change drawing labels.
The current results are recorded in section 3.4 of the VZT report. Re-run the
check and update the report when the room geometry or flows change.

Run `python3 house2.py vytapeni_ground` for the ground-floor
heating plan, `build/house2/vytapeni_ground.svg` and
`official/SO01/D.1.2. Technologické řešení/VYT. Vytápění a chlazení/D.1.2.2-VYT-01. Vytápění a chlazení – půdorys 1.NP.pdf`.
It starts with the same bare-wall service plan, room labels and room legend,
including the existing fan coils and other furniture.
The outdoor heat pump is explicitly included from the basement storey.
Fan coils, the heat pump, hydrobox and TUV have bright orange outlines and labels
in this drawing, using a generated stylesheet based on `plan.css`.
Four broad red arrows (40% opacity) follow smooth Bezier curves from the
hydrobox to the FCUs. They show schematic connectivity, with tips stopping
120 mm before the room casings and directly on the bathroom casing.
`add_ground_heating_connections()` sets their
control points; these drawing annotations do not add physical pipework.
Two matching arrows connect the heat pump to the hydrobox and the hydrobox
to TUV, with the latter bowing toward the stairway before returning to the tank.
Run `python3 house2.py vytapeni_upper` for `build/house2/vytapeni_upper.svg` and
`official/SO01/D.1.2. Technologické řešení/VYT. Vytápění a chlazení/D.1.2.2-VYT-02. Vytápění a chlazení – půdorys 2.NP.pdf`.
The upper FCU is orange between the garden windows. A schematic arrow starts
at the downstairs hydrobox's XY position. An orange dashed outline labelled
`Hydrobox (1.NP)` shows the projected equipment at the arrow's start without
adding another physical unit upstairs. `vytapeni` generates both heating plans.

Run `python3 house2.py elektro` for all three electrical plans and the
distribution-board schematic, or select
`elektro_ground`, `elektro_upper`, and `elektro_basement` individually.

The equipment feeds in `elektro_ground` and `elektro_basement` use
`electrical_circuit_ids()` to match the board's FA numbers. The hydrobox backup
heater and DHW element have independent fixed feeds; HERU has a dedicated
single socket in S.04. The general bathroom circuit serves only the double
sockets at the basin and door; the former heater and stair-facing sockets
and their redundant wiring have been removed. The outdoor
heat-pump feed follows the east wall and ends at the unit's actual rear face,
so changing its placement also moves the connection. Regenerate just these
plans and the board with
`.venv-pdf/bin/python house2.py elektro_ground elektro_basement rozvadec`.

Their working SVGs are in `build/house2/`; PDFs use
`official/SO01/D.1.2. Technologické řešení/ELE. Elektroinstalace/`, numbered basement 01,
ground 02, upper 03 and distribution board 04. Blue circle-with-X light symbols sit near room/area
centroids, nudged to maintain 250 mm clearance from the room boundary where
needed. Room IDs are offset from the lights, and the symbol legend uses
the original electrical plans' `Světlo` sample. All three electrical plans
include a room legend with room IDs, names and areas above the electrical legends.
`ELECTRICAL_LIGHT_OFFSETS` allows room-specific offsets. Room 1.01 has two lights,
centred on its clear areas below and above the middle VPC wall. The former
technical area is part of room 1.01. The upper plan adds a separate
light centred over the middle stair landing, with both flights and the landing
shown for context. The ground-floor plan adds an outside landing light 250 mm
from the finished west facade, aligned in Y with the entrance opening's centre.
The plans contain 5 basement, 6 ground-floor and 5 upper-floor lights.
Run `python3 house2.py rozvadec` to generate only `build/house2/rozvadec.svg` and
`D.1.2.2-ELE-04. Rozvaděč – jednopólové schéma.pdf` in the electrical folder.
The A2 landscape sheet has an incoming supply, main switch, surge protector,
HEP and earthing section, followed by 28 circuit columns grouped by floor
(12 ground/shared, 7 upper and 9 basement/garden). The shared stair-light
and fan-coil circuits each appear once; the thick inter-floor cable bundles
are not extra circuits. `electrical_distribution_circuits()` in `house2.py`
builds the inventory from the existing route definitions. `electrical_schematic.py`
contains the reusable symbols, paper layout and editable `Circuit` fields for
cables and protection. Unspecified incoming devices, cable sizes, breaker
ratings and RCD arrangements remain open and are identified in the drawing.
Two thick black routes leave the ground-floor rozvaděč. The basement bundle
runs diagonally to its riser in front of the chimney. The upstairs bundle leaves
at 12:00 and runs straight to the chimney centre's Y level, then rises. Its
matching upper-floor receiving point is in the hallway in front of bathroom
door 1.02. `electrical_trunk_layout()` shares the riser coordinates between floors.
The solid 0.70 mm line is labelled `Sdružená trasa kabelů` in each plan's legend.
All electrical floor-change symbols use black 0.30 mm strokes, matching sewer
and water drawings, controlled
by `ELECTRICAL_FLOOR_CHANGE_LINE_WIDTH`, including bundle, stair and FCU risers.
The basement has one shared blue socket circuit. From the incoming point it
runs down/left at 45 degrees to the S.04 face of the S.03–S.04 wall, down to
the front wall, then counter-clockwise along the front, west, garden and east
walls. Ten double sockets serve two per room: S.04 on the dividing wall,
S.05 on the front and west walls, S.02 on the west and garden walls, S.01 on
the garden and east walls, and S.03 twice on the east wall.
`electrical_basement_socket_layout()` defines this circuit.
Two red three-phase branches also start at the incoming basement cable point:
one runs horizontally through the S.03–S.04 wall to a socket inside S.03,
and the other runs down through the front wall to a socket at the outside
heat pump. Both use the red single-socket symbol and `Zásuvka 380V, 3 fáze`
legend convention. `electrical_basement_three_phase_layout()` defines them.
The S.03 light receives a magenta feed towards 8 o'clock (30 degrees down/left) from the incoming
point to its face of the S.03–S.04 wall. It passes a switch 200 mm below the
door opening, continues down to the front corner, turns left along the front
wall and then up to the existing light. The cable meets the switch stem;
the S.03 label is shifted right to clear the final vertical run.
`electrical_basement_garage_light_layout()` defines this branch.
The S.01 light feed runs diagonally to the room's bottom-right corner, inset
300 mm from the right wall to clear the chimney, then left along the bottom
wall and up to the existing light. A switch sits 200 mm right of the S.03
door opening on the S.01 side; the cable connects to its stem. The S.01 label
is shifted right to clear the vertical cable.
`electrical_basement_s01_light_layout()` defines this branch.
The S.02 light feed approaches the bottom-left corner along the right side of
the chimney, then runs right along the bottom wall and up to the existing
light. A switch is connected at its stem 200 mm after the upward turn, facing
right so its circle stays clear of the cable. The S.02 label is shifted right
to clear the vertical cable. `electrical_basement_s02_light_layout()` defines
this branch.
An additional blue socket feed follows the S.02 bottom-left approach and left
wall 160 mm inside the room, 140 mm closer to the corner than its light cable.
It continues up through the garden wall to a single socket outside, with
the endpoint derived from the basement's outer wall bounds.
`electrical_basement_garden_socket_layout()` defines this route; the basement
symbol legend includes the single socket.
The S.04 lighting cable runs diagonally from the incoming point to its light,
then straight down to a switch 200 mm before the front wall. The switch faces
left and connects at its stem; the S.04 label is shifted right to clear the
vertical wire. `electrical_basement_s04_light_layout()` defines this branch.
The S.05 light feed runs at a shallow down/right angle through the S.04–S.05
opening to the S.05 face of the dividing wall, then down along it and right
to the existing light. A right-facing switch connects at its stem 200 mm
before the final turn. `electrical_basement_s05_light_layout()` defines this
branch, with the entry position derived from the opening.
`electrical_board_ports()` assigns cabinet outputs using
`ELECTRICAL_OUTPUT_PORT_CLOCKS`: the basement bundle starts at 9:30 and the
upstairs bundle at 12:00. Outside lighting connects at 2:30 and the inside
stair light at 3:00. The room-1 light feed uses the former room-1 socket
position, with both garden-room socket feeds shifted right towards the bundle.
Bathroom sockets/light connect at 5:00/6:00;
room 0.03 sockets/light connect near the bottom of the cabinet's left edge,
with the light feed just above the sockets. The order reserves positions for
both black routes, all eleven planned ground-floor lighting/socket feeds,
and the shared fan-coil circuit;
only cables already specified are drawn. Room 0.01 and 0.02 feeds use these
shared positions rather than crowding the cabinet's right side.
A yellow circuit starts on the rozvaděč's left edge above the room-3 light
feed and runs horizontally below the chimney to the upstairs riser junction.
Its bathroom branch runs down, then left to a connection 150 mm above the
console's centre, clear of the lowered socket. The room-3 branch continues
100 mm beyond that FCU's room-facing edge, turns up alongside the casing,
then connects to its side at mid-height. Before the room-3
door, a branch turns up along the hallway face of the wall, then connects to
room 0.01; a horizontal cable links that unit to room 0.02.
`electrical_ground_fan_coil_layout()` derives the routes from the equipment
and wall positions; the line legend reads
`Okruh Fancoily`, using `ELECTRICAL_FAN_COIL_CIRCUIT_COLOR`.
At the junction a thin black floor-change arrow continues the circuit upstairs.
The upper plan receives it at the same XY position, shifts 300 mm left to
clear the chimney, then runs up to the FCU between the garden windows.
`electrical_upper_fan_coil_layout()` defines this route;
the upper line legend also includes `Okruh Fancoily`.
Room 0.01 has two branch cables from the rozvaděč, using straight segments.
The magenta lighting route starts at the former room-1 socket position and runs
straight up, then left along the existing run below the chimney to the hallway side of the room-3
drywall, then up into room 0.01 and left to the existing switch 200 mm left
of its door. The original diagonal from switch to light is retained.
The blue socket feed runs up from the cabinet, left
along the garden-room wall and up to its existing bottom-right loop entry.
Its vertical segment is left of room 0.02's feed, with its horizontal segment
60 mm farther below the wall. The circuit enters the bottom-right corner
and follows the room counter-clockwise, stopping 400 mm before the door's
left jamb. Eight green double sockets normally sit 650 mm from the corners
along the walls. The short bottom-right wall stub has no socket; that double
socket is instead at the loop's end, 400 mm before the door's left jamb.
`electrical_room01_layout()` contains the editable route
and socket positions. The ground electrical plan's legends include both branch
colours, the double socket and the switch.
Room 0.02's socket feed runs up parallel to the lighting feeds, turns left
50 mm before the garden-room wall, then up into the existing bottom-left loop
entry. The loop goes up the left wall, across the top, down the right wall and back
along the bottom, ending 400 mm before the door's right jamb. Its eight double
sockets include one at the loop end instead of on the short wall left of the
door. The lighting feed starts just right of the thick upper-floor bundle on
the cabinet's top edge, runs straight up parallel to it, then right to the existing
switch 200 mm right of the door. The diagonal switch-to-light segment is
retained, with the line connected to the switch stem endpoint.
Switches belong on the door's handle side so the open leaf does not hide them:
left of 0.01's door and right of 0.02's door.
`electrical_room02_layout()` defines its own
positions; `add_room_electrical_routes()` draws either room's specification.
Room 0.04 takes the former 0.02 vertical-feed position, to the right of the
repositioned room-2 feed. It runs up to the garden-rooms wall, then right to
the existing switch. A 300 mm continuation along the wall clears the switch
circle before turning down to the light's Y position, then left to the light.
The switch is 200 mm right of the room-2 door on the hallway side, facing down
into 0.04, and connects at its stem. Both switch and light retain their positions.
`electrical_room04_layout()` defines this route.
The outside landing light uses its reserved output port, runs horizontally
to the inside west wall, then up through the existing switch connection
200 mm below the entrance door. It continues up to the outside light's Y
position, then right to the light. The switch joins at its stem, with its
position and direction retained. The inside stair light has a separate switch
400 mm below the first.
Its cable goes from the board to that switch, along the west wall to the Y
centre of the middle landing, then ends in a `to up` symbol. The upper plan
receives it at the same XY position and connects to the existing landing light.
It continues horizontally to the stairway wall, then follows the stair-side
face to a second switch 250 mm beyond the upper flight's end. The cable joins
the switch stem; the switch and lighting colour are included in the upper
plan's legends. The shared layout exposes `upper_route` and `upper_switch`.
`electrical_stair_lighting_layout()` shares the switch and continuation positions.
The 0.04 room label is offset clear of these feeds using `ELECTRICAL_ROOM_LABEL_OFFSETS`.
Upper room 1.03's lighting starts at the incoming bundled-cable point in front
of door 1.02. Its feed goes up/right at 30 degrees to the VPC wall, then along
the wall to the switch 200 mm right of the living-room door on its hallway face.
The wire continues 300 mm horizontally past the living-room-door switch,
then turns down and left to the 1.03 light. From the light it runs left,
then down to the stairway-wall switch (400 mm above the stair-light switch).
Both cables meet stem endpoints; a short wall approach keeps the door branch
clear of the switch circle. `electrical_upper_hallway_layout()` defines the
feed, branches and switches. The 1.03 label is offset clear of both branches.
Its socket feed uses a 45-degree up/right approach from the receiving point,
then runs along the VPC wall 100 mm closer to the wall than the lighting route, turns down at
the west-wall corner and ends by the washing machine. Two double sockets
branch into the room at the basin and washing-machine positions.
Room 1.02 receives its lighting feed from the same bundled-cable point. It runs
straight down a short distance, then down-left at 45 degrees to the bathroom/
living-room wall, followed by a vertical run to its existing switch
near the top-left corner (200 mm below the top wall). The diagonal switch-to-light
segment is retained. The cable connects at the switch stem, with the symbol
facing into the room. `electrical_upper_toilet_layout()` defines this branch.
Room 1.01's lighting feed runs diagonally from the shared receiving point to
a switch 200 mm left of the living-room door on the living-room face, then
300 mm left, up and left to the garden-side light. From that light, the cable
runs left to the street-side light's X position, then straight down to it.
Both light positions are unchanged. `electrical_upper_living_light_layout()`
shares the light positions between the cable and symbols; the 1.01 label is
offset left to stay clear of the wiring.
The first 1.01 socket circuit serves only the garden-side area above the VPC
wall. Its feed rises up/right at 60 degrees from the receiving point, then
runs counter-clockwise around that area's walls, ending 400 mm before the
large opening. Each of the four corners has a double socket on both adjoining
walls. `electrical_upper_living_garden_socket_layout()` defines this circuit.
The second 1.01 socket circuit enters the living-room side of the kitchen
partition below its return, follows it down, crosses the front wall, then
turns up the east wall to the VPC wall. Nine double sockets serve the
dishwasher, fridge, five evenly spaced front-wall positions and the final
corner before the VPC, with one more 2 m below that corner socket.
`electrical_upper_living_street_socket_layout()` defines
the route; appliance socket positions follow the furniture.
The cooker has a separate red three-phase circuit, matching the old house's
electrical drawing. From the receiving point it rises up/left at 45 degrees
by 200 mm on each axis, turns left towards the chimney, then down to Sporák.
A red single-socket symbol and the legend entry `Zásuvka 380V, 3 fáze` identify
the connection. `electrical_upper_cooker_layout()` defines the route and keeps
its vertical run 140 mm apart from the blue kitchen socket circuit.
The kitchen extension shares room 1.01's street-side socket circuit.
Bathroom 0.05 has a socket feed to its top-right corner, then down the right
wall, across the bottom and up the left wall, ending 550 mm below the door wall.
Four double sockets serve the basin, TUV, hydrobox and loop end before the door;
the last sits on the left wall instead of the narrow top-left wall stub,
150 mm lower than its former position and below the yellow FCU cable.
Equipment socket positions follow the model, with offsets to clear labels.
Two additional double sockets face right into the stairway for the recuperation
unit, halfway between the toilet and basin and between the basin and TUV.
Short branches from the same bathroom circuit cross the wall to socket anchors
80 mm beyond its stair-side face. Their symbols face 180 degrees opposite
the basin/TUV sockets. `socket_branches` in `electrical_room05_layout()` defines
these connections.
Its lighting cable runs down from the rozvaděč, then left along the door wall,
connecting to the existing switch 200 mm right of the door on the bathroom
side. It continues left to the light's X position, then straight down to the
light. The switch position and direction are retained, with the wire joining
its stem. `electrical_room05_layout()` defines both routes.
Room 0.03's socket feed starts near the bottom of the rozvaděč's left edge,
runs left along the wall, then down to the existing top-right corner of the
wide section. The loop runs clockwise down the right wall, across the bottom, up the left wall,
across the top and down the narrow section's right wall, stopping above its door.
Ten double sockets cover both sides of the five corners visited by this route;
a short branch along the shoulder supplies the second socket at its starting
corner. The lower-right bottom-wall socket stays clear of the street window.
Its lighting feed starts a little higher on the cabinet's left edge, runs
horizontally behind the room door, then down through the existing switch
connection and left at the light's Y position to the light. The switch position
and direction, socket loop and all sockets are retained.
`electrical_room03_layout()` defines the routes and socket positions.
All switch cables connect to the outer end of the green stem, rather than the
small circle. Short approach/departure segments keep the cable from crossing
the circle, including the hallway, bathroom and entrance/stair switches.
Electrical branch routes use `add_poly_line(foreground=True)` so the native
SVG/PDF renderer paints them above white door/opening masks. This preserves
continuous cable lines across openings without changing their coordinates.
All native light, switch and socket symbols are painted in a final electrical
symbol layer above model geometry, opening masks and cable routes, so complete
symbols remain visible in every electrical plan.
Run `python3 house2.py ceiling` for `build/house2/ceiling.svg` and
`official/SO01/D.2. Základní stavebně konstrukční řešení/D.2.3-04. Strop nad 1.NP.pdf`.
The `ceiling` plan has thin solid wall outlines, red dash-dot beam axes,
spacing, end-bearing and wall-offset dimensions, a beam schedule and the
optional green purlin-post planning markers. Its bearing dimensions use the
actual ground-floor wall faces, which differ from the cloned basement offsets.
Run `python3 house2.py ceiling2` for the separate detailed model view,
`build/house2/ceiling2.svg`, and
`official/SO01/D.2. Základní stavebně konstrukční řešení/D.2.3-05. Strop nad 1.NP – kladečský plán MIAKO.pdf`
(`PDF_CEILING2`). It has the independent upper schedule, notes, facade wool,
ring beams, chimney and AA/BB symbols. Generate both with
`python3 house2.py ceiling ceiling2`; the basement targets remain separate.

The `Upper floor` storey starts at `UPPER_FLOOR_START` (Z = 3.035 m), with
four 240 mm Liapor KM 240 AKU exterior walls aligned above the ground-floor walls. The
east/west wall height is `NADEZDIVKA = 1.125 + UPPER_RING_BEAM_HEIGHT`;
with the initial 240 mm ring-beam-height parameter this is 1.365 m,
reaching Z = 4.400 m. The front/back masonry follows both roof planes at
`RAFTER_Z_OFFSET` near the sides and is capped horizontally at
`purlin_bottom_z = PURLIN_Z - PURLIN_SIZE[1]/2`. The upper facade panels
retain their roof-shaped tops all the way to the ridge. The existing wall
X ranges and thicknesses are preserved. A common horizontal concrete band
of height `UPPER_RING_BEAM_HEIGHT` ends at `UPPER_FLOOR_START+NADEZDIVKA`,
directly below the wall plates. It replaces masonry in the four exterior
walls, inherits each wall's width, and is
interrupted by any opening crossing the band. The existing ring-beam
helper supplies schematic reinforcement. Upper beams belong to the
`Upper floor` storey and are included explicitly in the roof plan.
The upper plan includes the same drawing-only Rockwool,
material legend, and overall and inside dimensions. Both existing stair
flights and the middle landing are explicitly included with their plan
symbols and one continuous ascent arrow, retaining their ground-floor storey.
The upper vertical SDK separates the front kitchen area from the technical
rooms and stairway; the full-width masonry wall separates it from the
garden-side living area.
`LIVING_ROOM_WIDTH` is the clear width of its east-side strip.
`LIVING_ROOM_DEPTH = HOUSE_DEPTH - BWT - living_room_back_face_y` is the
clear depth of the back/garden-side strip.
The former horizontal SDK and two 1.25 m VPC returns are replaced by one
300 mm load-bearing Porfix P2-440 PDK wall across the full inside house width.
Its centre follows the actual centre of the ground-floor garden-room divider.
Its sloped top is 50 mm below the rafter tops, measured perpendicular to the
roof slope (`UPPER_BEARING_WALL_RAFTER_TOP_CLEARANCE`). It is capped
horizontally at `purlin_bottom_z`; unlike the SDK, it is not capped at the
plasterboard. The exterior gable walls keep their separate underside cuts.
Cuts use the `ytong-klasik` hatch on white.
The removed returns' ring-beam bands are not extended
through this new wall; the wall-plate ring beams remain on the perimeter.
The vertical SDK partition turns towards the chimney before the middle
VPC wall. `LIVING_ROOM_PARTITION_RETURN_CLEARANCE = 0.70 m` is the clear
distance from the return's garden face to the VPC wall's street face.
The next vertical section's living-room face aligns with the chimney's
east face. Separate short pieces stop and resume at the chimney's front
and back faces, keeping drywall out of its masonry. The return has mitred
corners, and the room floors follow the new step. The upper plan dimensions
the actual clearance from the stair arrival to the living-room wall.
Behind the chimney, one straight diagonal SDK wall meets the VPC opening's
garden-side jamb, replacing the stepped corner. Its living-room face runs
from the chimney's east/garden corner to that jamb. The 100 mm wall is cut
flush at the chimney's garden face and the jamb plane. Above the opening
head it is notched where the VPC already occupies the same space. The room
floors follow both faces of the diagonal, including the small triangular
hallway recess. The structural VPC opening stays 2625 mm, as its opening
dimension records; its clear passage varies through the wall thickness.
The opening's `plan_mask_width` uses two widths, one at each wall face, so
the drawing mask follows the diagonal without erasing its hatch. A single
width still makes a rectangular mask; the default is the full opening width.
The non-load-bearing walls start at the upper-storey datum, meet without
overlap, and are clipped to the underside of the sloped plasterboard.
Timber clearances are retained where sedla and posts intersect the wall
or SDK finishes. The upper plan dimensions the clear sections on each side
of the VPC wall and includes both masonry and SDK material legends.
`living_room_floor_parts` models the clear kitchen and garden floor regions,
excluding masonry and the chimney while continuing through the wide passage.
All regions keep room `1.01` ("Obývací pokoj"). The room label and legend use
`living_room_outline.area`, including the passage threshold. Each uses 30 mm impact insulation and 65 mm screed/finish
relative to `UPPER_FLOOR_START`.
The living room has two 1.50 m back windows (`UPPER_BACK_WINDOW_WIDTH`),
centred as a pair with a 1.00 m gap (`UPPER_BACK_WINDOW_GAP`),
and a 1.50 m front window. The front opening
starts 2.00 m from the east wall's inside face
(`UPPER_FRONT_WINDOW_EAST_CLEARANCE`). Upper opening levels use their own
125 mm masonry courses (`UPPER_MASONRY_COURSE_HEIGHT`) above the 20 mm
levelling mortar, independently of the ground floor. The window sill is at
`ZAKLADACI_MALTA + 8*UPPER_MASONRY_COURSE_HEIGHT = 1.020 m` above the slab;
the top is at 19 courses, or 2.395 m. With 95 mm of floor layers, these are
0.925 m and 2.300 m above finished floor, retaining a 1.375 m window height.
`UPPER_WINDOW_SILL_HEIGHT` and `UPPER_WINDOW_TOP_HEIGHT` hold storey-relative
coordinates. All have opening dimensions in the upper plan, and
`upper_room_windows` supplies their combined area to the room legend.
`upper_room_floors` contains the living room/kitchen (`1.01`), Zachod (`1.02`)
and hallway (`1.03`), in room-number order. The former technical area is
included in the kitchen's floor polygon and area, with no separate room label
or table row. Plumbing label positions and electrical annotations use each
room object's `room_id`, so the bathroom number is defined at its floor layer.
`UPPER_TECHNICAL_CROSS_Y` positions the
100 mm SDK wall between the kitchen extension and the toilet, with its outer/street face
aligned to the west purlin post's street face. The opposite wall and its door
follow this alignment while retaining the bathroom's clear depth.
`UPPER_TOILET_DEPTH = 1.20 m` sets the toilet's clear depth
from this wall's garden face to the new horizontal end partition's street
face. `UPPER_BATHROOM_WIDTH = 1.00 m` sets the clear width between the actual
SDK faces. The kitchen-side drywall position follows the fixed stair-side
drywall, so changes to the stairway wall thickness do not alter this width.
The kitchen-side vertical partition ends at the bathroom's street face,
opening the former technical area into the kitchen. The stair-side partition
continues to the front wall and replaces the former technical-area railing.
It has two sections:
`wall_kitchen_stairway_u` is 300 mm load-bearing Ytong Klasik from the front wall to
the bathroom's street face; `wall_technical_stairway_u` is 100 mm drywall
along the bathroom. The masonry remains centred over the ground-floor Ytong
wall, controlled by `UPPER_STAIRWAY_WALL_THICKNESS` and `UPPER_STAIRWAY_WALL_X`.
The drywall keeps its original stair-side face at `STAIR_LEFT_X`, 30 mm inward
of the masonry face. The kitchen and bathroom polygons follow their respective
inside faces, `upper_kitchen_right_x` and `upper_technical_right_x`.
`upper_ring_beam_walls` includes this Ytong section alongside the exterior
walls, inserting the same reinforced 240 mm-high concrete band at the existing
upper ring-beam level. The masonry is removed within that band.
The hallway occupies the area behind the toilet and follows the living-room
return around the chimney.
The end partition hosts a 700 mm hinged door in an 800 mm opening. It opens
outwards into the hallway, with the hinge on the opening's right side.
`UPPER_TOILET_DOOR_SIDE_CLEARANCE = 0.05 m` locates the opening from the
vertical living-room wall's toilet face. `UPPER_TOILET_DOOR_WIDTH` and
`UPPER_TOILET_DOOR_OPENING_WIDTH` control its size. The 700 mm leaf is retained
as requested. Its manual
size label uses the standard position inside the outward swing symbol.
The toilet floor stops at the end wall's inside face, retaining its clear
area; the hallway floor continues through the doorway threshold. Both
exclude wall material, and the hallway also excludes the chimney footprint.
The upper plan dimensions the clear toilet width and depth, both gaps beside
the west post, and the stair-exit clearance to the new end wall.
`UPPER_BEARING_WALL_THICKNESS = 0.30` sets the full-width Ytong Klasik wall.
Its front/back faces also locate the adjoining SDK, room floors, basin
clearance and wall-section dimensions.
The floor outlines follow the new wall faces, fill the removed step, and
exclude the chimney footprint. The upper plan also
dimensions the clear gap from the remaining street-side west post to the living-room wall.
The 900 mm living-room door in a 1000 mm opening is hosted by the VPC
wall. Its opening's west edge is 1.76 m from the inner west wall face,
controlled by `LIVING_ROOM_DOOR_WEST_CLEARANCE`. The wide unfilled opening
starts 1.76 m from the inner east wall face and is 2.625 m wide
(`LIVING_ROOM_OPENING_WIDTH`). `LIVING_ROOM_OPENING_END_X` follows that
start and width rather than the vertical SDK.
`LIVING_ROOM_OPENING_EAST_CLEARANCE` controls the starting clearance. Both openings share their sill and
top elevations and have opening dimensions in the upper plan. The upper doors
and wide opening use `UPPER_DOOR_TOP_HEIGHT`, 20 mm mortar plus 18 courses:
2.270 m above the slab, or 2.175 m above finished floor.
`UPPER_DOOR_CLEAR_HEIGHT = 2.1` retains the usable door height. This is the
nearest course-aligned head that leaves room for that clear height; 17 courses
would leave only 2.050 m above finished floor. The existing opening bottoms
stay as configured (slab level in masonry, finished floor for the sliding door).
The door swings
towards the garden (+Y), with an opening dimension on the living-room side.
The kitchen-side SDK partition starts at the bathroom's street-side wall;
there is no partition across the former technical area's kitchen opening.
The upper room floors share the living room's 30 mm impact
insulation and 65 mm screed/finish. The kitchen and garden-side living area
remain room `1.01`, now connected through the wide passage. One room symbol
and legend row report the clear area and existing window areas; no extra
kitchen room number is introduced. Other room areas follow their updated
clear outlines.
The upper hallway has the old house's 700 × 700 × 800 mm washing machine
beside the west exterior wall, centred in the half nearest the stair arrival.
The former street-side VPC pair is removed. The washing machine retains its
position, using the downstairs bathroom partition as its reference.
A basin sits beside the west wall, gardenward of the washing machine in
the hallway's second half, with a 50 mm gap before the nearby VPC segment.
It faces into the hallway (-X, `rotation=-90`).
`UPPER_BASIN_SIZE` controls its plan size;
its top remains 850 mm above the finished floor. The
HERU 100 T EC-y2 recuperation unit is mounted in the garden/left corner of
S.05, on the S.04 dividing wall, facing right into S.05 (`rotation=90`).
`RECUPERATION_ROOM_ID` selects its room and finished-floor datum.
`RECUPERATION_SIZE` is 796 × 492 × 759 mm (width, depth, overall height).
Its width runs along Y; `basement_recuperation_center` follows the room's
left and garden wall faces with 50 mm corner gaps. The casing clears the
S.04–S.05 doorway by 154 mm (`RECUPERATION_OPENING_CLEARANCE` requires 150 mm).
Its bottom is 800 mm above the S.05 finished floor, with 691 mm above the
casing and an 800 mm service zone facing right. Its dedicated socket sits
between the casing's street edge and the door jamb, on the S.05 wall face.
Run `python house2.py vetrani_basement` for the new D.1.2.2-VZT-03 equipment
plan, or `vetrani` for all three ventilation plans. Ground and upper plans
refer to the basement drawing without projecting another unit. Basement and
garage rooms have no ventilation terminals. All sections retain automatic
furniture labels; AA, BB and CC also include the `Rozvaděč` label.
The toilet faces the garden and stands gardenward of the first west-purlin
post; `upper_toilet_center` controls its placement. The hydrobox has moved
to the ground-floor bathroom under the window.
Equipment starts at the finished upper floor;
`upper_fixture_wall_gap` controls its wall spacing (currently 50 mm).
Zachod has its own label behind the toilet.
When a plan cuts below a door's raised swing symbol, export lowers only
the 2D symbol just beneath the cut. This keeps low upper-floor cuts from
hiding the bathroom door, without changing its 3D position or floor levels.
The cooker and sink follow the kitchen side of the bathroom's vertical SDK
partition. The sink cabinet extends towards the street until its lower edge
aligns with the bathroom's street-facing wall, using `kitchen_sink_start_y`
and `kitchen_sink_end_y`. Its width is 640 mm and its length follows the walls.
The dishwasher and fridge form a second run against
the extended stairway wall, positioned by `kitchen_lower_center_x`.
`KITCHEN_WALL_GAP = 0.03 m` keeps this run off the stairway wall and the
bathroom's street wall. The cooker and dishwasher use 640 × 640 × 750 mm boxes;
the sink and front counter are also 750 mm high. The boxes start 30 mm above the
finished upper floor. There is one counter along the front wall, extending to
the 300 mm Ytong stairway wall with the same 30 mm wall gap. The former vertical
counter below the fridge is removed. Appliance socket positions follow the new run, and the cold-water
branch ends at the relocated dishwasher.
`FRIDGE_SIZE = (0.64, 1.0, 1.95)` controls the fridge. The dining table reuses the old house's
four-seat asset, aligned with the cooker between it and the east wall.
`DINING_TABLE_SIZE = (1.25, 1.7)` includes the chairs, and
`DINING_TABLE_WALL_GAP = 1.0` sets its clearance from the east wall's inner face.
The attic `kamna` uses the original house's stove placeholder, controlled by
`STOVE_SIZE = (0.60, 0.50, 1.50)`. Its X centre matches `kitchen_center_x`;
its Y follows `CHIMNEY_CENTER[1]`. It faces the back/garden wall (+Y) and
clears the continuous vertical SDK wall on the kitchen side.
Two wooden wall plates (`wall_plate_east`, `wall_plate_west`) sit directly
on the east and west upper walls, centred across their 240 mm thickness.
`WALL_PLATE_SIZE = (0.16, 0.12)` sets their width and height, matching the
original house. `WALL_PLATE_OVERHANG = 0.20` extends them beyond both outside
front/back wall faces. Their bottoms are at `UPPER_FLOOR_START+NADEZDIVKA`;
their tops are one wall-plate height above that.
Two wooden purlins (`purlins`) run parallel to the wall plates at
`PURLIN_X_POSITIONS`, currently X = 3.085 and 5.665 m. Their section is
`PURLIN_SIZE = (0.17, 0.25)`. Despite its legacy name,
`PURLIN_CENTER_HEIGHT = 3.75 m` specifies their **top** above the upper-storey
datum (the ceiling top). `PURLIN_Z` is the derived centreline elevation.
Changing the purlin height keeps its top and roof slope fixed and adjusts
the post height below it.
They share `WALL_PLATE_OVERHANG`, giving Y = −0.20 to `HOUSE_DEPTH+0.20`.
Each purlin now has one street-side post (`purlin_supports`), centred in the
clear span between the front wall and the Ytong wall:
`PURLIN_SUPPORT_STREET_Y = (BWT+PURLIN_BEARING_WALL_Y-UPPER_BEARING_WALL_THICKNESS/2)/2`,
currently Y = 2.67875 m. The former garden posts are removed; the Ytong wall
at `PURLIN_BEARING_WALL_Y = 5.2425 m` supports the purlins there instead.
`PURLIN_SUPPORT_Y_POSITIONS` retains one tuple per purlin for editable layouts.
The 160 × 160 mm posts run from the ceiling top to the underside of a sedlo,
currently 3.25 m high. `PURLIN_SADDLE_LENGTH = 1.50` and
`PURLIN_SADDLE_SIZE = PURLIN_SIZE` create a 170 × 250 mm saddle beam centred
on each post, immediately under its purlin. All diagonal braces are removed
from the IFC. Their old `PURLIN_BRACE_*` settings remain solely for optional
legacy simulator comparisons with `--no-saddles --braces`.

X-aligned connecting beams remain between the purlin inner faces at
`PURLIN_Z`, with section `PURLIN_CONNECTION_BEAM_SIZE = (0.16, 0.16)`.
The street connector follows the moved posts; the garden connector retains
its old Y through `PURLIN_CONNECTION_GARDEN_Y`. The two end connectors retain
`PURLIN_CONNECTION_WALL_CLEARANCE = 0.10` from the gable walls.
The roof drawing and schedule include the two sedla and no brace rows;
XX dimensions the shortened post and sedlo height, YY the sedlo length.
Ground and ceiling planning markers follow the two remaining posts.
The `ceiling` and `ceiling2` plans always show these green crossed footprints,
with a matching “Sloupek krovu” material-legend sample.
`SHOW_PURLIN_SUPPORT_PLANNING_MARKERS` controls only their optional ground-plan display.
The upper plan dimensions the east post stations and kitchen-run clearance,
and the west post's clearance to the front face of the Ytong wall.

The roof has pairs of `RAFTER_SIZE = (0.08, 0.20)` rafters at the editable
`RAFTER_Y_POSITIONS`, from `RAFTER_FIRST_Y = -0.125` through
`RAFTER_LAST_Y = HOUSE_DEPTH + 0.125`. Both slopes are defined by
the outer top corners of their wall plate and purlin, meeting at
`X = HOUSE_WIDTH/2`. `RAFTER_Z_OFFSET = -0.05` sets the rafter bottom
50 mm below that reference plane, measured perpendicular to the slope.
`ROOF_EAVE_OVERHANG = 0.30` controls the initial X overhang independently
of the Y spacing. Each rafter is cut vertically at its eave and the ridge;
the members are grouped under the roof in the upper-floor storey.
`ROOF_EAVE_DROP_BELOW_WALL_PLATE = 0.30` adds the original house's
horizontal cut, measured below the wall-plate bottom. It applies to the
rafters and roof build-up alongside the retained vertical overhang limit.
Layer source extents and tile-batten rows respect both limits.
Both slopes use the previous house's build-up, with interior
layers clipped at the inner purlin faces and horizontally at the purlin
undersides: 200 mm
under-rafter wool, 15 mm OSB/vapour barrier, a 30 mm empty service space,
and 25 mm plasterboard. Above the rafters are 15 mm MDF, 1 mm underlay,
60 × 60 mm counter-battens at every rafter, 60 × 40 mm tile battens at
320 mm slope spacing, and 30 mm roof tiles with the shared tile pattern.
The materials and IFC colours match `house_ifc.py`. As in that model,
the between-rafter wool space has no additional solid overlapping the rafters.
The sloped inner sheets and wool run from the inside wall faces to the
purlins. Between the purlins' inner faces, a horizontal roof plane carries
25 mm plasterboard whose underside, `FLAT_GYPSUM_PLASTERBOARD_BOTTOM_Z`,
meets the sloped plasterboard underside at the purlins' inner faces.
This height is calculated from the offset roof plane. Above it are a
30 mm service void and the 15 mm vapour barrier, whose top is
`FLAT_VAPOUR_BARRIER_TOP_Z`. There is no horizontal under-rafter
insulation solid: that insulation belongs between the collar ties. Both
horizontal layers share their corresponding `Roof - …` visibility storeys
with the slopes, receive timber-clearance openings, and are penetrated by
the same chimney opening. Outer roof layers still continue to the ridge.
The upper plasterboard partitions are clipped to the underside of this
horizontal ceiling as well as to the sloped finishes.
`ROOF_GABLE_OVERHANG = 0.25` sets the
front/back tile extents; `ROOF_EAVE_SETBACK = 0.02` leaves the same 20 mm
setback beneath the tiles for boards and battens. Each new layer type has
its own `Roof - …` visibility storey, including both roof slopes.
The chimney starts at the top of the foundation slab (`BASEMENT_FLOOR_START`), centred at
`CHIMNEY_CENTER`. Its Y coordinate is calculated from the centreline of the
basement garden-room wall, using
`CHIMNEY_WALL_CENTER_OFFSET = 0.125 + 0.075 m` to the chimney's garden
face. This 200 mm setout gives 50 mm clear from the 300 mm basement wall.
Half the chimney depth along Y is then subtracted to locate its centre.
The vertical SDK wall stops at the chimney's front face,
and the kitchen follows the shortened wall. Ground-plan clearance dimensions
reference the chimney faces and the stairway/bathroom walls. The new house uses
a 500 × 400 mm body (`CHIMNEY_SIZE`, global X × Y) with a 200 mm circular flue. Its top is
`CHIMNEY_ABOVE_ROOF` above the roof-tile ridge. It belongs to the Basement
storey; drawing bounds use the chimney's actual storey to retain the same roof
and chimney-top elevations. A 900 × 800 mm concrete pad below the slab is
centred under the stack: `CHIMNEY_FOOTING_OVERHANG = 0.20` adds 200 mm on
every side, and its height follows `FOUNDATION_FOOTING_HEIGHT`. Its outline
joins the strip-footing outlines in the foundation plan. The roof receives
an exact vertical shaft opening. `Storey.chimney(size=(width_x, depth_y), ...)`
supports a rectangular stack; a scalar `size` still creates a square chimney.
Both forms expose `width` and `depth`. The SDK partitions meet the chimney
without intersecting it. The upper plan includes the chimney/flue
symbol. Basement, ground and ceiling plans now include the real chimney and
flue symbol through `drawing.add_chimney_annotation(chimney)`, replacing the
temporary dashed planning outlines. The current MIAKO layouts leave the
chimney-side strip open; the final opening detail remains to be designed.
`SHOW_PURLIN_SUPPORT_PLANNING_MARKERS = True` adds green crossed rectangles
for all timber-post footprints to the same plans. These follow the actual
post positions and section size; set the flag to `False` to hide them.
The ground-floor plan also projects the upstairs stove as a green outline
labelled `Kamna` under this same switch. Its footprint follows the stove's
actual placement and rotation without adding a second stove to the model.
Run `python3 house2.py roof` for the roof framing plan (`build/house2/roof.svg`)
and `official/SO01/D.2. Základní stavebně konstrukční řešení/D.2.3-06. Krov.pdf`.
The roof PDF is an A3 portrait sheet: the framing plan with its schedule above
and sections XX and YY below, all at 1:100. `roof_xx_cut` is fixed at `Y = 4.00 m`,
looking toward −Y; it does not depend on AA's position. `roof_yy_cut` runs along
the ridge at `X = HOUSE_WIDTH/2`, looking toward +X, perpendicular to XX.
Their X/Y markers appear only in the roof plan. Both sections use
`add_roof_framing_section()` and share `roof_framing_elements` and
`roof_timber_schedule_rows` with the plan; the schedule is printed once. Edit the normalized
centres in the `roof_sheet.add(...)` calls to adjust the sheet layout.
XX dimensions show purlin centre spacing, finished rafter and collar-tie lengths,
and three rafter segments between the eave, wall-plate bearing, purlin bearing
and ridge. The bearing points are the supports' outer top corners. Finished tips
are measured from the clipped solids and projected along the rafter axis, so
the segments add up to the finished length used in the timber schedule.
The total rafter dimension and segment chain share the west slope, with the
total farther outward. YY dimensions the finished length of a longitudinal
brace under a purlin. Both cuts use the same projected wall/ring-beam seam
cleanup as AA and BB. `PURLIN_CONNECTION_BEAM_SIZE = (0.16, 0.16)` sets the
connecting beams; `PURLIN_BRACE_SIZE = (0.12, 0.12)` sets all purlin braces.
`PURLIN_CONNECTION_BRACE_DROP = 0.60` sets the connector brace anchor below the
connector underside; `PURLIN_BRACE_DROP = 0.80` sets the purlin brace anchor
below the purlin underside (post top). XX dimensions the connector drop from
the connector underside; YY dimensions the purlin drop from the purlin underside.
Both brace types retain their 45° slope.
`ROOF_TIMBER_MATERIAL` supplies C22 for every row of the shared roof schedule.
BB adds two uninterrupted 200 mm drawing-only batting bands: through the cut
rafters and above the horizontal vapour barrier. Both extend to the outer
faces of the façade insulation and overlay the timber. BB's façade batting
continues up to the underside of the upper band to close the insulation outline.
`COLLAR_TIE_SIZE = (0.05, 0.15)` sets paired collar ties, one on each side
of every rafter pair. Their bottom is at the purlin top; their ends are cut
by the upper rafter-face planes. They belong to the upper-floor storey and
appear in the roof drawing and timber schedule. All 28 ties are retained
for layout review, including the garden-side tie at rafter pair 7 that
currently crosses the chimney.
It includes only the structural timber, exterior wall context and chimney,
with real material fills, rafter spacings, support centre distances and an
automatically measured timber schedule. Roof covering and interior finishes
and gutters are excluded from this framing view. Timber uses solid colours
without hatching: wall plates and collar ties `#f4d35e`, purlins `#f4a261`,
rafters bright yellow `#ffeb3b`, and posts, connecting beams and braces light
green `#c8e6c9`. The schedule uses the same colours. Gutters remain in the 3D
model and exterior views. Use `ground ceiling upper roof` to
generate all four drawing targets in one run.
Run `python3 house2.py upper` to create `build/house2/upper.svg` and
`official/SO01/D.1.1. Architektonicko-stavební řešení/D.1.1.2-03. Půdorys 2.NP – podkroví.pdf`.
Use `python3 house2.py ground ceiling upper` to generate all three plans.

## IFC wall types and material layers

`ifc_utils.py` can define a reusable wall construction as an `IfcWallType`.
Each layer is an ordered `(material_name, thickness_in_metres)` pair. Looking
from a wall's `start` point towards its `end` point, layers are listed from left
to right:

```python
from ifc_utils import House

house = House("My house")
exterior_wall = house.wall_type(
    "Brick and rock wool",
    layers=[
        ("Brick", 0.12),
        "axis",
        ("Rock wool", 0.10),
    ],
)

ground = house.storey("Ground floor", elevation=0)
wall_1 = ground.wall((0, 0), (5, 0), wall_type=exterior_wall, height=2.8)
wall_2 = ground.wall((5, 0), (5, 4), wall_type=exterior_wall, height=2.8)
ground.connect_wall(wall_1, wall_2)
house.write("house.ifc")
```

Pass `mirror_x=True` to mirror the exported house and its drawings across the
global `x=0` plane:

```python
house = House("My mirrored house", mirror_x=True)
```

The Python-side coordinates remain unchanged, including values returned by
walls, stairs, and roof planes. Only written IFC files and rendered drawings
are mirrored, so existing coordinate calculations need no special handling.

## Concrete girders with an embedded HEB

```python
girder = upper.girder(
    "Průvlak", start=(1, 2, 3.1), end=(5, 2, 3.1),
    width=0.30, height=0.35, heb=180,
)
```

The two points are **world XYZ centreline endpoints**, just like `beam()`;
the storey's elevation is not added to them. Width and height are in metres,
perpendicular to the span, with the height axis kept as upright as possible.
The HEB runs the full span, centred horizontally and vertically inside the
concrete block. Both ends are flush. A profile too large for the concrete
envelope is rejected.

`heb` takes the nominal size in millimetres (`180`) or its name (`"HEB180"`,
`"HE 180 B"`, case-insensitive). `steel_profiles.py` holds the standard HEB
sizes from 100 through 1000, using the [ArcelorMittal Orange Book dimensions](https://orangebook.arcelormittal.com/node/16),
including root fillets. The MIAKO HEB180 profile uses the same library.

The returned `Girder` is a `Beam`/`IfcBeam` whose concrete body excludes the
steel volume. Its embedded `IfcBuildingElementPart` has its own steel
material and geometry. Use `girder.concrete` and `girder.steel` to access
the two solids, and `girder.heb_section` for section dimensions in metres.
`concrete_color`, `steel_color` and `transparency` control their 3D styles;
the defaults are gray concrete and dark gray steel. Sections distinguish
the two materials. Drawing inclusion/exclusion of the girder also handles
its embedded steel, including in drawings scoped to another storey.

## MIAKO widths and spaces

The `"beam"` item is 160 mm wide; `"wide"` and `"narrow"` block bays are
455 mm and 330 mm. Use `"space"` for an explicit 5 mm gap between elements:

```python
structure=["beam", "space", "wide", "space", "beam"]
```

Spaces contribute to the layout width, component positions, beam centre
distances and axis offsets, without creating a beam or block. The concrete
topping stays continuous above spaces, and block-bearing lips retain their
actual reach across the gap. A wide bay with two spaces gives 625 mm beam
centres; a narrow bay with two spaces gives 500 mm. Without those spaces,
the centres are 615 mm and 490 mm. Existing ceiling lists are not modified
or automatically padded with spaces.

## MIAKO layout axis

Insert one zero-width `"axis"` marker in `miako_slab(structure=...)` to put
the supplied `start`–`end` line inside the layout:

```python
slab = upper.miako_slab(
    "Ceiling", start=(0, 0), end=(4, 0), top=0, direction=(0, 1),
    structure=["beam", "wide", "beam", "axis", "beam", "narrow", "beam"],
)
```

Items after `"axis"` lie on the side selected by `direction`; items before
it lie on the opposite side, in their original order. Here, the first group
occupies Y = −0.775 … 0 m and the second Y = 0 … 0.650 m. The marker uses no
space: the preceding item ends exactly at the line, and the following item
starts there. For `direction=(0, -1)`, the sides are reversed.

The marker also works between consecutive `"heb180-"` sections, placing one
on each side of the line. `slab.width_before_axis` and `width_after_axis`
report the two extents. Use at most one marker; without it, all items are
placed on the `direction` side as before.

## MIAKO HEB180 inserts

Use `"heb180+"` or `"heb180-"` between `"beam"` items in `miako_slab(structure=...)`:

```python
structure=[
    "beam", "wide", "beam",
    "heb180+", "beam",
    "narrow", "beam",
]
```

Both tokens are case-insensitive and create an HEB180 parallel to the MIAKO
beams, for their full start-to-end span. Their placements differ:

- `"heb180+"`: bottom flange at `beam_height` above the slab bottom, with
  30 mm bearing on each neighbouring beam. It adds a **120 mm gap**;
  `["beam", "heb180+", "beam"]` is 460 mm wide.
- `"heb180-"`: bottom aligned with the slab and beam bottoms, without any
  overlap. It adds the full **180 mm width**;
  `["beam", "heb180-", "beam"]` is 520 mm wide. Multiple minus entries may
  sit side by side between the flanking beams, for example
  `["beam", "heb180-", "heb180-", "beam"]` is 700 mm wide.

A zero-width `"axis"` marker may occur between these items without changing
their placement. Bare `"heb180"` is rejected; choose the desired variant.

The native IFC I-profile uses the [ArcelorMittal HE 180 B dimensions](https://orangebook.arcelormittal.com/node/16):
180 × 180 mm, 8.5 mm web, 14 mm flanges and 15 mm root fillets. Its top must
fit within `block_height + topping`. `steel_color` controls the 3D color
(default dark gray); cut steel is also dark gray. In both variants the
concrete reaches the slab bottom throughout the HEB gap; it stops at the
precast body tops over the neighbouring MIAKO beams. The steel profile's
occupied volume is subtracted from the concrete, including after
`add_stiffening_rib()` calls.

Steel members are in `slab.steel_beams` and the slab's IFC decomposition.
`slab.beams`, `beam_centerlines` and the MIAKO beam schedule retain just the
prefabricated concrete beams. Layouts consisting of two beams and an HEB180
are supported even without block bays.

## MIAKO stiffening ribs

Add a transverse **ztužující žebro** to an existing MIAKO slab:

```python
ceiling2.add_stiffening_rib(at=2.625, width=0.25, block_height=0.08)
```

`at` is the centre measured in metres from the slab's `start` towards `end`,
along the MIAKO beams. `width` is the strip's extent along those beams
(default 250 mm). The rib crosses the whole slab width, including both sides
of a layout `axis`. `block_height` is the retained insert height above the
slab bottom (default 80 mm), rather than an absolute Z coordinate. It must
be at least the slab's `beam_height` and below its normal `block_height`.

The helper trims the block occurrences in this strip and extends the slab's
existing concrete cover down over them. The concrete is joined into one
body with the cover. Prefabricated beams and their ceramic shells and
reinforcement are retained; shared block types and other slabs are unaffected.
Transverse reinforcing bars are not generated by this helper.

Call it after `miako_slab()` and before rendering or writing the IFC. It
returns the same slab, so calls can be chained. Multiple ribs may touch but
cannot overlap, and every strip must fit within the beam span. Definitions
are available in `slab.stiffening_ribs` as `MiakoStiffeningRib` records
(`at`, `width`, `block_height`) and are saved in `BBIM_MiakoSlab.StiffeningRibs`.
No ribs are added to the house until these calls are made explicitly.

## Railings

Create physical railings along a world-XYZ polyline, or derive the open edge
of a stair with `stair.railing_path()`:

```python
ground.railing(
    "Zábradlí schodiště",
    path=main_stairs.railing_path(side="left"),
    height=1.0, post_spacing=0.9,
    infill="vertical", material="Wood", color="#C8B090",
)
upper.railing(
    "Zábradlí galerie",
    path=[(4, 3, 3.24), (6, 3, 3.24), (6, 4, 3.24)],
)
```

Left/right means looking **upstairs**, before export mirroring. The stair
helper follows the tread nosings and retains actual tread heights for the
bottoms of posts and balusters. Its `inset` defaults to 30 mm. Use
`path.extended([(x, y, z), ...])` to continue onto the upper landing.
Raw paths use their Z coordinates as the support surface.

Height is vertical from the path to the handrail top; it defaults to 1 m.
`post_spacing` and `baluster_spacing` are maximum horizontal centre distances.
Defaults are 60 × 60 mm posts, 60 × 40 mm handrail, and 25 × 25 mm balusters
at no more than 120 mm centres. Override these with `post_size`,
`handrail_size`, `baluster_size` and `baluster_spacing`. `infill="none"`
leaves only the handrail and posts. Corners share a post and a mitered
handrail; repeat the first point to close a path. The returned element is a
single `IfcRailing`, with geometry, material and a `BBIM_Railing` property set.
Railings have separate plan, elevation and section representations. Plans use
a handrail and continuous panel, leaving a 50 mm gap above the pitch line and
below the handrail (reduced proportionally for very low railings). Elevations
and sections use wire linework for the handrail, panel boundaries and vertical
joints, spaced by `baluster_spacing`. These representations have no faces, so
the exporter retains outlines of equipment behind them. Full posts and balusters
remain in the normal `MODEL_VIEW` body for 3D viewing. Railings with
`infill="none"` retain their open handrail/post design in drawings too.
The unattended Bonsai exporter activates the corresponding drawing geometry
for visibility calculations as well as native linework generation.

`add_house_railings()` adds the open-side guards for both indoor flights,
the entrance flight and landing, and the gallery on either side of the
chimney. The upper flight continues into the gallery guard after the chimney;
the entrance guard similarly continues around the landing. Their dimensions
and color use `RAILING_*` constants; the gallery gap also uses
`GALLERY_RAILING_CHIMNEY_CLEARANCE`. Stair and doorway access remains clear.
Ground-storey indoor railings are explicitly included in the upper plan.

## 3D-only reference boxes

`House.add_panel(name, outline=[(x, y, z), ...], thickness=..., material=..., color=...)`
extrudes one planar polygon, including a concave outline, into a non-structural
panel. Coordinates are absolute and unmirrored; point winding determines the
extrusion side. Export mirroring is applied once, as with boxes.

`House.add_box()` creates an axis-aligned box in absolute, unmirrored metre
coordinates. `origin` is its minimum X/Y/Z corner; `size` is its X/Y/Z extent:

```python
house.add_box(
    "Installation space",
    origin=(2, -3, 0),
    size=(1, 2, 2.5),
    color="#80c0ff",
    transparency=0.5,
    show_in_drawings=False,
)
```

Boxes are eligible for drawing selection by default (normal storey filters
still apply). With `show_in_drawings=False` they
remain in the exported IFC, but are removed from disposable drawing models
before rendering, so they neither appear nor obscure other geometry. This
applies to plans, sections and the legacy `generate_plan()` entry point. The
visibility property and an exclusion rule are also persisted for Bonsai.

`house_ifc.py` uses `draw_garage(x1, y1, x2, y2, height)` to add four corner
posts and one flat roof, all 3D-only. Its call controls the initial footprint
and clear height; `GARAGE_POST_SIZE` and `GARAGE_ROOF_THICKNESS` control the
placeholder member dimensions. This is visual reference geometry only.

## Roof openings

For longitudinal sections through rafters, use drawing-only batting between
their actual cut sections:

```python
section.add_rafter_section_batting(
    rafters,
    size_factor=0.7,  # Symbol thickness / actual section height.
    end_inset=0.03,  # Clearance from each rafter face, in metres.
)
```

The helper intersects finished beam geometry with the drawing plane, ignores
projected-only rafters, and merges doubled/overlapping sections before placing
symbols in the remaining gaps. No insulation solids or convex hull fills are
added. `bb` uses it for the between-rafter insulation at the ridge.

Use `Roof.add_opening()` to cut a roof-normal opening through every intersecting
roof slab or beam. The absolute XY rectangle defines the opening at the roof
plane's zero-offset surface. The two supplied points are opposite
corners and may be given in either order:

```python
upper = house.storey("Upper floor", elevation=3)
roof = upper.roof("Main roof")

opening = roof.add_opening(
    rectangle=((2.4, 1.8), (3.2, 3.0)),
    name="Bedroom roof window",  # Optional; defaults to "Roof Opening 1".
)
```

For a vertical chimney shaft, use `vertical=True`. Its XY rectangle stays
fixed through all layer heights, rather than shifting along the roof normal:

```python
chimney_opening = roof.add_opening(
    "Chimney penetration", rectangle=((x0, y0), (x1, y1)),
    vertical=True, trimmers=False,
)
```

The house's `chimney_roof_opening` follows the chimney's exact outside
footprint and cuts intersecting roof layers and plane-based members. This is
geometry only: it does not specify required fire clearance or flashing, add
headers, or change the roof-force simulator. Skylight openings retain the
existing roof-normal default. The real penetration gives Bonsai the missing
roof/chimney boundary, so its native SHAPELY fill creates the opaque chimney
face in the street elevation; no extra 2D edge or chimney-fill workaround is
needed.

The opening may be registered before or after the roof planes, layers, and
beams are created. IFC permits one opening to void only one host, so the
returned `RoofOpening.elements` contains one aligned `IfcOpeningElement` for
each intersecting roof part. To fill it with a sloped window, use the roof
plane containing the opening and its roof-tile layer:

```python
window = garden_roof.add_window(
    opening,
    top_layer=roof_tiles,  # RoofLayer returned by garden_roof.layer(...).
    frame_depth=0.10,
    frame_thickness=0.04,
)
```

The outer frame face is flush with the tile layer's top surface. Frame depth
extends inward, perpendicular to the roof; the frame's width and height are
derived from the opening along the slope. This creates an `IfcWindow/SKYLIGHT`
with frame and glazing and fills the tile-layer void without cutting the
window itself. The rectangular opening must align with the roof-plane axes
and fit entirely within that layer. `opening.window` returns the created window.

To conceal the cut edges of the roof layers, add plasterboard reveals after
creating the window:

```python
reveals = garden_roof.add_opening_lining(
    opening,
    bottom_layer=roof_plasterboard,
    thickness=0.0125,
    material="Gypsum plasterboard",
)
```

The four IFC coverings lie just inside the opening and run perpendicular to
the roof, from the back of the interior plasterboard to the underside of the
window frame. A configurable `bottom_overlap=0.001` embeds their ends 1 mm into
the plasterboard. The helper reduces only the plasterboard's opening by the
lining thickness on each side, so it covers the panel ends from below; other
roof layers retain the full opening. The reveals have
nonoverlapping butt-jointed corners, and are not cut away by their own
opening. `opening.lining` returns the panels; they can be assigned to the
plasterboard visibility storey with `storey.add(*reveals)`.
An opening may span multiple adjacent plasterboard pieces at the same offset
and thickness; in that case, supply any intersecting piece as `bottom_layer`.

The optional `"axis"` marker places the reference line at a boundary between
layers. In this example, brick extends 120 mm to the left of the axis and rock
wool extends 100 mm to the right. Without a marker, the wall construction is
centred on its axis. The direct `thickness=...` form also creates a centred
wall. `connect_wall()` creates an
`IfcRelConnectsPathElements` relationship and regenerates both wall bodies. By
default it joins their nearest ends; pass `is_atpath=True` to terminate the end
of the first wall along the path of the second wall at a T-junction.

To vary a wall's material from bottom to top without splitting its geometry,
assign vertical material layers after all wall joins have been made. Their
thicknesses are vertical heights and must add up to the wall height:

```python
wall.set_vertical_material_layers(
    [
        ("Liapor brick", 0.25),
        ("Brick", wall.height - 0.25),
    ],
    type_name="Ground load bearing wall - Liapor base course",
)
```

The original wall, its body, and its hosted door and window openings remain
unchanged; the resulting IFC material usage has layers along `AXIS3`.

To insert a reinforced-concrete band into existing walls, use
`storey.add_ring_beams_from(source_storey, height=0.25, start_height=1.125,
replace_wall_band=True, source_wall_type=load_bearing_wall)`. The height offset
is relative to the destination storey. This removes the structural band from
the masonry without introducing new hosted openings and splits both concrete
and longitudinal bars at existing openings intersecting that level. Walls
wholly above or below the band are skipped. Call after wall joins and openings;
the original wall heights and roof clipping planes are preserved. Without
`replace_wall_band`, the helper retains its existing wall-capping behaviour.
For section elevations, `hide_projected_ring_beam_seams=True` on
`house.add_drawing()` removes shared level strokes between an inserted beam
and its source wall. Cut geometry, reinforcement, fills, jambs and exterior
silhouettes remain intact. This uses the `BBIM_RingBeam` source-wall link and
`ReplacesWallBand` flag; it does not infer joins between unrelated elements.
House 2 enables it for AA and BB only. Plans and exterior views keep the
default `False`.
In `house_ifc.py`, `UPPER_RING_BEAM_HEIGHT` controls the additional concrete band,
whose top is at `UPPER_FLOOR_START + NADEZDIVKA` on the higher perimeter parts
and internal load-bearing walls, interrupted at existing openings.
`LOWER_NADEZDIVKA_X` is the outer X face of the closure masonry and ends the
high upper front/back knee walls and their ring beams between wall3 and wall4.
Its definition moved 155 mm inward from the former roof-step coordinate;
the other offsets were increased by 155 mm to retain existing positions.
They still follow this same parameter: purlin/wall-plate ends and the facade
split are at `LOWER_NADEZDIVKA_X + 0.105`, roof overlap trims at
`LOWER_NADEZDIVKA_X + 0.155`, and the transverse purlin centre at
`LOWER_NADEZDIVKA_X + 0.280`. Changing the parameter moves all these dependent
coordinates together. Facade insulation retains its architectural extent
to the roof boundary rather than stopping at the shortened masonry.
The former low knee walls and west upper gable have been removed;
there is no `LOWER_NADEZDIVKA` setting or low-level ring beam.

## Library objects and plan symbols

The roof framing drawing opts in to Bonsai's native visible surface fills with
`house.add_drawing(..., surface_fills=True)`. This uses `FillMode="SHAPELY"`
and member-ID metadata; colours and hatches from the timber schedule are
applied as CSS to those surface paths. No convex hulls, rectangular repairs,
or category-based ordering are used for this drawing. Visibility and holes
come from the actual model geometry. Other plan drawings retain their existing
linework/hull-fill behaviour. Chimney elevations now rely only on Bonsai's
native surfaces and their white CSS fill; the former hull-fill workaround
has been removed.

### Exposed section outlines

`house.add_drawing(..., section_outline_width=0.20)` adds heavier exposed
boundaries to wall, floor and ceiling assemblies (width in printed mm).
Use `None`, the default, to disable it. Ground/upper plans and AA/BB sections
enable this pass; roof drawings do not.

`section_outline_color="black"` sets the added outline's color; named colors
and `#RGB`/`#RRGGBB` values are supported, e.g. `"#555555"`. Original thin model
lines are unchanged. In `house_ifc.py`, edit `SECTION_OUTLINE_COLOR` next to
`SECTION_OUTLINE_WIDTH` to change all configured drawings. The standalone
postprocessor calls this option `color`.

In section/elevation drawings, the same pass also thickens just the cut roof
plasterboard's room-facing underside. This is an edge-only addition: the board
does not join the wall/floor/ceiling assembly union, and its upper edges, end
faces, projections and roof-window linings are not outlined. It shares the
outline width, color and outward offset, preserves cut opening gaps, and masks
parts in contact with walls or other solids. The standalone pass needs the
drawing's elevation camera to identify the underside; the `ceilings` category
controls this addition.

`section_outline_offset_ratio=0.25` shifts the new outline centreline toward
air by 25% of its printed width, so a 0.6 mm stroke moves outward by 0.15 mm.
Use `0` for the previous centred stroke or `0.5` to put the heavy stroke fully
outside the assembly. This also moves hole boundaries into rooms/openings;
the original SVG lines, fills and dimension positions stay unchanged. The
offset is applied after assembly merging, and contact masks move with it to
avoid reintroducing hidden edges. The standalone postprocessor calls this
option `offset_ratio`.

With `section_outline_projected_walls=True`, visible projected wall contours
and their insulation join the cut regions. Set it to `False` in any
drawing definition to restore cut-only outlines. This switch has no effect
unless `section_outline_width` is set. The standalone postprocessor exposes
the same switch as `projected_walls=True`.
Projected wall regions are clipped by the existing door/unfilled-opening
masks before assembly merging and offsetting. Their 25 mm endpoint insets are
restored using the SVG drawing scale, so outlines stop at the actual jambs
without thick stubs. Cut-wall geometry and the original thin lines stay intact;
cut-only drawings are unchanged.

The independent `section_outlines.add_section_outlines()` postprocessor reads
Bonsai's actual closed SVG cut polygons and uses IFC metadata to group the
assemblies. It merges adjoining materials, retains room and opening boundaries,
and suppresses edges in contact with other cut solids. MIAKO internal ceramic
cells are not treated as room openings. Foundation slabs (`BASESLAB`) keep
their original thin lines in all views and still mask contact edges of
adjoining outlined solids. Permanent-formwork (`ztracene bedneni`) basement
walls receive the same exposed outlines as other walls, floors and ceilings.
Roof layers, rafters, purlins and other
projected objects retain their original line weights. Existing SVG paths are
unchanged; a replaceable `section-outlines` group is inserted below annotation
overlays before PDF/PNG export. No convex hulls are constructed. The pass accepts
closed straight-edged paths/polygons, including wool boundaries exported as
separate line segments forming closed loops. Floor/roof classification also
respects IFC types inherited from their definitions. Open or branching wool
outlines are not closed artificially; unsupported selected geometry is skipped
with a warning rather than approximated.
When Bonsai merges adjoining wall cuts, all wall IDs on the resulting polygon
are recognised as insulation hosts, not just the first one.
SHAPELY surface classes can omit `$` and `_` from IFC identifiers. The outline pass
resolves these classes through native SVG product groups that retain the exact
identifier, independent of element order. Ambiguous aliases are not guessed.
Projected wall regions are polygonized from the exported visible linework,
merging face divisions and retaining nested holes. Open contours are not closed
artificially; fragmented contours can use touching rendered cut/closed-wall or
covering-beam boundaries to complete a region. Faces outside the visible extent
or inside those supporting solids are rejected. All closed visible projected
beam regions remain unoutlined and mask wall contact edges, whether or not they
were needed for contour completion. Original thin timber lines remain intact;
the same outward tolerance follows the configured outline offset. Full hidden wall footprints
are never substituted. Visible ring beams also qualify their source wall as an
insulation host when the masonry underneath is hidden.

Wall plates created with `storey.beam(..., kind="WALL_PLATE")` are an exception:
their visible cut/projected regions join the wall assembly outline, removing
heavy seams between the plate, masonry and facade insulation. IFC stores this
role as `IfcBeam/USERDEFINED` with `ObjectType="WALL_PLATE"`; it does not depend
on beam names or change their geometry. The five pozednice in `house_ifc.py`
use this role. `section_outline_projected_walls=False` still excludes projected
wall plates while retaining cut wall-plate outlines. Contour completion repeats
until no new faces can be found, so a plate completed against a wall can in turn
complete the ring-beam contour without depending on SVG element order.

`House.assets` provides a searchable catalog of the plan-ready objects in
Bonsai's IFC furniture library. You do not need to remember its original type
names:

```python
house.assets.search("toilet")
house.assets.search("cooker")
house.assets.list(category="sanitary")
```

Each result is an `AssetInfo` with a short `alias`, the original `type_name`,
its category, and its IFC classes. Place an object using the alias:

```python
ground.asset(
    "WC",
    asset="toilet_with_cistern",
    center=(2.85, 2.05),
    size=(0.7, 1.1),
    rotation=90,
)
ground.asset("Basin", asset="basin_medium", center=(2.1, 1.2))
ground.asset("Sink", asset="sink_86x44", center=(5.0, 1.0))
ground.asset("Cooker", asset="cooktop_58x51", center=(6.0, 1.0))
ground.asset("Shower", asset="shower_90x90", center=(0.8, 1.8))
```

The object keeps its semantic IFC class and shares its imported IFC type with
repeated instances. Its 3D body and purpose-made 2D plan symbol are both
included. On import, duplicate closing segments in area profiles are removed
from the imported copy. This repairs missing basin edges in elevations without
modifying the installed library or its plan symbols.
`center` consistently means the centre of the object in plan even
when the source library uses a corner or wall face as its origin. Pass
`size=(width, depth)` to resize the complete footprint, including surrounding
parts such as the chairs in a dining-table asset. The original height is kept.
If an asset is given `label="..."`, that text is also centred on its visible
projection in elevation drawings.

For a generic wall-mounted fan coil, use the native equipment helper:

```python
ground.fan_coil(
    "FCU 1",
    center=(3.0, 2.0),
    size=(.90, .23, .30),  # Width, depth and height; generic sample dimensions.
    start_height=GROUND_FLOOR_THICKNESS+2.10,  # Underside above the storey elevation.
    rotation=0,
    label="FCU",
)
```

The white casing has a rounded side profile, a dark outlet with three louvres
and a small indicator. Its back faces local +Y and the outlet faces -Y;
`rotation` turns it counter-clockwise in plan. It is an `IfcUnitaryEquipment`
with `ObjectType=WALL_MOUNTED_FAN_COIL`. The physical body stays at its actual
mounting height while a separate footprint, outlet symbol and label remain
visible below the normal plan cut, 20 mm above the local floor finish.
Plan labels are offset toward the wall by 15% of the casing depth to clear
the outlet lines. `label_rotation` can set their absolute plan angle;
the room-0.03 label uses 90° so its top faces left on the drawing.
These are generic dimensions and geometry.
Run `python3 fan_coil_preview.py` to generate the isolated sample IFC, a Blender
3D preview and a Bonsai plan PDF in `cache/fan_coil_preview/`, outside the
issued project folder.
The selected `house2.py` fan coils use local **width, depth, height** dimensions,
in metres. Five IVAR units stand on 80 mm feet; the bathroom Reverso is wall mounted:

- Rooms 0.01–0.03 and hallway 0.04: `FAN_COIL_SIZE=(1.135, .129, .659)` (IVAR SL600).
- Living room: `LIVING_ROOM_FAN_COIL_SIZE=(1.535, .129, .659)` (one IVAR SL1000,
  on the street face of the middle wall beside the large opening).
- Bathroom: `BATHROOM_FAN_COIL_SIZE=(.565, .156, 1.100)` (Reverso BT400,
  manual MIU.REBATH.015.22). The casing is 122 mm deep; the model reserves
  the full 156 mm depth including towel rails.

The garden-room units run along the dividing wall, 750 mm clear of the
inside face of the garden-room wall. Room 3's unit is centred under its street
window. The hallway unit ends at the end of the bathroom/stairway wall,
with the 51 l buffer in the clear strip toward the landing post.

The Reverso remains at the same Y centre, 1.700 m from the bathroom door wall.
`BATHROOM_FAN_COIL_CENTER_WALL_OFFSET` derives its centre from its overall
half-depth plus a 20 mm wall allowance. Its bottom is
`BATHROOM_FAN_COIL_BOTTOM_ABOVE_FLOOR=.20` above the finished floor;
it has no console feet. The manual requires 80 mm side clearances and
200 mm above and below. The current shower-to-unit gap is 222.5 mm.
Its heating arrow ends at the centre of the front edge.

`ground_fan_coils`, `bathroom_fan_coil`, `hallway_fan_coil` and
`upper_fan_coil` hold the instances. Plan geometry and labels retain the
light-blue equipment styling; heating plans highlight them in orange.
The shared fan-coil helper provides simplified geometry with the selected
unit's envelope, rather than a detailed manufacturer model.

For simple cylindrical objects, provide the centre of the circular footprint,
its radius, and its vertical dimensions:

```python
ground.cylinder(
    center=(3.0, 2.0),
    radius=0.25,
    height=1.0,
    start_height=0.1,
    material="Concrete",
    color="#cccccc",
)
```

The cylinder's 3D body is projected or cut as a circle in plan drawings.

Common search synonyms such as `wc`, `toilet`, `cooker`, `basin`, and `sink`
also work directly as the `asset` value. To select a type outside the stable
aliases, use the exact name returned by a search:

```python
ground.asset(
    "Special fixture",
    type_name="Generic Toilet without Cistern",
    center=(3.5, 2.0),
    start_height=0.1,
    label="WC",
)
```

The Bonsai library is discovered automatically. If it is installed elsewhere,
configure it once when creating the house:

```python
house = House("My house", asset_library="path/to/IFC4 Furniture Library.ifc")
```

## Automated Bonsai plans

Generate the ground-floor electrical wiring draft with
`python3 house_ifc.py elektro_ground`. It saves `elektro_ground.svg` and the PDF
at `PDF_ELEKTRO_GROUND` under `projekt/D1.4. Zařízení Silnoproudé Elektrotechniky/`.
The right panel includes circuit line colors (blue: zásuvkový okruh, red:
3-fázový okruh, pink `#f080f0`: světelný okruh), single/double socket symbols,
and symbols for a blue crossed-circle light (Světlo) and a green switch (Vypínač).
Temporary magenta corner guides use the existing room IDs and one-based floor
outline order, e.g. `0.01.1`. Every room floor in `ground.floor_layers` is
included automatically; `floor_layer(room_id="0.01", ...)` sets the ID, with
the floor name used as a fallback. No physical 3D guide geometry is added.

Generate the upper-floor electrical draft with
`python3 house_ifc.py elektro_upper`. It saves `elektro_upper.svg` and
`PDF_ELEKTRO_UPPER` in the same electrical folder, using the upper plan's
`P.01`–`P.05` room IDs (e.g. corner `P.01.1`). The ground-floor hallway's
`0.04.1`–`0.04.6` corners are also included, without adding the rest of the
ground floor to the plan. Both floors share electrical
legends. The upper block exposes `elektro_upper_corners` and its own
`draw_elektro_line` instance for adding routes before rendering.

Set `ELEKTRO_SHOW_ROOM_CORNERS = False` or run
`python3 house_ifc.py elektro_ground --no-room-corners` to hide the guides.
The same switch/flag hides guides in `elektro_upper` too.
The returned `elektro_ground_corners` dictionary always remains available, so
wire routes can reference `elektro_ground_corners["0.01.1"]` even in the final
drawing. `drawing.add_floor_corner_labels(storey, show=True)` is reusable for
other floor-plan drawings.
Use `extra_floors=[chodba]` to include selected room-floor outlines from another
storey in the same label layout and returned coordinate map.

Use the stateful `draw_elektro_line` helper before `elektro_ground.render(...)`:

```python
draw_elektro_line(["-+0.03.2", "--0.01.7"], style="solid", color="red", line_width=0.3)
draw_elektro_line(["-+0.03.2", "--0.01.7"], style="dashed", color="blue", line_width=0.3)
```

The first two signs change model X and Y by 0.1 m **before** placing each point.
For example, `-+0.03.2` first uses corner `0.03.2` minus 0.1 m in X and plus
0.1 m in Y; the second call uses minus/plus 0.2 m. Each corner has independent
state, shared across all sign combinations and repeated references within a
route. Signs follow model coordinates, even when the drawing mirrors X.
Use a literal space in either of the first two positions to keep that axis's
current accumulated value: `" +0.04.1"` changes only Y, `"- 0.04.1"` changes
only X, and `"  0.04.1"` changes neither. Keep both prefix positions, including
leading spaces, inside the string.
Failed calls leave offsets unchanged; the original corner dictionary is never
modified. The helper works even with corner guides hidden.

Append `;x,y` to a corner reference for an additional one-time shift in metres,
e.g. `"++0.04.1;0.25,-0.05"`. The normal `++` offset still accumulates, but the
extra `(0.25, -0.05)` applies only to this occurrence. It uses model X/Y axes,
not page directions. Socket positions interpolate between the final, shifted
segment endpoints.

For another plan, create its own callable with
`draw_elektro_line = ElektroLineDrawer(drawing, corners, step=0.1)`.
Creating a new instance resets offsets. Styles, colors, printed-mm `line_width`
and optional `name` work exactly as in `drawing.add_poly_line()`; it returns
the resulting drawing annotation.

Insert socket entries between the two corner IDs defining a segment:

```python
draw_elektro_line([
    "-+0.03.2",
    "socket,0.4,up",
    "d_socket,0.8,left",
    "--0.01.7",
], color="blue", line_width=0.3)
```

The fraction (0–1) measures from the preceding corner to the following corner,
after their cumulative offsets. Multiple sockets may share a segment; they do
not bend the route or advance corner offsets. Each draws a solid dark-green
(`#008000`) branch ending in an open semicircle. `up`, `down`, `left`, `right`
refer to the **page**, including mirrored exports. The wire keeps its own
style/color; sockets use its line width. The default branch is 0.225 m long and
the semicircle radius is 0.1125 m (75% of the original size). `d_socket` adds
a second, nested semicircle with 2/3 of the outer radius; both rims align and
it supports the same fractions and directions as `socket`.
Standalone/custom-sized sockets can use
`drawing.add_socket_symbol(point, "up", branch_length=0.225, radius=0.1125)`;
add `double=True` for a double socket. Explicit dimensions and line widths
are used as supplied, without additional scaling.

Three-phase outlets use `"socket3f,0.4,up"`: the same single-socket geometry,
size and placement rules as `socket`, but red regardless of the route color.
The shared legend labels them “Zásuvka 380V, 3 fáze”. Existing outlets on red
electrical routes use `socket3f`; ordinary `socket` and `d_socket` remain green.
For standalone placement, use `drawing.add_socket_symbol((x, y), "up", color="red")`.

Lights use a blue circle with a diagonal X, placed directly on the route with
`"light,0.4"` (40% between the neighboring corner points, without a branch).
Standalone placement uses `drawing.add_light_symbol((x, y))`; its default
radius is 0.15 m. Optional `radius`, `color`, `line_width` and `name` are supported.
The light stays blue even when the circuit line uses another color.

Switches use `"switch,0.4,up"`, just like sockets: a green branch extends from
the point 40% along the segment to a small circle with a tilted lever and a
short tip. Directions (`up`, `down`, `left`, `right`) refer to the page, even
with X mirroring, and rotate the whole symbol. Standalone placement uses
`drawing.add_switch_symbol((x, y), "up")`; optional `branch_length` (default
0.225 m), `radius` (default 0.075 m), `color`, `line_width` and `name` are supported.
Switch entries do not advance corner offsets and use the route's line width.

For other drawings with a right panel of at least 40 mm, symbol legends can use
`drawing.add_symbol_legend([("socket", "Zásuvka"), ("d_socket", "Dvojitá zásuvka"), ("light", "Světlo"), ("switch", "Vypínač")])`.
The `heb` symbol draws a filled I-section from the HEB180 dimensions and shares
the `Structuralsteel` cut classes in `plan.css`, so its fill and outline colors
follow the section cuts. An explicit legend color overrides this style.
House 2's BB and CC symbol legends include it as `Nosník HEB`, followed by
`ring_beam` as `Železobetonový věnec`: four black dots joined by an unfilled
rectangle. The ring-beam entry is omitted from those sections' material legends.
They reuse symbol geometry, add no objects to the plan, and stack with other
legends. Optional `title`, `color` and `line_width` control their appearance;
omitting `color` uses green ordinary sockets/switches, red `socket3f` and blue lights, while an explicit color
overrides all samples.

Linear and angular dimensions, including labels and extension/reference lines,
are placed above model fills and masks in the final SVG, PNG and PDF output.

`Drawing.add_angle(vertex, start, end, radius=0.65)` adds a native angular
dimension between two rays, with an arc, arrowheads, degree label and reference
lines. Coordinates are `(x, y)` in plans, `(y, z)` in sections looking along X,
or `(x, z)` when looking along Y, matching `add_dimension()`. Ray lengths are
ignored; `radius` controls the arc size in metres. Collinear rays are rejected.
The helper defaults the drawing's `AngleDecimalPlaces` to 2 if unset and
preserves an existing setting. AA uses it for the main and dormer roof pitches,
derived from their model planes.

```python
drawing.add_angle(
    vertex=(2.5, 5.0),
    start=(1.5, 5.0),
    end=(1.5, 4.3),
    radius=0.65,
)
```

The authoritative `roof_under_rafter_x_ranges` and `roof_over_rafter_x_ranges`
are independent lists of `(x_min, x_max, profile)` entries. Exterior profiles
are `"normal"` and `"dormer"`; interior ranges also accept `"ceiling"`, which
creates only the retained horizontal vapour barrier and plasterboard.
Inner ranges do not overlap; exterior ranges may overlap at the dormer.

The low roof has been removed: no low rafters, ties, spacers, purlins, wall
plates, sloped build-up, roof tiles, battens, fascia or gable. Its replacement
transverse roof and the restored rectangular west facade are described below.
The MDF/wood roof-step closure is also removed. The high roof still ends
at its explicit range boundary, based on `LOWER_NADEZDIVKA_X`.
MIAKO slabs, floors, internal partitions, fixtures and stairs are retained.
The horizontal lower ceilings retain their exact previous heights and Y
footprints via `LOWER_CEILING_CLEAR_HEIGHT`, `LOWER_VAPOUR_BARRIER_TOP_HEIGHT`
and `LOWER_CEILING_Y_LIMITS`, independently of any roof slope or purlin.
Street/garden wooden facades retain their X bounds; their sloped tops follow
the transverse rafter underside.

Only roof tiles use the full `roof_over_rafter_x_ranges` extents. MDF,
underlay and tile battens use `[x_min + ROOF_EAVE_SETBACK, x_max - ROOF_EAVE_SETBACK]`
for each range, leaving 20 mm at each X end for slope-following siding.
Counter-battens follow these inset build-up footprints; structural rafter/tie
positions and under-rafter ranges are unchanged. `roof_under_tile_x_range()`
centralizes the shared inset, rejects ranges consumed by it, and restores the
full width if the setback is zero. This reuses the existing 20 mm eave-siding
allowance, rather than adding another parameter. Tile ranges and overlaps
remain untouched. Source outlines use
small thickness-aware ridge/eave overshoots to keep the correct clipping side.
Main roofs retain vertical eave cuts at `ROOF_EAVE_OVERHANG = 0.75` metres
beyond the outside walls; the dormer independently uses
`DORMER_ROOF_EAVE_OVERHANG = 0.5` (`DORMER_ROOF_EAVE_Y`). Main roofs (street and garden)
also have a horizontal cut `ROOF_EAVE_DROP_BELOW_WALL_PLATE = 0.30` metres
below their own wall-plate underside. The dormer has its own horizontal cut,
`DORMER_ROOF_EAVE_DROP_BELOW_WALL_PLATE = 0.0`, at the dormer wall-plate underside.
Both cuts apply to the roof layers, battens and rafters (including the extended
dormer rafters); neither changes the roof pitch or ridge-side connection.
`ROOF_EAVE_SETBACK = 0.02` trims rafters, MDF, underlay, counter-battens and
tile battens 20 mm back from the vertical tile edge. Source limits intersect
all cut half-spaces, so batten rows stop at whichever eave cut is reached
first at their height. Set the setback to zero to restore matching vertical edges
and X ends. Ridge cuts, tile overhangs and interior finishes are unchanged.
`add_roof_siding()` fills the setbacks with vertical, non-structural fascia
boards using the plain `Wood siding solid` material.
Their top follows the roof tiles' underside. Main fascia bottoms use the
horizontal eave-cut height (wall-plate underside minus 300 mm); the dormer
bottom uses its own horizontal cut. Thickness equals
`ROOF_EAVE_SETBACK`; zero disables them.
X extents follow the inset `roof_over_rafter_x_ranges`, merging touching or overlapping
ranges on each roof plane. The current layout creates four boards: one street
and three garden (high/dormer/high). They are returned as `roof_siding`
and live in the `Roof - Eave siding` visibility container.
`add_sloped_roof_siding()` adds two main gable-end caps at both X ends
of the high main roof. Each is one
continuous panel following both pitches, in the 20 mm X-end allowance, from
the rafter underside to the tile underside, respecting both eave cuts.
It also adds a side cap at both X ends of each dormer exterior range, along
the dormer's single pitch. These stop at the roof layers' ridge-side boundary
(local Y=0), not the extended structural rafters, and at the full tile eave,
also clipped by the dormer horizontal eave plane.
The current layout has four caps in total, including the two dormer side caps.
Results are `roof_sloped_siding`
in the `Roof - Sloped siding` container. `Wood siding solid` has a plain view
fill `#f9e5bf` set in `.material-Woodsidingsolid.surface` in
`bonsai_scripts/assets/plan.css`; there are no board-joint lines or sloped pattern
yet. Section cuts remain timber-yellow, independently of that view color.
Counter-battens use the existing main/dormer rafter positions but are generated
outside the structural-rafter loop. Main positions are filtered by their explicit
high-roof assembly positions. Dormer battens keep their paired dormer
positions. Coincident intervals on the same plane are unioned as before.

`exterior_roof_sections_at(x)` returns every matching range, not a single
winner. AA roof angles, SK3 composition markers and ridge-cap symbols include
each distinct exterior profile crossing the view. Under-rafter batting and
interior-height dimensions continue to select the independent inner profile.
Structural framing now uses only `high_rafters`; `rafters` keeps the same
high-roof assembly order for shared drawing indices. Entries still accept
numbers, paired dormer tuples, `StrongerRafter` and `SplitRafter`. The last
high rafter, its collar ties and spacer stay in place. The middle purlins and
high wall plates end at the facade material transition,
`LOWER_NADEZDIVKA_X + 0.105`.
Timber schedules contain only the remaining members, grouped by measured
section and finished length. The former low-rafter ZZ cut is removed from
the roof sheet; XX and YY remain.

Roof and closure boards use the canonical `MDF` material, with
`MDF_THICKNESS`, `MDF_BOTTOM` and `MDF_LAMBDA` settings in `house_ifc.py`.
MDF has a pink (`#f2b6d0`) cut fill and outline, with white projections.
The `mdf-solid` legend pattern uses the same pink. Styles also retain support
for the `Wood fiberboard` and `mdf-solid` material names in older IFC files.
The thin dark `Roofing underlay` remains a separate membrane above the MDF.
The reusable `Wood siding` material for facades uses closed projected faces with thin
horizontal board joints (`wood-siding` pattern), and yellow wood fill in cuts.
Open projected edges stay unfilled; no grain texture or individual-board solids
are generated. Roof-edge siding (eave boards and sloped caps)
uses `Wood siding solid`: `#f9e5bf` without joints. Patterned siding uses the
lighter `#fcf2df` background set in `drawings/assets/patterns.svg`.
The two colors are independent and also applied in 3D by `wood_siding_color()`.
Joint pitch is 150 mm by
default: edit `data-board-height-mm` on `wood-siding` in
`drawings/assets/patterns.svg` to change it. Rendering adjusts the pitch to the
drawing scale while keeping the joint stroke at 0.06 mm on paper. AA/BB share
the same projected-siding legend swatch.
Flashing, attachment details and remaining wall details are not modelled.
The 3D force simulator has not yet been updated for the low-roof removal.
There is no shortened house-cut slope or raised street-side wall plate.
The street, garden and dormer wall plates are centred at `BWTy / 2` and
`HOUSE_DEPTH - BWTy / 2`. Roof-plane contact points use their actual outer top
corners, preserving the bearing heights as wall thickness changes. The transverse
plate follows the wall-4 ring-beam centre (`HOUSE_WIDTH - BWTx / 2`).

Run `python3 house_ifc.py roof` for one A3 portrait sheet containing the roof
plan above the XX and YY framing sections, with a single timber schedule.
The separate `roof_xx`, `roof_yy` and `roof_zz` command-line targets are removed;
their previous PDF numbers remain reserved to avoid renumbering later documents.
The XX framing section looks along +X (parallel to AA). Its
`add_roof_elevation()` call selects index 1 in
`rafters` and puts the camera 0.15 m before it. It uses the roof plan's
structural timber selection and upper-floor walls, without roof build-up layers,
furniture or roof-layer finishes. The complete timber schedule comes from the same
`timber_schedule_rows` definition as the roof plan. Only the selected rafter
assembly (both roof sides, paired dormer members, collar ties and spacer) and
the purlins cut by the camera, all wall plates and purlin packing blocks receive
its colours/hatches (including projected plates/blocks); other timber stays
white with outlines, and Bonsai still determines visibility. The camera is
mirrored with the IFC as usual. The YY section also includes the chimney and
its collar-board clearance dimension.

Reuse the same helper in `house_ifc.py` for additional framing sections:

```python
section = add_roof_elevation("roof_yy", rafter_index=5, offset=0.15)
# Add dimensions or notes here, if needed.
section.render("roof_yy.svg", png=True, png_dpi=600)
```

Paired entries in either framing array can optionally trim their two IFC collar boards:

```python
(rafter_x, "before", {"min_y": BWT + CHODBA_DEPTH + 0.02})
```

`min_y` is an absolute house Y coordinate in metres. Both boards keep only
the part at or beyond that boundary; the rafters and other collar pairs are
unchanged. Their shorter finished lengths are reflected in the timber schedule.
This is an IFC geometry option. The 3D force simulator accepts it with
`--no-collar-ties`; with collars enabled it stops explicitly, because the
shortened boards need a new connection model rather than an uncut axial tie.

The index is zero-based and accepts any existing `rafters` entry, including
paired dormer, stronger and split rafters. Positive offsets move the camera
before the assembly, zero cuts through it, and negative offsets move it past
the assembly. `radius=6` controls the view size. The helper returns a `Drawing`
without rendering; each drawing keeps independent styles and uses the same
full schedule definition.

These framing sections also dimension the sloping rafter spans between the
outer top corners of the wall plates and purlins, and from the street purlin's
outer top corner to the ridge. The ridge endpoint remains on the rafter axis.
`add_roof_rafter_dimensions()` uses the selected assembly's actual beams,
including the dormer wall plate and local purlin sections. The street plate
now spans the whole house; the former raised house-cut plate is removed.
Unequal lower spans are shown on both sides (YY); symmetric ones are shown
once (XX/ZZ). Dimension lines are offset 0.45 m outward and exclude eave
overhangs and fabrication allowances.
Each framing section also calls `add_roof_purlin_dimension()` to show horizontal
purlin centre-to-centre spacing below the beams. It uses the local purlin pieces
(side pieces in XX/ZZ, middle pieces in YY), with a default offset of -0.5 m
from their centreline level. Existing rafter dimensions are unchanged.
Linear dimension labels stay centred along their dimension lines in plans and
elevations, even for very short spans. This overrides Bonsai's automatic
endpoint placement. Text is kept upright regardless of endpoint order or X-axis
mirroring. When a label needs a half-turn, its perpendicular offset is reversed
too, keeping opening widths above the line and heights below it (widths to the
left and heights to the right for vertical dimensions). Opening-height labels
are centred as well.

To mark an elevation relative to a reference datum, use:

```python
drawing.add_elevation_dimension(x0=2, x1=4, z0=0, z1=1.5)
```

This draws a horizontal line from `(2, 1.5)` to `(4, 1.5)`, with an open
downward arrow at its midpoint and `+1500` above/right of the arrow. `z0`
only supplies the reference height; no line is drawn there. Labels use signed
whole millimetres without thousands separators (`±0` at zero); input coordinates
remain metres. The arrow stem is 2.5 mm tall with a 0.75 mm arrowhead. The horizontal
coordinate is world X when looking along Y, or world Y when looking along X,
just like `add_line()`. Axis-aligned elevation views are required. Optional
`font_size=2` (matching other dimension labels), `line_width=0.1` and
`color="black"` control appearance; sizes
are printed millimetres, independent of scale. Mirroring keeps the arrow
upright and the label readable. `side="left"` reverses the shelf and puts
right-aligned text above/left; the default `side="right"` keeps it above/right.
These choices describe the printed page, including when the model is mirrored. The symbol and its
text are native IFC annotations kept above model fills like other dimensions.

`roof_elevation_definitions` holds the rafter indices, offsets and marker
letters for `roof_xx` and `roof_yy`. The roof plan displays their
X–X and Y–Y cut lines, derived by `roof_elevation_cut()` from those same
settings, even when only the plan is being generated. Section cameras use
that cut-definition helper too, keeping locations and viewing arrows aligned
through export mirroring. Tune the settings in that shared dictionary.
Bonsai's automatic camera-position markers are disabled (`GlobalReferencing=False`);
only explicitly added cut symbols appear in other views.

`drawing.add_timber_schedule(rows, styled_members=members)` limits diagram
styles without filtering the schedule's counts, lengths, volumes or pattern
examples. Omit `styled_members` to style all scheduled members, or pass an
empty list for white timber throughout. Styling native elevation cuts and
surfaces does not construct hulls or reorder elements.

After writing the IFC model, `House.generate_plan()` can launch Blender and
Bonsai, create a downward-looking orthographic camera, and save a styled SVG:

```python
house.write("house.ifc")
house.generate_plan(
    "house.svg",
    x=0,
    y=0,
    z=1.6,
    radius=5,
    png=True,
)
```

Door openings use thin solid wall-continuation lines (0.1 mm); pass
`show_overhead=False` to omit them. Unfilled `wall.add_opening()` openings
have no continuation lines by default; `show_overhead=True` explicitly opts
back in. Facade-insulation opening boundaries are independent of this switch.
Unfilled openings retain an invisible mask source so projected wall/lintel
edges are covered even when no continuation line is drawn. The cover is only
used when the plan cut intersects the opening.

Use `wall.add_door(..., glazed=True)` for a balcony-style glazed door. It
remains an `IfcDoor` with the same construction opening, handles, casing,
plan swing and dimensions. The leaf becomes a frame around a centred glass
pane; frame width is 80 mm (scaled for small leaves), glass is 10 mm thick.
The default frame/glass color follows the house's window color, or can be
overridden with `color`. `transparency` controls the frame and
`glass_transparency=0.75` independently controls the glass. Single, double
and sliding doors are supported; opening/closing and X mirroring also move
the glass. Without `glazed=True`, solid doors are unchanged.

Use `wall.add_garage_door(opening, section_height=0.5, color="#ffffff")`
to fill an existing unfilled wall opening with a sectional garage door.
It retains the original opening and its dimensions, lintel tags and facade
voids. The closed 3D door has a frame and horizontal panel joints (equal
sections no taller than `section_height`); a continuous backing closes the
joints. Plans show a thin closed panel and frame without a swing arc.
`panel_thickness=0.04` and `frame_width=0.06` control the simplified geometry.
It is an `IfcDoor` with a user-defined `SECTIONAL_OVERHEAD` operation;
tracks and opening motion are not modelled.

Plan drawings automatically label every included door with its width and
height in millimetres, separated by a line. The label sits inside the door
swing. Use `clear_height` when the usable passage is lower than the door's
construction height; it changes the annotation without changing the opening
or door geometry:

```python
kitchen_door = wall.add_door(
    at=1.0,
    width=0.9,
    height=2.375,
    clear_height=2.1,
)
```

For an external plan dimension of a door, window, or unfilled wall opening:

```python
drawing.add_opening_dimension(
    kitchen_door,
    offset=-1,
    finished_floor_height=GROUND_FLOOR_THICKNESS,
)
```

The construction width is above the line; `height (sill_height)` is below it,
all in millimetres. Height is opening top minus bottom, not its top elevation
or the door's usable passage height. Sill height is relative to finished floor.
For a negative sill, the lower label instead shows height above floor + depth
below floor, e.g. `2100 + 100`.
`finished_floor_height` is in metres above the host storey base, not absolute Z.
Omit it to use the common top level of that storey's FLOOR layers; absent or
different floor levels require an explicit value. Offset follows the normal
dimension convention, relative to the wall's start-to-end direction. Native
dimension markers, readable mirrored text, and topmost dimension layering are
preserved. This does not replace automatic labels inside door swings.

Use `opening_width` and `opening_height` for the larger construction opening.
The door casing automatically bridges that clearance on both wall faces and,
by default, continues 25 mm over the surrounding wall with a 5 mm projection.
Both dimensions are configurable in metres:

```python
wall.add_door(
    at=1.0,
    width=0.9,
    height=2.1,
    opening_width=1.0,
    opening_height=2.15,
    casing_overlap=0.03,
    casing_depth=0.008,
)
```

Set `casing_depth=0` when a door should have no casing.

To span storeys, supply the additional aligned walls with `through_walls`:

```python
basement_door = basement_street_wall.add_door(
    at=wall3_start - 1.0, width=0.9, opening_width=1.0,
    sill_height=1.25, height=3.25, clear_height=2.0,
    through_walls=[wall_front_g],
    through_elements=[chodba],  # optional floor/ceiling layers to cut
)
```

Heights remain relative to the host storey's elevation: this example runs
from Z = -1.25 to +0.75 m. One full-height door and its opening belong to the
basement; extra wall openings are clipped to the corresponding walls. Wall
directions can be reversed and thicknesses can differ. All wall cuts are
validated before creating the door, including alignment, length and clashes
with existing openings. `through_elements` cuts the listed floor/ceiling
layers over the rough-opening width and host-wall depth. Facades copy the
wall openings, and drawings scoped to either storey include the same door
automatically. Its plan symbol is raised above intersected-storey floor
finishes. Ordinary single-wall doors retain their height-fit validation.

A common offset can move all labels farther into the room:

```python
drawing = house.add_drawing(
    "Ground plan",
    x=6,
    y=4,
    z=1.6,
    radius=8,
    storeys=[ground],
    door_annotation_offset=0.05,
)
```

Add a section reference to a plan (coordinates are in model metres):

```python
drawing.add_cut_symbol(
    start=(1, 2), end=(8, 2), identifier="A", direction=-1,
)
# Equivalent positional ID:
# drawing.add_cut_symbol((1, 2), (8, 2), "A", direction=-1)
```

This draws a dash-dot line with a perpendicular open arrow and the same letter
at each endpoint, above the plan geometry. Looking from `start` towards `end`,
`direction=1` looks to the left and `direction=-1` (the default) to the right.
The letters stay upright. It labels an existing cut; it does not create a new
section drawing/camera automatically.

For one shared definition of the plan markers and the actual section view:

```python
aa_cut = CutDefinition(start=(4.31, -1), end=(4.31, 9), identifier="A", direction=-1)
aa_cut.add_symbol(ground_drawing)
aa_cut.add_symbol(upper_drawing)
aa_drawing = aa_cut.add_drawing(house, "aa", z=3.5, radius=8, doors_closed=True)
```

The section camera uses the cut midpoint and the same viewing direction as
the arrows. In `house_ifc.py`, `aa_cut` is defined alongside the house geometry
constants; editing it updates both plans and the AA view.
`bb_cut` defines a longitudinal section through the ridge at `HOUSE_DEPTH / 2`,
perpendicular to AA and looking towards the garden (+Y). Both cuts are marked
on the ground, upper and roof plans. Generate the section with
`python3 house_ifc.py bb` (outputs `bb.svg` and `bb.png`).

For manual control, disable the automatic labels and add selected doors with
individual offsets:

```python
drawing = house.add_drawing(
    "Ground plan", 6, 4, 1.6, 8,
    storeys=[ground],
    door_annotations=False,
)
drawing.add_door_annotation(kitchen_door, offset=0.05)
```

Room labels are deliberately manual: provide the separator centre, room
identifier, and area in square metres. The helper formats the area with two
decimal places and does not attempt to infer room boundaries:

```python
drawing.add_room_annotation(
    (4.5, 3.2),
    identifier="P.01",
    area=8.30,
)
```

Mark the building entrance with a drawing-scoped direction arrow. Rotation is
counter-clockwise in degrees: zero points right and 180 points left.

```python
drawing.add_entrance_arrow(
    (9.0, -0.5),
    rotation=180,
)
```

Add drawing-only façade insulation outside an individual wall with
`add_wall_insulation()`. It does not alter the wall or its 3D construction.
The default `side="right"` means the right side when looking from the wall's
start towards its end. Doors and windows intersecting the plan cut are left
clear. Positive extensions can close corner gaps, while negative extensions
trim the insulation before a wall end. A zero extension is automatically
resolved to 17.5 mm so perpendicular insulation strips meet:

```python
drawing.add_wall_insulation(
    wall_front,
    thickness=0.16,
    material="polystyrene",  # or "xps" / "rockwool"
    start_extension=0.16,
    end_extension=0,
)
```

For horizontal walls, the insulation endpoints may instead be specified as
absolute model X coordinates. Vertical walls accept the corresponding Y
coordinates:

```python
drawing.add_wall_insulation(
    horizontal_wall,
    thickness=0.16,
    material="polystyrene",
    start_x=1.38,
    end_x=2.30,
)
drawing.add_wall_insulation(
    vertical_wall,
    thickness=0.20,
    material="rockwool",
    start_y=3.50,
    end_y=1.75,
)
```

The two coordinates may be given in either order; they are automatically
matched to the wall's start-to-end direction, including for walls drawn
right-to-left or top-to-bottom. A coordinate and its corresponding extension
cannot be supplied together.

Polystyrene uses the existing white hexagonal hatch. XPS uses the same hatch
with the light-pink perimeter-insulation tint. Rockwool uses the conventional
batting wave and follows the wall direction. Rockwool also receives an
opening-aware boundary box matching the polystyrene outline; its batting is
inset slightly inside that box on all four sides and uses a lighter stroke. A
single thin solid outer boundary continues across each door or window opening
for all insulation materials (0.1 mm, without a heavy section outline);
the wall-side boundary remains absent to avoid duplicating opening linework.
The insulation begins directly at the finished wall face and is drawn at its
full requested thickness. It is placed behind the wall linework so the shared
boundary remains visible without introducing a geometric gap.
In elevation sections, `opening_walls=[upper_wall]` includes openings from
aligned walls on other storeys in the same `start_z`–`end_z` strip, avoiding
separate boundary lines at floor levels.

The camera is centred at `(x, y, z)`. Its square view covers `2 * radius`
metres in both X and Y, so the example cuts the model at 1.6 m and covers a
10 m by 10 m area. `png=True` additionally creates `house.png` through
Inkscape.

Pass a PDF output path (or `None` to skip PDF export) to render a vector PDF
of the finished drawing, including all legends, notes and post-processing:

```python
from pathlib import Path

drawing.render("house.svg", png=True, pdf=Path("house.pdf"))
drawing.render("house.svg", pdf=Path("house-a3.pdf"), paper="A3")
drawing.render("house.svg", pdf=Path("house.pdf"), title="Půdorys přízemí")
```

PDFs default to **A4 landscape** with **10 mm margins**. `paper` supports
`"A4"`, `"A3"`, `"A2"`, `"A1"` and `"A0"`; `orientation` is `"landscape"`
or `"portrait"`, and `margin` is in millimetres. The complete SVG is centred
on the sheet without resizing it, preserving its drawing scale and vector
linework. Oversized drawings raise an error rather than silently shrinking.
Existing PDFs are replaced only after a successful export. `title` adds a
centred, bold 4 mm heading to SVG, PNG and PDF in a compact 10 mm header. If
omitted, it uses the PDF filename without its directory or extension (or the
SVG filename when no PDF is requested). The drawing scale is appended to both
automatic and custom titles, e.g. `D1.1.5. Krov 1:100`. The drawing is moved down, not scaled;
the header is included in the paper-fit check. Print the PDF at actual size /
100%, not "fit to page".

Project PDFs can share a title block through `title_block.json` next to their
source SVGs. `build/house2/title_block.json` sets the author and investor to
Ing. Jiří Bobek, project to RD Lažánky and stage to DSP. The 85 × 64 mm block
sits 5 mm from the bottom and right sheet edges. The `chief_engineer` and
`responsible_designer` fields and the logo cell are empty for now. Drawing title
and number come from the PDF filename; scale comes from the drawing headers,
and format follows the selected paper. An empty `date` uses the export month
and year; set it to a fixed value to retain an issue date.
The shared exporter applies this to individual drawings and `DrawingSheet`
PDFs. Compact plans move to a 5 mm left margin to leave the block clear;
full-page A3 compositions keep their layout. Neither drawing scale nor the
cached source SVG changes. Projects without this file keep centred exports.

### Finding dimensions in the source

Use `drawing.add_dimension(..., highlight=True)` for a white background behind
overlapping dimension text. It defaults to `False` and also works with
`add_opening_dimension(..., highlight=True)` for opening captions.

Every drawing render writes a UTF-8, tab-separated index beside the SVG,
for example `build/house2/basement.dimensions.tsv`. Search by the exact value
shown in the drawing:

```bash
rg '^3955\t' build/house2/basement.dimensions.tsv
```

Rows include the displayed value, drawing and dimension names, a
`/path/to/house2.py:line` source location, original endpoints and offset,
unrounded length in millimetres, and the caller chain for project helpers.
Repeated values stay as separate rows, including iterations of the same loop.
Opening captions below the width are indexed separately with `label=description`.
Labels come from the final SVG, preserving Bonsai's rounding and formatting.
The index covers linear dimensions, opening dimensions and helpers built on
`add_dimension()`. Source information is captured when the dimension is
created and persists in the IFC's `BBIM_DimensionSource` property set; rebuild
older IFCs from Python to populate missing source locations. Source lines
refer to generation time; regenerate a drawing after editing its script.
A sheet's index
combines its subdrawings and retains their drawing names. Indices are replaced
on each render, including when the drawing no longer contains dimensions.

### Multiple drawings on one sheet

New-house document numbers and output paths are defined in
`project_documents.py`, independently of the order in which drawings render.
Architectural sheets use `D.1.1.2-xx`, structural sheets `D.2.3-xx`, and
services `D.1.2.2-{ZTI,ELE,VZT,VYT}-xx`. Services are grouped under
`official/SO01/D.1.2. Technologické řešení/`; situations use
`official/C. Situační výkresy/` with C.1-C.2, C.3 and C.4-01 identifiers.
`build/house2/seznam_vykresu.json` lists the current PDF/SVG paths and former names.
`python reorganize_project.py` migrates a legacy set using its cached SVGs,
updates headings and title blocks, and exports PDFs without running Blender.
It creates a ZIP backup in `/tmp` before modifying files. The old-house
generator retains its original naming scheme.

The B and ZTI reports have maintained `.md` sources beside their PDFs. Edit
the Markdown for subsequent report work. Their superseded Word originals are
kept in `archive/projekt2-obsolete-2026-11-30/`, preserving the former folder
structure; they are not synchronized automatically. That archive also contains
the unrevised A template (with the wrong project name and obsolete quantities),
the old standalone neighbour previews and the FCU sample. Its `manifest.json`
records the original paths, archive reasons and SHA-256 checksums. The current A
report has its PDF in `official/A. Průvodní list/` and Markdown under its `src`.
The electrical report has also been converted to editable Markdown beside its
drawing files. Its load inventory and phase checks can be recomputed with
`.venv-pdf/bin/python electrical_loads.py`; assumptions and manufacturer links
are in `elektro_zdroje.md`. The upper floor has a shared five-core cooker feed
for hob and oven and separate dishwasher, fridge and washing-machine feeds.
Lighting uses one protected circuit per floor: ground/entrance/stairs on L1,
upper rooms on L2 and basement on L3, each with a B10, type-A 30 mA RCBO.
The pink room routes are branches of these floor circuits; the stair-landing
light belongs to the ground circuit. The board now has 22 active circuits.
Plans and the board share their inventory and phase assignments. Remaining findings
are recorded under "Kontrola zprávy ELE" in `TODO.md`. Its original `.doc` is
archived outside `official`; the revised electrical-report PDF is generated
from the maintained Markdown source under `src` using `pdf_utils.markdown_to_pdf`.
The conversion preserves body text, tables and images, simplifies merged cells,
and removes the old page-numbered contents. ZTI uses the SVG equation under
`assets/zti-report/media/`; its original WMF is in the archive. Technical
corrections remain in `TODO.md`;
the shared report layout and generated contents still need to be finalized.

`./zip.sh` recreates `official.zip` from the entire `official` folder,
including editable sources and hidden files. It works from any current
directory. Working caches and archived documents live outside `official`
and are excluded.

Edit each report in the `src` subdirectory beside its PDF. The main heating
report's authoritative source is now
`official/SO01/D.1.2. Technologické řešení/VYT. Vytápění a chlazení/src/D.1.2.1-VYT-01. Technická zpráva.md`;
the old root `topeni.md` was archived during migration. Export reports without Blender:

```bash
.venv-pdf/bin/python pdf_utils.py 'official/SO01/D.1.2. Technologické řešení/VYT. Vytápění a chlazení/src/D.1.2.1-VYT-01. Technická zpráva.md'
.venv-pdf/bin/python pdf_utils.py 'official/SO01/D.1.2. Technologické řešení/VZT. Vzduchotechnika/src/D.1.2.1-VZT-01. Technická zpráva.md'
```

When output is omitted, `pdf_utils.py` publishes `src/report.md` to the parent
folder as `report.pdf`. Explicit output paths remain supported. Python callers
can use `project_documents.report_source_path(pdf)` and `report_pdf_path(source)`.

Heating report publishers archive non-ČSN web references in the internal root
file `topeni_zdroje.md` and omit those links from the issued Markdown/PDF. ČSN
references and local illustration links stay in the reports. The source archive
is not a project deliverable; subsequent regeneration preserves this separation.

Use `.venv-pdf/bin/python` for these exports. Recheck room volumes with
`ventilation_airflow.py` before exporting VZT after room or ceiling changes.
The simplified winter heat-loss calculation is reproducible without Blender:

```bash
.venv-pdf/bin/python heating_loss.py --pdf
.venv-pdf/bin/python -m unittest test_heating_loss
```

It reads current dimensions, insulation conductivities and thicknesses from
`house2.py`, and room footprints and actual exterior openings from `house2.ifc`.
An IFC older than the source is rejected; regenerate just one drawing first.
The calculation writes `D.1.2.1-VYT-02. Zjednodušený výpočet tepelné ztráty.md`
and, with `--pdf`, its PDF in the VYT folder. Detailed results, input hashes and
room/component budgets are in `cache/heating_loss.json`. Room surface allocation
uses a grid of at most 100 mm for the spaces between clear floor polygons; the
whole-envelope totals are independent of that allocation and are checked exactly.
The main report's summary in the main VYT Markdown source must be updated when the calculation changes,
then published with the export above. This is an approximate winter sizing check;
cooling loads are screened in VYT-04 and hydraulic/control coordination is in VYT-05.
Quiet-speed outputs and heat transfer to rooms without emitters remain stated
selection assumptions; annual energy follows the PENB.

The follow-up winter-system check uses the confirmed higher hot-water draw of
300 litres/day mixed to 40 °C:

```bash
.venv-pdf/bin/python heating_checks.py --pdf
.venv-pdf/bin/python -m unittest test_heating_checks
```

It verifies the existing heat-loss input hashes, applies the explicit design
conductivity sensitivity (wool +7%, EPS +3%), and writes the VYT-03 Markdown/PDF
and `cache/heating_checks.json`. It checks daily heating/DHW budgets, constant-water
space-heating bivalence, necessary hall heat transfer, FCU limits, preliminary
hydraulic routes, volumes and the actual hydrobox/tank clearance. Its report
distinguishes manufacturer ratings, estimates and unresolved commissioning or
supplier confirmations. It does not reposition equipment or regenerate plans.

The coordinated six-branch design and editable hydraulic schematic are generated without Blender:

```bash
.venv-pdf/bin/python heating_checks.py --pdf
.venv-pdf/bin/python cooling_estimate.py --pdf
.venv-pdf/bin/python heating_design.py --pdf
.venv-pdf/bin/python -m unittest test_heating_design test_heating_equipment
```

`heating_design.py` writes VYT-05 Markdown/PDF, its editable diagram under the VYT
`src` directory, and `cache/heating_design.json`. It checks the six initial branch
flows against the source range and pump head, including the selected ESBE valve.
It also specifies control interfaces, reserved-current load priorities, DHW settings
and product-independent window/shading requirements. Uw and street-window
acoustics retain numerical limits; external shading is required on every window.
Glass g and combined gtot have no acceptance limit. The cooling screen uses
nonbinding assumptions g = 0.60, glass fraction 0.75 and shading factor 0.35,
with sensitivity cases. Heating assumes 20 °C except the bathroom at 25 °C. Maximum normal-operation Mitsubishi noise is now documented by
manufacturer-supplied BWP record 3229, preserved under `manufacturer_data/`;
individual cold/cooling/defrost noise curves are not supplied. The issued report specifies Quantum delivery requirements rather than an open
manufacturer-confirmation task. `TANK_DESIGN` in `heating_equipment.py` holds the
pressure/volume/thermal limits shared by both checks; expansion uses the 30-litre
coil-volume ceiling directly. Unpublished catalogue properties and analogous
Hu.Ray data remain documented internally in `topeni_zdroje.md`, without being
represented as manufacturer-certified measurements. Normal commissioning tests
and the PENB handover remain in the issued specification. Regenerate VYT-03 and VYT-04 before VYT-05.

Set `house.add_drawing(..., scale=200)` to render a drawing at 1:200;
the default denominator is 100. Sheet composition preserves that scale and
the physical text sizes and line widths.

```python
sheet = DrawingSheet(paper="A3", orientation="portrait")
sheet.add(roof, x=0.5, y=0.25, title="D1.1.5. Krov", crop=False)
sheet.add(roof_xx, x=0.25, y=0.64, title="Řez XX", tables=False)
sheet.add(roof_yy, x=0.74, y=0.75, title="Řez YY", tables=False)
sheet.add(roof_zz, x=0.25, y=0.87, title="Řez ZZ", tables=False)
sheet.render("roof.svg", pdf=PDF_KROV)
```

Each `x`, `y` is the drawing's centre as a fraction of the **whole page**:
`0` is left/top and `1` right/bottom. Placement is manual; overlaps are allowed.
There is no automatic layout, resizing or fitting. Drawings crossing the sheet
margins produce an error. Constructor defaults are A4 landscape, 10 mm margins
and 2 mm cropping padding; the roof sheet explicitly uses A3 portrait.

`crop=True` (the default) trims empty camera space around the actual SVG
geometry, text and markers, moving the title next to the cropped diagram.
The original viewport clipping is retained so cropping cannot reveal geometry
outside the camera frame.
`crop=False` preserves the entire original viewport: an A4-sized main drawing
centred at `(0.5, 0.25)` retains its previous position in the top half of A3.
Neither option changes scale, line widths or text sizes. `title` defaults to
the drawing name; its actual scale is appended as for standalone drawings.

`tables=False` hides the right-side panel but retains all timber colors and
hatches. Schedules and document links on the original drawing objects remain
unchanged. This option is also available on `drawing.render(...)` for standalone
exports. Sheet SVGs remain vector drawings, with separately scoped styles,
marker/pattern IDs and references for each view. `house.write(...)` must precede
rendering, just as with standalone drawings. Old separate-cut PDF files are not
automatically deleted.

Every SVG-based PDF export also saves the complete editable paper sheet in
`src/` inside the PDF's folder, with the same basename. For example,
`official/SO01/D.1.1. Architektonicko-stavební řešení/D.1.1.2-02. Půdorys 1.NP.pdf`
has source `official/SO01/D.1.1. Architektonicko-stavební řešení/src/D.1.1.2-02. Půdorys 1.NP.svg`.
This version includes the paper size, drawing placement and title block used
for the PDF. Original working SVGs and drawing caches keep their existing
paths. Relative resource links are adjusted for the new source location.
The same convention applies to the cadastral and neighbour-comparison sheets.
To export an edited source without rerendering the model, run
`inkscape 'path/to/src/Drawing.svg' --export-type=pdf --export-area-page --export-filename='path/to/Drawing.pdf'`.
Generating that drawing again replaces its saved SVG and PDF.

### Drainage schematic

Run `python3 house_ifc.py kanal_ground` for the ground-floor drainage plan.
It initially includes only the ground-floor model, without the architectural
plan's manually added dimensions, legends or notes. The outputs are
`kanal_ground.svg` and the path specified by `PDF_KANAL_GROUND`, currently
`projekt/D1.5. Zdravotechnické instalace/D1.5.2. Kanalizace - Půdorys 1.NP.pdf`.

Run `python3 house_ifc.py kanal` to create the annotation-only drawing
`kanal.svg` and `projekt/D1.5. Zdravotechnické instalace/D1.5.1. Kanalizace.pdf`.
It uses `storeys=[]`, so no house plans or other model geometry are shown.
Its seven horizontal reference lines use the finished ground-floor surface
as height zero: ground-floor surface and basement foundation-slab top; MIAKO bottom,
MIAKO top and upper-floor surface; plasterboard bottom and roof-tile top.
The last two are measured at `DRAINAGE_STACK_X, DRAINAGE_STACK_Y` using
`roof.layer_vertical_extent(material, x=..., y=...)`, which intersects the
actual clipped roof/ceiling solids, including any openings. Horizontal
positions are schematic; vertical coordinates retain the model's heights.

Draw simple washbasin (`umyvadlo`) and kitchen sink (`dřez`) symbols with:

```python
drawing.add_basin(x=2, z=0.65)
drawing.add_sink(x=4, z=0.65, width=0.8, height=0.25)
drawing.add_toilet(x=6, z=0.2)
```

`x` is the bowl's horizontal centre, and `z` its bottom. The washbasin has a
rounded bowl; the sink is rectangular. Both have a horizontal rim and a
short central outlet below the bowl. Dimensions use metres: default width
0.60, bowl height 0.20 and `outlet_length=0.10` (set to 0 to omit the outlet).
The rounded bowl is a half-ellipse; `height=width/2` makes it a semicircle.
These are unfilled, thin black native linework icons, scoped to the drawing,
not physical IFC fixtures. All sanitary helpers add a centred identifier
above the symbol: `Umyvadlo`, `Dřez`, `WC`, `Sprcha`, `Pračka` or `Odvětrání`,
according to type.
Override it with `identifier="U1"`, for example:

```python
drawing.add_basin(x=2, z=0.65, identifier="U1")
```

Identifiers use the symbol color, selectable 2.5 mm text and a text centre
3 printed mm above the icon's top (including the toilet rim), independent
of drawing scale. `name` remains the internal IFC annotation name, not the
visible identifier. Actual drainage pipes are added with `add_line()`.
In the plan-based `kanal` schematic, `z` maps to the vertical page coordinate
(model Y); the helpers also support axis-aligned elevations.

`add_toilet()` uses the same coordinates and a rounded bowl with a thin,
closed rim (two horizontal lines). Default bowl dimensions are 0.40 m wide
and 0.20 m high, with `rim_thickness=0.025` above the bowl. There is no outlet
stub by default (`outlet_length=0`); draw the waste pipe separately. Width,
height, rim thickness, outlet length, color and name are configurable.

For a shower tray, use `drawing.add_shower(x=7, z=0.2)`. It draws only a
0.90 m wide, 0.30 m high rectangle. **Its coordinates specify the bottom-left
corner, not the centre.** Optional `width`, `height`, `color` and `name`
parameters work as for the other icons. There is no rim or outlet stub.

Use `drawing.add_washing_machine_connection(x=4, z=0.6)` for a washing-machine
wall waste connector, **not the machine itself**. It is a 0.16 m wide,
0.24 m high upright rectangle with a small circular socket inside. X is the
horizontal centre and Z the bottom; the socket centre is at
`(x, z + 2*height/3)`. `width`, `height`, `color`, `identifier` (default
`"Pračka"`) and `name` are configurable. Connect pipes separately with
`add_line()`; the helper creates no physical plumbing.

`drawing.add_roof_vent(x=0, z=6.5)` draws an upward-pointing outlined triangle
labelled `"Odvětrání"`. X is its horizontal centre and Z its bottom edge,
where the separately drawn vent pipe connects. Default width is 0.40 m and
height 0.20 m; `width`, `height`, `color`, `identifier` and `name` can be
overridden. It adds no physical roof-vent geometry.

### PDFs from Markdown

Use the independent Markdown helper, also re-exported by `ifc_utils`:

```python
from pathlib import Path
from pdf_utils import markdown_to_pdf

markdown_to_pdf(source=Path("skladby.md"), output=Path("skladby.pdf"))
markdown_to_pdf("checklist.md", "checklist.pdf", paper="A3", orientation="landscape")
```

The default is **A4 portrait**, with **20 mm margins**, page numbers, readable
DejaVu fonts and selectable Czech text. Headings, lists, tables (with repeated
headers), fenced code and local images are supported. Image paths resolve
relative to the Markdown file. Raw HTML is escaped and remote resources are
not downloaded. Existing PDFs are replaced only after a successful export.
`margin` is configurable in millimetres; paper sizes A4 through A0 are available.

The helper uses `markdown-it-py` and WeasyPrint, listed in `requirements.txt`.
WeasyPrint also needs system Pango libraries; see its
[installation instructions](https://doc.courtbouillon.org/weasyprint/stable/first_steps.html).
These system libraries are already available on this machine. Dependencies
for this helper have been installed in the isolated `.venv-pdf` environment:

```bash
.venv-pdf/bin/python pdf_utils.py skladby.md skladby.pdf
```

For a fresh environment:

```bash
python3 -m venv --system-site-packages .venv-pdf
.venv-pdf/bin/python -m pip install -r requirements.txt
```

Generate the west exterior elevation from the lower-roof end with
`python3 house_ifc.py pohled_zapad`. It looks from +X towards -X, includes both
storeys and all roof layers (without foundations or plan annotations), and
saves `pohled_zapad.svg` and the PDF configured by `PDF_POHLED_ZAPAD`.
For the opposite, east elevation from the high-roof end, use
`python3 house_ifc.py pohled_vychod`. It looks from -X towards +X with the
same storeys and annotation settings, saving `pohled_vychod.svg` and
`PDF_POHLED_VYCHOD` ("Pohled - Východ").
For the street elevation, use `python3 house_ifc.py pohled_ulice`.
The camera looks from negative Y towards positive Y, with both storeys and all
roof layers (including eave siding), without foundations or plan annotations.
It saves `pohled_ulice.svg` and `PDF_POHLED_ULICE` ("Pohled - Ulice").
For the opposite, garden-side elevation, use `python3 house_ifc.py pohled_zahrada`.
It looks from positive Y towards negative Y with the same storey and annotation
settings, saving `pohled_zahrada.svg` and `PDF_POHLED_ZAHRADA` ("Pohled - Zahrada").
The garden elevation excludes only the concealed upper ring beam hosted on
`wall_back1_u` and its reinforcing bars. This avoids an OpenCascade projected
edge leaking between the dormer-window sills; it is a per-drawing visibility
workaround, not a general hidden-line repair or a geometry change. The beam
remains in the IFC, sections and other drawings. Use
`drawing.exclude_element(element)` for explicit per-drawing exclusions;
existing 3D-only exclusions are preserved, and parts are excluded separately.

`add_facade()` creates the street finish; `add_facade("garden")` creates the
garden finish. Both use two full-height IFC coverings, white on the high
part and `Wood siding` on the low part, meeting at `FACADE_MATERIAL_SPLIT_X`.
All exterior wall finishes are contained in the artificial `Facades` storey
(`facade_storey`) so they can be toggled together in a 3D viewer. This includes
the basement finishes, dormer sides and west closure finish. Their geometry
and openings remain anchored to the original walls. Drawings continue to
include each finish with its host wall's physical storey; explicit per-element
exclusions still apply. Roof-edge siding keeps its separate roof-layer storeys.
Each wooden covering is one four-point profile whose top follows
`transverse_roof` at `RAFTER_Z_OFFSET`, from its higher inner end to its
lower west end. Its height updates with the transverse support positions.
The garden's white covering is one stepped polygon raised at the dormer,
not separate touching panels, so there is no horizontal joint to mask.
`add_dormer_side_facades()` adds the white east/west dormer cheeks, returned
as `dormer_side_facades`. Both use `FACADE_THICKNESS` outside the side-wall
insulation, from the main roof's tile top to the dormer-rafter underside.
Their ridge-side ends follow the intersection of those two planes. The
garden facade's raised part overlaps these corner finishes by 1 mm.
Thickness is `FACADE_THICKNESS`, immediately outside the respective street
polystyrene/garden rockwool insulation. Tops meet the respective rafter
undersides. Ground and dormer openings are cut automatically, including the
door crossing the material change. Results are `street_facade` and `garden_facade`.
All facade insulation uses one `FACADE_INSULATION_THICKNESS = 0.20` setting,
for both EPS and mineral wool. Insulation materials remain unchanged.
The outer X limits are `-FACADE_INSULATION_THICKNESS - FACADE_THICKNESS + 0.001`
and `HOUSE_WIDTH + FACADE_INSULATION_THICKNESS + FACADE_THICKNESS - 0.001`,
staggering the perpendicular corner joints by 1 mm. Panels span the
storey/construction joints rather than introducing horizontal finish seams.
`add_facade("east")` creates one white gabled covering, returned as
`east_facade`. It extends from
`-FACADE_INSULATION_THICKNESS - FACADE_THICKNESS + 0.001` to
`HOUSE_DEPTH + FACADE_INSULATION_THICKNESS + FACADE_THICKNESS - 0.001` along Y,
directly outside the end-wall insulation, up to both high-rafter undersides.
Door/window openings from both storeys are cut automatically.
`east_upper_windows` contains the two centred `wall_1_u` windows, configured
by `EAST_UPPER_WINDOW_*` beside that wall. Each is 1 m wide, with a 1 m clear
gap. Their sill and head are 1.0 m and 2.375 m above `UPPER_FLOOR_START`
(excluding floor finishes), giving a 1.375 m opening height. The upper ring
beam and east facade inherit the openings; P.02's window area totals 2.75 m².
`add_facade("west")` returns one white rectangular covering (`west_facade`)
outside wall 4's insulation, using the same Y limits as the east facade.
It starts at ground-storey Z=0 and ends at the transverse wall-plate underside,
covering the ring beam while preserving the ground-floor window opening.

`House.add_facade_layer(..., outline=[(along, height), ...])` supports such
continuous profiles in general. Outline coordinates are relative to the
covering's start and bottom and must fit inside its length/height bounds;
omitting `outline` preserves the existing rectangular behavior. IFC voids,
host-wall clipping and X mirroring apply to either shape.

Projected roof tiles use the `roof-tiles` SVG pattern: vivid terracotta red
background (`#e46b55`), thin darker red (`#b33425`) side joints and curved course edges.
The roof trim and ridge-tile symbols use the same colours in `plan.css`;
`ROOF_TILE_COLOR` sets the tiles and trim in the house2 3D model. Projected facade siding
uses the `wood-siding` pattern with a warm timber-brown background. Change the
background `<rect fill="...">` in either pattern in `drawings/assets/patterns.svg`
to tune its view color; the render passes preserve it while scaling/projecting
the pattern. Exposed tile edges use that same color as a solid fill, without
the top-face tile pattern. The source path's `stroke` sets the pattern outline
colour, including PDF exports. Section-cut colours are controlled in `plan.css`. Tile width is
`ROOF_TILE_PATTERN_WIDTH` (initially 300 mm); course length follows
`TILE_BATTEN_SPACING` (320 mm along the slope). `RoofLayer.set_tile_pattern()`
persists these dimensions in `BBIM_RoofTilePattern`, without changing the 3D
slab. The render pass in `roof_tile_patterns.py` maps the pattern through each
exported roof layer's frame into the drawing, so main, dormer and lower roofs
have independently foreshortened courses. Pattern anchoring is shared by
adjoining pieces on the same plane and works with X mirroring and any drawing
scale. The glyph and 0.06 mm printed stroke are defined in
`drawings/assets/patterns.svg`. Fixed-width stroke outlines are baked before
the pattern transform, so SVG, raster and PDF backends keep the same line
weight even for the shallow dormer (rather than relying on vector-effect).
Hatching uses Bonsai's existing visible `GlobalId` surface paths and a clip
from the actual top-face triangles, not convex hulls or replacement fills.
Bonsai can merge touching regions of the same material even across different
roof slopes and give the combined region only one product identifier. The
pass resolves the nearest roof faces in projected depth, so a merged main/
dormer region still gets separate patterns; tile edge faces also mask hatches.
Openings and depth order stay intact. Undersides, edge-on roofs, thin tile
edges and native projection linework are not hatched; section cuts remain red.
This projected pattern is added by the Python render pass (including PDF/PNG
export), not by creating individual 3D tiles or changing their 3D appearance.

A basic side elevation uses the same persisted drawing interface.  Place the
camera outside the building and point ``direction`` toward it:

```python
elevation = house.add_drawing(
    "South elevation",
    x=6,
    y=-1,
    z=3.5,
    radius=8,
    view="elevation",
    direction=(0, 1, 0),
    storeys=[ground, upper],
)
house.write("south.ifc")
elevation.render("south.svg", png=True, png_dpi=600)
```

Elevation directions must currently be horizontal. Elevations project the
existing 3D model bodies and deliberately omit plan-only annotations such as
door dimensions, room labels, and stair tread symbols. Furniture labels remain
automatic in plan drawings but are opt-in for elevations:

```python
stove = ground.furniture("Kamna", ...)
elevation.add_furniture_label(stove)
```

In `house2.py`, AA, BB and CC request every registered furniture and equipment
label. The exporter retains labels for objects with visible geometry, faces them
towards the section camera and uses the shared light-blue furniture text style.

Axis-aligned exterior elevations can have a drawing-only terrain overlay:

```python
elevation.add_terrain(
    profile=[(-2, 417.0), (5, 417.0), (HOUSE_WIDTH + 2, 416.8)],
    earth_to_z=earth_to_z,
    hatch="earth", hatch_depth=0.4, line_width=0.35,
)
```

Profile positions are global X for views looking along Y, or global Y for
views looking along X. Heights use model Z unless `earth_to_z` is supplied;
that callable converts above-sea-level heights once when adding the profile.
Points must be ordered horizontally; consecutive points with the same
horizontal position and different heights create a vertical terrain step.
Hatch depth is in model metres and line
width in printed millimetres. Terrain masks building geometry below the
profile while dimensions and annotations remain visible.
For distant terrain, `background=True, opacity=0.2` draws a pale
profile and hatch behind the model without masking it. In `house2.py`,
`STREET_BACKGROUND_TERRAIN_BELOW_STAIRS` sets the distance below the lowest
entrance step for both faint wall bases and their background earth profiles.
The normal terrain profile remains the foreground mask. Terrain adds no 3D earth
solid and affects only the drawing receiving the call. Include the basement
storey to show exposed walls when lowering the profile. In `house_ifc.py`, edit
`TERRAIN_PROFILES` to tune each of the four exterior views independently.

Each selected label faces the elevation camera, is centred on the projected
object, and is omitted when that object has no visible SVG geometry.

A stylised ridge-tile section can be attached to an elevation without adding
3D roof geometry. The supplied world point is the underside crown of the cap;
the intersection of the two roof outer faces is therefore a useful anchor:

```python
drawing.add_ridge_tile(
    ridge,
    width=0.40,
    rise=0.12,
    thickness=0.025,
)
```

The curved, terracotta-filled annotation is scoped to that drawing and stays
attached to the model when its camera or scale changes.

## Coordination situation

The shading-clearance diagram is generated independently of Bonsai with:

```sh
.venv-pdf/bin/python cadastral_shading.py
```

It writes `build/house2/zastineni.svg` and
`official/C. Situační výkresy/C.4-01. Posouzení odstupového úhlu stínění.pdf`.
`.venv-pdf/bin/python house2.py zastineni` selects the same drawing through the house generator.
The A3 landscape cadastral plan at 1:250 follows the current
`survey_points.HOUSE_PLACEMENT`. The house has a thick black outline. The
viewing half-plane faces the house, perpendicular to the measured neighbour
façade; excluding 25° along each façade direction leaves one continuous 130°
sector. The current control-point coordinates, floor elevation and maximum
vertical roof/chimney viewing angles appear beside the diagram. Roof and
chimney geometry is read from the live arithmetic inputs in `house2.py`,
including the pitched roof and the 400 mm chimney top, with edge-interior
maxima checked analytically. The supplied compliance note is included verbatim.
If the current geometry reaches 45°, generation stops rather than publishing
that note with an inconsistent result. The shared project title block is included.

The companion C.1-C.2 sheet is generated with:

```sh
.venv-pdf/bin/python cadastral_overview.py
```

It writes `build/house2/situace_prehled.svg` and
`official/C. Situační výkresy/C.1-C.2. Přehledová a katastrální situace.pdf`.
The A3 landscape sheet places `lokalizace.jpg` on the left and a north-up
cadastral map at 1:1000 on the right. Parcels 105, 106/1 and 103/2 are
highlighted, with an arrow labelled **Zájmové území**. The proposed house,
existing utility networks, NN supply from the pillar at survey point 14,
and the existing entrances are also shown. The map uses the frame and centre
saved in `build/house2/situace.svg`; detailed surfaces, levels and setbacks are
shown on C.3. The shared project title block
is included. `--image`, `--source-map`, `--cadastre`, `--output` and `--pdf`
override the default inputs and outputs.

`cadastral_situation.py` draws the cadastral neighbourhood around the surveyed
points, independently of the IFC model and Bonsai. The default outputs are
`build/house2/situace.svg` and
`official/C. Situační výkresy/C.3. Koordinační situační výkres.pdf`.

Install the mapping dependencies from `requirements-situation.txt` in your
Python environment. In the existing PDF environment, regenerate with:

```sh
.venv-pdf/bin/python cadastral_situation.py
```

The A3 landscape sheet uses scale 1:200 and covers 61.2 × 51.4 m, centred on
the investor's parcels 105, 106/1 and 103/2. Distant survey points are clipped
to this local viewport; the wider context stays on C.1-C.2. `--cadastre`,
`--points`, `--output` and `--pdf` override the input and output paths.
The existing grey sewer network is stored in `situation_sewer.json` in S-JTSK
coordinates. It was extracted from the reference situation's vector strokes,
using the same cadastral registration as the ČOV route. Regeneration reads
this saved data directly; the original PDF is only needed to repeat extraction
with `.venv-pdf/bin/python extract_sewer_network.py`. The extractor checks the
source PDF fingerprint before using reviewed vector groups. The original
legend identifies this network as existing municipal combined sewerage;
the blue proposed ČOV connection is a separate route.
In C.3 the existing network is labelled “Dešťová kanalizace, město Blansko”
as specified by the investor. The proposed house–ČOV–sewer connection is
shown in brown, using the same coordinates as `cov_route.py` and the
longitudinal profile, with RŠ1/RŠ2 and the terminal connection marked.
`site_plan_annotations.py` reads facade dimensions, floor datum, roof/chimney
heights and design terrain levels directly from the current arithmetic model
inputs. It adds facade corner coordinates, footprint dimensions, minimum
setbacks to cadastral boundaries and clearance to the surveyed retaining wall.
The neighbour dimensions include the clearance at the garden corner and at
the street corner B. Survey points 142 and 143 identify the cadastral edge
of forest parcel 806/16 used for the forest distance.
The existing building is marked for removal under its separate permit. The
site/working boundary stays within the three owned parcels, the entrances are
retained, and the NN connection from point 14 is schematic. The ČOV and rainwater
design are explicitly deferred. PBŘ and PENB are externally assigned; fire zones
will be coordinated from the separately supplied PBŘ rather than invented here.

Parcel boundaries, parcel labels, building footprints and house numbers come
from the SHP/DBF layers in `katastr/679453`. Additional cadastral linework is
grey; survey points are blue, with small pink Bpv elevations (e.g. `415.13` m)
at half the parcel-label font size. Nearby labels are offset to avoid overlaps.
The survey polylines supply the placement and
surface boundaries without being drawn as a separate dashed overlay.
Point **294** in `points.txt` marks the neighbour's house č.p. 41 on parcel 107:
its plan position is derived from the midpoint of the building's shared edge
with sidewalk parcel 343/146, offset 0.5 m into the building. Its user-supplied
elevation is 422.87 m Bpv (Y 588818.533, X 1144315.368).
The project title block uses `build/house2/title_block.json`.

Parcel-label arrows (code 1033) from `PARCELY_KN_B` and their additional line
segments (1032) from `PARCELY_KN_L` are rendered in black. Arrow geometry,
3 m × `MERITKO` size and `ROTACE` follow the
[ČÚZK QGIS styles and symbol set](https://services.cuzk.gov.cz/shp/ku/QGIS-plugin/QGIS_verze-3.x/).
Parcel labels retain their stored `VZ_BOD` alignment and `ROTACE`, adjusted for
the north-up map frame, so off-parcel numbers remain associated with their arrows.

The house's red outline and light red fill use `survey_points.HOUSE_PLACEMENT`, shared with the
old-house `points` drawing (currently 9.17 × 9.42 m). Its position and rotation
come from the same fitted `street`/`neighbour` axes and are transformed through
S-JTSK into the north-up map. Edit that one placement definition to move the
box in both drawings.
A red ridge line joins the midpoints of the house's two shorter edges, dividing
the shorter dimension into equal halves.

A light blue band, labelled **Zpevněné plochy**, follows the measured `street` polyline
on its south side. Its inner edge runs straight between a 5.5 m perpendicular
offset at the southwest neighbour-side boundary and a 7 m offset at the northeast
stone-wall-side boundary. It is clipped to the enclosure made by the street,
the pink `neighbour` polyline and the green stone-wall polyline (which may also
be named `garden_wall`). Their first and last segments are extended to find
the intersections; intermediate measured bends are preserved. The enclosure
containing the house centre is used, excluding remote intersections of the
extended lines. `STREET_BAND_SOUTHWEST_WIDTH` and `STREET_BAND_WIDTH` control the
two end widths in metres.
The rest of this enclosure is light green, labelled **Trávník**, clipped to the
union of parcels **105** and **106/1** (`LAWN_PARCEL_NUMBERS`). Both surface
fills exclude the proposed house footprint, which retains its light red fill.
The remaining parts of cadastral parcels **106/1** and **103/2**, excluding the house, paving
and lawn, is light brown and labelled **Zahrada**. Its boundary comes directly
from the parcel polygons; `GARDEN_PARCEL_NUMBERS` selects the parcels.
The line from survey point **1** to the nearest house corner divides the paving;
the smaller part beside the lawn is also grass. This divider follows changes to
the survey point and the house placement automatically.
Both shared boundaries of the paved and lawn polygons are drawn as bold dark
magenta lines, labelled **Drátěný plot** in the legend. The fence geometry is derived from
the planned surface division before parcel clipping of the lawn;
`FENCE_LINE_WIDTH` sets its paper thickness.
The street-side fence is black and labelled **Zděné oplocení z cihel ztraceného
bednění. Výška 120cm**. It has a 4 m opening at
each end, measured along the surveyed street polyline. Change
`STREET_FENCE_END_GAP` to adjust both openings.
The original green survey polyline is drawn as a thick green line, labelled
**Stávající opěrná stěna**. Its measured segments are drawn without extending
the ends; the colour and thickness use `RETAINING_WALL_COLOR` and
`RETAINING_WALL_LINE_WIDTH`.
A dark magenta wire-fence segment connects point 1 at the street to the first
measured point of the retaining wall.

Two 5 m cars use `drawings/assets/car-top.svg`, with dimensions stored on the
asset's SVG root. Their axes pass through the centres of the street-side fence
openings. The neighbour-side car is perpendicular to the measured street;
the other is parallel to the magenta fence from point 1 to the house.
Both cars sit fully inside the paved area, with `CAR_STREET_CLEARANCE` (200 mm)
between the car envelope and the street edge. The asset is embedded in the map
so the exported SVG and PDF do not depend on external image links.
Cars have fully transparent interiors and opaque dark outlines. The map uses
`CAR_LINE_WIDTH` (0.12 mm on paper) for consistent visibility over all backgrounds.

**Geographic north is at the top.** The script reads the dataset's `.prj`
and uses PROJ to calculate north at the survey centre, correcting the roughly
6.09° difference from S-JTSK grid north. A rigid rotation preserves the original
plan distances and drawing scale. The SVG embeds the coordinate frame, extent,
scale and survey points in its `situation-data` metadata.

## Pick positions on the map

The water routes on the situation map are stored separately in
`situation_water.json`: **1 → 2**, branching at **2** to **19 → 20** and
**6 → 7**. These are the S-JTSK positions captured in the picker, so later
changes to `selected_points.json` do not move the water lines. They are drawn
in blue with a junction at point 2 and a **Vodovod** legend sample.
The replacement branch **2 → 19 → 20** is listed in `adjusted_routes`, drawn
in light blue and labelled **Vodovod - tato část vedení bude upravena**.
Edit the saved coordinates or route ID sequences in `situation_water.json`
and regenerate with `.venv-pdf/bin/python cadastral_situation.py`.

The gas line uses picked points **8 → 9 → 10 → 11 → 12 → 13 → 14 → 15**,
saved in `situation_gas.json`. It is drawn in gold with a **Plynovod** legend
sample, independently of the water routes and later picker selections.

The overhead communications route uses picked points **16 → 17 → 18**,
saved in `situation_cetin.json`. It is drawn as an orange dash-dot line with
the matching legend **Nadzemní sdělovací vedení, CETIN**.

Electrical routes are read directly from `katastr/139202/VYJ-ELE/Elektro.dgn`
using `ezdgn` (included in `requirements-situation.txt`). Active NN routes
on levels 21 and 22 retain their native S-JTSK metre coordinates. Underground
routes are solid red and overhead routes dashed red, with separate legend
samples. Decommissioned routes and equipment symbols are excluded. Layer and
line-style definitions are supplied in `katastr/139202/DATA-INFO/data_info_ele.pdf`.

Open the existing situation map in a small desktop window:

```sh
.venv-pdf/bin/python pick_points.py
```

The app rasterizes `build/house2/situace.svg` once using Inkscape. It opens the map
area without regenerating drawings or running Bonsai. It needs Pillow and
Python's Tkinter (already available in the current PDF environment).

- Click an empty place to add a numbered **×**; click an existing marker to select it.
- Arrow keys move the selected point by **10 cm** in the displayed map directions.
  Hold **Shift** for 1 m or **Ctrl** for 1 cm.
- Use the mouse wheel to zoom around the pointer, and drag with the right or
  middle button to pan. **Fit map** restores the full view.
- **Tab** selects the next point. **Delete** or **Backspace** removes the selected
  point. **Ctrl+Z** or **Undo** reverses the last edit.
- **Done**, **Escape**, or closing the window finishes.

Every edit atomically saves `selected_points.json` and prints coordinates to
the terminal. Reopening loads that selection. Use `--output another.json` for a
separate set, or `--map path/to/map.svg` to open another situation SVG containing
coordinate metadata.

Each saved point contains `id`, local map `x`/`y`, positive **S-JTSK `Y`/`X`**
in metres, and `Z: null` for an unspecified elevation. Survey coordinates are
authoritative when reloading, so regenerated map extents or orientations do not
move the selected positions. The app edits its selection file; `points.txt`
continues to supply the background survey.

## Survey points

`python3 house_ifc.py points` reads `points.txt` and creates a top-down point
drawing: `points.svg`, `points.png`, and `projekt/Zaměření pozemku.pdf`.
The standalone command `python3 survey_points.py` creates the same outputs
without building the house model or running Bonsai.

Input rows use **point ID, Y, X, Z, optional note**, in S-JTSK/Bpv metres.
The original geodet header is optional. Blank lines separate groups; start a
group with a color such as `#ff0000` to join its points in file order:

```text
#ff0000
10 588808.00 1144310.00 418.00 B
1 588802.23 1144303.39 415.73 other

2 588802.24 1144303.40 415.74 B
```

Here points 10 and 1 are connected in red, while point 2 is unconnected.
Each blank line resets the color. Colors may be hex values or names such as
`#red`. Groups with no color (or only one point) have no connecting line.
Add `, closed` to a color header (e.g. `#ff0000, closed`) to connect the last
point back to the first. Without it the polyline stays open. Blank lines also
reset this option.
Name a polyline by appending `: name`, e.g. `#0000ff: street` or
`#ff0000, closed: boundary`. Names are case-sensitive and must be unique.
`named_survey_groups(read_survey_groups(path))` returns a map from names to
their groups. Blank lines reset the name as well as the style.
Notes are preserved for reference and do not affect connections or ordering.
Repeat a point's complete row in another group to use it in multiple polylines.
Every occurrence stays in its group's path, while its cross, height label and
SVG point record are drawn only once. Repeated IDs must have the same Y/X/Z
coordinates; conflicting rows report both line numbers. Unique points keep
their first-occurrence order and the first row's note for their label/tooltip.
The drawing preserves each measured position, using small crosses and height
labels directly below the crosses, in light blue and without leader lines.
Hovering over a cross in the SVG reveals its ID, original coordinates and note,
and hovering over a polyline shows its color and ordered point IDs. Add `--point-ids` to either
command to print IDs too. All points are retained, including points describing
structures; no terrain surface or property boundary is inferred from them.

When a `street` polyline exists, its unique points define a best-fit straight
line by orthogonal least squares (minimum sum of squared perpendicular
distances). The drawing rotates to put that line on the x axis, with the
origin at the street points' centroid. The view is reversed by 180° to place
the street below the land, matching the house plans. Positive x points toward
grid west (grid south for a vertical line), regardless of vertex order. All groups,
crosses and the grid-north arrow rotate together; heights and plan distances
stay unchanged. A street needs at least two distinct plan positions and a
unique fitted direction. The rotation and RMS distance from the line are
printed in the terminal.

Without `street`, the plot uses local grid-east/grid-north axes,
`east = Y0-Y`, `north = X0-X`, as before. The origin and scale bar are printed.
`SurveyFrame` stores the origin and x-axis angle (`rotation_radians`), and
provides an inverse mapping for later placement work. Grid north follows
S-JTSK, not geographic north.
Original coordinates and notes are also embedded in the SVG's `survey-data`
metadata. House coordinates and X mirroring do not affect this drawing.

PDF defaults to A4 landscape and chooses a scale that fits (currently 1:500).
For a larger copy, run
`python3 survey_points.py --paper A3 --scale 250`.

The two drawing commands also place an **11.6 × 8.4 m rectangular house**.
Edit `HOUSE_PLACEMENT` in `survey_points.py` to move or rotate it:

```python
HOUSE_PLACEMENT = SurveyHouse(center=(-8.0, 7.0), angle_degrees=0.0)
```

Placement origin `(0, 0)` is the intersection of the best-fit `street` and
`neighbour` lines. Positive x runs right along the street; positive y follows
the neighbour line upward. Both are measured in metres along their respective
lines. They form an oblique basis: a center `(x, y)` is the origin plus
`x * unit_street + y * unit_neighbour`. It is **not** a perpendicular offset
from either line. The house stays a true rectangle, with its 11.6 m side along
the street at zero rotation. Positive angles rotate it counterclockwise about
its center. The drawing grid remains Cartesian, with its origin moved to the
intersection; short x/y arrows show the oblique placement axes.

For a one-off placement without editing the configuration, use:

```bash
python3 survey_points.py --house-center -8 7 --house-angle 10
```

Use `--no-house` to omit the rectangle. Python callers can pass
`house=SurveyHouse(...)` to `render_survey_points`; its default `None` omits the
overlay. Placement requires both named lines and rejects parallel fitted
lines. SVG metadata includes the oblique directions, center, rotation, and
rectangle corners in drawing and original survey coordinates.
The terminal also prints the shortest perpendicular distance from the rotated
house rectangle to each infinite fitted line, in metres. A line that crosses
or touches the rectangle has distance zero. These are actual perpendicular
gaps, rather than distances measured along the oblique placement axes.
With a green (`#00ff00`) survey polyline, both drawing commands also print
the shortest house-to-green-line distance, the measured segment's point IDs,
and the closest point on each object. The house point is reported in both
street/neighbour placement coordinates and original S-JTSK Y/X coordinates.
This calculation follows the finite surveyed segments, including bends; it
can find a closest point along a house edge rather than only at a corner.

When both fitted lines are available, a derived **neighbour window** point is
drawn at placement coordinates `(0, 7.75)`, with elevation **417.60 m Bpv**.
It follows the fitted neighbour line automatically, even with `--no-house`.
Tune `NEIGHBOUR_WINDOW_DISTANCE` and `NEIGHBOUR_WINDOW_ELEVATION` in
`survey_points.py`. It is labelled by name and elevation and included in SVG
metadata, but never added to `points.txt` or used to fit the measured lines.

Both drawing commands show a **blue 9.95 × 9.75 m roof outline**, including
the overhangs. `ROOF_FOOTPRINT_SIZE` controls its dimensions. It shares the
house's centre and rotation, so placement edits move both rectangles together.
The two legacy roof-height profiles are disabled (`HOUSE_ROOF_ENABLED = False`).
The neighbour-window observer is highlighted in orange and labelled with
placement coordinates and its S-JTSK Y/X and Bpv Z. It remains the derived
point at `(0, 7.75)` with Z = 417.60 m Bpv.

The blue outline is checked as a flat-topped box with `ROOF_BOX_HEIGHT = 4.3025 m`
above `ROOF_BOX_GROUND_ELEVATION = 417.90 m Bpv`, the new house's finished floor.
Thus the top is at 422.2025 m Bpv. For a top above the observer, the closest
point of the full footprint governs the maximum vertical angle; this includes
edge interiors, rather than checking only the four corners. Every lower point
at the same XY has a smaller angle. If the entire top is below eye level,
the farthest corner governs instead. Both drawing commands print the exact
flat-box check, observer and governing top-point coordinates, plan distance,
elevation difference, maximum angle and vertical margin below the 45° cone.
The drawing shows the governing plan sightline and result, also embedded in
the SVG metadata. This is the specified flat-box geometry check.

The first optional legacy roof profile follows the **two right-hand corners of the
placed house**, including its current rotation. Its midpoint elevation is
`417.0 + total_house_height - 0.875` metres Bpv. A second parallel profile is
2.25 m away, perpendicular to the first and on the side farther from the
neighbour line. It retains the original midpoint elevation
`417.0 + total_house_height`. Both use the main roof angle.
`HOUSE_ROOF_EDGE_DROP` and `HOUSE_ROOF_PROFILE_SPACING` control these distances.
`house_ifc.py points` supplies the live calculated values. The standalone
command reads the current arithmetic geometry definitions without executing
the model or solver, using the same normal-offset roof-plane geometry.
`HOUSE_ROOF_ENABLED` turns these profiles on/off; `HOUSE_ROOF_GROUND_ELEVATION`
sets the explicit 417.0 m datum. Python callers enable it with
`house_roof=True` and can supply `total_house_height` and `main_roof_angle`.

Define additional roof profiles in the shared `ROOF_SLOPES` tuple in `survey_points.py`:

```python
ROOF_SLOPES = (
    RoofSlope(start=(-10, 5), end=(-10, 14), elevation=423.0, angle_degrees=35),
)
```

The example values are illustrative. Both points use the same oblique
street/neighbour coordinates. The highest elevation (metres Bpv) is at their
midpoint, and the roof descends toward either point at the specified angle
to horizontal. Heights use actual plan distances, rather than distances in
the oblique coordinate pair. At any plan position, the height is
`elevation - abs(projected_distance_from_midpoint) * tan(angle)`; it is
constant in the direction perpendicular to the specified line. Query it with
`roof.elevation_at((x, y), axes)` using `SurveyAxes.from_polylines(...)`.
The calculation extends indefinitely past both points, without clipping.

Both drawing commands show each profile as a line that fades from red at the
highest point to pale red at the sides, labelled with its midpoint elevation
and slope. `ROOF_SLOPE_OVERHANG` adds 2 m beyond each endpoint for the preview;
this affects only the drawing. The page fits the preview as well as the points
and house. Python callers can pass `roof_slopes=(...)` and `roof_overhang=2.0`
to `render_survey_points`. Roof profiles require both named reference lines
and can be drawn with the house overlay disabled.

For every drawing with roof profiles, the terminal reports the first
**clockwise rotation from neighbour window → origin** at which any profile
is seen at least 45° above horizontal. At each ray/profile intersection,
the test is `plan_distance <= roof_elevation - window_elevation`. Distances
are true Cartesian plan distances. The calculation uses infinite profile
lines, including their continuing downhill heights; drawing overhangs and
endpoints do not limit it.

`first_roof_45_degree_hit(roof_slopes, axes, observer)` returns the first hit
(or `None` if there is none in a full turn). It solves the quadratic
intersection of each two-sided height profile with the observer's 45° cone,
and also tests the initial bearing. Tangencies and roofs already above the
threshold at the starting direction are included without angular stepping.
Output includes clockwise angle, roof profile number, intersection in
street/neighbour coordinates, roof elevation, plan distance, elevation rise,
and vertical angle.

## IFC basement and foundations

`foundation_specs` in `house_ifc.py` explicitly lists every supported
ground-floor load-bearing wall, including `wall_kitchen_3` and `wall_bathroom`.
It is evaluated after those walls are created, and missing load-bearing walls
are reported instead of silently omitted. Each entry can override the defaults:

```python
FoundationSpec(
    wall_kitchen_3,
    wall_thickness=0.30,
    footer_width=0.80,
    footer_height=0.50,
)
```

Omitted dimensions use `FOUNDATION_WALL_THICKNESS`, `FOUNDATION_FOOTER_WIDTH`
and `FOUNDATION_FOOTER_HEIGHT`. Footers are centred under the configured
foundation wall and retain corner returns at real wall ends.

`FOUNDATION_HEIGHT_MAP` holds ordered `(global_y, nominal_footer_bottom_z)` breakpoints:

```python
FOUNDATION_HEIGHT_MAP = FoundationHeightMap((
    (0.0, FOUNDATION_FOOTER_BOTTOM_Z),  # one entry gives a uniform level
    # (3.0, FOUNDATION_FOOTER_BOTTOM_Z + 0.25),
    # (6.0, FOUNDATION_FOOTER_BOTTOM_Z + 0.50),
))
```

Each level applies until the next Y breakpoint; the first/last levels extend
outside the range. Values are absolute model Z, so `earth_to_z(...)` can also
be used. Footer tops change immediately at each breakpoint, at nominal bottom
plus `footer_height`. The actual underside follows 45-degree ramps on the
shallower side, adding concrete while preserving the configured minimum height.
A 0.4 m upward change at Y = 3.3 starts its underside ramp there and reaches the
new bottom at Y = 3.7. Downward changes ramp before the breakpoint. Closely
spaced ramps combine continuously without becoming steeper than 45 degrees.
`foundations.py` clips both wall bodies and complete footer footprints at the
Y boundaries, including transverse strips crossing a step. No corner return is
added at an artificial step. Wall tops remain at `-BASEMENT_CEILING_SPACE`;
bottoms follow footer top plus `FOUNDATION_BASE_PLATE_THICKNESS`. The foundation
plan camera follows the highest footer and section legends mark ramped-footer
heights as minima. `BBIM_StripFooting.BottomZ` retains the nominal level;
`MinimumBottomZ` and `BottomProfile` describe the actual underside.

The basement slab footprint and exterior finishes are separate from this
depth profile. Changing it does not change the slab footprint; defining the
partial basement is a separate layout change.

The ground-floor storey stays at Z = 0. `BASEMENT_FLOOR_START` is the top of
the basement slab, derived from `FOUNDATION_WALL_HEIGHT = 2.25` and
`BASEMENT_CEILING_SPACE = 0.25`. The latter reserves space for a future
ceiling; no ceiling element is generated yet.

| Part | Absolute Z range (m) | Storey |
|---|---|---|
| Strip footers | −3.15 to −2.65 | Foundations |
| 150 mm base plate | −2.65 to −2.50 | Basement |
| 2.25 m walls | −2.50 to −0.25 | Basement |
| Reserved ceiling space | −0.25 to 0.00 | — |

The slab sits directly on the footer tops; the walls start at the slab top.
The Foundations storey is at `FOUNDATION_FOOTER_BOTTOM_Z`, and Basement is
at `BASEMENT_FLOOR_START`. All above-ground storey elevations are preserved.
`found` cuts the footers at mid-height and adds the basement wall footprints
as drawing-only dashed outlines. `add_wall_outlines()` can use walls from
other storeys without including their 3D bodies in the drawing.
The AA/BB sections and the drainage schematic reference the relocated slab.
The optional foundation-insulation helper follows that slab in Basement.

## IFC purlin sections

The replacement perpendicular roof has its two support members, rafters and
above-rafter layers. No simulator connections have been added yet.
`TRANSVERSE_PURLIN_TOP_ABOVE_FLOOR` sets the new purlin's top relative
to the upper structural slab/storey datum (`UPPER_FLOOR_START`).
Its centreline is X = `LOWER_NADEZDIVKA_X + 0.280`, its section reuses
`VAZNICE_SIDE_BASE` / `VAZNICE_SIDE_HEIGHT`, and it remains one continuous
piece for now. It runs along Y over wall 4's ring-beam span. The new transverse
wall plate uses `WALL_PLATE_SIZE`, with its centreline and underside derived
from that ring beam so it sits directly on the concrete. Both are created by
`add_transverse_roof_supports()` as `transverse_purlin` and
`transverse_wall_plate`, included in the roof drawing and shared timber schedule
(GL24c purlin, C16 plate), without changing existing rafter-support lookups.

`transverse_roof` slopes through the outer top edges of these two supports.
`transverse_rafters` uses `TRANSVERSE_RAFTER_SIZE` (80 × 140 mm) and `RAFTER_Z_OFFSET`, with
centres returned by `transverse_rafter_y_positions()`: `TRANSVERSE_RAFTER_SIZE[0]/2`,
each integer metre strictly between the edge centres, then
`HOUSE_DEPTH - TRANSVERSE_RAFTER_SIZE[0]/2`. The current house has nine rafters.
Their high ends are cut vertically at `LOWER_NADEZDIVKA_X + 0.155`. Outside wall 4,
both main-roof eave rules apply: the vertical limit is
`HOUSE_WIDTH + TRANSVERSE_ROOF_EAVE_OVERHANG - ROOF_EAVE_SETBACK`; the horizontal limit
is controlled by `TRANSVERSE_ROOF_EAVE_REFERENCE_X_OFFSET` and
`TRANSVERSE_ROOF_EAVE_REFERENCE_DROP`, retaining the previous roof outline
independently of its supports.
The finished beam follows whichever cut is reached first. The common
`local_y_limits_from_cuts()` now handles global-X, Y and Z boundaries, so
the complete rafter section reaches all cuts without guessed source lengths.
These rafters share the Rafters visibility container and have their own
measured C22 schedule row, without changing the high/dormer rafter arrays.

`add_transverse_rafter_braces()` adds one outward-rising 45° brace beneath
each transverse rafter. The former outer beam and four posts are removed.
The brace centreline starts at the structural wall's outer face, 0.50 m below
the wall-plate underside (`TRANSVERSE_RAFTER_BRACE_DROP`), and meets the
rafter underside. Vertical wall-face and sloped rafter cuts trim the full
section. `TRANSVERSE_RAFTER_BRACE_SIZE` defaults to the transverse rafter
section. Braces use the exposed-wood finish and appear in the shared roof
schedule as `Vzpěry – příčné krokve` with material C22.

`add_transverse_roof_layers()` reuses the main-roof MDF board, underlay,
counter-battens, tile battens and tiles on this slope. Set
`TRANSVERSE_ROOF_Y_OVERHANG` (default 0.25 m) to control the overhang past
both street/garden walls: the tiles span global Y from `-overhang` to
`HOUSE_DEPTH + overhang`. The layers below them keep the shared 20 mm siding
allowance at both Y ends and at the X eave. Counter-battens follow the new
rafters; tile battens cross them at the existing `TILE_BATTEN_SPACING`.
`add_transverse_roof_siding()` closes the two sloped street/garden edges
and the west eave using plain `Wood siding solid` in the shared
`ROOF_EAVE_SETBACK` slots. The side caps run from rafter underside to tile
underside, clipped by the horizontal eave cut; the west fascia runs from
that horizontal cut to tile underside. The facade's board pattern is not used.
The high ends remain cut at `LOWER_NADEZDIVKA_X + 0.155`; the retained interior
ceilings and their independent ranges are unchanged.

`add_west_roof_closure()` closes the high roof above the upper floor.
The white `Facade finish` occupies X = `LOWER_NADEZDIVKA_X + WEST_CLOSURE_AIR_GAP`
to `LOWER_NADEZDIVKA_X + WEST_CLOSURE_AIR_GAP + FACADE_THICKNESS`.
The outer wall face is exactly `LOWER_NADEZDIVKA_X`; its inner face is
`LOWER_NADEZDIVKA_X - WEST_CLOSURE_WALL_THICKNESS`.
Towards decreasing X, it is followed by an empty cavity
(`WEST_CLOSURE_AIR_GAP`) and a 175 mm VPC wall
(`WEST_CLOSURE_WALL_THICKNESS = BWTy`). The wall reuses the project's
`VPC cihla 175mm` type and its Brick material. The siding's outer position
stays fixed; its offset from the wall is the cavity width.

`west_closure_wall` is an upper-floor `IfcWall`; `west_roof_closure` contains
just its opening-aware siding `IfcCovering`. The cavity has no solid IFC
element. `west_roof_closure_x_ranges` records `Siding`, `Air gap` and `Wall`.
The closure masonry reuses all cut planes from the east upper gable (`wall_1_u`):
the two rafter-underside slopes and the horizontal masonry cap. Its facade uses
those same two slopes up to the ridge, matching the east facade. The masonry
runs only between `BWTy` and `HOUSE_DEPTH - BWTy`; the siding extends beyond its
host ends to meet the street/garden facade faces. `add_facade_layer(cuts=...)`
can override the host cuts; the default inherits them.

The masonry bottom follows the common top of `pruvlak31x`, `pruvlak32x` and
`pruvlak33x` (`WEST_CLOSURE_SUPPORT_GIRDERS`), currently 300 mm above
`UPPER_FLOOR_START`. The supports must be horizontal and have matching top
levels. The siding extends down to the upper-floor slab, covering the girders.
The window's sill remains referenced to the finished upper floor.

`west_closure_window` is defined before the siding so its opening is copied
through that covering across the gap. Tune `WEST_CLOSURE_WINDOW_CENTER_Y`,
`WEST_CLOSURE_WINDOW_WIDTH`, `WEST_CLOSURE_WINDOW_HEIGHT` and
`WEST_CLOSURE_WINDOW_SILL_HEIGHT` beside the helper. Defaults are centred along
Y, 1.0 × 1.0 m, with a 1.5 m sill above the finished upper floor.
The window moves with its wall while retaining its Y and Z coordinates.

`west_roof_closure_layout()` is also the source for `WEST_CLOSURE_INNER_X`.
Service-room floor boundaries, partition lengths and dimensions use that
inner wall face. The stiffening ribs under the closure also derive their
position from it, so they remain centred under the 175 mm wall.

Each street/garden purlin consists of two independent pieces. The left and
middle pieces meet at the wall2 centre line and share the top `PURLIN_TOP_Z`.
The middle piece extends to `LOWER_NADEZDIVKA_X + 0.105`. Only the left and middle purlin pieces remain;
the low right pieces and their independent roof settings have been removed.
The middle pieces bear on the unchanged inner-wall level
`PURLIN_WALL_TOP_HEIGHT`. `VAZNICE_BASE`, `VAZNICE_HEIGHT` and `VAZNICE_DIST`
describe the middle piece; `VAZNICE_SIDE_BASE` and `VAZNICE_SIDE_HEIGHT`
describe the high left piece.

`VAZNICE_SIDE_DIST = VAZNICE_DIST + (VAZNICE_BASE - VAZNICE_SIDE_BASE) / 2`
aligns the outer faces (DIST measures to the centreline), preserving both the
main and dormer roof angles. The high left piece sits above the inner-wall
level by `PURLIN_SIDE_PACKING_HEIGHT = VAZNICE_HEIGHT - VAZNICE_SIDE_HEIGHT`.
The left gable top rises by that amount. At wall2, two
short timber blocks support just the left-piece halves: width
`VAZNICE_SIDE_BASE`, height `PURLIN_SIDE_PACKING_HEIGHT`, length `BWT/2`.
They appear as “Podložky vaznic” in the roof timber schedule. Spacers and
collar ties follow the explicitly selected framing supports; lower under-rafter
insulation independently uses the lower purlin faces throughout its inner bay.
The timber schedule separates the middle/side collar ties and spacers.
Its `Material` column starts with `gl24c` for purlins and `c22` for other
members. Override a row using `"material"` in its fourth settings dictionary
in `house_ifc.py`; these labels do not change IFC materials or simulator inputs.

## 2D roof-frame model

Run `python3 roof_frame.py` to compare a normal roof section with horizontally
free versus restrained purlin supports, with and without kleštiny. It reads
geometry, member dimensions and tributary widths from `house_ifc.py` without
importing it or generating an IFC. The default selects an actual interior
uncut normal main-rafter line; material classes remain explicit in `main()`.
Masses and snow are shared with `rafter_load.py`.

It prints forces/reactions and generates `roof_frame_report.pdf`, including
a comparison table, signed horizontal purlin loads, assumptions, and frame/N/M
diagrams. The no-collar comparison keeps the ceiling mass as vertical loads at
the former collar ends; a replacement ceiling is not designed. This is a
preliminary normal-section model, not a dormer or complete roof safety verification. See
[roof_frame.md](roof_frame.md) for the interfaces, support assumptions,
load conventions and remaining checks.

## House 2 roof simulator (PyNite)

The current connector experiment places one transverse 160 × 160 mm beam at
every rafter pair in the simulator, replacing the four sparse IFC rows.
`Settings.rafter_connectors` controls this layout; use `--no-rafter-connectors`
to restore the IFC rows for a comparison. The IFC geometry remains unchanged.
`--horizontal-stiffness rigid` selects rigid rafter-to-wall-plate X restraint.

`roof_frame_3d_house2.py` reads the current `house2.py` geometry without
executing the IFC generator. It models the rafters, purlins,
side cross beams, configurable posts, optional pin-ended braces and paired
collar ties above the purlins. Each collar pair is one bilateral axial spring
with the combined stiffness and self-weight of its two IFC boards.
Each purlin accepts one or more posts at independent Y coordinates. By default
each purlin is split at every post centre (two pieces for one post),
with bending hinges shown as blue diamonds on the plan. Use
`--continuous-purlins` to restore continuous purlins. The cuts do not add
ground supports or change timber weight; the IFC purlins remain unchanged.
The default includes gable-wall bearings and omits the tesařské pásky,
including their self-weight and attachment arms. Use `--braces` to include
three per post as compression-only axial springs, or `--braces --brace-action both`
to allow tension too. The IFC braces remain in the house model.
Rafter-to-wall-plate seats are vertically supported; Y stays fixed to prevent
sideways tipping. X restraint follows `Settings.horizontal_stiffness_kn_mm`,
currently `None` for rigid seats. Use `--horizontal-stiffness free` for
unrestrained X sliding with zero X reaction. The console
prints the maximum movement, including separate SLS/ULS maxima. Use
`--horizontal-stiffness rigid` to select restrained seats,
or supply a positive kN/mm stiffness for elastic X connections (Y fixed).
All simulation defaults are in the **USER INPUTS** block at the top of
`roof_frame_3d_house2.py`: edit `Settings.roof_mass`, `snow_load`, material
grades and connection/support options there. The CLI uses these local
defaults and changes only explicitly supplied options. Loads are independent
of `rafter_load.py`; geometry follows `house2.py`, and material properties
use `materials.py`.

Roof layers use the full `roof_mass` between the wall plate and outer purlin,
and `Settings.roof_mass_outside_supports_factor = 1/3` before the wall plate
and above the purlin. Snow and timber self-weight still cover each full rafter.
Use `--roof-mass-outside-supports-factor 1` to compare with uniform layer weight.

```bash
.venv-roof3d/bin/python roof_frame_3d_house2.py
.venv-roof3d/bin/python -m unittest test_roof_frame_3d_house2 -v
```

Outputs include 3D/plan PNGs, force and support CSVs, instantaneous L/300
and L/500 chord checks, and a JSON calculation basis. Red circles mark
support uplift forces. See [roof_frame_3d_house2.md](roof_frame_3d_house2.md)
for assumptions, material/load overrides and connection comparisons.
The default plan image is `roof_frame_3d_house2_plan.png`, the counterpart
of the old `roof_frame_3d_restrained_plan.png`. It shows wall-plate reaction
arrows over undeformed timber footprints: green when all SLS chord checks
pass L/500, orange when L/500 fails but L/300 passes, red when L/300 fails,
and grey for unassessed members and rigid wall plates. Colours use the worst
support span and SLS combination. It also shows magenta collar forces (positive tension, negative compression,
total per board pair). `--plot-combination ULS_symmetric` selects ULS forces;
the default is `SLS_symmetric`.

## Original house 3D roof-frame model (PyNite)

The simulator has not yet been updated for the lowered roof section and split
wall plates. The description below refers to its previous, single-level framing;
do not use its results to assess the current stepped IFC roof.

`roof_frame_3d.py` models rafters (including the dormer), the six independent
purlin pieces, with paired axial kleštiny by default (`--no-collar-ties` for comparison).
The six purlin sections follow the current middle/side dimensions, common
top level and aligned outer faces from `house_ifc.py`.
Adjacent pieces have separate supported ends, with no Gerber joints or sedla.
Spacers and automatic collar heights follow their local purlin sections.
The four wall-plate outlines represent
one immovable rigid wall plate/ring-beam support, not elastic timber members.
It safely reads the
current `house_ifc.py` input geometry without regenerating the IFC. Purlins bend
between their actual wall bearings, rather than being fixed at each rafter.
Shortened dormer-side rafters end at the local purlin bottom datum. Packing
blocks are ideal rigid bearings in the simulator, not separately deformable
members; their compression/fastening is not checked.

Install the optional dependencies in a separate environment (PyNite uses NumPy
2), then run:

```bash
python3 -m venv .venv-roof3d
.venv-roof3d/bin/python -m pip install -r requirements-roof3d.txt
.venv-roof3d/bin/python roof_frame_3d.py
.venv-roof3d/bin/python roof_frame_3d.py --no-collar-ties
```

The optional ties use pinned axial tension/compression links. Edit their
`COLLAR_TIE_*` dimensions and placement parameters near the top of this script,
independent of the IFC collar definitions. Ties add their own weight but not
suspended-ceiling loads; bending, buckling and joint capacity are not checked.
Reports without ties use `_no_collars_restrained` (or `_no_collars_free`) filenames so
they do not overwrite the default reports. The terminal/CSV include signed axial
forces, positive for tension and negative for compression.

It uses a shared horizontal spring stiffness **only for the rafter connections to
the rigid wall plate/ring beam**, set by
`HORIZONTAL_SUPPORT_STIFFNESS_KN_MM`. Rafter motion at a wall plate is connection
slip; the supporting structure does not move. Purlin bearings are rigid and do
not use this setting. `DORMER_HORIZONTAL_SUPPORT_STIFFNESS_KN_MM` separately
controls only dormer seats in both horizontal directions: `"inherit"`,
a positive kN/mm value, or `None` for rigid. The CLI equivalent is
`--dormer-horizontal-stiffness 0.12` (or `inherit` / `rigid`). Normal-roof and
legacy house-cut seats keep the general value. Reports record both effective values.
The original
0.12 kN/mm sensitivity calibration gave about 39 kN on the street middle
purlin with 135 kg/m² roof layers in the previous elastic wall-plate model;
that calibration is historical, **not verified connection stiffness**.
Use `--horizontal-stiffness rigid` for a fixed-connection comparison, or
`--purlin-lateral both` to compare explicitly free/rigid lateral purlin bearings.
It exports timber forces, support/ring-beam loads and movements, input
assumptions and a deformed 3D image. It retains
absolute displacement and also screens rafter and purlin departure from their
displaced endpoint/bearing line against L/300 and L/500. Rafters without a
wall-plate–ridge pair use their actual two supports by default. All timber
defaults to C22. Suspended ceiling loads are omitted because their replacement
support is unspecified.
This is a preliminary force model, not a roof safety assessment. See
[roof_frame_3d.md](roof_frame_3d.md) for assumptions, options and regression tests.

It also generates `roof_frame_3d_restrained_plan.png`: a top view coloured
green/orange/red by the worst SLS L/500 and L/300 chord checks. Unassessed
members and rigid wall-plate/ring-beam outlines are grey. Optional collar ties have magenta
outlines and axial force labels between two inward (compression) or outward
(tension) arrows; magenta does not indicate a passed check. Signed outward force arrows in kN
mark every rafter/wall-plate connection for ULS symmetric snow; use
`--plan-force-combination SLS_symmetric` for service loads. These are **direct
connection reactions delivered to the rigid wall plate/ring beam**, identical
to terminal/support CSV values for the same combination. `--no-plot` suppresses
both images.

## Rafter load helper

Structural timber properties live in the dependency-free [materials.py](materials.py).
It defines C16, C18, C20, C22, C24, GL24c, GL24h, GL28c and GL28h once: strengths, E/G/E90,
mean density for connection slip, and the material partial factor. Use
`resolve_timber_grade("c16")` to retrieve a frozen grade; names are case-insensitive.
`rafter_load.py`, `roof_frame.py`, `roof_frame_3d.py` and the IFC roof schedule
all use this registry. Element selections, drawing colours/hatches, loads and
the separately configured conservative self-weight density remain local.

The report/check wrappers accept `material="gl24c"` for combined glulam
(EN 14080), alongside C16, C18, C20, C22, C24, GL24h, GL28c and GL28h. This applies to rafters,
simple/continuous purlins and stacked double purlins. Material names in this
script are case-insensitive; existing selections are unchanged.

`rafter_load.py` checks the main and dormer rafters as simply supported
rectangular members. It checks the street-side purlin as one continuous beam
over four supports. Edit its `USER INPUTS` constants or override them on the
command line:

```bash
python rafter_load.py --width 80 --height 200 --span 3.7 \
    --angle 36.65 --dormer-span 3.1 --dormer-angle 17.03 \
    --deflection-ratio 300 --modulus 11 --spacing 0.8 --snow-load 1.5 \
    --purlin-width 160 --purlin-height 280 \
    --purlin-left-width 140 --purlin-left-height 240 \
    --purlin-right-width 120 --purlin-right-height 220 \
    --purlin-spans 3.74 4.80 2.75 \
    --upper-rafter-length 1.08
```

Enter each permanent roof-layer mass in `ROOF_LAYERS_KG_M2` near the top of
the script. Values are kg/m² of the actual sloping surface. Leave an unknown
value as `None`: the script will calculate with the known layers while clearly
marking the result incomplete instead of silently treating that layer as
weightless.

The snow input is a vertical roof load per square metre of horizontal
projection; the helper applies both its tributary-area projection and its
component perpendicular to the sloping rafter. It reports immediate and
creep-adjusted final deflection, followed by preliminary C24 bending, shear,
and support-bearing checks for both the main and dormer rafters. Both cases
share the section, spacing, material, layers, snow, and safety factors; only
their support spans and roof angles are separate. The Eurocode-style material,
creep, action, and partial factors are all editable constants. Lateral
stability, axial force, notches, connections, wind uplift, fire, and the
selection of governing snow arrangements remain outside this member check.

The purlin check intentionally uses only the simple street roof. Its
transferred permanent load uses the entered upper rafter contribution plus
half of the lower rafter support span. Snow uses the horizontal projection of
that tributary roof width and is applied uniformly to all three purlin spans.
Rafter self-weight and purlin self-weight are included. Use
`PURLIN_ADDITIONAL_PERMANENT_LOAD_KN_M` (or `--purlin-extra-load`) for a
ceiling, collar-tie, or other vertical line load that really bears on the
purlin. The purlin calculation smears discrete rafter reactions into a uniform
line load. It reports deflection in every span, positive span moments, negative
support moments, shear, and reactions/bearing. The garden/dormer purlin, end
overhangs, non-moment-transferring splices, snow drift/shape cases, and
lateral-torsional stability remain outside this simplified check.

The report also checks all three purlin spans as independent, simply supported
pieces. Configure their `(width, height)` pairs in
`PURLIN_SEGMENT_SIZES_MM`. On the command line, `--purlin-width` and
`--purlin-height` set the middle piece, while the corresponding
`--purlin-left-*` and `--purlin-right-*` options set the side pieces. The
continuous alternative deliberately uses the middle piece's dimensions over
all three spans; the split alternative calculates each piece with its own
self-weight, stiffness, and resistance.

For a butt joint centred over a support, each independent piece defaults to
half of `--purlin-bearing-length`; override that detail with
`--purlin-split-bearing-length`. The calculation checks the individual timber
pieces, but not the splice hardware or the supporting wall itself.

Persisted plan and elevation drawings may reserve additional paper space on
their right side without changing the camera framing.  The width is expressed
in printed millimetres.  Optional tables are stacked from the top of this
panel; the first supported table is a material-pattern legend:

```python
drawing = house.add_drawing(
    "Ground plan",
    x=6,
    y=4,
    z=1.6,
    radius=8,
    storeys=[ground],
    right_panel_width=100,
)
drawing.add_material_legend(
    [
        (
            "brick",
            "OBVODOVÉ ZDIVO Z BROUŠENÝCH KERAMICKÝCH TVÁRNIC, "
            "TLOUŠŤKY 440 MM",
        ),
        (
            "diagonal1",
            "VNITŘNÍ NENOSNÉ ZDIVO Z BROUŠENÝCH KERAMICKÝCH CIHEL",
        ),
        (
            "crosshatch1",
            "TVÁRNICE ZTRACENÉHO BEDNĚNÍ PROLITÉ BETONEM C 20/25",
        ),
    ],
    title="LEGENDA MATERIÁLŮ",
)
```

The `reinforced-concrete` material sample adds four black bar dots joined by
a rectangular stirrup over the concrete-grey background. The ceiling and AA/BB
legends in `house2.py` use it for “Železobetonový věnec”.

Line legends use the actual linework annotation's style, so dash spacing and
thickness stay consistent with the drawing:

```python
outline = drawing.add_wall_outlines(walls, style="dashed")
drawing.add_line_legend([(outline, "Obrys nosných stěn")])
```

Draw individual lines using model-space 2D coordinates (metres):

```python
line = drawing.add_line(start=(1, 2), end=(3, 2), style="dashed", color="red")
drawing.add_line((2, 0.65), (2, 0.1), color="orange", line_width=0.3)
```

`style` defaults to `"solid"`; `color` defaults to `"black"` and accepts
named colors or `#RGB`/`#RRGGBB`. Plans use `(x, y)`, elevations looking along
X use `(y, z)`, and elevations looking along Y use `(x, z)`, just like notes
and dimensions. Lines are drawing-only annotations, not physical model parts.
`line_width` sets stroke thickness in printed millimetres (default 0.1),
independently of drawing scale. It must be positive. Legend samples inherit
the line's thickness; style-only legend dictionaries also accept `line_width`.

Use `add_poly_line()` to draw a connected route through more than two points:

```python
pipe = drawing.add_poly_line(
    [(2, 0.65), (2, 0.2), (4, 0.25), (4, 1)],
    color="orange", line_width=0.3,
)
```

Coordinates and options match `add_line()` (in `kanal`, points are `(x, z)`).
It returns a single native annotation, usable in `add_line_legend()`.
At least two points are required, with no consecutive duplicates. Repeat the
first point at the end to close an unfilled outline. For `dashed-arrows`,
arrows follow point order and the pattern restarts at each corner.

For a single route spanning stair flights and their landing, add optional
endpoint symbols instead of repeated arrows:

```python
drawing.add_poly_line(
    [(1, 1), (3.7, 1), (4.2, 1), (4.2, 2.5)],
    style="dashed", arrow_end=True, circle_start=True,
)
```

Both options default to `False` and may be used independently. The open
arrowhead sits at the last point and follows the final segment; the small
unfilled circle is centred on the first point. They share the line's color
and width, but remain solid even for dashed routes. Symbols have fixed printed
sizes (arrowhead 2 mm long × 1.5 mm wide; circle radius 0.5 mm), independent of
drawing scale. They work in plans, axis-aligned elevations and mirrored exports.
The returned entity is still the route; its endpoint symbols use one additional
native annotation scoped to the same drawing.

For one diagonal floor-change arrow, use:

```python
drawing.add_change_floor_symbol(x=2, y=1, type="to up")
```

Left/right always mean the rendered page, even when the house's X axis is
mirrored. `"to up"` starts at the point and points right/up; `"to down"`
starts there and points left/down; `"from up"` comes from right/up and ends
at the point; `"from down"` comes from left/down and ends there. Coordinates
match `add_line()` (in `kanal`, `y` is the diagram's height Z). Optional
`size` sets the diagonal shaft length in metres (default 0.6); `color`,
`line_width` (printed mm, default 0.1) and `name` are also supported. Each
call adds one drawing-only arrow with a single open head and a small
outlined circle at the supplied anchor point. The circle radius is `size/12`
and uses the arrow's color and line width.
The complete symbol is moved to a final SVG overlay layer, so wall-opening
masks, walls, doors and other drawing geometry cannot cover it. This applies
to SVG, PNG and PDF exports and does not alter the IFC model geometry.

`style="dashed-arrows"` alternates a plain dash with an arrow pointing toward
`end`; reversing the endpoints reverses the arrows. The pattern uses actual
vector segments (including the arrowheads), at a constant paper size for the
drawing scale, and the same geometry is used in legend samples.
Pass `(line, description)` to `add_line_legend()` to reuse its appearance, or
use a style-only dictionary when the line has not yet been placed:

```python
drawing.add_line_legend([
    {"style": "solid", "color": "black", "description": "Spodní úroveň základových pasů"},
    {"style": "dashed", "color": "red", "description": "Zemnící pásovina FeZn 30/35"},
])
```

Circles, rectangles and text use the same model coordinates as `add_line()`:

```python
drawing.add_circle(center=(2, 3), radius=0.5, color="blue")
drawing.add_text(point=(2, 3), text="ČOV", font_size=3)
drawing.add_rectangle(start=(4, 2), end=(6, 4), style="dashed")
drawing.add_rectangle(start=(7, 2), end=(7.5, 4), pattern="stone-wall")
drawing.add_polygon([(8, 2), (11, 2), (11, 4), (8, 3.5)],
                    pattern="stone-wall-background", color="#d0d0d0", background=True)
drawing.add_text(point=(5, 3), text="Nádrž", color="green")
```

Circle radii and rectangle corners are in metres. Both shapes are unfilled
by default and support `style="solid"` (default) or `"dashed"`. Rectangles
accept `pattern="stone-wall"` (or another ID in `drawings/assets/patterns.svg`)
for a native filled area; the stone pattern has irregular polygon outlines
and narrow white mortar gaps. Rectangles and polygons accept `background=True`
to paint them behind model geometry and terrain, keeping stairs and other
foreground parts visible. Text uses printed
millimetres for `font_size` (default 3 mm), so its size does not depend on the
drawing scale. It is centred horizontally and vertically by default;
`alignment="left"`/`"right"` changes horizontal alignment. All three helpers
accept named or hex colors (default black), return drawing-scoped native IFC
annotations and work in plans or axis-aligned elevations. Czech text remains
selectable in PDF exports. None of these helpers adds physical 3D geometry.

For a drainage stack (stoupačka kanalizace), use a diagonal half-white,
half-orange circle without a surrounding box:

```python
stack_position = (2, 3)  # model coordinates, shared by all floor plans
ground_drawing.add_drainage_stack(center=stack_position)
upper_drawing.add_drainage_stack(center=stack_position, diameter=0.11)
```

`add_drainage_stack()` is plan-only; its diameter is in metres (default
0.11 m). It returns the circular outline and creates drawing-scoped native
IFC annotations, without adding a physical pipe or cutting any openings.

Like material legends, `add_line_legend()` requires a right panel at least
40 mm wide and stacks with other tables. Its default title is `LEGENDA ČAR`.

Descriptions wrap automatically and may also contain explicit newlines.
Available pattern names are defined in `drawings/assets/patterns.svg`, including
`diagonal1`, `diagonal2`, `crosshatch1`, `brick`, `concrete`, `sand`, and
`wood`. Project-specific reusable patterns include `drywall-diagonal1` (the
`diagonal1` hatch on white, matching the untinted Porfix hatch) and `random-dots` (the preserved
irregular dot field). A zero `right_panel_width` (the default) keeps the
original square drawing sheet.

The Blender-side implementation is in `bonsai_scripts/generate_plan.py`.
Parameters are passed directly after Blender's `--` command separator instead
of through a shared parameter file, preventing stale settings and allowing
independent runs. Bonsai must be installed and enabled in Blender. The current
drawing operators require a live 3D viewport, so Blender opens normally, runs
without user interaction, and closes after creating the SVG.

The editable drawing stylesheet is `bonsai_scripts/assets/plan.css`. Each plan
generation explicitly assigns this file to the Bonsai drawing and embeds its
current contents in the SVG. This makes the SVG disposable: change `plan.css`
and regenerate instead of editing `drawings/assets/default.css` or the output
SVG. A different complete stylesheet can be supplied with
`stylesheet="path/to/other.css"`.


### Lightning-protection roof plan

Run `.venv-pdf/bin/python house2.py hromosvod` for
`D.1.2.2-ELE-05. Ochrana před bleskem – půdorys střechy.pdf` and its editable
SVG under the electrical folder's `src/`. The A3 portrait sheet includes the
roof at 1:100 and a chimney detail at 1:50. It follows current roof/chimney
geometry and the existing foundation corner leads, with one house only.
J1 is 500 mm from the chimney casing on insulating chimney-mounted supports,
with its tip 1,300 mm above the completed head. A fifth conductor runs directly
down the east roof slope and façade, using the existing east-side foundation
exit aligned with the garden-room divider. `lightning_side_earth_connection()`
shares this exit with `found`; the longitudinal offset is below grade.
`LIGHTNING_CHIMNEY_AIR_CLEARANCE` and `LIGHTNING_CHIMNEY_TERMINAL_RISE` in
`house2.py` control the editable chimney arrangement. `lightning_protection.py`
defines the paths and local geometry checks; results are saved in
`build/house2/cache/hromosvod_geometry.json`. Design basis and remaining risk,
separation and anchoring checks are recorded in `elektro_zdroje.md` and `TODO.md`.
The saved conservative full-current screen is retained; the adopted 500 mm
arrangement requires a network separation calculation and suitable insulating
supports. The separate resistor sensitivity study is not a compliance check.
The bathroom foundation lead now supplies HEP below the hallway distribution
board; `bathroom_grounding_layout()` defines its plan route.

### Isolated HAMOPY calculations

`bash hamopy-sandbox.sh --self-test` runs a harmless NumPy/SciPy isolation probe,
without downloading or executing HAMOPY. Bubblewrap must be permitted to create
Linux namespaces; failure stops execution, with no unsandboxed fallback.

Run `bash hamopy-sandbox.sh INPUT_DIRECTORY NEW_OUTPUT_DIRECTORY` with a dedicated
input directory containing `main.py`, calculation data, and the reviewed
HAMOPY source package as `hamopy/`. An optional third argument selects a different
relative script. The output directory must not already exist. With no output
argument a fresh directory is created under `/tmp`. Scripts write to `/output`.

The launcher mounts the existing `.venv-pdf` Python runtime and system libraries
read-only, clears the environment, isolates the network/process/IPC namespaces,
drops capabilities, starts a new session and closes stdin. The real home, project,
SSH agent, desktop and Docker sockets are absent unless a user explicitly chooses
an input folder containing private files. Inputs are read-only; only the new
output directory persists writes. Scratch `/tmp` is private and limited to 256 MiB.
The launcher uses a locally built seccomp filter to block child process/thread
creation and namespace changes in the calculation. BLAS is limited to one thread;
multiprocessing and libraries that require worker threads cannot run in this mode.
It also applies per-process memory (3 GiB), CPU (600 seconds), file-size (256 MiB)
and file-descriptor limits, plus a 15-minute wall timeout.
These are not an aggregate cgroup resource quota. Use a disposable VM if a separate
kernel security boundary is required. Program output is saved to `run.log`, rather
than streamed to the host terminal. Treat all generated files as untrusted data.

No package installer runs in the launcher. Download and inspect a pinned source
revision as data first; do not run its `setup.py`/build hooks on the host.

Run `bash run-hamopy-validation.sh` to repeat the offline numerical benchmark.
Results go to a fresh `sandbox/hamopy-runs/run.XXXXXX/results/` directory; an
optional argument chooses a new output directory. No download or installer runs.
For a plot, run `MPLCONFIGDIR=/tmp/hamopy-validation-mpl /usr/bin/python3 -I
sandbox/plot-hamopy-validation.py RESULTS_DIRECTORY` (one command).
The plotting helper reads numeric CSV/JSON and never imports HAMOPY on the host.

Source is pinned to commit `5ed90e804a38b557871d2042203c38e4e78c017e`
(2019-12-17), archive SHA-256
`355534de3bff90c8cadd313d793bd6a7c5eb763e06d9353d1b1ef553dd41d808`.
`sandbox/hamopy-upstream/` is the pristine archive contents. The minimal execution
copy in `sandbox/hamopy-validation/` has hash verification and a recorded patch,
`sandbox/hamopy-local.patch`. `sandbox/hamopy-audit.json` records review findings.

The original interpolation-function order was reversed relative to the element
nodes and derivatives. It fails linear-field reproduction, and the original
numerics failed to converge on the first benchmark step. The local execution
copy fixes that order; also replaces plotting imports by equivalent NumPy
functions and defers the unused Pandas import. Neither the pristine source nor
the general material/solver equations were rewritten. CSV climate inputs still
need Pandas and have not been tested in this isolated runtime.

The corrected copy passed **48/48** Claesson temperature/water-content comparisons
at 7, 30 and 365 days, using EN 15026 Annex B reference values and their published
tolerances. The benchmark uses its specified water density 1000 kg/m³ and fixed
293.15 K reference in vapour permeability, rather than generic library defaults.
A 240-element run with a maximum three-hour step differed from the 120-element,
six-hour run by at most 0.023 °C and 0.057 kg/m³ at reference points.

References: [Fraunhofer benchmark specification](https://wufi.de/download/EN15026_en.pdf),
[EN 15026:2023, Annex B reference tables](https://www.scribd.com/document/843481901/BS-EN-15026-2023),
and [Min et al., 2020, Tables 2/3](https://www.jkiaebs.org/articles/xml/wMEN/).
The latter paper's original rounded intervals are kept separately: its lower
moisture bound at 365 days / 0.04 m differs from the standard's reference/band.
The final comparison uses the standard's Claesson rows, without fitting bounds
to the simulation. Initial paper comparisons and the final-source audit are
preserved alongside the final run. This checks one benchmark, not compliance
with the entire standard, all HAMOPY features, or the actual roof assembly.

### Comparative roof moisture simulation

Run the three roof variants, entirely inside the same offline sandbox:

```bash
bash run-roof-moisture.sh all
# Or: current / no_membrane / no_membrane_split
# Plot a completed results directory without importing HAMOPY on the host:
.venv-pdf/bin/python -I sandbox/plot-roof-moisture.py sandbox/roof-runs/run.XXXXXX
```

The editable inputs are `sandbox/roof-input/roof-config.json`, `materials.json`
and `roof_simulation.py`. The runner refuses an existing output directory.
Each case produces hourly numeric CSV, a JSON summary and the isolation check.
The simulation imports only the reviewed, locally corrected HAMOPY copy, after
verifying its pinned source hashes. This calculation does not change `house2.py`
or the roof specification.

The variants retain 400 mm total mineral wool: (1) 400 mm outside the 15 mm OSB
plus an inner sd = 6.45 m membrane; (2) the same without that membrane; (3) 350 mm
outside and 50 mm inside the OSB, without the membrane. The exterior board is
15 mm DHF. Current geometry comes from `house2.py` / SK1 in `vrstvy.md`; the
340 mm total in the older `skladby.md` is not used. The membrane itself is
represented as a resistance, not a fictional 1 mm heat-storing material.

OSB/3 and DHF sorption curves and humidity-dependent vapour resistance come
from [EGGER TLBP552, revision 02, July 2022](https://www.egger.com/get_download/589ad5c0-83b2-4329-b03f-127b02fc6721/TL_EGGER_TLBP552_OSB_DHF_material_characteristics_hygrothermal_simulation_cz.pdf).
The manufacturer's 100% RH sorption values are extrapolated; vapour resistance
is held constant beyond the measured RH range. These are product proxies until
the actual boards are selected. Density, conductivity and heat capacity are
listed in `materials.json`; mineral-wool moisture storage is an estimate.

The weather is the hourly Brno-Turany 2011–2025 TMYx dataset from
[Climate.OneBuilding](https://www.climate.onebuilding.org/WMO_Region_6_Europe/CZE_Czechia/BK_Jihomoravsky_South_Moravia/CZE_BK_Brno.Turany.117230_TMYx.2011-2025.zip),
repeated for three years, starting at 20 °C / 70% RH. The site in Lažánky is
about 22 km away and 180 m higher: this regional typical year is not a local
moisture-design year. Indoor air is 20 °C in winter, 25 °C in summer and 50% RH,
with seasonal temperature ramps. The final repeated year is compared, along
with the change in year-end board moisture between years two and three.

This is a one-dimensional diffusion screen in the insulation field. It assumes
a shaded, fully ventilated cavity above the underlay (sd = 0.1 m). The interior
plasterboard, service cavity and surface films are lumped resistances. It does
not model solar/night-sky radiation, rain storage, leakage, air convection,
liquid redistribution, ice, rafters or junctions. Reported RH and board water
content are not calculated liquid condensate quantities or a mould pass/fail
assessment. In particular, drying over a year does not establish freedom from
mould. The earlier solver benchmark does not remove these roof-model limits.

Initial roof results (1 December 2026) are in
`sandbox/roof-runs/run.NK3RBB/`, including `roof-comparison.pdf`, `.svg`, `.png`,
`comparison.csv` and each case's complete `hourly.csv`. All three baseline
calculations completed 1,095 days. Third-year results:

| Variant | Peak hourly OSB surface RH | Peak hourly DHF surface RH | Maximum mean OSB water / dry mass |
| --- | ---: | ---: | ---: |
| Current, extra membrane | 68.1% | 85.7% | 7.82% |
| No extra membrane | 68.1% | 86.0% | 7.79% |
| No membrane, 50 mm wool inside OSB | 68.9% | 86.0% | 7.88% |

Neither board reached 95% RH in these baseline runs. Year-end water contents
repeated between years two and three, with no calculated accumulation. The
outer DHF still has several hundred hours above 80% RH at temperatures above
5 °C; this has not been converted into a mould-growth assessment. Removing
the membrane leaves it slightly wetter in winter. The small differences in
OSB peaks do not demonstrate a benefit from either proposed modification.

A separate first-year convergence check doubles the cubic-element mesh and
reduces the maximum timestep from one hour to 30 minutes. Matching hourly
results differ by at most 0.86 percentage point RH after the first week
(2.52 points during initial conditioning). Maximum board-temperature difference
is 1.01 °C; mean-board water-content difference is at most 0.037 percentage point
after the first week. Small inter-variant differences in peak RH are therefore
not a reliable ranking. Details are in `additional-checks.json`, with the
refined numeric output in `refined/`.

Additional inputs are preserved separately in `sandbox/roof-input-stress/`
and `sandbox/roof-input-refined/`. Reproduce the checks with new output paths:

```bash
bash hamopy-sandbox.sh sandbox/roof-input-stress /tmp/roof-stress-NEW stress.py
bash hamopy-sandbox.sh sandbox/roof-input-refined /tmp/roof-refined-NEW refined.py
```

The summer sensitivity repeats the split-insulation variant for three years
with May–September outdoor air 4 °C warmer, maintaining the original hourly
relative humidities. This is an artificial humid-heat stress, not a local
weather prediction or a model of solar/rain effects. In the baseline weather,
the maximum outdoor dew point is approximately 22.9 °C; in this sensitivity it
is approximately 26.7 °C, with eight hours above the 25 °C cooling setpoint.
That run also completed 1,095 days. Its peak hourly OSB surface RH is 76.1%,
maximum mean OSB water content 8.35% of dry mass, and there is no calculated
year-to-year accumulation. Its outer DHF peaks at 86.0% RH. These remain
diffusion-screen results, without a mould criterion or solar/rain assessment.
The dashed fourth series in `roof-comparison.*` shows this sensitivity.

Every case includes `input-provenance.json` with hashes of its dedicated input
snapshot. `output-checks.json` verifies complete hourly sequences, finite
outputs and surface RH bounds. To refresh the additional numerical comparisons:

```bash
/usr/bin/python3 -I sandbox/summarize-roof-checks.py sandbox/roof-runs/run.NK3RBB
```

Operating-temperature sensitivity: the separate editable input snapshot
`sandbox/roof-input-operating/` uses **25 °C in winter / 20 °C in summer**, still
at 50% indoor RH, leaving the official-profile defaults at 20/25 °C. Both the
winter and summer settings now drive the seasonal schedule; its previous
hardcoded 20 °C winter value has been removed. The original verified inputs
are archived in `sandbox/roof-runs/run.NK3RBB/input-snapshots/`, with provenance
paths pointing to those snapshots. The plotting caption now reads the actual
temperature/humidity settings from each result.

```bash
bash run-roof-moisture.sh --inputs sandbox/roof-input-operating all
# The same artificial +4 °C summer stress, for the split-insulation variant:
bash hamopy-sandbox.sh sandbox/roof-input-operating /tmp/roof-operating-stress-NEW stress.py
```

Results for the 25/20 °C case are stored separately in
`sandbox/roof-runs/operating-25w-20s-20261201/`. To compare its final-year values
with the original temperature assumptions:

```bash
/usr/bin/python3 -I sandbox/compare-roof-temperatures.py \
    sandbox/roof-runs/run.NK3RBB sandbox/roof-runs/operating-25w-20s-20261201
```

All four 25/20 °C runs completed 1,095 days, and exported winter/summer boundary
temperatures were checked against 25/20 °C (not just the settings file).
Third-year hourly peaks at either face of each board:

| Variant | OSB, original 20/25 °C | OSB, operating 25/20 °C | DHF, operating 25/20 °C |
| --- | ---: | ---: | ---: |
| Current, extra membrane | 68.1% RH | 79.6% RH | 86.3% RH |
| No extra membrane | 68.1% RH | 78.5% RH | 88.7% RH |
| No membrane, 50 mm wool inside OSB | 68.9% RH | 77.9% RH | 89.1% RH |

Maximum mean OSB water contents are respectively 9.22%, 8.62% and 8.52% of dry
mass. Highest seven-day mean OSB surface RH is respectively 71.2%, 69.9% and
68.9%. No baseline case reaches 95% RH or shows calculated year-to-year water
accumulation. The small peak differences between variants should not be used
as a precise ranking; the previous numerical refinement was at 20/25 °C,
not repeated for this profile. Removing the membrane makes the outer board
wetter in winter, while permitting more inward drying during cooling.

At 25/20 °C, the +4 °C summer sensitivity for the split-insulation variant has
86.8% peak hourly OSB surface RH and 80.4% highest seven-day mean RH; mean OSB
water content peaks at 9.62% of dry mass. The outer DHF peaks at 89.1% RH.
It also has no saturation or year-to-year accumulation in this model. However,
absence of saturation/accumulation is not a mould-safety conclusion: no mould
model, solar/rain effects, air leaks or local moisture-design year are included.

The new folder contains `roof-comparison.pdf` / `.svg` / `.png`,
`temperature-comparison.csv` / `.json`, `additional-checks.json` and the four
complete numeric case outputs. Official report temperatures and the house
geometry were not changed by this operating-temperature sensitivity.

Retained-membrane / split-insulation comparison uses the separate
`sandbox/roof-input-membrane-split/` snapshot, at 25 °C winter / 20 °C summer
and 50% indoor RH. It keeps 400 mm total wool and checks both layer orders
(outside → inside):

- 350 mm wool → OSB → membrane → 50 mm wool → interior finish;
- 350 mm wool → OSB → 50 mm wool → membrane → interior finish.

Both use sd = 6.45 m. The first requires an internal membrane layer; it is
represented as a 0.25 mm resistance-only proxy with negligible numerical
heat/moisture storage, not a measured hygroscopic paper model. Its equivalent
mu is sd / thickness = 25,800. The declared sd and thickness come from
[ISOCELL ÖKO Natur product data](https://www.isocell.com/en/product/airstop-oeko-natur).
The second retains the equivalent boundary resistance after the inner wool.
Neither changes the audited HAMOPY library. A 14-day January check with no
insulation shift compared the explicit layer against the prior boundary
representation: maximum differences were 0.011 percentage point RH and
0.0021 °C. Details are in `membrane-layer-check.json`.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-membrane-split /tmp/roof-under-osb-NEW under_osb.py
bash hamopy-sandbox.sh sandbox/roof-input-membrane-split /tmp/roof-inside-insulation-NEW inside_insulation.py
# Corresponding +4 °C summer sensitivities: under_osb_stress.py / inside_insulation_stress.py
# Existing arrangement in the same hot weather: current_stress.py
```

Results are in `sandbox/roof-runs/membrane-split-25w20s-20261201/`. The retained
membrane variants are compared against the prior operating-temperature
baseline and a new hot-weather reference with the unchanged arrangement:

```bash
.venv-pdf/bin/python -I sandbox/plot-membrane-split.py \
    sandbox/roof-runs/membrane-split-25w20s-20261201 \
    --reference sandbox/roof-runs/operating-25w-20s-20261201
```

All five full retained-membrane runs completed three years. The 50 mm shift
gives a modest improvement while retaining the winter DHF protection:

| Arrangement | Typical-year OSB peak RH | Hotter-summer OSB peak RH | Hotter-summer highest 7-day mean OSB RH |
| --- | ---: | ---: | ---: |
| Current, all wool outside OSB | 79.6% | 90.1% | 84.8% |
| 350 mm outside, membrane directly under OSB, 50 mm inside | 78.9% | 88.0% | 82.1% |
| 350 mm outside, 50 mm inside, membrane below inner wool | 78.9% | 88.0% | 82.0% |

Typical-year DHF peak RH changes from 86.3% to 86.2%; the split variants do not
show the rise to approximately 89% seen when the membrane was removed. The
membrane position has a negligible effect on these simulated board results;
this comparison does not assess air leakage or the construction details of
the airtight layer. The explicit membrane's two faces stay below 66% RH in
the typical year and below 69% in the hot sensitivity. Its material water
content is not modelled, because it is a resistance-only proxy.

In the hot sensitivity, maximum local OSB surface water content decreases
from 21.4% to 19.4% of dry mass, and maximum mean OSB water content decreases
from 11.73% to about 11.20%. These are improvements, not a mould-safety result:
the warm-season seven-day mean surface RH still reaches approximately 82%.
No case reaches saturation or shows year-to-year accumulation. Previous mesh
refinement is not repeated for this new layer arrangement; the small
typical-year difference should not be read as a precise ranking.

`membrane-split-comparison.pdf` has two pages: surface RH, then local surface
water content. SVG/PNG versions and the complete `comparison.json` / `.csv`
are alongside it. `output-checks.json` verifies all 26,280 hourly rows per run,
the actual 25/20 °C temperature schedule, retained 6.45 m membrane resistance,
400 mm total wool, layer order, input hashes and sandbox checks. This remains
the same shaded, ventilated, one-dimensional diffusion screen; it does not
include solar/rain effects, air leaks, ice or a mould-growth model. No house
geometry or official assembly specification is changed by the comparison.

Further assessment notes (1 December 2026): relative-humidity peaks alone are
not a mould-growth assessment. The [Finnish mould model](https://research.tuni.fi/buildingphysics/finnish-mould-growth-model/)
uses hourly temperature/RH, material sensitivity and drying/decline periods;
its material classes must be chosen explicitly for the actual boards.

The [current EGGER DHF installation guide, TLBP130 rev. 05, page 9](https://www.egger.com/get_download/9d5d316e-3ed0-4718-9a99-42591315b11d/TL_EGGER_TLBP130_DHF_Installation_and_use_guideline_en.pdf?country=DK)
also says permanent moisture content should not exceed 15% for boards used
structurally. This is separate from the generic 18% fungal-risk discussion.
The split-insulation / retained-membrane model has mean DHF water content above
15% for 1,919 hours (80 days) in the repeated typical year and 2,384 hours
(99.3 days) in the artificial hotter-summer year. These model estimates do not
establish a product-limit failure, but the board's structural role, permitted
duration and actual product selection need to be addressed. The roof-frame
model explicitly omits a roof diaphragm, so that model alone cannot settle
whether the sheathing is relied on structurally.

Candidates for further comparisons, not changes to the chosen roof: a
humidity-variable membrane using its measured sd(RH) curve; a larger inner
insulation share with both membrane positions checked in winter; insulation
above DHF to warm that board in winter; and realistic indoor humidity / cooling
setpoints. [Fraunhofer](https://wufi.de/en/product-development-with-the-help-of-hygrothermal-simulations/)
describes improved inward drying with humidity-variable membranes;
[pro clima](https://int.proclima.com/products/internal-sealing/intello/planning-notes)
also notes that OSB can restrict inward drying. A smart membrane responds to
local humidity, so a fixed winter/summer switch is not an adequate simulation
of its behaviour. Airtightness, dry construction and the assumed ventilation
above the roof underlay remain necessary practical conditions outside this
diffusion-only model.

Humidity-variable membrane trial (1 December 2026): inputs are in
`sandbox/roof-input-smart-membrane/`, with 350 mm wool outside the OSB and
50 mm inside, 25 °C winter / 20 °C summer and 50% indoor RH. Both membrane
positions are modelled explicitly: directly beneath OSB, and beneath the
inner 50 mm wool. Typical and artificial +4 °C summer cases each run three
repeated years, compared with the earlier fixed-sd split-insulation results.

The reference product is [pro clima INTELLO](https://www.proclima.com/products/internal-sealing/intello/technical-specs).
Its published range alone is insufficient to simulate it. The effective
sd(RH) curve is approximated from charts 10/11 in the
[manufacturer's technical study](https://proclima.com/media-download/85/pro%20clima%20study.pdf),
PDF page 5 / printed page 8. `digitize-intello-curve.py` samples the centre
of the graph strokes in a Poppler-generated SVG: full-scale graph through
62% RH, higher-resolution humid-range graph from 64% RH. The two schematic
graphs differ in the overlap; these are graphical estimates, not the raw
manufacturer laboratory/WUFI dataset. The dry end is capped at the graph's
45 m limit and the wet end at the declared 0.25 m minimum. Every-two-percent
knots use monotone log-sd PCHIP interpolation. Example values: 13.4 m at
50% mean RH, 6.75 m at 60%, 2.17 m at 70%, 0.82 m at 80%.

The membrane resistance is evaluated from the arithmetic mean of physical RH
at its two faces and updated in every solver matrix assembly. No calendar-based
winter/summer switch is used. Both sides are explicit negligible-storage
membrane elements; the nominal 14 m product value is not held constant.
`hourly.csv` exports controlling mean RH and effective sd, while the result
JSON audits the coefficients actually applied inside the copied solver mesh.
The audited HAMOPY source itself remains unchanged.

Validation: forcing the new controller to a constant 6.45 m reproduced the
prior two membrane-position pilots to within 0.007 percentage point RH.
An independently variable pilot changed the physical moisture results and
applied varying coefficients. `implementation-checks.json` records these
checks. Three initial diagnostic runs caught an update to the original rather
than HAMOPY's deep-copied material object; those invalid runs are listed in
`invalid-pilots-v1.json` and excluded. Corrected `_v2` pilots and full runs use
the material belonging to the actual solver mesh. A separate first-year
mesh/timestep refinement uses `sandbox/roof-input-smart-refined/`.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-smart-membrane /tmp/roof-smart-under-NEW under_osb.py
bash hamopy-sandbox.sh sandbox/roof-input-smart-membrane /tmp/roof-smart-inside-NEW inside_insulation.py
# Hot sensitivities: under_osb_stress.py / inside_insulation_stress.py
.venv-pdf/bin/python -I sandbox/plot-smart-membrane.py \
    sandbox/roof-runs/smart-membrane-25w20s-20261201 \
    --reference sandbox/roof-runs/membrane-split-25w20s-20261201
```

Results are kept in `sandbox/roof-runs/smart-membrane-25w20s-20261201/`.
`membrane-resistance-curve.*` visualises the digitisation and its overlap
uncertainty. The final comparison PDF includes board surface RH, surface
water content and the actual resistance/control histories.

All four smart-membrane cases completed 1,095 days. They show no useful
reduction in critical summer OSB humidity compared with the fixed 6.45 m
membrane in the same 350/50 mm arrangement:

| Case | Typical-year OSB peak RH | Hotter-summer OSB peak RH | Hotter-summer highest 7-day mean OSB RH |
| --- | ---: | ---: | ---: |
| Fixed 6.45 m, directly below OSB | 78.9% | 88.0% | 82.1% |
| INTELLO curve, directly below OSB | 78.9% | 88.1% | 82.1% |
| INTELLO curve, below inner wool | 78.8% | 88.0% | 82.0% |

Differences of a few hundredths of a percentage point are not significant
relative to model/numerical/curve uncertainty. Typical-year peak mean DHF
water content improves slightly, from 16.34% to 16.17% / 16.11% of dry mass;
its surface RH remains approximately 86.1%. This does not resolve the DHF
structural-use moisture question or establish mould safety.

The recorded effective resistance explains the limited benefit. At 50% indoor
RH, median summer sd is about 10.3 m / 9.7 m in the typical year and 8.7 m /
7.4 m in the hotter-summer case (direct-under-OSB / below-inner-wool). These
are mostly more resistant than the fixed 6.45 m reference. The lowest hourly
sd in the hot case is 3.84 m / 4.17 m, far from the declared 0.25 m wet-end
value. Median winter sd is about 15.7 m / 22.9 m in the typical year.
The material does not simply switch to its most permeable state in summer.

These are results for this graph-derived INTELLO curve, OSB-containing build-up
and indoor/weather assumptions, not a conclusion that variable membranes
cannot help other assemblies. Official roof specifications are not changed.

Numerical/output checks for the smart trial are recorded by
`sandbox/check-smart-membrane.py`. All four 26,280-row runs and the 8,760-row
refinement have complete finite output, verified 25/20 °C schedules, one
explicit membrane and 400 mm wool. Hourly sd values reproduce the digitized
curve at recorded mean face RH; applied-coefficient audits confirm the solver
actually varied the resistance. Input hashes and sandbox checks pass.

The first-year refinement (double mesh, half maximum timestep, membrane below
inner wool) changes OSB outer-face RH by up to 1.92 percentage points after
the first week (2.53 during initial conditioning). Its seven-day running mean
differs by at most 0.18 point, and the maximum seven-day mean by 0.083 point.
The maximum effective-sd difference is 0.085 m. Full details are in
`refinement-check.json`. Consequently, tiny inter-variant differences in peak
RH are unresolved; the trial does not demonstrate a useful extra summer
drying margin. It is not a mould-safety assessment or product approval.

Mid-insulation INTELLO experiment (1 December 2026):
`sandbox/roof-input-smart-midpoint/` implements the separate proposed order,
outside to inside: DHF 15 mm / mineral wool 200 mm / INTELLO 0.25 mm /
mineral wool 200 mm / OSB 15 mm / 30 mm service space / 25 mm gypsum.
The service space and gypsum retain the previous lumped thermal/diffusion
resistances. There is no second room-side membrane. The official roof model,
assembly descriptions and drawings are not changed.

The membrane is now explicitly at 215–215.25 mm from the outside DHF face;
OSB is at 415.25–430.25 mm. All report positions are derived from layer
boundaries, rather than assuming OSB follows the first three materials.
Both membrane faces, both board faces and maximum nodal RH are exported.
The same graph-derived sd(RH) controller, 25/20 °C indoor schedule, 50% RH,
TMY weather and artificial +4 K May–September sensitivity are used.

Uniform 20 °C / 70% RH initialization followed immediately by January weather
reaches almost 100% RH at the membrane's room-facing face after approximately
3.48 hours. A constant-sd diagnostic also reaches this limit. This is a
starting-condition sensitivity, not a completed annual result or calculated
condensate quantity. A 50% RH startup diagnostic was stopped after excessive
time spent on small solver steps and is excluded from conclusions.

Seasonal runs instead start on 1 July, retaining the same initial conditions,
and request three repeated years; this allows conditioning before the first
winter. The independent refinement doubles the mesh and halves the maximum
timestep for one July–June year. These checks do not replace construction
moisture assessment: starting in summer avoids the abrupt initial winter
shock but does not demonstrate that winter installation would be safe.

Only the midpoint copies of HAMOPY have a small termination/reporting patch:
stop the retry loop when its minimum timestep is exhausted, discard the
last unaccepted trial, and return a completion flag. Accepted integration
states and constitutive equations are unchanged; updated hashes and the
patch description are recorded in the input source manifest. Earlier trial
inputs remain unchanged. Hourly output is saved after every completed month.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-smart-midpoint /tmp/roof-midpoint-NEW midpoint_summer_start.py
bash hamopy-sandbox.sh sandbox/roof-input-smart-midpoint /tmp/roof-midpoint-hot-NEW midpoint_summer_start_stress.py
bash hamopy-sandbox.sh sandbox/roof-input-smart-midpoint-refined /tmp/roof-midpoint-fine-NEW midpoint_summer_start.py
.venv-pdf/bin/python -I sandbox/plot-midpoint-membrane.py \
    sandbox/roof-runs/smart-midpoint-25w20s-20261201 \
    --reference sandbox/roof-runs/smart-membrane-25w20s-20261201
```

Results and diagnostics are in
`sandbox/roof-runs/smart-midpoint-25w20s-20261201/`.
`input-provenance.json` records both numerical input sets and
`diagnostic-notes.json` distinguishes startup/aborted diagnostics from the
seasonal runs. `midpoint-membrane-comparison.pdf` compares the board/membrane
humidities and shows the two membrane faces, temperature and effective sd.

Both seasonal runs completed 1,095 days with 26,280 finite hourly samples
each. The third year is effectively periodic (board end-year changes below
4e-10 mass percentage point). Final-year results:

| Layout / weather | OSB peak face RH | DHF peak face RH | Membrane peak face RH |
| --- | ---: | ---: | ---: |
| Previous INTELLO below inner 50 mm, typical | 78.8% | 86.1% | 67.4% |
| INTELLO between 200 + 200 mm, typical | 63.9% | 85.6% | 99.1% |
| Previous INTELLO below inner 50 mm, +4 K summer | 88.0% | 86.7% | 77.1% |
| INTELLO between 200 + 200 mm, +4 K summer | 73.3% | 85.7% | 99.7% |

The colder membrane trades improved OSB moisture for a much wetter interface.
Its room-facing face has maximum 7-day mean RH 90.6%, approximately 1,223–1,228
hours above 85% RH while warmer than 5 °C, and 30 hours above 95% RH. Its
winter peak is about 99.1% at 8.8 °C. In the hotter-summer case the exterior
face reaches 99.7% and has 40 hours above 95% RH. The membrane polymer itself
is not modelled as timber; these values identify a potential problem at
adjacent timber/interfaces, not predicted mould on the membrane.

The refined first-year run completed 365 days. Its winter inner-face peak
is 99.28% versus 99.07% on the coarse mesh, with a 90.58% versus 90.57%
maximum 7-day mean. The largest instantaneous face-RH discrepancy after
the first week is 3.63 percentage points on the membrane's exterior face;
the corresponding maximum 7-day mean discrepancy is 0.10 point. The
inner-face maximum 7-day discrepancy is 0.29 point. Thus near-saturation
peaks must not be interpreted to hundredths of a percent or as a reliable
remaining margin against condensation. `refinement-check.json` records all
six face comparisons; `comparison.json` includes layer/node/controller and
isolation checks. All recorded checks pass.

The midpoint arrangement is not demonstrated to improve overall moisture
safety: it mainly relocates the critical interface. These are diffusion-only
results with an approximate membrane curve; neither mould growth nor liquid
condensate amount is calculated.

Summer boundary clarification: the experiments above use outdoor air
temperature at a shaded, ventilated underlay boundary. They do not predict
the actual sunny tile, ventilation-cavity or DHF surface temperatures.
[Fraunhofer's ventilated-roof field study](https://wufi.de/en/wp-content/uploads/sites/11/Guidline_ventilated_pitched_roofs.pdf)
finds substantially warmer sub-roof surfaces during sunshine, with dependence
on orientation, ventilation and position between eaves and ridge. Thus these
outputs must not be presented as a calibrated sun-exposed roof prediction.
Solar heating, nocturnal radiation and ventilation need a separate boundary
model; the temperature of the tiles cannot simply be assigned to DHF.

The artificial +4 K summer case keeps outdoor RH unchanged, increasing
outdoor vapour pressure. It represents hotter and more humid weather,
not solar heating of the same outdoor air. Pure sensible solar heating
at unchanged vapour pressure lowers RH. Solar heating can also drive
moisture out of damp outer boards toward the interior, so it cannot be
assumed to improve every interior moisture metric without a coupled run.
The weather input already contains solar radiation and wind data, but
the current experiments intentionally do not use them in the boundary.

DHF-only vapour-resistance sweep (1 December 2026):
`sandbox/roof-input-resistance-sweep-410mm/` tests DHF 15 mm / 200 mm
between-rafter wool / 160 mm under-rafter wool / OSB 15 mm / fixed-sd
membrane / 50 mm inner wool / existing lumped service space and gypsum.
Total mineral wool is 410 mm. The user restricted this step to DHF protection;
no OSB/summer-performance conclusion or membrane-product selection is made.
The official house geometry and layer specifications are unchanged.

The added membrane resistances are 0, 3, 6.45, 20 and 1,000 m, separate from
the OSB's humidity-dependent sd of approximately 2.3–3.5 m. The 1,000 m case
is a diagnostic approaching negligible indoor vapour diffusion, not a
recommended membrane. Every case uses the same shaded boundary, 25 °C
winter / 20 °C summer, 50% indoor RH and three repeated weather years.
The membrane is directly on the room side of the OSB, before the inner
50 mm insulation. The earlier safe termination/accepted-state patch is
retained and hashed in the source manifest; no solver equations change.

“No winter problems” is not equated with zero yearly moisture accumulation.
The comparison reports DHF face RH, local surface water content, temperature,
duration/longest run of warm humid exposure, mean board water content, and
the remaining change between repeated years. RH thresholds of 80/85% and
warm exposure above 5 °C are screening indicators, not universal mould
pass/fail limits. EGGER's separate 15% moisture condition applies to
structural use; exceeding it in the model is flagged without declaring a
product-limit failure from an approximate board proxy alone.

Manufacturer criteria PDFs, source hashes and extracted text are retained in
`sandbox/roof-runs/resistance-sweep-410mm-20261201/criteria/`. The underlying
sorption/diffusion data remain the measured EGGER TLBP552 proxy used in the
earlier comparisons; selected-product performance is not newly established.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-resistance-sweep-410mm /tmp/roof-dhf-sd20-NEW sd20.py
# Other entries: sd0.py, sd3.py, sd6_45.py, sd1000.py
.venv-pdf/bin/python -I sandbox/plot-dhf-resistance.py \
    sandbox/roof-runs/resistance-sweep-410mm-20261201 \
    --inputs sandbox/roof-input-resistance-sweep-410mm
```

The TMY minimum is only −7.8 °C. A separate, reproducible stationary bound in
`sandbox/check-dhf-cold-spell.py` therefore checks −15 °C outside / 25 °C,
50% RH inside. It uses the same liquid-water saturation-pressure equation,
the 410 mm thermal profile, temperature-weighted vapour diffusion resistances,
OSB's lowest tabulated sd = 2.28 m, DHF sd = 0.18 m and the existing 0.1 m
underlay. The target is checked at 31 points through DHF. It omits sorption
storage, ice, air leakage and radiation, and is not a transient cold-spell,
frost or mould prediction. With outdoor RH 80 / 90 / 95%, avoiding liquid-water
saturation requires added membrane sd approximately 4.4 / 9.5 / 15.9 m.
Equality is the saturation boundary, not a design margin. Added sd = 20 m
(combined OSB + membrane approximately 22.3–23.5 m) is therefore a working
winter diffusion target for those assumptions, not a final roof approval.

At −15 °C and 90/95% outdoor RH, maintaining every DHF point below 85% RH
is impossible in this stationary screen even with indoor diffusion blocked:
the exterior moisture itself prevents it. This illustrates why no single
interior sd guarantees all-purpose DHF moisture safety. The 85% target also
does not represent mould growth at −15 °C. Full parameters and numerical
thresholds are saved in `steady-cold-diffusion-screen.json`.

```bash
/usr/bin/python3 -I sandbox/check-dhf-cold-spell.py \
    sandbox/roof-runs/resistance-sweep-410mm-20261201/steady-cold-diffusion-screen.json
```

Conditioned annual DHF results (third repeated year; winter exposure means
October–April):

| Added membrane sd | Insulation-facing DHF peak RH | Peak mean DHF water / dry mass | Winter hours inner RH >85% and T >5 °C |
| ---: | ---: | ---: | ---: |
| 0 m | 89.07% | 17.82% | 406 |
| 3 m | 85.36% | 16.63% | 0 |
| 6.45 m | 84.17% | 16.35% | 0 |
| 20 m | 83.28% | 16.14% | 0 |
| 1,000 m, diagnostic | 82.91% | 16.02% | 0 |

At added sd = 20 m the exterior DHF face still peaks at 86.14% RH and has
33 winter hours above 85% RH while warmer than 5 °C; the longest such spell
is 11 hours. Neither DHF face has local water content above 18% while warmer
than 5 °C in this case. No case reaches 95% RH in the transient TMY run,
including the unprotected case; the separate colder stationary bound is
therefore needed when selecting a winter target. These screening indicators
are not a mould-growth assessment.

Increasing resistance from 20 to 1,000 m only reduces peak mean DHF water by
0.12 percentage point: external weather dominates the residual moisture.
Mean DHF water remains above 15% for 1,669 hours with 20 m and 1,591 hours
with 1,000 m. Keeping DHF below 15% at every hour is therefore not achieved
by interior resistance alone in this shaded model. That strict target is
reported separately from condensation control, mould indicators and the
manufacturer's structural-use condition; it does not establish a product
failure for an as-yet unspecified structural role.

The working **winter diffusion target is added sd ≈20 m**, or combined
OSB + membrane approximately 23 m, for the assumed 25 °C / 50% RH interior
and −15 °C cold bound. This is not a finished all-season membrane selection;
the user reserved the OSB assessment for a later step.

All five transient runs completed 1,095 days and 26,280 finite, consecutive
hourly samples each. The analysis verifies the 200/160/50 mm insulation
geometry, membrane placement, 25/20 °C temperature schedule, fixed indoor
RH and sandbox isolation. DHF end-year changes between years two and three
are below 1.2e-6 water mass percentage point. `dhf-comparison.json` / `.csv`
contain the detailed metrics, `input-provenance.json` hashes the inputs, and
`dhf-resistance-comparison.pdf` shows DHF-only time histories and resistance
response. No mould index, formal structural moisture approval or all-season
OSB assessment is claimed.

Fixed 20 m membrane on either OSB face (1 December 2026):
`sandbox/roof-input-osb-face-20m-410mm/` compares the same 410 mm wool roof
with the membrane immediately above OSB (exterior/insulation face) and
immediately below OSB (room face). The exterior-to-interior orders are:

- DHF / 200 + 160 mm wool / membrane / OSB / 50 mm wool / interior finish;
- DHF / 200 + 160 mm wool / OSB / membrane / 50 mm wool / interior finish.

The fixed membrane has sd = 20 m in both directions; this is not an INTELLO
humidity-variable run. OSB and membrane surface nodes are derived from actual
material boundaries, including the 0.25 mm shift in OSB position when the
membrane is inserted before it. Both membrane faces and maximum nodal RH
are exported so dry boards cannot hide a wet wool/membrane interface.
Only accepted states are exported after a convergence stop; a separate
`failure-profile.json` retains the last accepted full-depth RH/T profile.
Hourly output is checkpointed monthly. No house geometry or official layer
description is changed.

The completed prior `resistance-sweep-410mm-20261201/sd20` supplies the exact
below-OSB typical-weather reference. Three new runs request three years:
above-OSB typical, above-OSB +4 K summer, below-OSB +4 K summer. The boundary
and indoor assumptions remain unchanged: 25 °C winter / 20 °C summer,
50% RH, shaded ventilated roof. The +4 K case heats May–September outdoor
air at unchanged RH; it represents more humid hot weather, not solar heating.

Numerical checks in `sandbox/roof-input-osb-face-20m-410mm-refined/` double
the mesh and halve the maximum timestep for the above-OSB cases. They request
180 typical-weather days and 160 hotter-weather days, beyond the corresponding
coarse solver-stop times. These short checks investigate near-saturation
convergence; they do not produce conditioned annual predictions.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-osb-face-20m-410mm /tmp/roof-face-above-NEW above.py
bash hamopy-sandbox.sh sandbox/roof-input-osb-face-20m-410mm /tmp/roof-face-above-hot-NEW above_stress.py
bash hamopy-sandbox.sh sandbox/roof-input-osb-face-20m-410mm /tmp/roof-face-below-hot-NEW below_stress.py
.venv-pdf/bin/python -I sandbox/plot-osb-face-placement.py \
    sandbox/roof-runs/osb-face-20m-410mm-20261201 \
    --reference sandbox/roof-runs/resistance-sweep-410mm-20261201 \
    --inputs sandbox/roof-input-osb-face-20m-410mm \
    --refined-inputs sandbox/roof-input-osb-face-20m-410mm-refined
```

Above-OSB placement reaches the model's near-saturation limit on the membrane's
exterior/wool-facing face, x = 0.375 m, in the first modeled cooling season.
The last accepted profile is approximately 100% RH at 20.36 °C on day 169.634
in typical weather and at 20.22 °C on day 142.592 in the +4 K sensitivity.
The OSB is on the other side of the membrane and remains much drier at these
events. A dry OSB result alone would therefore miss the critical interface.

Both numerical refinements reproduce the same near-saturation location:
day 169.628 at 20.34 °C in typical weather and day 142.579 at 20.17 °C in the
hotter sensitivity. Differences from coarse stop times are approximately
10 and 19 minutes respectively. This supports a physical saturation warning
within this model, rather than a coarse-mesh artefact. The diffusion-only
solver cannot continue through saturation and does not calculate the ensuing
liquid water amount. It is not proof of actual condensate volume or a mould
prediction. These incomplete above-OSB runs are not annual results.

The comparison plots show first-year traces on both sides, using matching
starting conditions; above-OSB traces stop at their last accepted sample.
Completed below-OSB third-year metrics are reported separately in
`comparison.json`. `refinement-check.json` records numerical stop comparisons;
`input-provenance.json` hashes the main and refined input sets. Profiles before
solver stops are included in `osb-face-placement-comparison.pdf`.

Below-OSB placement completes all 1,095 requested days in both weather cases;
each has 26,280 finite consecutive hourly rows with verified geometry, fixed
20 m resistance, 25/20 °C schedule and 50% RH boundary. Third-year results:

| Below-OSB membrane | Typical weather | +4 K summer sensitivity |
| --- | ---: | ---: |
| OSB peak surface RH | 78.79% | 88.03% |
| OSB highest 7-day mean surface RH | 70.18% | 82.11% |
| OSB peak local surface water / dry mass | 13.19% | 19.37% |
| OSB peak mean water / dry mass | 9.22% | 11.47% |
| OSB exterior-face hours RH >85% and T >5 °C | 0 | 24 |
| OSB exterior-face hours local water >18% and T >5 °C | 0 | 8 |
| Membrane highest face RH | 66.06% | 71.29% |

There is no modeled year-on-year water accumulation in the completed
below-OSB runs. The hotter sensitivity retains summer OSB humidity concerns;
absence of saturation/accumulation is not a mould-safety result. Between
these two placements, below OSB is the more promising location within this
shaded diffusion model. Above OSB mainly transfers the critical interface
from an absorbent board to the exterior face of a low-storage membrane.
Solar effects, real ventilation, air leaks, ice and liquid-water redistribution
remain outside the calculation. Neither a final all-season approval nor a
condensate quantity is inferred from the incomplete above-OSB cases.

Interpretation of the no-added-membrane DHF result (1 December 2026): the
17.82% peak mean board moisture and 89.07% peak local RH are not simultaneous.
The mean moisture peak occurs around +4.98 °C at the inner face; local inner
moisture there is 18.70%. The 89.07% RH peak occurs around −6.62 °C and
corresponds to local moisture 20.23%, while the mean board moisture is 17.15%.
The board mean exceeds 17% for 1,043 hours and 17.5% for 217 hours in the
conditioned year. These quantities and coincident temperatures are retained
in `resistance-sweep-410mm-20261201/sd0-peak-context.json`.

The cold RH maximum is not the key biological exposure by itself. More
relevant are the 406 cumulative hours with inner-face RH >85% and T >5 °C,
including a longest continuous spell of 61 hours at mean temperature about
9 °C (range 5.4–12.9 °C). Local inner water exceeds 18% at T >5 °C for
138 cumulative hours, longest continuous spell 15 hours. The 17.8% mean
must not be treated as the worst local moisture. Neither 18% water nor 85%
RH is a universal instantaneous damage threshold.

[VTT's time-dependent wood mould research](https://cris.vtt.fi/en/publications/modelling-the-time-factor-in-the-development-of-mould-fungi-the-e/)
and the [Finnish mould model](https://research.tuni.fi/buildingphysics/finnish-mould-growth-model/)
distinguish temperature, cumulative/continuous exposure, material sensitivity
and drying/decline. Those pine/spruce results are not a DHF product-specific
growth test. The no-added-membrane assembly is therefore not rejected from
its two peaks alone, nor demonstrated safe by annual drying. Its mould risk
needs evaluation with the full hourly history and an appropriate material
class. The earlier 20 m working target came from the separate sustained
−15 °C diffusion bound, not a universal rule that 89% RH means failure.

160 mm wool outside DHF experiment (1 December 2026): final user-specified
order is Sunflex Contact PRO / 160 mm wool / DHF 15 mm / 200 mm wool between
rafters / OSB 15 mm / 50 mm wool / assumed 25 mm gypsum finish. The 50 mm
wool fills the service zone; there is no separate empty air gap and no added
vapour-control membrane. Total wool remains 410 mm. This is a separate
moisture experiment, not a change to the house geometry or official assembly.

The [official Sunflex Contact PRO sheet](https://www.sunflex.cz/wp-content/uploads/2022/01/TL-Contact-PRO-2018.pdf)
specifies sd = 0.045 ±0.015 m, water resistance W1 and emissivity 0.05.
Nominal sd = 0.045 m is used as the outside vapour boundary resistance.
The reflective/radiative effect is not represented in the existing shaded
roof boundary. The source PDF and hash are retained in
`sandbox/roof-runs/exterior-wool-160mm-20261201/manufacturer/`.

Removing the former separate 30 mm air gap changes the lumped interior
finish to R = 0.20 m²K/W and sd = 0.25 m, assuming 25 mm generic gypsum
with lambda = 0.25 W/(mK), mu = 10 and room-side Rsi = 0.10 m²K/W. The
gypsum thickness/properties are assumptions, not a newly selected product.
Matched controls retain the 160 mm wool inside DHF, with the same Sunflex,
finish, material properties, climate and 410 mm total wool. This isolates
relocation of the insulation instead of attributing changed underlay/finish
parameters to that relocation.

Inputs: `sandbox/roof-input-exterior-wool-160mm/`; refined inputs:
`sandbox/roof-input-exterior-wool-160mm-refined/`. Coordinates start at the
outer underlay/wool face. DHF is explicitly at 0.160–0.175 m and OSB at
0.375–0.390 m; both board inventories and face nodes use derived material
boundaries. The extra `underlay_inside` node tracks the outer wool surface
so condensation there cannot be hidden by apparently dry timber boards.

Uniform 20 °C / 70% RH initialization directly into January weather reaches
near-saturation on the initially warm exterior wool during the first seconds
of cooldown. A January thermal-profile start also reaches the exterior
saturation limit. These starts and the early superseded gap assumptions
are explicitly excluded from the final comparison in `diagnostic-notes.json`.
A July start with a steady initial thermal profile and 70% RH passes a
14-day pilot; all seasonal runs then use that start. Subsequent heat/moisture
transfer remains transient. This conditioning does not establish safety
during wet winter construction.

Two new-roof and two matched-control runs request three repeated years,
at 25 °C winter / 20 °C summer, 50% RH. The hotter sensitivity adds 4 K to
outdoor May–September air temperature at unchanged RH; it is not solar
heating. Refinements double the mesh and halve the maximum timestep for
the first 120 days of the new roof in each climate.

```bash
bash hamopy-sandbox.sh sandbox/roof-input-exterior-wool-160mm /tmp/roof-outside-wool-NEW july.py
bash hamopy-sandbox.sh sandbox/roof-input-exterior-wool-160mm /tmp/roof-outside-wool-hot-NEW july_stress.py
# Matched controls: control_july.py / control_july_stress.py
.venv-pdf/bin/python -I sandbox/plot-exterior-wool.py \
    sandbox/roof-runs/exterior-wool-160mm-20261201 \
    --inputs sandbox/roof-input-exterior-wool-160mm \
    --refined-inputs sandbox/roof-input-exterior-wool-160mm-refined
```

The new roof's summer-start runs stop in early autumn at near-saturation
on the cold exterior wool surface immediately beneath Sunflex (x = 0),
not at DHF or OSB. Typical weather stops at elapsed day 100.212, with that
surface at 4.35 °C; the hotter sensitivity stops at day 95.006 and 7.17 °C.
The refined runs reproduce the same location and condition on days 100.214
and 95.010, approximately 1.8 and 5.5 minutes later respectively. This is
strong numerical support for a saturation warning within the assumed model,
not a computed condensate quantity or proof of unacceptable real-roof damage.

At the typical stop, the DHF faces are approximately 14.6–14.8 °C and
58.8–61.6% RH; OSB faces are approximately 21.8–21.9 °C and 42.2–55.3% RH.
In the hotter sensitivity the DHF faces are 15.3–15.4 °C and 64.5–67.8% RH.
Thus a cold underlay/wool saturation warning must not be described as a
wet-DHF failure. There are no completed annual predictions for the new roof:
the accepted records cover 2,405 / 2,280 hours from July to early October.

On matching first-year intervals, DHF peak face RH is 71.18% / 73.63% in
the new roof versus 82.82% / 83.45% in the controls (typical / hotter).
Peak mean DHF water is 11.13% / 11.08% versus 12.20% / 12.43%. OSB peak
face RH in the incomplete new-roof intervals is 74.57% / 82.48%. These are
partial summer/early-autumn values, not verified winter maxima or annual
moisture limits. They support further investigation of exterior insulation
but do not establish all-season safety.

The diffusion-only model cannot continue through saturation to calculate
liquid water accumulation, drainage or subsequent evaporation at the cold
wool/underlay interface. Whether a small seasonal amount there is acceptable
is a different question from mould or structural moisture in the warmer DHF.
It cannot be answered from the stop alone. Source emissivity, real ventilation,
solar/night-sky radiation, rain, air leakage and ice remain outside this run.
The new assembly is therefore not automatically rejected for the exterior
saturation warning and is not approved by the dry-board partial results.

Both matched controls complete 1,095 days with 26,280 finite consecutive
hourly samples each. Post-processing verifies Sunflex sd, final no-empty-gap
finish, board/node coordinates, full wool geometry, July initial phase and
the 25/20 °C indoor schedule in all reported cases. `comparison.json` separates
completed control-year metrics from incomplete new-roof intervals and includes
matching first-year comparisons. `refinement-check.json` records saturation
location and stop-time agreement; `input-provenance.json` hashes the main and
refined inputs. `exterior-wool-comparison.pdf` shows the first-year traces and
last accepted full-depth profiles without extrapolating beyond a solver stop.

Surface-condensate quantity extension (2 December 2026): inputs are in
`sandbox/roof-input-surface-condensate-v2/`; the initial verified prototype
is retained in `sandbox/roof-input-surface-condensate/`. All HAMOPY imports
and execution remain inside `hamopy-sandbox.sh`. There are no changes to
the official house roof or to the audited bulk HAMOPY material equations.

The new local `surface_film.py` adds a non-negative, area-specific retained
water mass at the outer wool/underlay node. The active-set scheme alternates
between a dry node with ordinary capillary pressure and zero free liquid,
and a wet node pinned at Pc = −1 Pa (numerically saturated) with the liquid
mass as its moisture unknown. The moisture conservation row is retained:
incoming water is stored, not discarded by clipping RH. The water reservoir
also stores sensible heat, while the existing latent vapour-energy terms
remain active. Once the reservoir evaporates to zero, the node becomes dry.

This is a liquid-only surface-reservoir approximation. It does not model
runoff, capillary liquid penetration into wool, freezing/fusion, ice-dependent
vapour pressure, solar/night-sky radiation or air leaks. All liquid remains
at the interface until it evaporates; this is a retained-water scenario,
not an established drainage or product-retention model. Formation at surface
temperatures below zero is logged separately and must not be interpreted as
a validated frost prediction. Gross formed water, gross evaporated water,
maximum retained water and water remaining at the end of a cycle are separate
quantities; repeated condensation of the same water can contribute repeatedly
to the gross total.

The active-set linear system replaces the saturated boundary pressure DOF
with the reservoir mass DOF. It includes the corresponding sensible enthalpy
and thermal capacity. No unaccepted state or internal supersaturation is
silently exported: a problem away from the single supported liquid node
still terminates the calculation. Water and energy budget residuals are
audited at each accepted step and across every monthly integration block.
Monthly numeric state checkpoints support verified restart/refinement.

`validate_film.py` verifies this extension against independent manufactured
formation and evaporation cases and the original dry solver. The constant
wet-flux calculation agrees with the analytic rate to approximately 0.134%;
the 10 g/m² evaporation test dries in 1,081 s versus approximately 1,069 s
analytically, within its 30 s maximum step. The final dry-field RH agrees with
the original solver to approximately 2.4e-11 percentage point in that case.
Test mass-balance errors are below 1e-7 kg/m². These are numerical verification
cases, not a validation of the complete roof against measured performance.
V2 only avoids unnecessary sparse-matrix format conversion in dry steps;
its independently repeated verification also passes.

The 110-day pilot continues beyond the old October saturation stop. It
retains at most 0.955 g/m² in that initial interval, with about 2.509 g/m²
formed and 1.982 g/m² evaporated by day 110. Its global water-balance error
is approximately −8.8e-9 kg/m². This is a partial pilot, not the annual
quantity; the final annual values are recorded separately.

The new roof layout and assumptions remain the final Sunflex / 160 mm wool /
DHF / 200 mm wool / OSB / 50 mm wool / gypsum experiment, including the
absence of a separate empty service gap, sd = 0.045 m, 25/20 °C indoors and
50% RH. Full runs use July–June cycles and export numeric terminal states
for repeated-year checks. The manufacturer tolerance, actual weather and
roof boundary conditions remain physical uncertainties beyond solver budget
closure. Outputs are in `sandbox/roof-runs/surface-condensate-20261202/`.

[Fraunhofer's November 2026 condensate-runoff guidance](https://wufi.de/download/guideline/Guideline_Risk_of_interstitial_condensate_runoff_20261111.pdf)
distinguishes transient retained condensate from Glaser accumulation and
assesses retention according to the adjacent insulation, surface and slope.
It does not justify treating any universal gram-per-square-metre limit as
a complete moisture-safety approval for this prototype.

The annual calculation initially stalled at a February wet/dry transition.
Tracing the accepted and rejected steps showed a numerical boundary-node
problem, rather than a new interior condensation location. V3/V4 active-set
changes alone did not resolve it. V5 supplies the analytic derivative of
the storage actually used by `Mesh.system_conserv`: that function linearly
interpolates log(-Pc) and temperature at quadrature points, whereas the
ordinary HAMOPY capacity matrix assumes a different interpolation. The
conserved storage, quadrature and material laws themselves are unchanged.
An independent ten-direction finite-difference check spanning Pc = −1 to
−1e8 Pa gives maximum relative derivative errors of 9.21e-10 (moisture) and
1.91e-10 (energy). The manufactured condensation, evaporation and dry-limit
checks also pass with V5. The previously stalled February–June interval
then completes with mass closure 7.3e-11 kg/m². Failed diagnostic runs are
retained separately; they are not reported as physical roof failures.

Final numerical inputs are in `sandbox/roof-input-surface-condensate-v5/`.
Execute them only through the existing sandbox, e.g.:

```bash
bash hamopy-sandbox.sh sandbox/roof-input-surface-condensate-v5 /tmp/roof-film-validation validate_film.py
bash hamopy-sandbox.sh sandbox/roof-input-surface-condensate-v5 /tmp/roof-storage-validation validate_storage.py
bash hamopy-sandbox.sh sandbox/roof-input-surface-condensate-v5 /tmp/roof-film-annual main.py
```

Each output directory must be new. No HAMOPY import or execution takes
place on the host. The analysis/plotting helper only reads numeric outputs:

```bash
.venv-pdf/bin/python -I sandbox/analyze-surface-condensate.py sandbox/roof-runs/surface-condensate-20261202
```

`hotter_y1` is a completed full first July–June cycle, using V2 with the
same conservation equations and accepted-step residual checks. It peaks
at 2.682 g/m² retained water, forms and evaporates 11.481 g/m² over the
year, and ends without retained surface liquid. About 1.660 g/m² of the
gross formation occurs below zero; the model treats this as liquid water
equivalent and does not resolve frost. `typical_y1_v5` is the full first
typical-weather cycle with the corrected derivative. All annual values,
water-balance errors and wet durations are exported to `results.json` and
`summary.csv`; the plots and assumptions are in
`surface-condensate-results.pdf`.

Separate November refinements double the mesh and reduce the maximum time
step to 1,800 s, restarting from interpolated coarse October-end fields.
Their maximum retained quantities are 2.186 g/m² (typical) and 2.753 g/m²
(hotter). A second hot July–November interval, restarted from the first
year's terminal fields, peaks at 2.666 g/m². This 153-day repeat checks the
effect of initial moisture on the peak season; it is not a full second
annual cycle or a long-term equilibrium proof. `sensitivity-checks.json`
records these checks separately. The early failed `typical_y1` and its
restart diagnostics are excluded from the final annual plots.

The completed V5 typical-weather year retains at most 2.131 g/m² at one
time, forms and evaporates 6.528 g/m² over the year, and ends with zero
retained surface water. Its annual water-balance error is 5.39e-10 kg/m².
About 1.425 g/m² (21.8%) of the gross formation occurs below zero and
therefore has the same frost-interpretation limitation. November refinement
increases the typical peak by 2.58%; the hotter peak increases by 2.66%.
The refined peak estimates are thus about 2.2–2.8 g/m², or approximately
2–3 ml/m², under the stated assumptions. They are numerical screening
quantities, not a validated moisture-safety limit or roof approval.

### DHF thickness and 40 mm exterior insulation experiment (2 December 2026)

The user confirmed that the moved insulation is **outside the DHF**, to warm
the board. The experimental input template is
`sandbox/roof-input-dhf-40mm-20mm/`; separate immutable case snapshots and
outputs are in `sandbox/roof-runs/dhf-40mm-20mm-20261202/`.

The four combinations are 15/20 mm DHF, each with 0/40 mm mineral wool
outside it. These are comparisons with the current house-model assembly:
200 mm between rafters, 200 mm below rafters, 15 mm OSB and the existing
inner vapour membrane. The exterior-wool variants move 40 mm from below
rafters, leaving 160 mm there. All retain 400 mm total wool, with no wool
on the room side of OSB. They do not reuse the previous 410 mm wool / 50 mm
inner-wool experimental geometry. This is a simulation-only study; the
house model and official assemblies are unchanged.

The existing fixed-sd membrane proxy is 6.45 m. The outer underlay uses the
selected Sunflex Contact PRO's nominal sd = 0.045 m in **all** new cases;
the older current-house baseline used an assumed 0.1 m and is therefore
not substituted for the new matched control. The original current-house
interior finish stays at lumped R = 0.38 m²K/W and sd = 0.28 m, representing
the 30 mm service cavity, 25 mm plasterboard and internal surface film.
The DHF thickness changes while its density, sorption, vapour-resistance
curve, conductivity and heat capacity remain the same EGGER proxy. Thus a
20 mm board has one third more dry mass and storage at a given moisture
percentage, but also one third more vapour resistance at a given RH. This
is not an assumption that extra mass simply dilutes equilibrium moisture.

Typical weather and the existing +4 K May–September/same-RH sensitivity
are checked separately at 25 °C winter / 20 °C summer and 50% indoor RH.
Two July–June years are requested, with second-year metrics and changes
from the first reported explicitly. The exact-storage-derivative surface
reservoir solver from V5 is unchanged; only the roof-layer constructor is
generalized to insert exterior wool and subtract its thickness from the
under-rafter zone. All eight cases use the same solver, including controls
without exterior wool, and retain its per-step/global conservation checks.

As before, the shaded ventilated-roof screen excludes solar/night-sky
radiation, leaks, liquid redistribution and ice. Condensate remains at the
underlay until evaporation; water transfer through wool to DHF is not
included. A complete roof moisture or mould assessment is not inferred.

The initial two-year jobs were deliberately stopped at accepted monthly
checkpoints and continued in shorter segments to stay within the unchanged
600 CPU-second sandbox limit. `segments/<case>/prefix` preserves those
initial logs/checkpoints. `year1_tail` completes the first year; `year2_a`
and `year2_b` cover July–December and January–June of the second year.
`sandbox/dhf-study-segments.py` prepares numeric restart inputs and assembles
the consecutive accepted output. The interrupted prefix has logged monthly
water-budget closure, while full per-step audit summaries are retained for
all complete restart segments, including the whole second year. The final
combined output is explicitly marked as an assembly of restart segments.

Reproduce a segment in a **new** output directory through the sandbox:

```bash
bash hamopy-sandbox.sh sandbox/roof-runs/dhf-40mm-20mm-20261202/segments/outer40_typical/year2_a_input /tmp/roof-outer40-NEW main.py
.venv-pdf/bin/python -I sandbox/analyze-dhf-thickness-insulation.py sandbox/roof-runs/dhf-40mm-20mm-20261202
```

The host-side analysis imports no HAMOPY code. It verifies case geometry,
weather/setpoints, complete hourly samples, source isolation and water
budgets, then exports mean/local board moisture, RH/temperature exposure,
stored water per area, annual condensate and cycle-to-cycle differences.

The separate stdlib-only `sandbox/check-dhf-insulation-cold-spell.py` checks
the same variants in a steady −15 °C / 25 °C, 50% RH interior diffusion
bound, with outdoor RH 80/90/95%, the low tabulated OSB sd = 2.28 m and DHF
mu = 12. It uses liquid-water saturation pressure and no sorption or ice;
uncapped RH above 100% indicates a breakdown of the dry-state assumption,
not a computed physical supersaturated state or condensate mass. Its output
is `steady-cold-diffusion-screen.json`. This diagnostic is kept separate
from the transient typical year, whose minimum outdoor temperature is
approximately −7.8 °C.

All eight two-year cases completed through their restart segments, with
17,520 finite consecutive hourly rows per case and identical exported
climates/setpoints across each four-case comparison. Second-year results
(typical / hotter-summer sensitivity; moisture is water as % of dry mass):

| Variant | Peak mean DHF moisture | Peak DHF face RH | Cumulative days mean DHF moisture >15% |
| --- | ---: | ---: | ---: |
| 15 mm DHF, no exterior wool | 16.72 / 17.07% | 89.77 / 90.05% | 76.9 / 106.7 |
| 15 mm DHF, 40 mm exterior wool | 12.78 / 13.42% | 80.20 / 80.76% | 0 / 0 |
| 20 mm DHF, no exterior wool | 16.17 / 16.52% | 89.50 / 89.77% | 69.2 / 85.3 |
| 20 mm DHF, 40 mm exterior wool | 12.58 / 12.99% | 80.30 / 80.91% | 0 / 0 |

The 40 mm move produces a much larger reduction than changing DHF thickness.
Thicker DHF buffers the mean-moisture peak by about 0.55 percentage point
without exterior wool, but barely changes its maximum face RH. It contains
more total sorbed water: in typical weather the peak is 1.99 kg/m² for the
20 mm control versus 1.54 kg/m² for 15 mm. This is moisture held in the
board, not free liquid condensate. Neither reference threshold alone is a
structural-failure or mould criterion.

Second-year free condensate at the outer underlay stays below 0.283 g/m²
at any time across all cases, with zero retained at year-end. The 15 mm
DHF / 40 mm exterior-wool case has no free condensate in typical weather
and a 0.078 g/m² peak in the hotter sensitivity. The 20 mm / 40 mm case
peaks at 0.033 / 0.282 g/m². Liquid routing through insulation remains
excluded, rather than demonstrated impossible.

The exterior-wool variants also reduce OSB surface RH, but the hotter-summer
peaks remain 87.79% / 87.17% for 15/20 mm DHF respectively. No all-season
mould-safety approval follows. End-year mean-moisture changes between the
two cycles are below 0.000159 percentage point for either board, without a
modeled increase. The maximum absolute combined two-year water-budget
closure error is 6.32e-9 kg/m².

The four typical-weather December periods were independently rerun with
doubled mesh and maximum 1,800 s timestep, restarting from interpolated
coarse second-year November-end fields. December DHF mean-moisture peak
differences are below 0.0111 percentage point and face-RH peak differences
below 0.138 point. These are December numerical checks, not fully refined
annual cycles; the 20 mm control's annual mean-moisture peak occurs in
January. Full values are in `refinement-checks.json`.

`dhf-insulation-comparison.pdf` has DHF, OSB, condensate and summary pages,
with PNG/SVG versions alongside it. `comparison.json` / `.csv` record the
metrics, exposure durations and stability checks. `input-provenance.json`
hashes the original, restart and refinement input snapshots. No official
house geometry, roof height or assembly specification was changed.

### Pavatex 30 mm outside DHF, sd20 and 40 mm inner wool (2 December 2026)

The requested outside-to-inside order is Sunflex Contact PRO / 30 mm
Pavatex / 15 mm DHF / 200 mm between-rafter wool / 140 mm under-rafter wool /
15 mm OSB / fixed sd = 20 m membrane / 40 mm wool / gypsum. The model's
25 mm gypsum thickness is retained, without an extra empty service cavity.
Mineral wool totals 380 mm, plus the 30 mm wood-fibre board. Indoor climate
remains 25 °C winter / 20 °C summer at 50% RH. The official house geometry
and assembly specifications remain unchanged.

The user's [DEK item 3010504180](https://www.dek.cz/produkty/detail/3010504180-pavatex-isolair-multi-30mm-610x1880-pd)
now displays the title ISOLAIR 30 mm, despite retaining MULTI in its URL.
Its density is 200 kg/m³, declared conductivity 0.044 W/(m K), and mu = 3.
The matching [manufacturer ISOLAIR sheet](https://www.pavatex.de/fileadmin/produkt/Produktinformationen/Pavatex/PI_ISOLAIR.pdf)
also gives cp = 2100 J/(kg K). The [Czech MULTI declaration](https://pavatex.cz/wp-content/uploads/2022/11/DoP_CZ_Isolair-Multi.pdf)
distinguishes the 30–35 mm grade (lambda 0.044, compression class 200 kPa)
from thicker/lighter variants. The new simulation therefore does not use
the newer 40 mm MULTI's 160 kg/m³ density or 0.043 conductivity.

Product-specific sorption and liquid-transport curves were not located.
The primary **explicit proxy** is the mean water/dry-mass sorption curve in
[Slimani et al. (2019), Applied Sciences 9, 2359, Table 1](https://www.mdpi.com/2076-3417/9/11/2359),
measured on a different 146 kg/m³ wood-fibre insulation. Its mass-based
curve is applied at the product density 200 kg/m³; only the 100% RH endpoint
is linearly extrapolated from 93–97% RH. A second sensitivity uses the
existing measured EGGER DHF fibreboard mass curve at the same Pavatex
density, mu, lambda and cp. Neither is measured ISOLAIR sorption data, and
the two curves are not validated upper/lower bounds. Pavatex moisture
percentages must be identified as proxy-dependent estimates.

Manufacturer PDFs, the open-access paper, extracted text, source data and
hashes are retained in `sandbox/roof-runs/pavatex-30mm-20261202/sources/`.
No downloaded code is executed on the host. The separately editable template
is `sandbox/roof-input-pavatex-30mm/`, with dedicated input snapshots for
the two sorption proxies and typical/+4 K summer climates. The underlying
audited HAMOPY copy and V5 surface-reservoir solver are unchanged.

The driver explicitly inserts the Pavatex before DHF, models the fixed-sd
membrane immediately on the room side of OSB, then inserts 40 mm wool.
The numerical membrane is 0.25 mm with mu = 80,000, so sd = 20 m; this
negligible-storage numerical thickness does not select a membrane product.
Reported nodes are at both faces of Pavatex, DHF, OSB and the inner membrane.
The gypsum and indoor surface remain lumped as R = 0.20 m²K/W and
sd = 0.25 m. The outer Sunflex boundary remains sd = 0.045 m.

`sandbox/pavatex-study-segments.py` prepares and assembles four consecutive
half-year sandbox segments per case, preserving numeric terminal states
without changing the existing sandbox limits. Two July–June cycles are
requested; the second year and its change from the first are assessed.
Every segment retains per-step and global water/energy-budget checks.

```bash
# Reproduce a stored half-year segment in a NEW output directory:
bash hamopy-sandbox.sh sandbox/roof-runs/pavatex-30mm-20261202/segments/slimani_typical/p0_input /tmp/roof-pavatex-NEW main.py
.venv-pdf/bin/python -I sandbox/analyze-pavatex-roof.py sandbox/roof-runs/pavatex-30mm-20261202
```

The host-side analysis only reads numeric outputs. The existing shaded
1D screen still excludes solar/night-sky radiation, rain and air leakage,
ice, liquid redistribution and 2D roof/wall details. Condensate, if any,
is retained at the outer underlay until evaporation; no liquid routing
into Pavatex or DHF is calculated. No EGGER structural-use moisture limit
is automatically applied to the different Pavatex product.

One geometry conflict was explicitly reported while the simulation ran:
with unchanged rafters and wall plates, 140 mm below-rafter insulation
puts the OSB upper edge approximately 18 mm above the ring-beam top at
the inside wall face (the lower edge is approximately 0.5 mm below it).
The exact requested diffusion experiment is still simulated, but adopting
it would need a junction detail to meet the previous OSB-to-ring-beam
requirement. This experiment does not silently change the house geometry.

All four two-year cases completed as four complete half-year segments per
case. Each assembled case contains 17,520 finite consecutive hourly rows;
exact layer order, node positions, setpoints, weather consistency and
water-budget closure are checked by the host-only analysis. Second-year
results, with moisture as water / dry board mass:

| Pavatex sorption proxy / weather | Pavatex peak mean moisture / peak face RH | DHF peak mean moisture / peak face RH | OSB peak mean moisture / peak face RH | Outer free condensate |
| --- | ---: | ---: | ---: | ---: |
| Research wood fibre / typical | 14.09% / 89.53% | 13.18% / 77.92% | 9.14% / 75.86% | 0 g/m² |
| Research wood fibre / hotter | 14.38% / 89.99% | 13.70% / 79.35% | 11.47% / 86.65% | 0 g/m² |
| Alternative fibreboard / typical | 15.40% / 88.59% | 13.13% / 77.74% | 9.14% / 75.96% | 0 g/m² |
| Alternative fibreboard / hotter | 15.76% / 89.00% | 13.64% / 79.09% | 11.48% / 86.72% | 0 g/m² |

No modeled free condensate forms at the outer Sunflex membrane in either
year. The second-year inner sd20 membrane reaches approximately 63.3% RH
in typical weather and 71.6% in the hotter sensitivity. Average DHF moisture
never exceeds 15%. All three boards' end-year changes between cycles are
below 0.000783 percentage point. Maximum absolute two-year water-budget
closure error across cases is 1.424e-8 kg/m².

The Pavatex outer face remains the most humid wood-based surface. It has
160–208 cumulative hours above 85% RH while warmer than 5 °C, depending on
weather/proxy. This is a screening indicator, not a mould prediction or
an automatic product failure. Summer OSB face RH still approaches 87% in
the hotter case. Neither a generic DHF 15% criterion nor annual stability
establishes Pavatex product acceptability or complete roof moisture safety.

The first-year December / typical and August / hotter periods were rerun
with doubled mesh and maximum 1,800 s timestep, restarting from the
preceding coarse month. Board mean-moisture peak changes are below 0.0099
percentage point. Peak face-RH changes are below 0.132 point except for
the hotter-summer OSB outer-face peak, which rises by 0.822 point. These
are two one-month resolution checks, not fully refined annual runs.

`pavatex-roof-results.pdf` has time histories for all three boards,
membrane RH/free condensate and a summary/input page; PNG/SVG versions
are alongside it. `comparison.json` includes warm/humid exposure durations,
local and mean water contents, annual film totals, stability and budget
checks. `summary.csv`, `refinement-checks.json`, the source archive and
`input-provenance.json` preserve the numerical evidence and input hashes.


Pavatex humidity / mould follow-up (2 December 2026): the official SOPREMA
Pavatex Neubau & Sanierung brochure, printed page 9, reproduces general
Holzbau Deutschland guidance warning about prolonged or regularly repeated
surface moisture / local RH above 75%, with temperature also governing
mould growth. This is general wood/wood-based-material guidance, not an
ISOLAIR-specific 75% rejection criterion. The ISOLAIR product sheet lists
roof-underlay applications and temporary weather exposure, but no
product-specific 90% RH acceptance limit or mould sensitivity class was
found in the reviewed manufacturer documents. Weather resistance alone
does not establish mould immunity.

A host-side data-only screen is saved as
`sandbox/roof-runs/pavatex-30mm-20261202/mould-threshold-screen.json`.
It checks the existing second-year hourly Pavatex face temperature and RH
against the generic VTT sensitive-material initiation threshold
`max(80, -0.00267*T**3 + 0.160*T**2 - 3.13*T + 100)` below 20 degrees C,
and 80% above, within the 0–50 degrees C growth range. This is only an
initiation-condition screen: it does not calculate growth, drying decline,
a mould index, or a product-specific pass/fail.

The 88.6–90.0% outer-face RH maxima occur at approximately +1.96 degrees C,
where the generic critical RH is approximately 94.5%. However, warmer
periods also occur: near 11.9 degrees C, outer-face RH reaches 88.2–89.6%,
above the generic approximately 80.9% initiation threshold. Across the four
cases the outer face exceeds the temperature-dependent threshold for
275–428 cumulative hours in year two; the longest continuous interval is
92–94 hours. The inner face has zero such hours. Thus the cold RH peak is
not by itself evidence of mould, but the complete history cannot be
cleared using peak RH, zero condensate, or stable annual moisture alone.
The model uses proxy Pavatex sorption data and excludes radiative roof
boundary effects; these remain relevant limitations.

Sources:
- https://www.soprema.de/fileadmin/user_upload/40_Broschueren/Broschuere_PAVATEX_Neubau_und_Sanierung.pdf
- https://www.pavatex.de/fileadmin/produkt/Produktinformationen/Pavatex/PI_ISOLAIR.pdf
- https://research.tuni.fi/buildingphysics/finnish-mould-growth-model/
- https://journals.sagepub.com/doi/full/10.1177/1744259121995221


### 28 mm timber / no boarding, two membranes and Fermacell experiment (3 December 2026)

The user requested (outside to inside): outer diffusion-open membrane,
optional 28 mm solid timber boarding, 200 + 200 mm mineral wool, inner
membrane directly below all wool, 40 mm installation cavity formed by 40×60 mm timber battens, and three
10 mm Fermacell gypsum-fibre boards. This is a separate experiment; no
house geometry or official assembly specification is changed. The outer
membrane is the recent Sunflex Contact PRO proxy, sd = 0.045 m. The inner
membrane is the recent fixed sd = 20 m assumption, explicitly stated to
the user. There is no DHF, OSB or additional exterior insulation.

Inputs are in `sandbox/roof-input-timber-fermacell/` and immutable case /
phase snapshots in `sandbox/roof-runs/timber-fermacell-20261203/`. The
sandbox-only driver is `sandbox/roof-timber-fermacell.py`;
`sandbox/timber-fermacell-segments.py` prepares half-year snapshots and
assembles exact numeric state continuations. All HAMOPY execution remains
inside the unchanged `hamopy-sandbox.sh` isolation and resource limits.

Fermacell manufacturer data: lambda 0.32 W/(m K), mu 13, density 1150 kg/m3,
cp 1100 J/(kg K). Thus three boards have sd = 0.39 m and R = 0.09375 m2K/W.
The 30 mm unventilated high-emissivity cavity uses R = 0.16 m2K/W and
sd = 0.03 m. As in earlier roof screens, the room finish is represented by
massless equivalent thermal/vapour boundary resistances: R = 0.35375
including Rsi = 0.10, sd = 0.42 m, in series with the inner membrane.
Fermacell sorption/heat storage, paint, joint adhesives and lath bridges
are NOT simulated; no Fermacell moisture prediction is claimed.

Generic spruce boarding uses density 460 kg/m3, lambda 0.13 W/(m K),
cp 1600 J/(kg K). The USDA Wood Handbook equation 4-5, evaluated at 20 C,
provides a generic equilibrium sorption curve, with no hysteresis or
liquid transport. Timber mu = 20 and mu = 50 are separate sensitivity
cases (sd 0.56 / 1.40 m), from published wet/dry reference values; these
are not a fitted humidity-dependent curve or measured selected-board data.
Board joints and their airflow/diffusion effects are not simulated.
`sources.json` records sources, values and formula coefficients.

Initial trials using the previous outer-only condensate reservoir stop
when the wool face of the inner membrane approaches saturation in summer.
These rejected trials are retained as `pilot` / `pilot2` and excluded from
annual results. The accepted `sandbox/two-surface-films.py` extends the
same conserved mass/heat equations to two independently wet/dry boundary
reservoirs. Condensate stays at each membrane until re-evaporation; no
runoff, transfer into wood/wool or ice is calculated. `solver-checks.json`
records exact agreement with the previous dry-branch solver over the
first 72 hours and a 14-day wetting/re-evaporation check. This is internal
verification, not external validation of a complete roof model.

Three typical-weather cases completed two full July–June years each,
52,560 consecutive finite hourly rows in total. Indoor temperature remains
25 C in winter / 20 C in summer with seasonal ramps and constant 50% RH;
Brno-Turany TMYx 2011–2025 is repeated. Second-year results:

| Variant | Peak mean timber moisture | Peak cold-face RH | Peak outer condensate | Peak condensate on wool side of inner membrane |
| --- | ---: | ---: | ---: | ---: |
| No boarding | not applicable | 99.67% | 0 g/m2 | 1.22 g/m2 |
| 28 mm timber, mu 20 | 16.36% | 91.60% | 0 g/m2 | 6.19 g/m2 |
| 28 mm timber, mu 50 | 15.39% | 93.57% | 0 g/m2 | 7.59 g/m2 |

Timber mean moisture never exceeds 20%, but the outermost timber surface
locally reaches 21.72 / 23.03% moisture. Peak outer RH occurs near +8.3 C;
generic sensitive-material initiation screening finds 441 / 706 favourable
hours (longest continuous 78 / 80 hours). This is not a mould index or an
automatic material failure. The no-boarding insulation-field run does not
assess the actual timber rafters that remain in the roof.

Annual gross inner condensate formation is 1.46 / 36.25 / 48.43 g/m2 for
no-board / mu20 / mu50. Almost all evaporates again; June-end retained
inner water is respectively 0 / 0.151 / 0.775 g/m2. Do not equate gross
formation with maximum simultaneous storage, or claim every case is dry
at year-end. Total end-cycle water changes from year one to two are near
zero, -0.000613 g/m2 and -0.374 g/m2; no increasing total inventory is seen.
The mu50 mean timber end-cycle change is -0.00312 percentage point.
Maximum absolute all-years mass-balance error is 4.01e-9 kg/m2; maximum
monthly energy closure error is 0.00227 J/m2.

Doubled mesh / maximum 1800 s timestep checks of first-year July and
December for mu50 complete. Mean timber peak changes by -0.00383 and
-0.01027 percentage point; July inner-film peak increases by 0.356 g/m2
(about 4.3%). These are month-only checks, not fully refined annual runs.
`refinement-checks.json` preserves the details.

Additional +4 K May–September/same-RH exploratory runs are NOT part of the
annual comparison. In the mu50 case, an interior wool node reaches near
saturation at about +20.84 C after 51.59 days; the two-boundary-reservoir
solver cannot quantify distributed bulk condensate and stops without
exporting an unaccepted trial. Other hotter cases complete only the first
half-year and are not continued to annual results. `hotter-diagnostics.json`
records these incomplete diagnostics. No hot-year pass/fail is inferred.

The transient weather minimum is only -7.8 C. The independent stdlib-only
`sandbox/check-timber-cold-bound.py` therefore checks a steady -15 C outside /
25 C, 50% RH inside profile at outdoor RH 80/90/95%, using temperature-
weighted sd and the same layer resistances. The no-board dry profile remains
below saturation. Timber mu20 exceeds saturation at 90/95% outdoor RH
(the 90% case is only marginal); mu50 exceeds it in all three humidity
cases. This stationary diagnostic omits sorption buffering and time to
steady state. Uncapped RH above 100% is a dry-state breakdown indicator,
not physical supersaturated air, computed condensate mass or proof that a
short cold spell produces damage. Full values are saved in
`steady-cold-diffusion-screen.json`.

All runs remain 1D insulation-field screens with no solar/night-sky
radiation, rain, air leakage, board-joint convection, ice, bulk liquid
redistribution, 2D rafters or product-specific mould-growth calculation.
Stable typical-year moisture is not a complete roof-safety demonstration.

`timber-fermacell-results.pdf` has five pages of time histories, annual
results, inputs, limitations and cold/hot diagnostics. PNGs are alongside;
editable SVG plots are in its `src/` directory. `comparison.json`,
`summary.csv`, `cycle-stability.json`, `input-provenance.json`, source data,
accepted monthly states and conservation audits preserve the evidence.
The own host-side analysis imports no HAMOPY code:

```bash
.venv-pdf/bin/python -I sandbox/analyze-timber-fermacell.py sandbox/roof-runs/timber-fermacell-20261203
/usr/bin/python3 -I sandbox/check-timber-cold-bound.py sandbox/roof-runs/timber-fermacell-20261203/steady-cold-diffusion-screen.json
# Reproduce an isolated segment in a NEW output directory:
bash hamopy-sandbox.sh sandbox/roof-runs/timber-fermacell-20261203/segments/timber50_typical/p0_input /tmp/roof-timber-NEW main.py
```

Sources:
- https://www.fermacell.com/cz-cs/produkty/steny/sadrovlaknite-desky
- https://www.dek.cz/produkty/detail/3630453350-fermacell-10-deska-2000x1250x10mm-60ks-pal
- https://www.egger.com/get_download/03914b22-7290-4c5f-979a-977e06d0337a/Brochure_Timber_2017.pdf?country=DK
- https://www.fpl.fs.usda.gov/documnts/fplgtr/fplgtr282/fpl_gtr282.pdf
- https://www.sunflex.cz/folie-sunflex/sunflex-contact-pro/
- https://cdn.standards.iteh.ai/samples/40968/eef030b005bd4146b90cddaf78c64f06/ISO-6946-2007.pdf


### Move 40 mm wool inside the roof vapour membrane (3 December 2026)

The user accepts a 25% timber-moisture screening threshold and requested:
outer membrane / 28 mm timber / 200 mm between-rafter wool / 160 mm
under-rafter wool / 40 mm service zone filled with wool / 3x10 mm Fermacell.
The inner membrane is retained immediately BELOW the 160 mm wool and ABOVE
the 40 mm service wool, as explicitly stated to the user. It retains the
recent fixed sd = 20 m assumption; the outer Sunflex remains sd = 0.045 m.
The total wool remains 400 mm. There is no empty service cavity in the new
assembly. This updates experimental simulation inputs only; no house
geometry or official assembly specification is changed.

The 40 mm service wool now has explicit heat/moisture storage, rather than
being a lumped boundary resistance. The computational layers are timber
0.028 m / wool 0.200 m / wool 0.160 m / resistance-only membrane 0.00025 m /
wool 0.040 m. Both membrane faces and the service-wool inner face are
reported. The negligible-storage numerical foil has mu = 80000, sd = 20 m.
Only Fermacell remains an equivalent thermal/vapour boundary: R = 0.09375
m2K/W, sd = 0.39 m, plus Rsi = 0.10. No Fermacell storage is simulated.
Timber/basic properties, generic USDA sorption, wool parameters, Brno TMY,
25 C winter / 20 C summer and 50% indoor RH are retained from the control.
Both constant timber mu = 20 / 50 and typical / +4 K May-September,
unchanged-RH weather are tested. The latter is a warmer AND more humid
sensitivity, not solar heating.

The initial `sandbox/roof-runs/timber-inner40-20261203/` two-reservoir trials
are development diagnostics, excluded from final annual tables. The hotter
mu50 run stops after 18.52 days because an additional wool node saturates.
To calculate water quantities rather than stop there, the final experiment
uses `sandbox/nodal-condensate.py`: the same mass/heat-conserving active-set
equations, with immobile free-liquid storage allowed at each computational
node. No capillary redistribution, drainage, gravity, rain or ice is added.
Outer-surface, inner-membrane-node, bulk, and combined interior inventories
are separately exported. Combined interior water EXCLUDES the outer
surface and includes the inner membrane plus all other internal free water.
Its peak is evaluated simultaneously; individual regional peaks are not
added together. The liquid vector is passed unchanged through monthly and
half-year restart states.

The driver `sandbox/roof-timber-inner40-nodal.py` and helper
`sandbox/timber-inner40-nodal-segments.py` execute only inside the unchanged
`hamopy-sandbox.sh` isolation/resource limits. Final immutable inputs,
complete outputs and numeric restarts are under
`sandbox/roof-runs/timber-inner40-nodal-20261203/`.
The trusted host-side analysis imports no HAMOPY code.

The extended solver agrees exactly with the previous dry branch over the
first 72 hours. Its original-geometry 14-day condensate peak differs by
0.19%; additional temporary active nodes change adaptive timestep/rejection
sequences after wet transitions, so complete hourly histories are not
claimed identical. The hotter 31-day pilot continues through the former
bulk-saturation limit and conserves water/energy. `solver-checks.json`
records the actual differences and audits. This is branch/conservation
verification, not external validation of a complete hygrothermal model.

Four cases complete two July-June years each: 70,080 finite consecutive
hourly records. Second-year results follow. Timber maximum is checked at
ALL boarding mesh nodes over accepted solver steps; the 25% screen is not
implemented as a physical clamp, and no universal biological-durability
claim is inferred from it.

| Case | Peak mean wood moisture | Peak any-node wood moisture | Peak interior free water g/m2 | Annual gross interior formation g/m2 | June-end interior water g/m2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| timber20_typical | 16.36% | 21.72% | 5.09 | 25.76 | 0.00 |
| timber50_typical | 15.39% | 23.03% | 6.43 | 36.29 | 0.00 |
| timber20_hotter | 16.38% | 21.73% | 14.88 | 213.09 | 9.36 |
| timber50_hotter | 15.40% | 23.03% | 21.16 | 232.28 | 9.49 |

In typical weather, peak interior water falls from 6.186 to 5.089 g/m2 for
mu20 (-17.74%) and 7.585 to 6.432 g/m2 for mu50 (-15.20%). Annual gross
formation falls from 36.248 to 25.755 g/m2 (-28.95%) and from 48.434 to
36.293 g/m2 (-25.07%). At the previous critical August event, the inner
membrane is 0.85 / 0.93 K warmer. Brief saturation and condensate still occur.
The boarding mean-moisture changes relative to the old layout are under
0.002 percentage point, and no boarding mesh node exceeds 25% in any case.
There is no modeled free liquid at the wood nodes or beneath the outer
membrane. The physical rafters and laths remain excluded from this 1D
insulation-field section.

Typical-weather cases end June with zero retained liquid. Hotter cases
retain about 9.36 / 9.49 g/m2 then, during the ongoing warm season, but dry
during winter. Total inventory changes from the first to second year are
negative in all cases; their absolute values are below 0.373 g/m2. Thus no
increasing total annual inventory is seen over these two cycles. Gross
formation is not annual accumulation: repeated evaporation/condensation
and vapour transfer between wet nodes can be counted more than once.

The original-geometry typical controls come from the complete previous
`timber-fermacell-20261203` runs (400 mm wool outside the membrane, 30 mm
empty inner cavity). The previous hotter annual controls were incomplete;
no annual before/after percentage is claimed for hotter weather.

The doubled-mesh / maximum 1800 s timestep checks cover hotter July and
typical December, for mu50. July combined-water peak changes from 31.781
to 32.339 g/m2 (+1.76%); local allocation is less resolved, with the small
bulk peak changing from 0.009 to 0.149 g/m2. Report combined water for the
comparison, without claiming precise individual-droplet locations.
December mean wood peak changes by -0.0103 percentage point, and maximum
local wood moisture rises from 23.035 to 23.181%, remaining below the
requested screen. These are month-only checks, not fully refined annual
runs. `refinement-checks.json` preserves the details.

Maximum absolute second-year monthly mass-closure error is 1.046e-09 kg/m2;
maximum monthly energy-closure error is 0.003306 J/m2.

Remaining scope: shaded 1D vapour/heat transfer with immobile liquid storage;
no solar/night-sky radiation, rain, air leakage, liquid routing, ice,
board-joint airflow, 2D rafters/laths or mould-growth prediction. The weather
minimum is only -7.8 C. The model extension is not independently validated
as a complete roof model, and the 25% reporting threshold does not establish
product-specific durability.

`timber-inner40-results.pdf` contains time histories, before/after tables,
wood-moisture screens, inputs and limitations. PNG figures are alongside;
editable SVG plots are in `src/`. `comparison.json`, `summary.csv`,
`input-provenance.json`, `sources.json`, full hourly data, adaptive-step
moisture maxima and conservation/restart audits preserve the evidence.

```bash
.venv-pdf/bin/python -I sandbox/analyze-timber-inner40.py sandbox/roof-runs/timber-inner40-nodal-20261203
# Reproduce one isolated segment in a NEW output directory:
bash hamopy-sandbox.sh sandbox/roof-runs/timber-inner40-nodal-20261203/segments/timber50_typical/p0_input /tmp/roof-inner40-NEW main.py
```


INTELLO in the timber / 40 mm inner-wool roof (3 December 2026):
`sandbox/roof-timber-inner40-intello.py` replaces only the fixed inner sd20 m
membrane of the preceding nodal-liquid experiment with the existing
humidity-variable INTELLO curve. Outside to inside: Sunflex Contact PRO
sd0.045 m / 28 mm spruce proxy / 200 + 160 mm wool / INTELLO / 40 mm wool /
3x10 mm Fermacell. The whole 400 mm wool thickness is explicit. Fermacell
remains an equivalent boundary resistance without its own heat/moisture
storage. Indoor conditions remain 25 C winter / 20 C summer and 50% RH.
No official house geometry, drawings or assembly specifications are changed.

The sd(RH) data are the graph-derived approximation already documented in
`roof-input-smart-membrane/smart-membrane-curve.json`: monotone log-sd PCHIP
through manufacturer charts 10/11, not a laboratory/WUFI dataset. Arithmetic
mean physical RH at both membrane faces controls a uniform membrane
resistance, updated at every nonlinear matrix assembly on the actual copied
solver mesh. There is no calendar switch or assumption of sd0.25 m throughout
summer. All calculations execute in the unchanged isolated HAMOPY sandbox.

A 72-hour constant-sd20 override reproduces ALL original pilot hourly
outputs exactly. Enabling humidity control changes membrane RH by up to
4.43 percentage points in that pilot and applies varying coefficients.
`implementation-checks.json` and `numerical-checks.json` retain the evidence.
The upstream-code integrity manifest and isolation probes pass.

Four independent cases complete two July-June years, assembled from four
consecutive half-years with exact PC/T and all nodal-liquid restart states.
`timber-inner40-intello-segments.py` prepares and verifies these segments.
There are 70,080 finite consecutive hourly rows in total. The matched fixed
controls are the complete `timber-inner40-nodal-20261203` runs, with identical
weather, geometry, material proxies, finish and indoor schedules.
Second-year results:

| Case | Fixed peak liquid g/m2 | INTELLO peak liquid g/m2 | Fixed gross formation g/m2/year | INTELLO gross formation g/m2/year | INTELLO peak mean wood | INTELLO peak local wood |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| timber20_typical | 5.089 | 0.000 | 25.755 | 0.000 | 16.30% | 21.71% |
| timber50_typical | 6.432 | 0.000 | 36.293 | 0.000 | 15.25% | 23.01% |
| timber20_hotter | 14.883 | 1.518 | 213.093 | 2.574 | 16.31% | 21.71% |
| timber50_hotter | 21.157 | 0.686 | 232.279 | 0.703 | 15.20% | 23.00% |

Liquid is simultaneous combined interior free-water storage; gross formation
may count repeated condensation/evaporation, not annual accumulation.
INTELLO removes modeled liquid in typical weather. Hotter-weather peak
reductions are 89.8% (mu20) and 96.8% (mu50); gross annual formation falls
from 213.09 / 232.28 to 2.57 / 0.70 g/m2. Hotter still means +4 K during
May-September with unchanged RH: warmer AND more humid, not solar heating.

There is no winter liquid, no liquid at the wood nodes or beneath the outer
underlay, and zero accepted-step hours above the requested 25% wood screen.
The ordinary-year maximum local timber moisture is about 23.01%. Timber
moisture changes little relative to the fixed membrane. All cases end June
with zero liquid, and total water inventory falls slightly between years:
absolute cycle changes are below 0.178 g/m2. These two cycles show no growing
annual inventory; they do not establish universal long-term durability.

Effective sd in December-February has a median of 22.7-23.2 m. June-August
medians are 6.1-9.1 m, but during the critical humid events it falls to
0.25-0.254 m. This event-dependent opening is what the old OSB-containing
experiment did not achieve.

Additional winter check: for each membrane, its own preceding December
state after six conditioning months starts a January run. Set 336
half-hour-stamped hourly weather observations to -15 C, retaining their
RH; interpolation gives a 335-hour plateau and ramps at the two edges.
Indoor conditions are 25 C / 50% RH. Neither case produces liquid. Maximum
local wood moisture is 20.56% fixed / 20.54% INTELLO. This is a separate
cold-spell sensitivity, not a replacement annual weather file or a freezing
physics model. Actual input weather and boundary histories are retained.

Double-mesh / maximum 1800 s checks:
- Hot August, mu20: peak interior water 1.537 -> 1.897 g/m2; local wood
  maximum 15.810 -> 15.830%. The small remaining liquid quantity is not
  precise to hundredths of a gram; the large comparison improvement is robust.
- Typical December, mu50: no liquid on either mesh; local wood maximum
  23.011 -> 23.158%, still below the requested screen.
These are one-month refinements from identical preceding coarse-mesh states,
not fully refined annual runs. Maximum absolute second-year monthly mass
closure is 7.573e-10 kg/m2 and energy closure 0.002819 J/m2.

Earlier failure: the OSB/DHF roof kept summer INTELLO resistance around
7-10 m at median and never below roughly 3.8-4.2 m, versus a 6.45 m fixed
reference. It therefore did not provide extra useful summer drying while
OSB remained in the inward drying path. The separate midpoint experiment
placed INTELLO between 200 + 200 mm wool, making it cold enough for winter
RH around 99%. The present roof has no OSB/DHF and leaves only 40 mm wool
on the room side. These are different assemblies and moisture conditions.
Inner-membrane changes also could not remove the old outer DHF's exposure
to the outdoor humidity cycle.

Scope remains a comparative 1D insulation-field screen with immobile nodal
liquid. No 2D rafters/laths, rain, leaks, airflow, solar/night-sky radiation,
ice, capillary flow, drainage or mould-growth prediction. The requested
25% screen is not a product-specific biological/structural acceptance rule.
The manufacturer curve is approximated from a drawing; actual membrane
kinetics/hysteresis are not simulated. Fermacell moisture is not predicted.

Results: `sandbox/roof-runs/timber-inner40-intello-20261203/`, including
`timber-intello-results.pdf` (four pages), PNG previews, editable SVGs in
`src/`, `comparison.json`, `summary.csv`, complete hourly data and solver
states. `numerical-checks.json` records pilots/refinements/cold spell;
`execution-input-provenance.json` hashes every base and actual restart input,
plus analysis sources. `sources.json` preserves material/curve references.

```bash
/usr/bin/python3 -I sandbox/check-timber-intello.py
.venv-pdf/bin/python -I sandbox/analyze-timber-intello.py
# Reproduce one segment in a NEW output folder:
bash hamopy-sandbox.sh sandbox/roof-runs/timber-inner40-intello-20261203/segments/timber50_typical/p0_input /tmp/roof-intello-NEW main.py
```

Roof moisture experiment: 60 mm wool above 24 mm boarding (8 December 2026)
----------------------------------------------------------------------------

The requested single case is saved under
`sandbox/roof-runs/timber24-outer60-intello-20261208/`. Outside to inside:
SOLITEX MENTO 3000 sd0.05 m / wool60 mm / timber24 mm / wool200 mm between
rafters / wool100 mm below rafters / humidity-variable INTELLO / wool40 mm /
Fermacell3×10 mm. Total wool stays 400 mm. The existing ventilated/shaded
outdoor boundary, Brno typical weather, wood μ50 proxy, INTELLO curve and
25°C winter / 20°C summer / 50% RH indoor conditions are retained.
Fermacell remains an equivalent boundary resistance without moisture storage.
No official model, drawing or selected future assembly was changed.

Only this case ran: two consecutive July–June years at the original mesh,
with no hotter-weather case, μ20 sensitivity, cold-spell test or refinement.
Four half-year segments retain exact PC/T and all nodal-liquid states inside
the unchanged `hamopy-sandbox.sh` isolation/resource limits. The driver
`sandbox/roof-timber24-outer60-intello.py` adds an explicit outer wool layer
and correctly offsets both timber diagnostic faces and the timber node mask;
`sandbox/timber24-outer60-intello-segments.py` prepares and assembles segments.
All 17,520 hourly rows, layer sizes/positions and restart continuity are checked.

Second-year peak local wood moisture is **16.112%**, peak thickness mean
**12.759%**, and summer minimum mean **10.360%** (dry mass basis).
No free liquid occurs inside the assembly or in the wood. At the outer
underlay, peak retained liquid is **0.1022 g/m²**, gross annual formation
**0.1206 g/m²**, and final retained liquid is zero. Total water inventory
changes by **−0.0597 g/m²** between year ends, rather than accumulating.
Maximum monthly mass closure is 6.16e-11 kg/m²; energy closure 0.00142 J/m².

The existing reference's local/mean peaks were 23.008% /15.246%, but it used
28 mm timber, Sunflex sd0.045 m and no outer wool. No matched 24 mm /MENTO
control was run, so the comparison also includes boarding/underlay changes.
This remains a comparative 1D screen, excluding air leaks, rain, solar/sky
radiation, 2D rafters, liquid redistribution/drainage, ice and mould growth.

Read `results.md`, `summary.json`, `moisture.png` /`moisture.svg` and the full
hourly output in that run directory. `execution-input-provenance.json`
records actual phase inputs, including restart states; `sources.json` links
unchanged inherited material/weather data and the checked MENTO sd value.
To reproduce one segment in a new output directory:

```bash
bash hamopy-sandbox.sh sandbox/roof-runs/timber24-outer60-intello-20261208/segments/timber50_typical/p0_input /tmp/roof-timber24-outer60-NEW main.py
```

The analysis/report scripts read completed numeric outputs without importing
HAMOPY or running further cases:

```bash
.venv-pdf/bin/python -I sandbox/analyze-timber24-outer60-intello.py
.venv-pdf/bin/python -I sandbox/report-timber24-outer60-intello.py
```

Roof counterfactual: remove inner membrane (8 December 2026)
----------------------------------------------------------

`sandbox/roof-runs/timber24-outer60-no-membrane-20261208/` tests exactly the
preceding 60 mm outer-wool /24 mm timber case with its inner membrane
removed. It is **not a real airflow-leakage simulation** and does not change
the intended construction: the user retains INTELLO. Fermacell resistance
is retained. No convective transport, pressure-driven leak or local bypass
is introduced; full membrane removal is not a calibrated leak-size model.

`sandbox/roof-timber24-outer60-no-membrane.py` removes the membrane element,
its vapour resistance, thermal resistance and negligible artificial storage;
it does not substitute a weak membrane. Retained wool is still 60 +200 +100
+40 mm. `membrane_*` output columns mark the former interface in continuous
wool, not an actual membrane; effective sd is zero and coefficient updates
are zero. The same isolated HAMOPY sandbox, source-integrity checks,
wood μ50/sorption proxy, weather, indoor 25°C winter /20°C summer /50% RH,
initial RH, original retained-layer mesh and timestep settings are used.
Only one two-year case ran, without refinements or other sensitivities.

Second-year results against the completed matched INTELLO control:

| Metric | INTELLO | No inner membrane |
| --- | ---: | ---: |
| Peak local sorbed timber moisture, % dry mass | 16.112 | 28.838 |
| Peak thickness-mean sorbed moisture, % dry mass | 12.759 | 18.690 |
| Summer minimum thickness-mean moisture, % dry mass | 10.360 | 9.739 |
| Peak free liquid at timber nodes/faces, g/m² roof | 0 | 913.483 |
| Peak liquid at outer underlay, g/m² roof | 0.102 | 0.256 |
| Final retained liquid, g/m² roof | 0 | 0 |

Saved winter month-end liquid occurs at x=0.084 m, the timber's inner face
against wool. The wood percentages are sorbed water only: the reported
free liquid is additional, not included in 28.838%. Local moisture exceeds
the previously used 25% screening threshold for about 4599 h in year 2;
that threshold is not a product-specific mould/structural acceptance rule.
Gross interior condensation is 990.849 g/m²/year, with repeated evaporation
possible; retained peak is 913.483 g/m². It dries out by end June. Change
in total water inventory between year ends is only +0.0278 g/m², so this
case shows repeating seasonal wetting, not a material two-year buildup.

`timber24-outer60-no-membrane-segments.py` prepares and assembles four
consecutive half-years with exact PC/T/liquid restarts. Analysis verifies
all 17,520 hourly rows, absence of membrane elements, stack geometry,
identical control boundary series and retained material/configuration
settings. Monthly mass closure is at most 8.34e-11 kg/m² and energy closure
0.000279 J/m². The same exclusions apply: no air leaks, rain, solar/sky
radiation, 2D rafters, liquid redistribution/drainage, ice or mould model;
Fermacell is a boundary resistance without its own storage.

Outputs: `results.md`, `summary.json`, `comparison.png` /`comparison.svg`,
full hourly results and `execution-input-provenance.json` in the run folder.
Analysis/reporting is numeric postprocessing, not another solver run:

```bash
.venv-pdf/bin/python -I sandbox/analyze-timber24-outer60-no-membrane.py
MPLCONFIGDIR=/tmp/matplotlib-roof-no-membrane .venv-pdf/bin/python -I sandbox/report-timber24-outer60-no-membrane.py
# Reproduce one segment into a new output directory:
bash hamopy-sandbox.sh sandbox/roof-runs/timber24-outer60-no-membrane-20261208/segments/timber50_typical/p0_input /tmp/roof-no-inner-membrane-NEW main.py
```
