# C15 fix-round audit (review round 2)

Date: 2026-12-07. Auditor: a fresh agent (`agent:claude-code`) that did not write C14 or C15 and took no part
in round 1. Job: step 7 ("Fix round") of `.agents/skills/design-study/SKILL.md` and ADR 0036.

What was audited:

- `projects/my-house/design/985_2026-12-07_claude-c15/reviewed-2/study.json` (the fix-round export)
- `projects/my-house/design/985_2026-12-07_claude-c15/reviewed-2/judge.json` (the judge's report on it)
- the fixed drawings, the page `index.html` (156 724 bytes, built 16:05), the 3D model and its 23 stills

| | |
|---|---|
| `export_sha256` | `185d077433de49eecf838c6327573440d6395647d38210941968ebf7fa14d28f` |
| `previous_sha256` | `6de4628581866102fb5f56ed41c934488cfe445e7b14f79e2ea0cbe83ac04928` |
| Judge's result line | `c15: 1 FAIL, 100 pass, 1 not checked. Limits: 1 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c15. Exploratory study: size, garden, rooms and growth only; no engineering check.` |

Nothing here is an approval. C15 stays an exploratory concept; nothing is engineered or code-checked.

## Summary

The export is a true picture of the fixed drawings. The judge was run on the right files, and both of its
reports on the page are its own output, quoted unchanged. Every growth row of the fix round passes, and
`growth.removed` passes. I found no difference between the export and the drawings, so no row of the judge
changes because of this audit.

The owner's seven points about the 3D model are fixed in the 23 stills. The porch, the table, the alcove, the
wudu room, the pantry, the road stair's walls and the trees are drawn as the page describes them, with the
limits listed below.

Two findings are major, because the drawing or the page says the opposite of the model at a place the owner
is asked to look at:

- The road-level plan still draws a solid brown wall across the head of the road stair and across the
  forecourt. They are walls under the edge of a slab, with their tops at the paving; people walk and drive
  over them. This is round 1's blocker D-01, fixed for the walls typed in the structure list and not for the
  walls derived from the ground (F-01).
- Three sentences give C14's halls, stairs and lift as 139 m². The judge says 130.24 m². Decision 2 tells the
  owner the count grows "from 139 to 139 m²" (F-02).

No finding needs a room or an outdoor outline to change. Fixing them changes the drawing of walls and guard
lines, text, and one question to the owner. The export should come out with the same digest, so this is a
rebuild of the drawings and the page, not another judged round. The one exception is F-05: if the author
chooses to widen the porch steps instead of correcting the number, `ps-f1` and `loggia` change, and that is
round 3, judged against `reviewed-2/study.json`.

| Id | Severity | One line |
|---|---|---|
| F-01 | major | `drawings/road.png` draws a solid wall across the head of the road stair (`SW-13`, 1.6 m) and an L of solid wall across the forecourt (`SW-1`, `SW-2`, 5.9 m); `drawings/lower.png` draws a stub 0.27 m into the foot of the porch steps (`SW-31`). All have their top at the walking surface. D-01 is called fixed |
| F-02 | major | "Halls, stairs and lift count 139 m² (C14: 139)", "against 139 m² in C14", and in decision 2 "grow from 139 to 139 m²". C14 had 130 m². `report.py` reads the figure from the fix round's `judge.json`, whose previous study is C15 itself |
| F-03 | minor | Decision 4, option B: "would bring the lawn to about 111 m², under the 110 m² target". 111 is over 110. The review README says that this paved place, when drawn, closed the terrace's way to the upper lawn and failed the paving row; neither cost is in the option |
| F-04 | minor | The headline says 116 m² of grass in five places. The judge measures 115.47 m², and the same page says 115 m² twice. 115.47 was rounded to 115.5 and then to 116 |
| F-05 | minor | The porch steps are "1.0 m clear" on the page. That is a typed value. Between the wall faces the plan draws they are 0.89 m (the fix round made them 0.06 m narrower). Check 4.11b reads typed widths and does not look at the porch steps |
| F-06 | minor | The guard line stops 0.31 to 0.34 m short of column `C-18/13` at three edges with drops of 2.4, 2.0 and 5.7 m. A main-floor wall is taken as a rising wall for the porch 3.6 m below it. The check's own re-sampling cannot see it. On the main plan 0.4 m of the road stair's first flight has no guard line |
| F-07 | minor | Sentences and labels that are not true of the fixed drawings: "the closed space" under the stair (four places), "eight cuts" and "Sections A–H" (nine are drawn), the guest WC's door "3 m away" on the main plan (3.5 m in the check, 4 m on the page), "Open Slats (outside) 9" among the outdoor places, the support sheet titled "C13", and five more |
| F-08 | minor | Wudu room: the seat's front edge is 0.40 m from the tap wall and 0.05 m from the trough; 0.27 to 0.31 m beside the seats. With the door open, half the room's floor is still seen from the middle of the hall (round 1: 56%); the seats are not. Not stated on the page |
| F-09 | minor | Alcove under the lower stair: 0.55 m between the bench and the balustrade; the "low cupboards" are one block 0.83 m wide and 2.6 m deep, reached from its 0.83 m end. The 3D model draws neither the bench nor the cupboards |
| F-10 | minor | `targets.yaml`: the one entry marked as the owner's (floor area up to 450 m²) still rests on a figure inside a question about the pantry, and decision 1 does not ask it. The `wet-cluster` line and the header still say the owner took the wudu room out; stmt-063 says the opposite |
| F-11 | note | `build.py` passes the plans' guard lines to `model3d.blocked_joints`, not the rails the model draws. The page says the model "reports its own rails". Run on the model's own rails it returns `[]`, so the sentence is true and untested |
| F-12 | note | The road stair's two other walls, in numbers the page does not give: the south wall stands 0.7 to 1.3 m above the second flight's steps and 1.1 to 1.95 m above the corner landing; the road-side wall 0.8 to 2.8 m above the steps. Each carries a railing |
| F-13 | note | The pantry's sliding leaf clears the hall's coat cupboard by 0.05 m. The sliding-door check tests the wall, not what stands in the leaf's way |
| F-14 | note | State of the folder: `README.md` and `HANDOFF.md` appeared in the study folder at 16:07 to 16:08, during this audit. Nothing else changed. The author's table has no row for A-16 and A-17; neither needs a change |
| F-15 | note | Decision 1 asks two limits in one answer (20 rooms and 329 m³). The skill asks for one limit at a time |
| F-16 | note | The still "from the hall near the lounge's opening" shows one corner of the two wide steps and nothing of the alcove |

## How I worked

- Read the contract, the skill in full, ADR 0036, both round-1 reports, the author's table in `README.md` of
  this folder, C14's fix-round audit for its form, `targets.yaml` with its diff, and stmt-040 to stmt-066.
- Recomputed the digests with `StudyExport.digest`: `reviewed-2/study.json` is `185d0774…`,
  `reviewed-1/study.json` is `6de46285…` (the digest both round-1 reports quote), C14's
  `reviewed-2/study.json` is `6292b57a…`.
- Ran `export.py`'s own `main()` with its output folder pointed at a scratch folder outside the repository:
  the file is byte for byte `reviewed-2/study.json`. Ran the judge with the author's arguments into scratch:
  byte for byte `reviewed-2/judge.json`. Ran it against C14's `reviewed-2/study.json`: byte for byte
  `judge_c14.json`. `study.json` and `judge.json` in the study folder are the kept files.
- Rendered the three plans, the sections, the support sheet and the site plan again into scratch from the
  code on disk: all six SVG files are byte for byte the ones in `drawings/`.
- Imported the study's `design`, `engine`, `structure`, `checks` and `model3d` in scratch processes (no
  bytecode written) and measured with shapely: every polygon against the export, the two kept exports item
  by item, the joints, the guards per floor without any mask, the walls, the stairs, the trees, the grass,
  the open-sky figure, the sight lines into the wudu room, the alcove's headroom. Proved by changing data in
  memory that checks 2.3b, 4.11d, 6.1c and 4.7d can fail.
- Looked at `road.png`, `main.png`, `lower.png`, `sections.png`, `site.png`, `supports.png`, one comparison
  sheet, zoomed crops of the plans rendered into scratch, and all 23 stills in `views/`
  (`structure.png` is the same file as `structure-main.png`).
- Read the page as text, line by line for the four sections named in the brief, and checked every judge
  message on it against the two judge files by program.
- Wrote nothing outside scratch and this report. I did not run `build.py`. At the end every file of the study
  had the hash it had at the start, except the two new files in F-14. The project's event log was not
  touched.

## A. The digests, the export and the judge

- `previous_sha256` equals the digest both round-1 reports quote. The result line reads "Growth: checked
  against c15", as step 7 asks: the previous export is C15's own round-1 export.
- Export and both judge reports reproduce byte for byte (see above).
- `targets.yaml` changed between the rounds: the growth allowance "21 rooms" was taken out (round 1's A-01).
  - Round 1's kept `judge.json` (`3 FAIL … 2 confirmed by the owner`) was made with that allowance. With
    today's file the same round-1 export reads `c15: 4 FAIL, 96 pass, 2 not checked. Limits: 1 confirmed by
    the owner …`: `growth.room_count` fails (19 to 20 rooms). The kept file is history and is not wrong.
  - Round 2's result does not depend on that allowance: 20 rooms against 20. It reproduces with today's file.
  - The fix-round line compares C15 with C15, so it cannot show what grew since C14. The page knows this and
    shows the second table from `judge_c14.json` (4 FAIL). That is the honest pair.
  - Without the one allowance that is left (floor area up to 450 m²), the fix round reads `1 FAIL … 0
    confirmed by the owner`, and against C14 `5 FAIL, 95 pass, 2 not checked` (see F-10).

## B. The export against the fixed drawings (the whole list of step 6)

Looked first for something that grew on the drawings and is missing from, or smaller in, the export. There is
none.

- **Counted**: 40 spaces (20 rooms, 12 halls, stairs and lifts, 8 shafts) and 31 outdoor surfaces. All 32
  outdoor surfaces of `design.build()` are in it except `pergola` (the open slats, left out on purpose and
  stated on the page). Nothing is in the export that the design lacks. The largest difference between a
  drawn and an exported polygon is 0.003 m². Every clear polygon equals `engine.clear_geom` of its room.
- **Kinds, levels, heights, mapping, parcel, `revises`**: as round 1 found them, unchanged and right.
  Parcel 600.0 m². `revises: c14`.
- **Reported quantities**: cut 329.0 m³, fill 142.0 m³, walls of 1.0 m or more 91.5 m. They equal
  `checks.json` (91.54) and my own count from the fixed design (329.0, 142.0, 91.51).
- **The two kept exports, item by item** (ids, kinds, levels, `level_m`, targets, names, polygons, clear
  polygons): the same 71 ids. Six items differ, and `retaining_wall_m` (91.6 to 91.5):

| Item | Round 1 | Round 2 | On the fixed drawings |
|---|---|---|---|
| `lawn` | 86.40 m² | 89.56 m² | The plan's label reads "90 m² of grass". One rule (`checks.wall_bodies`) trims it; the east wall is no longer trimmed twice |
| `lawn-up` | 26.00 m² | 26.04 m² | Label "26 m² of grass" |
| `bed-l` | 1.99 m², from u 18.0 | 1.36 m², from u 18.25 to v 8.15 | Trimmed by the lounge's wall and the terrace's wall, as A-05 asked. Still `planted` |
| `loggia` | 10.22 m² | 10.35 m² | The porch steps are 0.06 m narrower; the porch has that strip |
| `ps-f1` | 2.91 m², to u 16.70 | 2.78 m², to u 16.64 | Drawn so on `lower.png`; its cheek wall's east face now lines up with the first riser of the garden stair's second flight |
| `stair-l` clear polygon | 8.61 m² | 13.22 m² | The wall on u 8.0 stops at v 3.98; the space under the upper flight is open floor. The outline is the same box, 16.12 m², `circulation` |

- Five more clear polygons (`guest`, `laundry`, `lift-l` and two risers) differ in the order or the
  last digits of their points only (same area, same bounds).
- **Grass**: 89.43 + 26.04 = 115.47 m² by my own count with the study's wall rule (0.13 m² of the main lawn
  lies under the balcony's edge). The judge says 115.47. Nothing is trimmed in the author's favour: every
  wall that stands on a lawn's edge is taken off once, and along the east edge the typed wall's inner face is
  the lawn's edge.
- **The things the fix round changed, on the drawings**:
  - *Porch (`loggia`), its east side*: on `lower.png` the east edge shows a dashed foundation wall
    (`FW-18P`, top at the floor), a guard line, a post at the south-east corner (`C-18/15.85`) and column
    `C-18/13`. No wall rises there. Section I–I (14.0 m south) draws the wall up to the porch's floor and
    no higher, and the stills agree. As the page says, with F-06.
  - *Head of the porch steps*: a dashed line (`FW-PSN`), no solid wall. Fixed.
  - *Between the porch and the garden terrace*: the two columns and nothing else; 1.62 m free between the
    lounge's wall face and the column. No furniture stands on the garden terrace. No table is drawn anywhere
    outdoors on the lower level; the only outdoor furniture there is a bench on the porch's west wall, two
    chairs on the guest terrace and the drying line.
  - *Wudu room*: door at the north end of its wall, hinged on the south jamb; a trough with two taps on the
    south wall, two seats facing it, a towel rail on the north wall. See F-08.
  - *Pantry*: sliding door on the hall side, shelves on three walls (5.2 m of run), an aisle of 1.07 m.
  - *Alcove*: wall shortened, balustrade drawn, bench and a block of low cupboards. See F-09.
  - *Road stair*: `RW-W3a` to `RW-W3k` in runs of two risers, `RW-W4a` to `RW-W4c` stepping with the bank;
    one brown wall on each side on `main.png`.
  - *Trees*: three, on the lower plan, the site plan and in the 3D model.

## C. Growth

- `growth.previous`: "the previous export is an earlier export of c15 itself". Pass.
- `growth.removed`: "every space and outdoor surface of c15 is in this export". Pass, and true: the id lists
  are equal.
- Every other `growth.*` row passes: floor 449.89 to 449.89, built and paved 380.39 to 380.39, rooms 20 to
  20, circulation 139.32 to 139.32, cut 329 to 329, walls 91.6 to 91.5, lawn 112.3 to 115.47.
- The second table on the page is the judge's output for this export against C14's `reviewed-2/study.json`
  (`previous_sha256` `6292b57a…`, reproduced byte for byte). Its result line and its four rows
  (`growth.room_count`, `growth.circulation_m2`, `growth.cut_m3` FAIL; `growth.removed` not checked) are on
  the page word for word. The three FAILs are shown to the owner as FAILs and lead to decisions 1 and 2.

## D. Round 1's findings, row by row

"Holds" means the claim in the author's table is true of the drawings, the code and the page.

| Finding | Author's claim | Verdict |
|---|---|---|
| D-01 | fixed | **Partly.** The porch is fixed: the 3.6 m wall is gone, the foundation walls are dashed, the main plan draws `RC-0` as a wall. The rule "a wall under a floor is dashed" holds for typed walls only (F-01). The stub `SW-31`, which D-01 named, is still drawn. The guard stops short of the column (F-06) |
| D-02 | fixed | Holds. Decision 4 has three ways; one cost sentence is wrong (F-03) |
| D-03 | fixed | Holds. No floor on the lower level is walled in: my own count and check 2.3b find none, and 2.3b reports 4.0 m² when I seal the space again. See F-09 for what the alcove is |
| D-04 | fixed | Holds, with F-08. "2.3 m from the front door" is door centre to door centre |
| D-05 | fixed | Holds |
| D-06, part | fixed | **Partly.** "About 1.1 m" and "1.10 m on the garden stair" hold (1.12 m). "1.0 m on the porch steps" and "check 4.11b reads the clear widths" do not (F-05) |
| D-07, part | fixed | Holds. Kerb 0.12 to 0.62 m above the tread beside it; one wall drawn once |
| D-08 | fixed | Holds (F-13) |
| D-10, A-09 | eleven sentences corrected | The eleven are corrected. "Open Slats (outside) 9" from A-09 is still on the page, and the fix round made new stale sentences (F-07, F-02) |
| D-11 | checks new or wider | Holds for 2.3b, 4.11d and 6.1c. 4.11b reads typed widths (F-05) |
| D-12 | decisions rewritten | Holds, with F-02, F-03 and F-15 |
| D-13 | on the page | Holds |
| D-14, part | three trees, measured | Holds. The third distance is 1.98 m in `checks.json` and by my count; the author's table says 1.93 |
| A-01 | taken out | Holds. The page says what happened |
| A-02 | kept, with a note | Holds as described. The entry is still marked as the owner's (F-10) |
| A-03 | the 7 is on the page | Holds. The words in brackets after it do not match the auditor's list (F-07) |
| A-04, A-05 | one rule | Holds |
| A-06 | 8.9 marked "your decision" | Holds |
| A-07 | 6.9c | Holds |
| A-08 | open-sky figure | Holds, with one number (see below) |
| A-13 | a ninth cut | The cut is drawn (G–G, 8.4 m south). The page and the site plan still count eight (F-07) |
| D-06 landing, D-07 road plan, D-09, A-10, A-14 | left open, stated | Each is stated on the page under "Review" or beside the judge's row |
| D-14 panel | left open, "README says" | Holds since 16:07, when the study's `README.md` appeared (F-14). The front door's leaf is not mentioned on the page |
| A-11, A-12, A-15 | left open | Named in the author's table only. Unchanged in the drawings |

### Measured again

- **Lower plan, south-east corner.** Drawn solid there: `SW-33` and `SW-34` (the garden stair's two sides,
  real walls), `SW-32`, `SW-40`, and the stub `SW-31` at v 16.0, u 15.12 to 15.66, of which 0.27 m lies across
  the foot of the porch steps at the landing's own height.
- **Every outdoor joint, with walls, columns, guard lines and furniture.** 27 joints by the author's count.
  By my count, with every wall and column that rises there and every guard line of the floor, each joint
  that is a way keeps 0.99 m or more free. The narrowest is the head of the porch steps: 0.99 m between the
  house wall's drawn face and the line of the cheek wall. The author's check, which also keeps 0.45 m round
  outdoor furniture, gives 1.01 m at the garden stair's landing. No outdoor furniture stands in or beside a
  way. Check 4.11d's "closed: none" is true.
- **Alcove headroom.** The alcove's floor is at 1670.30. Under the upper flight, with the author's 0.28 m of
  waist measured vertically, the headroom is 2.09 m at v 3.98, 2.20 m at the bench's north end and 3.0 m at
  the south end. With a 0.18 m slab it is 2.02 m at v 3.98. So "2.0 m and more from v 3.98 south" is true,
  with 2 to 9 cm to spare at the north end.
- **Pantry door.** The leaf slides west along the hall's north wall: 0.9 m of wall is there (0.7 m of the
  pantry's own wall and 0.2 m beyond its corner). To the east only 0.6 m of wall stands before the stair's
  opening. The coat cupboard ends at u 4.35; the leaf's end is at u 4.40.
- **Road stair, wall tops above the steps.** Court side (`RW-W3`): 0.12 to 0.62 m above the tread beside it
  in every run; the page's "at most 0.60 m" is right to 2 cm. South side and road side: F-12.
- **Trees.** 2.14, 2.22 and 1.98 m to the nearest garden wall's face. The third stands 1.91 m from the foot
  of the garden stair and 2.6 m east of the porch's railing. They stand in 0.7 to 1.2 m of fill.
- **Largest rectangle.** 4.25 × 7.50 m on a 0.25 m grid (4.20 × 7.90 m on a 0.05 m grid), in the north part
  of the main lawn; no trunk stands in it.
- **Open to the sky, 188 m²** (C14: 174). By my count it holds: grass 115.5, the planting bed 1.4, the
  arrival court 36.2, the forecourt 31.3 and the part of the lounge's porch under the open slats 3.7 m².
  The page says "36 m² of that are the forecourt": 36.5 m² is the forecourt's whole area; 31.3 m² of it is
  inside the 188 (the rest is under walls), and 16 m² of that is the slab on piers. Without the forecourt the
  figure is 157 m². Under cover and counted apart: 17.9 m².

## E. The study's own checks that are new or changed

| Check | Can it fail | What it really tests | Evidence against the geometry |
|---|---|---|---|
| 2.3b | Yes: the space sealed again in memory is reported | Floor pieces of 0.5 m² or more that no opening joins to the hall | "none": true. It cannot see floor closed off by furniture (F-09) |
| 4.7 | Only as "target not met" | Grass of 110 m² or more by the one wall rule | 115.47 m²; rectangle as stated. The page rounds to 116 (F-04) |
| 4.7c | No, and it says so ("reported") | Nothing | Numbers right, but for the forecourt's share (see D) |
| 4.7d | Yes: a tree moved to the south wall is reported | Distance to garden walls of 1.9 m or more; the 1.9 is the author's and is said to be | 2.14, 2.22, 1.98 m: mine too. It does not measure to paving or to the house |
| 4.11b | Yes, on the route and the sitting places | A route over surfaces; the width is read from the typed table in `design.outdoor_stairs()` | 64 and 16 steps: right. "1.10 m" is true of the plan. The porch steps are not on the tested route (F-05) |
| 4.11c | Yes | Wall top less a ramp through the flight, court side only | 0.01 to 0.60 m by the ramp; 0.12 to 0.62 m on the treads. The other two walls are not tested (F-12) |
| 4.11d | Yes: the round-1 bench, a 0.6 m wall across the porch steps and a rail across the road stair's head are each reported | Guard lines, walls that rise 0.3 m or more above a joint, furniture within 0.45 m | True. It cannot see a wall that the plan draws solid with its top at the joint (F-01) |
| 6.1b | Partly, as in round 1 | A typed list of pans, a door to the hall, 2.8 m² | 1.79 × 1.70 m, 3.04 m²; 2.3 m and 3.5 m: right |
| 6.1c | Yes: with the hinge on the other jamb it reads 14% | Whether one of three points on each seat is seen from a 0.25 m grid in the hall and entry, walls and the open leaf in the way; limit 5% | 3.7%. With the whole seated body as target I get 5 to 10%. It does not test the half of the room where one stands (F-08) |
| 6.9c | No: it is a statement marked "your decision" | Names the slab over the porch | True. Check 6.9 still passes the window, with the words beside it |
| 8.9 | It is "your decision" while anything grew for an asked-for room | New room ids against a typed list; paving and wall length | Numbers right |
| 8.10 | Yes, for five typed places | A 2.0 × 2.0 m square clear of walls and columns | The porch (a bench is drawn in it) and the garden terrace are off the list by the author's choice; both would pass |
| Guard rule `uncrossed` | It removes guard lines; it cannot fail | A wall-top guard is dropped where surfaces, or a floor of the house, lie at one height on both sides | I listed every stretch it drops: the forecourt's two slab edges, the garage's threshold, the head of the road stair, the bed beside the garden terrace, the head and the upper side of the porch steps. Each lies between two surfaces at one height. It leaves no real drop open |

**Guards, re-sampled.** With no mask at all and the study's own cover rule I find nothing, like the check.
That rule pools the guard lines of all three floors, so a guard on the roof terrace covers a missing one on
the porch 7.5 m below it. Sampled floor by floor, with surfaces above the edge left out, four places are
left. They are F-06.

### F-06 in detail

- Column `C-18/13` is 0.35 m square. The drawn guard starts 0.315 m south of it on the porch's east edge
  (u 18.0, from v 13.49; drop 2.38 m to the main lawn), 0.325 m east of it on the garden terrace's south edge
  (v 12.8, from u 18.50; drop 2.0 m), and 0.335 m east of it on the east balcony's south edge (v 13.0, from
  u 18.51; drop 5.7 m). `drawings/lower.png` shows the gap at the porch.
- Cause: `checks.guards` takes `MW-SE` as a wall that stands in for a guard wherever its top is 1 m above the
  surface. It is a main-floor wall, with its foot at 1673.60; for the porch and the terrace at 1669.98 it is
  not there. Its mask is also 0.25 m wider than the wall.
- The 3D model's rails follow the same lines (gaps of 0.2 to 0.33 m).
- Road stair: the guard lines of runs `RW-W3b` and `RW-W3c` are drawn on the road plan, which does not draw
  the flight. On the main plan, which does, the flight's east side has no guard line from v 13.5 to 13.9.
- I call it minor because each gap is beside a column that a railing would be fixed to. Check §7.7 reports
  "drops without a guard: none", and its tolerance is the size of these gaps.

## F. The page

- It opens with a notice, one paragraph of the author's, and then the judge's result line, unchanged. Both
  rows that are not a pass are listed with the judge's message unchanged. It says "judged for size, garden
  and rooms, and for growth against the version of C15 that the reviewers read", and that structure, ground,
  guards and routes lie outside the judge. The feasibility sheet's verdict lines are quoted word for word.
- Headline numbers against `judge.json` and `checks.json`: 230 m², 4.25 × 7.50 m, 188 m², 450 m²
  (124, 163, 163), 64 and 16 steps, 329 and 142 m³, "79 pass, 0 fail, 1 target not met, 3 wait, 12 my
  judgement" all agree. The grass does not (F-04).

Sentences that are not true of the drawings, with what is true:

| Where | Sentence | What is true |
|---|---|---|
| "What it costs" | "Halls, stairs and lift count 139 m² (C14: 139)" | C14: 130 m² (F-02) |
| My own review | "139 m² of the floor (31%), against 139 m² in C14" | against 130 m² |
| Decision 2 | "grow from 139 to 139 m²" | from 130 to 139 m² |
| Decision 4, B | "about 111 m², under the 110 m² target" | 111 m² is over 110 m² (F-03) |
| Top of page, idea, tile, two tables | grass "116 m²" | 115 m² (115.47) |
| Review, first item; "what I changed" | "The plans now draw every wall on each floor it stands on" | True of typed walls. Four derived walls under a walking surface are drawn solid (F-01) |
| Comparison table | "Lower stair (in C15 with the closed space under it)"; "the store under the stair is closed" | An open alcove |
| Checks 4.7b, 8.6 and 6.3 | "the closed space under its lower flight"; "under its upper flight"; "is closed" | An open alcove, under the upper flight |
| Sections | "Eight cuts"; "Sections A–H"; site caption "A–H" | Nine are drawn, A to I. The site plan marks eight; I–I is missing from it |
| Main plan's note | "the guest WC's door is 3 m away" | 3.5 m (check 6.1b); the page's text says 4 m |
| Main floor's size table | "Open Slats (outside) 9" among the outdoor places | Not a floor (A-09) |
| `drawings/supports.png` | title "C13 · What stands on what" | C15 |
| Judge section | "7 fails instead of 3 (… the floor, the rooms and the pantry as growth)" | The four more were the guest room's size, floor area and room count as growth, and the wudu room answering a line that did not exist |
| Judge section | "1 rows rest on a limit you confirmed" | One row; and see F-10 |
| Your review, point 5; field table | "36 m² of that are the forecourt" | 31 m² of the 188 |
| Stair table; my own review | porch steps "1.00 m clear" | 0.89 m between the drawn wall faces (F-05) |
| "What I changed" | "The drying line stands at the garden terrace's edge" | It stands on the upper lawn, north-east of the terrace's corner, as the plan's note says |
| 3D, fourth eye view | "the foot of the stair with its two wide steps" | One corner of them (F-16) |

Everything else I read in "Your review of 7 December, point by point", "The idea in one minute", "Your
decisions" and "Review" is true of the drawings.

**Are decisions 1 to 5 fair, with true costs?**

1. Fair. Numbers true (20 rooms, 329 m³, split 6.5 and 2 m³). It asks two limits at once (F-15) and leaves
   the floor area out (F-10).
2. Options fair, and the reviewer's measured cost of B is given. The cost of A is misstated (F-02). It does
   not say what the alcove is in use (F-09).
3. Fair. All four costs of the window are named, and the size is asked.
4. A and C are fair. B's cost is wrong and incomplete (F-03).
5. Fair. "About 453 m² and one more room" and "64 steps up" are true.

## G. The 3D model

`vendor/README.md` lists seven files with a sha256 each; all seven match the files in `vendor/`. `3d.html`
(3.9 MB) holds the library as text and fetches nothing: the only addresses in it are a link inside a comment
of the library and the XHTML namespace. `model3d.blocked_joints` returns `[]` as `build.py` calls it (with
the plans' guard lines) and `[]` on the model's own rails (`rail_lines`, 152 m of railing) (F-11).

| The owner's point (stmt-059) | In the stills |
|---|---|
| 1. No glass or wall across the head of the road stair | Fixed. `eye-road-stair` stands at the head and looks down the steps; `open-road` shows the forecourt's railing turning down the flight's side with the head open. No rail lies across it in the model |
| 2. The forecourt one paving, no timber | Fixed. One grey paving from the road to the shutters and the porch (`open-road`, `house-road`) |
| 3. An open railing, not a wall, on the east side of the first flight and the north side of the second | Fixed. A stepped kerb with an open railing on both (`eye-road-stair`, `open-road`, `open-main`). The road-side wall and the south wall stay (F-12) |
| 4. An open way from the court stair to the main lawn, and from the porch to the garden terrace and the upper lawn | Fixed. `eye-garden-stair` looks down an open stair to the grass; `open-lower` shows the porch, the terrace and the upper lawn with no rail or wall between them |
| 5. "What stands on what" | Fixed, in my judgement. Three stills, one floor each: the plate coloured by what carries it, the walls, beams and columns under it, the floor below drawn plain, a legend with areas. No room names on the plate |
| 6. Digging and filling: the field alone | Fixed. `dig` shows the ground, dug places in orange and filled places in green with their volumes, and the house as a thin outline. No beam, column or wall |
| 7. The bare field | Fixed. `field` and `field-top`: a labelled line every metre, the two slopes with their drop, road, boundary, north, highest and lowest point |

The fix round's geometry in the 3D model: the porch's east side is open with a railing and a post
(`eye-porch`, `open-lower`); nothing stands on the garden terrace; three trees; the road stair's low stepped
walls. The alcove is there as floor, short wall and balustrade (`stair-lower`), without its bench and
cupboards: `model3d.py` leaves out all furniture inside the stair's and the lift's outline (F-09).

## H. `targets.yaml` as it stands

- Every limit line is `inference` or `assumption`. One entry is `preference`: the allowance "floor area up
  to 450 m²" for C15, `confirmed_by: stmt-064`. stmt-064 is the owner's "b" to a question about the pantry;
  the option's text ends "the house then about 450 m² against the 'about 430' target". The owner chose with
  that figure in view and did not name it as a limit. The file's note and the page say so. The judge still
  prints "1 confirmed by the owner", and the page "1 rows rest on a limit you confirmed". Round 1's A-02
  asked for one sentence in decision 1 (C15 is 449.9 m² where C14 was 440.4: accepted?). It is not there.
- The `wet-cluster` line is named "(taken out, stmt-040, stmt-043)" and its source says "the owner took the
  shower out (stmt-040), then the wudu room and its lobby (stmt-042, stmt-043)". The header's paragraph of
  2026-12-06 says the same. stmt-043 was a "yes" to "which of 1, 2 and 3", read by the agent as all three;
  stmt-063 is the owner saying the wudu room was never meant to go. The pantry's line admits this for the
  pantry. These two places still give the agent's reading as the owner's act. No mark of the judge depends
  on it.
- The other lines changed on 2026-12-07 (230 m² of cover, the wudu room, the pantry, the road-level WC, the
  guest room from 16 m², the household store) each cite the statement that carries them, as round 1 found.

## What has to change, in order

1. F-01: draw a wall dashed where its top is the walking surface on both sides, typed or derived
   (`structure.draw_on_plan`); then look at the road plan's stair head and forecourt and the foot of the
   porch steps again. Let check 4.11d list any wall drawn solid across a joint.
2. F-02: take C14's figure from `judge_c14.json`. Three sentences.
3. F-03, F-04, F-07: decision 4's option B with its true costs; the grass as 115 m² everywhere; the stale
   sentences and labels in the table of part F, the site plan's ninth cut and the support sheet's title.
4. F-06: `MW-SE` out of the mask for surfaces below its foot; the re-sampling floor by floor; the road
   stair's guard lines on the plan that draws the flight.
5. F-05: either give the porch steps' width as drawn (0.89 m) and say so in the weak points, or widen them
   and go to round 3.
6. F-08, F-09: state on the page what is seen of the wudu room with its door open and how far the seat is
   from the wall; say what the low cupboards are; draw the alcove's bench and cupboards in the 3D model.
7. F-10: one plain question to the owner about the floor area, recorded and cited; the `wet-cluster` line and
   the header reworded after stmt-063.
8. F-11: pass `rail_lines(...)` to `model3d.blocked_joints` in `build.py`.

Items 1 to 4 and 6 to 8 change no room and no outdoor outline. After them the export script should write the
same file, digest `185d0774…`; check that, rebuild the page, and no new judged round is needed. Item 5 is
another round only if the steps are widened.
