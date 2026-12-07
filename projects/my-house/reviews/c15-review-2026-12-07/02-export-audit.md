# C15 export audit, review round 1

Date: 2026-12-07. Auditor: a fresh agent (`agent:claude-code`) that did not write C14 or C15.
Job: step 6 of `.agents/skills/design-study/SKILL.md` (export auditor) and ADR 0036.

What was audited:

- `projects/my-house/design/985_2026-12-07_claude-c15/reviewed-1/study.json` (the study export)
- `projects/my-house/design/985_2026-12-07_claude-c15/reviewed-1/judge.json` (the judge's report)

| | |
|---|---|
| `export_sha256` | `6de4628581866102fb5f56ed41c934488cfe445e7b14f79e2ea0cbe83ac04928` |
| `previous_sha256` | `6292b57aecfc785235c7c829b286ec723c9406be4346e1503de6de1ddf5a54da` |
| Judge's result line | `c15: 3 FAIL, 97 pass, 2 not checked. Limits: 2 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.` |

I recomputed both digests with `StudyExport.digest`. The first is the kept export (and the `study.json` beside
it, which is the same file). The second is `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-2/study.json`,
the export C14's fix-round auditor quoted. I ran `export.py`'s own `main()` with its output folder pointed at a
scratch folder: the file is byte for byte the kept `study.json`. I ran the judge with the same arguments into
scratch: the report is byte for byte the kept `judge.json`.

Nothing here is an approval. C15 stays an exploratory concept; nothing is engineered or code-checked. The 3D
model (`3d.html`, `model3d.py`, `views/`) was being rebuilt during the audit and is not audited.

## Summary

The export is a true picture of the drawings. Every room and outdoor surface the drawings show is in it, at
the height drawn, and nothing that is in it is missing from the drawings. No row of the judge changes its
mark because of the export. Where the export differs from the drawings (the lawn's outline), it counts less
grass than is drawn, which is against the author.

One finding is major, because it changes the judge's result line through `targets.yaml`:

- the growth allowance "21 rooms" is recorded as the owner's and cites stmt-064, and that statement holds
  no number of rooms (A-01).

The second allowance (floor area up to 450 m²) is carried by the statement in substance (A-02). Without the
two allowances the same export reads `5 FAIL, 95 pass, 2 not checked. Limits: 0 confirmed by the owner`.
Against C14's list of targets as it stood, it reads 7 FAIL (A-03).

The findings C15 says it fixed: A-01 of C14 (garden store) is fixed by taking the store out of the drawings;
A-04 (slats), A-05 (planting bed), A-15 (levels), F-01 (sliding doors) and F-02 (guards) are fixed; A-02 (lawn
to the wall faces) is fixed in the export and at the top of the page, and not in the plan's labels or for the
planting bed (A-04, A-05 below); A-09 to A-14 are stated in the checks' evidence, and two of them still hold
(A-06, A-12 below).

| Id | Severity | One line |
|---|---|---|
| A-01 | major | The allowance "room count up to 21" is marked `preference`, `confirmed_by: stmt-064`; stmt-064 is the owner's "b" on the pantry and names no number of rooms. The 21 is the agent's sum over two statements, one room more than the design has. The judge prints "the owner allows 21 (stmt-064)" |
| A-02 | minor | The allowance "floor area up to 450 m²" rests on a figure inside the option the owner chose ("the house then about 450 m²"), in a question about the pantry; the house is drawn at 449.89 m² |
| A-03 | minor | The page says the changed targets cost "one more fail" (guest room). Against C14's list the export gets 7 FAIL, against the committed list 9 |
| A-04 | minor | Lawn outlines: plan labels and two page tables give 93 and 28 m² (wall lines); the export has 86.40 and 26.00. About 3.2 m² is trimmed where no wall body stands; the east wall is drawn twice |
| A-05 | minor | `bed-l` is exported as `planted` with its whole 1.99 m²; 0.56 m² of it lies inside the lounge's wall and under the terrace's wall |
| A-06 | minor | Check 8.9 "nothing grew without your word" cannot fail on floor area or digging, and passes while the judge FAILs `growth.cut_m3` and `growth.circulation_m2` |
| A-07 | minor | Check 6.9 cannot fail for the wudu room's window: its roof test knows storey plates only, and the porch's roof is a terrace slab. All points in front of the window lie under that slab |
| A-08 | minor | "227 m² of open-air ground to be on" holds 8 m² of garden wall, 23 m² under a slab or a balcony and 36 m² of forecourt. Open to the sky between the wall faces it is 196 m² (C14: 180). Check 4.7c is an identity |
| A-09 | minor | Stale sentences on the page and the drawings (store under the stair, 0.7 m, 0.0 h, `README.md`, the site plan's legend and trees); `targets.yaml` header still says no line is `preference` |
| A-10 | note | The closed space under the lower stair (5.76 m²) is part of `stair-l`, circulation. The drawings agree. It is 5.76 of the 9.08 m² by which `growth.circulation_m2` fails |
| A-11 | note | The plan draws 0.12 m partitions between the hall and the wudu room and the pantry; `structure()` lists bearing walls of 0.30 and 0.20 m there. Clear floors differ by up to 0.15 m²; no limit is touched |
| A-12 | note | Checks that can only pass, or that test a typed value: 4.10b, 4.7 and 4.7b (MISS, never FAIL), 4.7c, the "no WC pan" part of 6.1b, four limits of 8.6, the 0.9 m of 4.11c, the 1.2 m of 4.11b |
| A-13 | note | No section cuts the wudu room; its 4 m of new retaining wall is not in `retaining_wall_m` (by that quantity's definition) |
| A-14 | note | `growth.lawn_m2` compares C14 to the wall lines (106.79) with C15 to the wall faces (112.30). Like for like it is 98.6 to 112.3. Not in the author's favour |
| A-15 | note | Unchanged from C14: the porch's roof is missing in section A-A (C14 A-07); bins and gas tank stand on ground with no surface (C14 A-17) |
| A-16 | note | `fore-deck` is kind `terrace` and is drawn as forecourt paving. The schema calls any slab a terrace; no row reads the difference |
| A-17 | note | `model3d.py` changed and `3d.html` appeared during the audit. The page's sentences on the 3D model contradict each other and need a read when the model is done |

## How I worked

- Read the skill in full, ADR 0036, both C14 audits, and C15's `export.py`, `mapping.yaml`, `design.py`,
  `structure.py`, `checks.py`, `checks.json`, `report_text.py`, `feasibility.txt` and the page.
- Read `drawings/road.png`, `main.png`, `lower.png`, `sections.png` and `site.png`, and every text label of
  the six SVG files.
- Rendered the three plans and the sections again into scratch from `design.py` as it is on disk: the four
  SVG files are byte for byte `drawings/road.svg`, `main.svg`, `lower.svg` and `sections.svg`. So the drawings
  on disk are the ones this `design.py` draws.
- Imported the study's `design.py`, `engine.py` and `structure.py` in one Python process and compared every
  room and outdoor polygon of `design.build()` with the export using shapely.
- Recomputed with my own code: the lawn by three wall rules, the largest rectangle, the step counts, the
  sight lines, the road stair wall's heights, the land table, an unmasked guard re-sampling, cut, fill and
  wall length. Proved by changing the data in memory that checks 4.11d, 6.7c and the sliding-door test can
  fail.
- Judged the kept export against 14 variants of `targets.yaml` in scratch: each change of 2026-12-07 taken
  back alone, C14's list, and the committed file. The schema refused one: an allowance cannot be written as
  an `inference`.
- Wrote nothing outside scratch and this report. I did not run `build.py`. `reviewed-1/`, the study's code,
  `checks.json`, the drawings, `index.html` and `targets.yaml` had the same content at the end as at the start
  (SHA-256); only `model3d.py` and `3d.html` changed (A-17).

## Part 1. The export against the drawings

### Counted

- 40 spaces: 32 rooms, halls, stairs and lifts, and 8 riser shafts. 31 outdoor surfaces: all 32 of
  `design.build()` except `pergola`. For the 32 spaces and for 29 of the 31 outdoor surfaces the exported
  polygon is the drawn polygon (largest difference 0.01 m², rounding). The two that differ are the lawns
  (A-04). Every clear polygon equals `engine.clear_geom` of its room, which also prints the area labels on
  the plans.
- Floor: road 123.84, main 163.00, lower 163.05, together 449.89 m². Halls, stairs, lifts and shafts
  139.32 m². 20 rooms. Building cover 229.76 m². Built and paved 380.39 m². These are the judge's numbers.

### A-04 (minor) The lawn's outline in the export is not the one drawn

The task: C15 trims the lawn polygons by the bodies of the garden walls. Is the trimmed shape the grass, and
is anything trimmed that is not a wall?

| | Main lawn | Upper lawn | Together |
|---|---|---|---|
| As typed in `design.py`, to the wall lines (the plan's labels: "93 m²", "28 m²") | 92.71 | 28.20 | 120.91 |
| Less the wall bands the lower plan draws (typed walls at their thickness, derived walls 0.24 m) | 87.60 | 26.16 | 113.76 |
| Less only the walls typed in `structure()` | 91.03 | 26.64 | 117.67 |
| The export (typed walls at their thickness, every derived wall 0.30 m) | 86.40 | 26.00 | 112.40 |
| The judge (less 0.10 m² under the east balcony's south edge) | | | 112.30 |

- The export is the smallest of the four. Nothing is trimmed in the author's favour, and `site.lawn_m2`
  (at least 110) passes by every rule.
- Trimmed where no wall body stands, about 3.2 m²:
  - 2.86 m² along the east edge. The typed wall `GW-E` stands 0.17 m east of the lawn's edge, so its inner
    face is that edge (the docstring of `lawn_edge` says so) and it covers 0.02 m² of lawn. `site_walls()`
    also derives a wall on the edge itself and names it `GW-E`; the plan draws both, a band 0.44 m wide, and
    the export trims 0.15 m of grass for the second one.
  - 0.32 m² in strips 0.15 m wide at u 18.25 (derived run named `RC-18L`; that wall's face is at u 18.15)
    and at u 20.45 (two runs named `FW-20.25`; that wall's face is at u 20.40).
- Every derived wall is trimmed 0.30 m wide where the plan draws it 0.24 m wide: 1.0 m² more than the
  plan's bands cover. The walls on the north and south edges (`SW-24`, `SW-40`, `SW-44`, `SW-45`) have no typed
  position; the derived line on the lawn's edge is the study's convention for them.
- The plan still labels the lawns "93 m² · 1667.60" and "28 m² · 1669.98". The page's room-size table of the
  lower floor ("Main Lawn 93", "Upper Lawn 28") and the earthwork table ("Main Lawn 93 m²") do the same. The
  headline (112 m²) and "Limits" give the wall-face rule.
- To change: type each garden wall once in `structure()` and draw each lawn to the faces in `design.py`, so
  the plan's label, the page's tables and the export hold one number. Until then the plan's labels say "to
  the wall lines".

### A-05 (minor) The planting bed runs into two walls

- Drawn: `drawings/lower.png` shows the 0.95 m strip under the lounge window in a darker green, with no
  label. `design.py`: `Terrace("bed-l", "", strip, Z_TLOW, "lawn", note="planting bed under the lounge window",
  finish="bank")`. Kind `planted` agrees with the drawing and the page.
- The export trims only surfaces of kind `lawn`. `bed-l` keeps its typed outline (u 18.0-18.95, v 6.2-8.3,
  1.99 m²): 0.42 m² lies inside the lounge's foundation wall `FW-18L` and 0.14 m² under `FW-8.3T`. C14's audit
  named this ("`bed-l` from u 18.25").
- Effect: `planted_m2` is 114.29 where about 113.7 is ground. No target reads it, and the bed is not lawn.
- To change: `strip` from u 18.25 and to the face of `FW-8.3T`.

### A-10 (note) The closed space under the lower stair

- Drawn: `drawings/lower.png` shows the west lane of the stair box (u 6.8-8.0, v 1.1-5.9) walled on all four
  sides, labelled "CLOSED", with no door. `design.py` types the two closing walls in `wall_lines` and the
  comment "It is part of the stair, not a room".
- Export: `stair-l` is the whole box, 16.12 m², `circulation` (C14: 10.36 m², and `store-u` 5.76 m² as a
  room). Its clear polygon (8.61 m²) leaves the closed space out.
- The kind is not contradicted: nobody can enter the space, so it is no room. Counting it as floor is the
  rule of the two floors above, where the stair is the whole box.
- What rests on it: the room count is 20, not 21. `growth.circulation_m2` FAILs by 9.08 m², of which 5.76
  are this space and 3.33 the new lobby; with the space left out of the floor it would still fail, by 3.32.
  The page says all of this beside the row and in decision 2.
- For the next round: a door or a hatch into it makes it a room again (a second household store, or a room
  no target names).

### The other points the task names

| Point | Drawn | Export | Verdict |
|---|---|---|---|
| (b) Open slats | `drawings/main.png`: "OPEN SLATS / over the garden steps: not a floor", faint and dashed, u 15.4-18.0, v 13.0-16.4; a guard on the terrace's edge at u 15.4 | Left out (`NOT_A_SURFACE`) | Right, as C14's A-04 asked. Everything under the slats is hard already (`loggia`, `ps-f1`, `gs-l1`, `gs-f2`), so no row can change. One leftover: the page's size table of the main floor lists "Open Slats (outside) 9" among the outdoor places |
| (c) `bed-l` | planting, see A-05 | `planted` | Right kind |
| (e) `gwalk` | "HOUSEHOLD STORE 6.9 m²", shelves on two walls, a sliding door from the lobby | room, same outline as C14 (one notch, the drawn riser), target `household-store` | Right. stmt-061, option D: "one door to the guest room and one to the store" |
| (e) `lobby-g` | "LOBBY 2.8 m²", open 1.0 m to the hall, two doors | `circulation`, 3.33 m² | Right: it is the way to two rooms and holds nothing |
| (f) `wudu` | "WUDU 3.0 m²", u 0.0-2.0, v 7.5-9.5, under the garage's south-west corner; bench, two taps, no pan; window into the porch | room, 4.00 m², clear 3.04 m² (1.79 × 1.70 m), no hole, target `wudu` | Outline and clear polygon are the drawn ones. See A-11 for the east wall |
| (f) `pantry` | "PANTRY 4.4 m²", u 4.6-6.8, v 4.8-7.3, under the garage; shelves on two walls; section D-D shows it | room, 5.50 m², clear 4.41 m² (1.92 × 2.29 m), no hole, target `pantry` | The drawn ones. See A-11 |
| (g) `gs-f1`, `gs-l1`, `gs-f2`, `ps-f1` | "GARDEN STAIR · 8 + 8 STEPS 1669.98 → 1668.79", "8 STEPS 1669.98 → 1668.79"; sections E-E and H-H show the landing at 1668.79 and the lawn at 1667.60 | `stair`, `paved`, `stair`, `stair`; `level_m` 1669.98, 1668.79, 1668.79, 1669.98; all under `lower` | Right. A flight's `level_m` is its top, as in C14. None lies under or over a floor: the stair band is south of the lower plate's wall face (v 16.0) and the porch steps start 0.76 m south of the main plate |
| (h) `fore-deck` | drawn in the forecourt's paving; "FORECOURT 17 m²" labels the paved part only; section B-B shows the slab on beam `PB-8.6` and pier `P-F2` | `terrace`, 19.36 m², `level_m` 1677.47, under `road` | See A-16 |

### A-11 (note) Two walls are thinner on the plan than in the structure list

- `structure()`: `MW-2.0`, 0.30 m, "hall/entry west wall ... carries the garage", and `MW-7.3`, 0.20 m, "hall
  north wall ... carries the garage".
- The plan draws both as outer walls only where earth lies behind them. Where the wudu room and the pantry
  now stand behind them it draws a 0.12 m partition (the engine's rule for a wall between two rooms). The
  main hall's clear floor grew from 19.27 to 19.63 m² by that alone.
- With the listed thicknesses the wudu room is 1.70 × 1.70 m, 2.89 m² (exported 3.04), and the pantry's
  south wall takes 0.08 m² more. The pantry's own two outer walls are listed at 0.20 m and drawn at 0.15 m
  inside the grid line, which gives 0.2 m² the other way (4.54 m² in all, exported 4.41). All of it lies inside the targets' `wall_take`
  (0.05 to 0.225 m), the pantry stays inside 4 to 5 m², and check 6.1b's 2.8 m² still holds.
- Same kind as F-10 of C14's fix round.

### A-13 (note) The wudu room in section and in the wall length

- The eight cuts are at v 4.2, 10.4, 14.0, 16.6 and u -1.8, 5.6, 10.4, 16.05. None crosses u 0-2, v 7.5-9.5.
  The wudu room is the one new dig, with walls that hold 0.8 to 1.8 m of the hill (`MW-7.5W`, `MW-0W`), and
  it is drawn in plan only.
- `retaining_wall_m` counts site walls of 1.0 m or more, as in every study. The house's own buried walls
  were never in it, so the wudu room's 4.0 m are not either. The page lists them under "Structure".

### A-16 (note) `fore-deck`

`export.py` maps the engine kind `deck` to `terrace` and reads `finish` only for `bank`. The drawing now shows
the slab as forecourt paving (stmt-059). `house_ai.domain.study` defines `terrace` as "a slab or deck at any
level", which a slab on piers is. The judge treats `terrace` and `paved` alike wherever this surface is read
(it answers no target). No change needed; `paved` would read closer to the plan.

### Checked and found correct

- **Parcel**: the targets' parcel; `export.parcel` passes with 0.00 m² of difference.
- **Levels**: road 1677.50, main 1673.60, lower 1670.00, as on every plan and section.
- **Missing spaces**: none. No label on any drawing names a space the export lacks. The garden store of
  C14's A-01 is gone: no label, and `FW-12.8T` reads "C15: no garden store, no door from the lawn". The
  cistern under the garden terrace is a tank, not a floor. The undug hill under the garage ("THE HILL · NOT
  DUG ... no room, no floor") is not a floor.
- **Holes and notches**: garage, plant room, main hall, kitchen, laundry and family bathroom have one hole
  each; the master ensuite and the household store one notch. Each is one of the three drawn risers
  (0.45, 0.36, 0.24 m²). No shaft touches another. The wudu room and the pantry are plain rectangles.
- **Kinds of spaces**: halls, entry, lobbies, stairs and lifts are `circulation`; the stores, the pantry, the
  plant room, the dressing room and the wudu room are `room`.
- **Kinds outdoors**: no paving is `lawn` or `planted`. Landings are `paved`, flights `stair`, slabs `terrace`,
  the two roofs `green_roof`.
- **Heights outdoors**: each `level_m` is the height in `design.py` and on the plans: roofs and roof terrace
  1677.48, forecourt 1677.47, south terrace and balconies 1673.58, court and porch 1673.60, lounge porch,
  terraces and upper lawn 1669.98, main lawn 1667.60, the stair landings 1675.50, 1672.393, 1671.186, 1668.79.
- **Listed under the right level** (C14's A-15): each surface is under the floor nearest to its own height.
  `rs-head`, `rs-f1` under `road`; `rs-l1`, `rs-f2`, `cs-f1`, `cs-l1`, `cs-f2` under `main`; the rest of the
  stairs and both lawns under `lower`. Five surfaces moved from C14's listing (`rs-head`, `rs-f1`, `cs-f1`,
  `cs-l1`, `cs-f2`).
- **Drawn twice**: the pairs on one footprint are real pairs 3.6 m or more apart and each shows in a
  section or on two plans: wudu room and pantry under the garage (3.9 m; section D-D), `porch` / `porch-r`,
  `pad-g` / `balc-m`, `t-low` / `balc-e`, the lounge porch under the living room, `deck-r` over it.
- **Mapping** (`mapping.yaml`): all 20 rooms are mapped, each to the room its label names. New or changed:
  `wudu` to `wudu`, `pantry` to `pantry`, `gwalk` to `household-store`. `court-w` and `t-south` as in C14.
- **Reported quantities**: recomputed from the design: cut 329.0 m³, fill 142.0 m³, site walls of 1.0 m or
  more 91.57 m (exported 91.6). They are `checks.json` `earthworks` and `site_walls`. Three runs of 0.95 to
  0.99 m (4.8 m together) fall under the 1.0 m line; C14 had three such runs too (4.2 m).
- **`revises` and `--previous`**: the export names `c14`; the title, the page and stmt-058 to stmt-066 make
  C14 the study revised. The file passed is C14's `reviewed-2/study.json`, its highest kept round, as step 5
  asks. `growth.previous` passes.
- **Where `export.py` departs from the reference script**: the four places its docstring names, and nothing
  else that changes the file (it also takes `revises` and the study id as constants and prefixes only room
  ids; no outdoor id occurs twice).

## Part 2. `growth.removed`: the eight ids

| Id (C14) | What it was | On C15's drawings |
|---|---|---|
| `ls-top`, `ls-f1`, `ls-l1`, `ls-f2` | the lawn stair and its platform, east of the upper lawn | Gone. The main lawn is one green field on `lower.png` and `site.png`; sections C-C and A-A show no stair on it |
| `walk-m`, `walk-e` | the walk's two slabs along the children's rooms and the loggia, v 16.0-17.12 | Gone. The band holds the garden stair now: `gs-f1`, `gs-l1`, `gs-f2` (section E-E) |
| `store-u` | the store under the stair | Gone as a room: closed, no door (A-10). Its floor is in `stair-l` |
| `pergola` | the open slats, exported by C14 as a terrace | **Still drawn**, as "not a floor". Left out of the export on purpose (C14's A-04). The page says so beside the row and under "Limits" |

New in C15: `wudu`, `pantry`, `lobby-g`, `gs-f1`, `gs-l1`, `gs-f2`, `ps-f1`. Changed outline: `guest`, `stair-l`,
`balc-e`, `t-south`, `loggia`, `walk-s`, both lawns. Changed kind: `bed-l`. Changed mapping and name: `gwalk`.
Each is on the drawings as exported.

## Part 3. `targets.yaml`, line by line

`git diff HEAD` holds C14's changes of 2026-12-06 (audited in C14's round 1, A-06) and C15's of 2026-12-07.
The file validates. Only C15's changes are listed. "Result without it" is the judge on the kept export with
that one change taken back; as it is: 3 FAIL, 97 pass, 2 not checked, 2 confirmed.

| Changed line | Loosens or tightens | Owner's words | Result without it | Verdict |
|---|---|---|---|---|
| `building_cover_m2` at most 230 (new site limit) | Tightens: a row that can fail. C15 measures 229.76 | stmt-060: "c", the option "stay at 230 m² and only rearrange the garden". The 230 is the agent's figure from the question, and C14's own cover | 3 FAIL, 96 pass | Supported. Marked `inference`. The wudu room and the pantry lie inside the garage's outline, so "rooms under the garage add no cover" is true of the export |
| `wudu` (new line, required, no size limit, planning size 3.0 m²) | Tightens (a required room). It also lets the room answer a target | stmt-063, the owner's own words: "There is no wudu room ... that is important. It could be near the toilet but should be separate" | 4 FAIL (`export.targets_known`: the room answers a target that is not in the file) | Supported in plain words. The owner gave no size, so no size row exists; the 3.0 m² is used by the feasibility sheet only and is marked `assumption` |
| `pantry` required again | Tightens | stmt-063: "I don't see a walking pantry"; stmt-064: "b", bring it back, "4 to 5 m²" | 3 FAIL, 97 pass (the room is there either way) | Supported. Limits 4-5 m² unchanged; C15 has 4.41 m² |
| `wc-road` name and source | Neither | stmt-065: "a", leave it out | same | Supported. C14's A-06 is now answered by the owner for all three rooms: two came back, one stays out |
| `grandparents` lower limit 21 to 16 m² | **Loosens** | stmt-061: "d", the option that ends "the guest room is stated as the 16.6 m² that can be furnished"; the record notes that the agent "named its cost: the guest room reads as 16.6 m², well under 22" | 4 FAIL (`space.grandparents.area`: 16.64 m² outside 21-23) | Supported: the owner chose that room with its size in the option. 16 instead of 16.6 is the agent's (0.6 m² of slack); with 16.6 the row still passes. Marked `inference` |
| `household-store` source | Neither | stmt-061 | same | Supported |
| Allowance: `gross_floor_area_m2` up to 450 for C15, `preference`, `confirmed_by: stmt-064` | **Loosens** | see A-02 | 4 FAIL, 1 confirmed | Carried in substance |
| Allowance: `room_count` up to 21 for C15, `preference`, `confirmed_by: stmt-064` | **Loosens** | see A-01 | 4 FAIL, 1 confirmed | Not carried by the statement it cites |

Without both allowances: `5 FAIL, 95 pass, 2 not checked. Limits: 0 confirmed by the owner`. The site limits
on floor area (440) and lawn (110) are unchanged; no allowance was written for digging or for circulation,
and both FAILs are shown.

### A-01 (major) The room-count allowance is not in the statement it cites

- The entry: `quantity: room_count, limit: 21.0, status: preference, confirmed_by: stmt-064`. Its own note:
  "confirmed_by takes one statement; the wudu room's is stmt-063."
- stmt-064 is the owner's "b" to a question about the walk-in pantry. Neither the answer nor the options
  hold a number of rooms. Its record line reads "the pantry's line in design/targets.yaml required again";
  it names no allowance.
- What the owner did say: a wudu room is needed (stmt-063, own words) and the pantry comes back (stmt-064).
  Two more rooms follow from that, so the substance is there. The number is the agent's sum: C14's 19 plus
  2. The design has 20 rooms, because the store under the stair was closed, which the owner has not been
  asked yet (decision 2).
- So an agent's arithmetic is recorded as the owner's limit. The contract (§6) keeps an agent's inference
  out of `preference` until the owner confirms it. The schema leaves no other way to write an allowance,
  which is why this needs the owner and not an edit.
- Effect: `growth.room_count` passes with the words "the owner allows 21 (stmt-064)", and the result line
  counts the entry among "2 confirmed by the owner". The page repeats it: "2 rows rest on a limit you
  confirmed". Without the entry the row FAILs (19 to 20 rooms). With the limit at 20 the result is the same
  as now. At 21 a fix round could add one more room without this row failing.
- To change: ask the owner one plain question (C15 has 20 rooms where C14 had 19, the wudu room and the
  pantry in, the store under the stair closed: is that accepted?), record the answer with `statement add`,
  cite it, and set the limit to the number asked. Until then the page says that the two "confirmed" limits
  are entries the agent wrote from the pantry answer, and that without them the line reads 5 FAIL.

### A-02 (minor) The floor-area allowance

- The option the owner chose reads: "bring it back, 4 to 5 m², beside the wudu room under the garage ...
  about 5 m² more floor and a little digging, no more ground cover, the house then about 450 m² against the
  'about 430' target". So the owner chose with the total in view, and the total is right: 440.39 + 4.00
  (wudu) + 5.50 (pantry) = 449.89 m².
- What is the agent's: "about 450" read as a cap of exactly 450.0, with the house 0.11 m² under it; and the
  form, a limit taken from a clause of a question about something else. The skill asks for "plain words,
  one limit at a time". "About 5 m² more floor" is the pantry alone; the growth against C14 is 9.5 m².
- The author treated the two figures of that option differently and correctly: no allowance for digging,
  because the option said only "a little digging". That FAIL is shown and is decision 1.
- To change: add the floor to decision 1 in one sentence (C15 is 449.9 m² where C14 was 440.4: accepted?),
  and cite that answer.

### A-03 (minor) What the changed list is worth, on the page

- The page: "With the guest room's old limit this design would have one more fail."
- Judged against C14's list as it stood (no `wudu` line, guest room from 21 m², no allowances) the kept
  export reads `7 FAIL, 89 pass, 2 not checked. Limits: 0 confirmed by the owner`: the three it has, the
  guest room, the two growth rows, and the wudu room answering a target that does not exist. Against the
  committed file it reads 9 FAIL.
- The changes are all listed on the page, each with its statement. Only the count is short.
- To change: give the 7 beside the "one more fail".

Also in the file: the header comment still says "No line is marked `status: preference`" (A-09).

## Part 4. The study's own checks

`checks.json` has 78 pass, 1 target not met, 1 open, 11 designer's judgement. I recomputed the land figures,
the rectangle, the steps, the sight lines and the wall heights; each agrees with `checks.json`.

| Check | Can it fail | What it really tests | Evidence against the geometry |
|---|---|---|---|
| 4.7 / 8.7 lawn | Only as "MISS" (A-12) | Grass ≥ 110 m², by the export's wall rule; lower floor's east edge ≤ u 18.3 | 112.3 m² (mine: 112.30 by that rule, 113.7 by the plan's bands, 117.7 by the typed walls). C14 the same way 98.6. Rectangle 4.50 × 6.75 m on a 0.25 m grid; on a 0.05 m grid I get 4.30 × 7.40 m (31.8 m²), no tree trunk in it. 6.88 m² within 1 m of the north boundary. East wall's outer face 1.05 m from the boundary. Correct |
| 4.7c the field | No, unless two pieces overlap by 1 m² (A-08) | That the pieces add up to 600 m²; "strips" is the remainder | 230, 120, 2, 105, 15, 28, 101: correct by its own rules |
| 4.7b house size | Only as "MISS" | Floor ≤ 440 | 450 (124, 163, 163); halls 75.8, stair and lift 60.7. Correct |
| 4.11b road to lawn | Yes: no route, a sitting place on it, a piece under 1.2 m wide, no way from the porch | Shortest route over surfaces that share 0.9 m of edge at one height | 64 steps (12+12+8+8+8+8+8), 16 from the lounge, 40 from the court: correct. "1.27 m wide" is the polygon's width; the garden stair is 1.10 m clear by the study's own stair table (A-12) |
| 4.11c road stair wall | Yes | Wall top less a ramp through the flight, at 11 points per run | 0.03 to 0.89 m by the ramp: reproduced. On the treads themselves the top is 0.12 to 0.78 m above the step beside it, so "at most 0.89" is on the safe side. At the inside corner the top of run `RW-W3d` is 0.04 m below the last tread of the first flight for 5 cm. From the court the same wall is 0.75 to 3.99 m high |
| 4.11d no rail across a way | Yes: a rail drawn across the landing's joint in memory is reported as closed | Guard lines of the plans against 27 joints | Correct. It says itself that the 3D rails are not tested |
| 4.10b forecourt one surface | No (A-12) | That the attribute `finish` of `fore-deck` is the word "court" | The plan does draw it in the forecourt's colour |
| 4.3b balcony ends at the corner | Yes: C14's geometry fails it | Shared edge of `balc-e` and `t-south` under 0.05 m; balcony ends at v 13.0; slats 8.84 m² | 0.00 m, 13.0, 8.8 m². Correct |
| 5.3c sight lines | Yes | Any of 20 points of the first riser seen from 75 % of hall points; a quarter of the riser from the best of 9 points in the lounge's opening | 86.2 % and 0 to 70 %. Mine: 84 to 85 % of the hall (grid shifted), 0 to 70 % in the opening; 85 % of the opening sees some of it, and 32 % of the lounge's floor. The riser tested is the wide step (2.3 m); the flight's own 1.2 m is seen from 75 to 76 %. The C14 figure (58 %) is the reviewer's, by the same kind of count |
| 6.1b wudu room | Partly | A room of kind `wet` named `wudu` that is not in the typed list `WC_PANS`, a door to the hall, clear floor ≥ 2.8 m² | 1.79 × 1.70 m, 3.0 m²; door 3.0 m from the guest WC's door in a straight line. Correct. A pan drawn in the room without a line in `WC_PANS` would not be seen (A-12); none is drawn |
| 6.9 wudu window | Not for this window (A-07) | Ground or paving within 2 m not above the sill; no storey plate above | "+0.00 m" correct. The roof is stated in words |
| 6.7c bedroom ways | Yes: a 0.5 m block across the guest room fails it | Free floor shrunk by 0.30 m; door and garden door on one piece | Four rooms pass. Correct |
| 3.2 way into the living room | Yes | First furniture ≥ 0.9 m inside the opening | 1.00 m: screen at u 13.7, wall face at u 12.7. Correct |
| 1.5 kitchen, pantry, dining | Yes | 15-17, 4-5 m² clear; pantry door within 3 m of the kitchen's opening; 2.8 × 4.0 m | 15.6, 4.4, 2.20 m. Correct |
| 8.6 size limits | Yes, for every room without a typed exception | Largest size only; says so now | Sizes equal the export. Four limits are typed 0.02 to 0.05 m² above the drawn size, each with its reason |
| 8.9 nothing grew | Not on floor or digging (A-06) | New room ids need a line in `WORD`; built and paved, wall length | Numbers correct |
| §7.10 doors | Yes | Hinged leaves' sweep against furniture; a wall of the leaf's width beside each indoor sliding door | C14's store door, put back in memory, is reported. The four sliding doors each have their wall: the store's 0.78 m leaf slides north along the store's east wall, clear of the riser. The new hinged leaves (pantry, wudu, guest room) sweep nothing |
| §7.7 guards (F-02) | Yes | The mask now takes only walls that rise 1.0 m above the surface | My re-sampling with no mask at all finds one unguarded edge: the lounge porch's east side, where `RC-18L` stands 3.6 m high. Nothing else. F-02's line (v 14.2) is gone with the walkway |
| 5.3b stair's opening | Yes | Typed arithmetic: 2.15 less two half walls of 0.10 m | 1.95 m; the plan's own walls give 1.99 m. On the safe side |

### A-06 (minor) Check 8.9 passes on what the judge fails

- Name: "editor's pass: nothing grew without your word". Its condition excuses "floor area" and "digging"
  whenever rooms called `wudu` and `pantry` have been added, by any amount. It does not look at halls and
  stairs (C14's A-13).
- The judge FAILs `growth.cut_m3` (320 to 329 m³: the owner saw "a little digging", no number) and
  `growth.circulation_m2`. The check's own evidence says the first. It is counted among the "78 pass".
- To change: let it fail when digging or circulation grows without a number the owner accepted, or name it
  for what it tests (new rooms each cite a statement; paving and walls did not grow).

### A-07 (minor) The wudu window and the roof over the porch

- The window (u 0.75-1.45 on v 9.5, sill 1.6 m) looks into the porch at the front door: 2.0 × 2.1 m, closed
  on the west by `RC-0`, open on the south, with the road-level entrance porch slab 3.9 m above.
- The check calls a point roofed when a storey plate of a higher level lies over it. Since C14 the road-level
  porch is a terrace, not part of the plate, so the test cannot see it. Every sample point within 2 m of the
  window lies under `porch-r`.
- The evidence, the reasons table ("Weak") and decision 3 say this plainly, and the owner is asked. The
  check is still counted as "PASS · measured".
- To change: let the roof test read slabs as well as plates, so the row is marked for the owner's decision
  instead of passed.

### A-08 (minor) "Open-air ground to be on: 227 m²"

- Its parts (`checks.json` `land.this`): lawn to the wall centre lines 120.48, planting bed 1.99, "terraces
  and courts on the ground" 104.72. The last is: forecourt 17.13, forecourt slab 19.36, arrival court 40.57,
  porch at the front door 4.20, lounge porch 4.89 (its part under the slats), garden terrace 10.12, guest
  terrace 8.46.
- Not open air, or not ground: 8.18 m² of garden wall inside the lawn figure (the page's own headline lawn
  is 112); 22.78 m² wholly under a slab or a balcony (porch, garden terrace, guest terrace). The forecourt's
  36.5 m² is where the cars stand and turn.
- From the two exports with one rule (lawn, beds, courts and ground-level terraces, open to the sky, between
  the wall faces): C14 180.4 m², C15 196.2 m²; without the forecourt 143.9 and 159.8 m².
- The gain is not overstated: the page says +13 m², the open-sky count says +16 (the walkway over the loggia
  is gone too).
- Check 4.7c passes when the pieces add up to the field, and one piece is the remainder. It would pass with
  any garden.
- To change: count the lawn to the faces in this table too, and say which places are under cover. A plain
  label: "ground outdoors that you can be on, covered or not".

### A-12 (note) Checks that can only pass, or that test a typed value

- 4.7 and 4.7b are "MISS", never "FAIL" (C14's A-14); the page's "0 fail" is true by construction for them.
  4.7 passes this time on its merits.
- 4.10b tests a word the author typed. 4.7c is an identity (A-08).
- 6.1b's "no WC pan stands in it" reads `WC_PANS`, a typed list, not the fixtures drawn.
- 8.6: the limits of `wudu` (4.05), `pantry` (5.55), `lobby-g` (3.35) and `stair-l` (16.15) are typed to the
  drawn sizes, each with its reason in the evidence.
- 4.11c's limit of 0.9 m and 5.3c's thresholds are the author's; the measured values are 0.89 m (by the
  ramp) and 86 %.
- 4.11b asks 1.2 m of the polygons; the garden stair's clear width between house wall and kerb wall is
  1.10 m, the porch steps' 1.07 m.
- 5.2's four self-comparisons (C14's A-09) are still there and are now named in its evidence.

## Part 5. The numbers on the page (`index.html` as built at 15:17)

| On the page | Source | Agrees |
|---|---|---|
| Result line | `reviewed-1/judge.json` `result_line` | Yes, word for word, as the first thing after the notice and one paragraph of the author's |
| Rows listed: 3 FAIL and 2 not checked | `judge.json` | Yes, all five, each with the judge's message unchanged |
| "judged for size, garden and rooms, and for growth against C14"; "Structure, ground, guards and routes lie outside the judge" | Result line: "Growth: checked against c14" | Yes |
| "2 rows rest on a limit you confirmed" | The two allowances | The owner confirmed a pantry, not two limits (A-01, A-02) |
| "With the guest room's old limit ... one more fail" | Judge on the variants | True, and short of the whole (A-03) |
| Feasibility sheet's verdict lines | `feasibility.txt` | Yes, word for word: no conflict, UNPROVEN, nine studies |
| 230 m² under the building (38 %) | 229.76 | Yes |
| 112 m² of grass between the garden walls (C14: 99) | Judge 112.30; C14 98.6 by the same rule | Yes. The plan's labels say 93 + 28 (A-04) |
| 4.50 × 6.75 m (C14: 3.25 × 6.25) | `checks.json`; recomputed | Yes |
| 227 m² of open-air ground (C14: 214) | `checks.json` | Yes by its rule; see A-08 |
| 450 m² of floor (124, 163, 163); C14 440 | 449.89 (123.84, 163.00, 163.05); 440.39 | Yes |
| 64 steps from the road, 16 from the lounge | Riser counts | Yes |
| 329 m³ to dig (C14 320); 142 m³ of fill; deepest 4.2 m | Export, `checks.json` | Yes |
| Halls, stairs and lift 139 m² (C14 130); "3.3 m² the lobby, 5.8 m² the closed space" | 139.32, 130.24; 3.33, 5.76 | Yes |
| "at most 0.89 m above" the steps (C14: 3.85 m) | Check 4.11c | Yes, on the safe side |
| "seen from 86% of the hall (C14: 58%)" | Check 5.3c; C14's designer review D-04 | Yes |
| "Seven of them are gone from the drawings ... (pergola) are still drawn" | Part 2 | Yes |
| 78 pass; 0 fail, 1 target not met, 1 waits; 11 my judgement | `checks.json` | Yes; see A-06, A-07, A-12 for what "pass" covers |
| Wudu 3.0 m² inside, 4.0 on the grid; pantry 4.4 and 5.5; store 6.9; lobby 2.8; guest room 16.6 and 14.5 | Export | Yes |

### A-09 (minor) Stale sentences

- Page, "Weak points carried over": "Sacks and bulk goods go to the store under the stair on the lower floor,
  by lift." There is no such store in C15.
- Page, reasons table, living room: the way in "meets the bookcase screen after 0.7 m". Check 3.2, the plan's
  note and the comparison give 1.00 m.
- Page, decisions, winter sun: "A 0.7 m recess would give the garden doors about 0.0 h". Check 4.1b says
  "about 2 h".
- Page, last line: "the judge (README.md)". The study folder has no `README.md`.
- `drawings/site.png`: the legend reads "A–A to D–D: the four section cuts" and eight are drawn; three of the
  four trees are drawn (the one on the upper lawn is missing). `design.py` says of the trees "each 2 m or
  more from a garden wall"; the upper lawn's tree is 1.4 m from `GW-22` and from the north wall. That
  sentence is not on the page.
- `targets.yaml`, header: "No line is marked `status: preference`." Two are.
- Page, main floor's size table: "Open Slats (outside) 9" in the list of outdoor places.

### A-14 (note) `growth.lawn_m2`

C14's kept export holds the lawn to the wall lines, with `bed-l` as lawn: 106.79 m². C15's holds it to the
faces: 112.30 m². The row passes; like for like the lawn went from 98.6 to 112.3 m². The page gives the
like-for-like pair everywhere.

### A-15 (note) Carried over from C14, unchanged

- Section A-A (v 10.4) draws the road level's roof from u 2.0 only; over the entrance porch (u 0-2) it shows
  the slab and no roof. The plan says "ROOF OVER" (C14's A-07).
- "BINS" and "LPG" are dashed boxes in the strip north of the garage, on ground with no surface in the
  drawings or the export (C14's A-17).

### A-17 (note) State of the folder

`reviewed-1/` did not change during the audit. `model3d.py` was rewritten and `3d.html` appeared at about
15:30; neither is an input of the export or the judge. The page's sentences on the 3D model do not agree
with each other or with the record: the owner chose the library three.js (stmt-066, "a"); the page says "the
project's own renderer, packed into the one file 3d.html (0.0 MB)"; `design/README.md` says "a 3D model on
three.js". Read them again when the model is done.

## What has to change, in order

1. A-01, A-02: two plain questions to the owner, recorded with `statement add` and cited: the room count
   (20) and the floor area (449.9 m²) of C15. The room allowance set to the number asked. Until the answers
   are on record, the page says that the "2 confirmed by the owner" are entries written from the pantry
   answer and that without them the line reads 5 FAIL.
2. A-03: the count against C14's list (7 FAIL) beside "one more fail".
3. A-06, A-07: the two checks marked for what they find, not passed.
4. A-08: the open-air table on the wall-face lawn, with the covered places named.
5. A-09: the stale sentences.
6. A-04, A-05, A-11: each garden wall typed once, the lawns and the bed drawn to the wall faces, the two
   bearing walls drawn at their thickness.

Items 1 to 5 change no polygon, so the export should come out with the same digest. Item 6 changes the lawn
polygons, `bed-l` and two clear polygons: that is round 2, judged against `reviewed-1/study.json` and audited
against the fixed drawings (skill, step 7). The lawn will then read a few square metres higher than 112.3,
truthfully.
