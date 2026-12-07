# C15, audit of the second fix pass

Date: 2026-12-07. Auditor: a fresh agent (`agent:claude-code`) that did not write C14 or C15 and took no part
in rounds 1 and 2 or in the pass audited here. Job: test every claim of the pass that closed F-01 and F-05 to
F-16 of `03-fix-round-audit.md`, before the owner sees the page.

What was audited:

- `projects/my-house/design/985_2026-12-07_claude-c15/` as it stood at 17:13: the code, `study.json`,
  `judge.json`, `judge_c14.json`, `checks.json`, the six drawings, `index.html` (169 198 bytes, built 17:10),
  `3d.html` and its 23 stills, `README.md`, `HANDOFF.md`
- `projects/my-house/design/targets.yaml` against the copy kept from before the pass
- `README.md` of this folder
- the code from before the pass, kept runnable outside the repository, as the baseline

| | |
|---|---|
| `export_sha256` (recomputed) | `185d077433de49eecf838c6327573440d6395647d38210941968ebf7fa14d28f` |
| `previous_sha256` (recomputed, `reviewed-1/study.json`) | `6de4628581866102fb5f56ed41c934488cfe445e7b14f79e2ea0cbe83ac04928` |
| Judge's result line | `c15: 1 FAIL, 100 pass, 1 not checked. Limits: 1 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c15. Exploratory study: size, garden, rooms and growth only; no engineering check.` |
| Judge's result line against C14 (`previous_sha256` `6292b57a…54da`) | `c15: 4 FAIL, 96 pass, 2 not checked. Limits: 1 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.` |

Nothing here is an approval. C15 stays an exploratory concept; nothing is engineered or code-checked.

## Summary

The owner's conditions for the pass hold. The export script writes the same file, byte for byte, with the
same digest. Both judge reports reproduce byte for byte. `reviewed-1/` and `reviewed-2/` are untouched. No
room, outdoor surface, door, window, structure element, derived wall or earthwork figure differs from the
baseline. The only geometry that changed is two pieces of furniture: the wudu room's two seats.

F-01 is fixed on the drawings: the walls across the head of the road stair, across the forecourt, under the
garage's threshold and at the foot of the porch steps are dashed. Check 4.11d reads the wall list the plans
are drawn from and fails when those walls are made solid again. The stair widths the author now states are
right by my own measurement, and the two checks fail as the page says.

I found no blocker and no major finding. Five findings are minor. The one the owner would see first is new
in this pass: the caption under the site plan reads "A–{last_cut}: the section cuts". The others are a wall
and its railing missing from the plan that draws the road stair's corner landing, one check whose sentence
contradicts the stair table on the same page, a handful of stale sentences, and one rule that is applied two
ways to the same strips of wall.

No finding needs a room or an outdoor outline to change, and none adds paving, wall, floor or digging.

| Id | Severity | One line |
|---|---|---|
| G-01 | minor | The page's caption under `drawings/site.png` reads "A–{last_cut}: the section cuts": `report.py` line 401 lacks the `f` of its string. New in this pass |
| G-02 | minor | `drawings/main.png` draws the road stair's corner landing with no wall and no railing along 1.76 m of its south side. A wall stands there, 1.5 to 1.95 m above the landing (`RW-W4a`, `RW-W4a2`). `drawings/road.png` draws it, dashed and with a guard line, and does not draw the landing. The page says twice that the plans draw "every wall on each floor it stands on" |
| G-03 | minor | Check 4.11d says every joint keeps 0.9 m free and that the narrowest is 1.01 m (`gs-l1 → gs-f2`). Between the drawn wall faces that joint is 0.97 m, and the last tread before the foot of the porch steps is 0.89 m. The check does not count the house's own wall and measures each joint up to 0.1 m too long |
| G-04 | minor | Sentences not true of the drawings or the record: check 4.7c "of that the forecourt … is 36 m²" (31); "you then took that room out (stmt-043)"; "some digging" in quote marks, twice (the record says "a little digging"); planting beds 2 m² in one table and 1 m² in another; the stair table gives the garden stair's two widths in the reverse order of its flights |
| G-05 | minor | The strips of derived wall on the house's south face beside the court stair (`SW-46`, `SW-47`, `SW-48`, `SW-27`) are drawn dashed as "walked across", although their tops stand 0.15 to 0.46 m above the steps beside them, and `SW-46` is half dashed, half solid. `checks.flight_clear` counts the same strips as walls: they are why the court stair's second and third flights read 1.12 m and not 1.27 m |
| G-06 | note | What check 4.11d cannot see: a wall across an outside door (the garage's threshold wall drawn solid again passes), a wall drawn 0.2 m beside a joint line, and a stub of up to 0.30 m at a joint's end |
| G-07 | note | Check 6.1c's "4% of 347 points" counts four points in the entry that see a seat through the frosted window, and it counts points inside the coat cupboard as places to stand. Counted fairly it is 2 to 4%. The claim that the seats are hidden holds, except from the hall floor within about 0.9 m of the door |
| G-08 | note | The page, the study's `README.md`, `HANDOFF.md` and this folder's `README.md` named this report, and said the pass had been audited, before the report existed. `HANDOFF.md` heads the section "findings: done" |
| G-09 | note | Drawing details: the porch's guard line runs 0.09 m past column `C-18/13` into the opening between the porch and the garden terrace (1.54 m free; 1.62 m to the column's face); dashed wall outlines now lie over the black column squares; 0.13 m of `SW-13` stays solid at the east end of the road stair's head, against `RW-W3a` |
| G-10 | note | `targets.yaml`: the `wc-road` line still says "taken out by the owner on 2026-12-05 (stmt-042, stmt-043)"; "never meant to go" is a paraphrase of stmt-063, not its words; the 450 m² allowance is still marked as the owner's, citing stmt-064, until decision 1 is answered. The file says so |

Verdict on each finding of `03-fix-round-audit.md`, by my own evidence:

| Finding | Verdict |
|---|---|
| F-01 | **Fixed.** The four walls it named are dashed, and the garage's threshold wall too. Check 4.11d reads the plans' wall list and can fail. Its limits are G-06 |
| F-05 | **Fixed.** The widths are measured and right; checks 4.11b and §7.5 fail on the two narrow flights; decision 6 asks. G-03 and G-05 are loose ends beside it |
| F-06 | **Fixed.** The three gaps at column `C-18/13` are closed on the plans and in the 3D model; the re-sampling works floor by floor; the first flight's railing is on the plan that draws it. G-02 is another place of the same kind that F-06 did not name |
| F-07 | **Partly.** The items it listed are corrected, except the forecourt's share in check 4.7c's sentence. The correction of the cut letters broke the site plan's caption (G-01). One more misattribution is left (G-04) |
| F-08 | **Fixed.** The distances and what is seen through the open door are on the page and are true (G-07) |
| F-09 | **Fixed.** The 3D model draws the alcove's floor, bench and cupboards where the plan has them; nothing collides |
| F-10 | **Partly, as far as an agent can.** The wording is corrected and no limit changed. The owner has still to be asked the 450 m² on its own; decision 1 asks it (G-10) |
| F-11 | **Fixed.** `build.py` passes the model's own rails; the test returns `[]` and can fail |
| F-12 | **Fixed.** The two other walls are measured and on the page |
| F-13 | **Left as it is,** and named |
| F-14 | **Fixed** (1.98 m in the table) |
| F-15 | **Fixed.** Decision 1 asks three numbers, one at a time |
| F-16 | **Fixed.** The camera stands in front of the stair and the caption says what the still shows |

## How I worked

- Read the contract, the skill's step 7, `03-fix-round-audit.md`, this folder's `README.md`, and the diff of
  every code file against the baseline (`build.py`, `checks.py`, `compare.py`, `design.py`, `model3d.py`,
  `report.py`, `report_text.py`, `sitemap.py`, `structure.py` changed; `engine.py`, `export.py`, `shots.py`,
  `prev_dump.py`, the viewer template and the vendor folder did not).
- Recomputed the digests with `StudyExport.digest`. Ran `export.py`'s own `main()` with its output folder
  pointed at scratch, and the judge twice into scratch.
- Dumped rooms, clear polygons, doors, windows, furniture, outdoor surfaces, notes, structure elements,
  derived walls, ground regions, earthwork, guard lines, the plans' wall bands and the 3D model's rails from
  the baseline code and from the current code, each in its own process, and compared the two dumps item by
  item.
- Copied the study's code into a scratch tree and ran `build.py` there with the stills reused. `checks.json`,
  `index.html`, all six drawings and all six comparison sheets came out byte for byte as the files in the
  study folder. `3d.html` built by my own short script differs from the folder's only in the two lawn labels
  that `build.py` sets and my script did not.
- Measured with shapely, in scratch processes with no bytecode written: every outdoor flight between the
  drawn wall faces at 99 places; every wall band of every plan against the surfaces on both sides; every
  surface edge for a drop of 0.6 m or more, floor by floor, with no mask; the wudu room; the stair over the
  alcove. Changed data in memory to prove that checks 4.11d and the 3D rail test can fail.
- Looked at `road.png`, `main.png`, `lower.png`, `site.png`, zoomed crops of the plans rendered into scratch
  (current and baseline side by side), and the stills `stair-lower`, `eye-stair-foot`, `eye-porch`,
  `open-lower`.
- Read the page as text, whole (640 lines), and checked both result lines, every judge row that is not a
  pass, and the counts of the study's own checks by program.
- Wrote nothing in the repository but this report. At the end every file of the study folder, of this review
  folder, `targets.yaml` and the project's event log had the hash it had at the start. I did not run
  `build.py` or `export.py` in place and ran no command that changes state.

## 1. Export and judge

- `study.json`: digest `185d0774…4d28f`. `export.py`'s `main()` writes the same bytes. It is also byte for
  byte `reviewed-2/study.json`.
- The judge against `reviewed-1/study.json`: byte for byte `judge.json`, which is byte for byte
  `reviewed-2/judge.json`. Against C14's `reviewed-2/study.json`: byte for byte `judge_c14.json`.
- `reviewed-1/` and `reviewed-2/` (four files) are byte for byte the baseline's copies; their times are
  15:17 and 16:05. There is no `reviewed-3/`, and the pass needs none: the export did not change.
- Both reports reproduce with today's `targets.yaml`, so the rewording there (part 8) moved no mark.

## 2. Nothing moved, nothing added

Compared between the baseline code and the current code:

| What | Result |
|---|---|
| Rooms: 40 outlines and clear polygons, on three floors | the same |
| Outdoor surfaces: 32, each polygon, height, end height, kind and finish | the same |
| Doors (45) and windows (21) | the same |
| Structure elements (`design.structure()`): 121 | the same, every field |
| Derived site walls: 48 | the same |
| Ground regions and earthwork: cut 329.0 m³, fill 142.0 m³, every row | the same |
| Wall lines and suspended parts of each floor, footprints | the same |
| Furniture: 90 + 115 on the road and lower floors | the same |
| Furniture, main floor | two pieces differ: the wudu room's seats, from 0.46 × 0.35 m to 0.46 × 0.30 m. Their backs stay at v 8.60; their fronts moved from v 8.95 to v 8.90 |

The alcove's bench and cupboards are the same rectangles as before, now named (`ALCOVE_BENCH`,
`ALCOVE_CUPBOARDS`). Three notes on the plans changed (wudu room, lower stair, the way to the lawn). The
typed widths in `design.outdoor_stairs()` changed to the measured ones (1.34, 1.12, 1.12 and 0.97, 0.89 m).
No paving, wall, floor or digging was added.

What the drawings show differently:

- **Wall bands.** On every plan the union of all wall bands is the same area as before; only solid and
  dashed changed. Road plan: `SW-1`, `SW-2`, `SW-13` and the garage's threshold wall `MW-0F` went from solid
  to dashed (3 solid bands left: `RW-W2`, `RW-W3a` and 0.13 m of `SW-13`). Main plan: no change. Lower plan:
  `SW-31`, `SW-27`, `SW-47`, `SW-48` and the west 0.53 m of `SW-46` went from solid to dashed.
- **Guard lines.** 240.5 m before, 242.0 m now. Lower plan: the porch's east edge now runs from v 13.49 on
  to v 12.74, the garden terrace's south edge from u 18.50 on to u 18.25. Main plan: the east balcony's south
  edge from u 18.51 on to u 18.25; and the railings of `RW-W2` and `RW-W3a` to `RW-W3c`, which were on the
  road plan only. Road plan: the railings of `RW-W3b` and `RW-W3c` are gone from it.
- **3D rails.** 151.5 m before, 152.6 m now. They differ at three places only, all at column `C-18/13`:
  0.68 m on the porch's east edge, 0.49 m on the terrace's south edge, 0.12 m on the balcony's south edge.
- **Stills.** 15 of 23 changed; `eye-road-stair`, `stair-road`, `stair-main`, the field, digging and
  structure stills are the same files. `drawings/sections.svg` is the same file as before.

## 3. F-01: walls under a surface people walk on

**On the drawings.** `road.png`: the L across the forecourt and the wall across the head of the road stair
are dashed grey outlines; so is the wall under the two garage doors. `lower.png`: the stub at the foot of the
porch steps is dashed. `main.png`: nothing solid lies across the head of the stair; the square at its
north-west corner is pier `P-F4`, whose top is the paving.

**Is anything still solid where people walk across it?** I sampled every wall band of every plan each
0.05 m and compared its top with the surfaces on both sides. Two slivers are left: 0.13 m of `SW-13` at the
east end of the stair head, which merges with the end of `RW-W3a` (G-09), and 0.05 m of `SW-7` at the top
step of the court stair. Neither stands in a way.

**Is anything wrongly dashed?** No wall that stands in someone's way is dashed. Three things to know:

- Walls the baseline already drew dashed, because their top is at the floor of the plan: the porch's cheek
  wall `FW-PSE` (up to 1.2 m above the porch steps), the porch's front wall `FW-16.0`, the garden walls with
  a drop on one side. This pass did not change them. On the lower plan a solid derived wall (`SW-33`) lies
  on `FW-16.0` beside the garden stair, so the reader sees a wall there.
- G-05: the strips on the house's south face beside the court stair. `SW-47` stands 0.33 m above the
  landing beside it, `SW-48` 0.18 to 0.46 m above the steps, the dashed part of `SW-46` 0.15 to 0.42 m,
  `SW-27` 0.28 m. They are dashed by the new "plinth" rule, which takes a wall beside the house's own wall as
  flush when its top is less than 0.45 m above the surface. The east 0.67 m of `SW-46` is more than that and
  stays solid, so one strip is drawn two ways. They lie against the house wall and bar no way.
- G-02: `RW-W4a` and `RW-W4a2`, the south wall of the road stair's corner landing, are on the road plan
  only, dashed, as before the pass. `main.png`, which draws the landing, shows 1.76 m of its south edge bare:
  the brown wall and its railing begin at u −7.35, with `RW-W4a3`. The wall stands 1.5 to 1.95 m above the
  landing and holds the bank, so there is no drop; it is a wall and a railing missing from the drawing.

**Does check 4.11d read the list the plans are drawn from?** Yes. `build.py` calls `structure.plan_walls`
once for the check and `draw_on_plan` calls it again with the same arguments. I recorded what `draw_on_plan`
draws: its solid bands are the check's `plan_solid`, band for band, on all three plans. Without that list the
check fails by itself (`solid is not None`).

**Can it fail?** Yes.

- With the baseline's drawing rule it reports `fore → fore-deck` (5.81 m drawn across), `fore-deck →
  rs-head` (1.20 m) and `gs-l1 → ps-f1` (0.86 m free), as the README says.
- Each dashed band made solid, one at a time: `SW-1`, `SW-2`, `SW-13`, `SW-31`, `RC-0`, `FW-8.3T`, `FW-PSN`
  and `FW-18L` are reported. A wall typed across the porch and garden terrace opening is reported.

**The limits of the check (G-06).**

- It knows joints between two outdoor surfaces only. `MW-0F` drawn solid again, across both garage doors, is
  not reported; nor is a wall typed across the lounge's door to the porch.
- It tests points on the joint line. A wall 0.3 m thick drawn 0.2 m north of the head of the road stair, on
  the forecourt and right across the way, is not reported. The same wall 0.2 m south of the line is caught,
  by the next joint.
- The "more than 0.25 m from the joint's ends" rule: a stub of 0.30 m at one end of the stair head is
  reported, with 0.10 m "drawn across". A stub of 0.30 m or less passes unless less than 0.9 m stays free. So
  the rule is not a way round the check for a wall across a way, but a stub like `SW-31` (0.27 m) at the end
  of a joint that keeps 0.9 m free beside it would pass.
- Derived walls lie on region edges, which are the joint lines, so the first two limits do not bite on C15
  as drawn.

## 4. Stair widths (F-05)

Measured at 99 places down each flight, between the bodies the plans draw (the house's wall, solid bands,
dashed bands, columns):

| Flight | On the grid | Between the drawn faces | What narrows it | Author |
|---|---|---|---|---|
| `rs-f1` | 1.40 | 1.34 | `RW-W2`, 0.055 m | 1.34 |
| `rs-f2` | 1.40 | 1.40 | nothing | 1.40 |
| `cs-f1` | 1.27 | 1.12 | the court's wall `SW-7`, `SW-8` (0.15 m); it is drawn on `main.png`, the flight on `lower.png` | 1.12 |
| `cs-f2` | 1.27 | 1.12 | `SW-9` (court wall), then `SW-46` | 1.12 |
| `cs-f3` | 1.27 | 1.27, and 1.12 for 0.6 m beside `SW-48`, which the plan draws dashed | `SW-48` | 1.12 |
| `gs-f1` | 1.27 | 1.12 | kerb `SW-30` | 1.12 |
| `gs-f2` | 1.27 | 0.97 | `FW-16.0` and `SW-33` on the north (0.15 m), kerb `SW-34` on the south (0.15 m) | 0.97 |
| `ps-f1` | 1.24 | 0.89 | the house's wall (0.25 m), cheek `FW-PSE` (0.10 m) | 0.89 |

The author's figures are right. Checks 4.11b and §7.5 FAIL on `gs-f2` and `ps-f1` in `checks.json` and on
the page, and §7.5 would also fail if the typed table and the measure differed by more than 0.015 m.

`checks.flight_clear`, as it is:

- It takes off the house's outer wall (0.25 m outside the grid line), every typed wall whose top is at or
  above the step, and every derived wall whose top is at or above the step, at the drawn thickness.
- It counts a derived wall whether the plan draws it solid or dashed. That is right for `FW-PSE` and
  `FW-16.0`, which are real walls beside the steps. It is the other side of G-05 for the strips beside the
  court stair: the plan says people walk on them, the width says they are walls.
- It takes the house wall of every storey whose floor is less than 3 m below the step's level, also a storey
  overhead. No flight of C15 runs under an overhanging storey's wall line, so nothing is wrong today.
- It misses columns, guard lines, handrails and furniture. The page says a handrail takes about 0.1 m more.
- 19 stations are enough for these flights: my 99 give the same minima.

**G-03.** On the same page check 4.11d says: "27 joints … each with at least 0.9 m free … the narrowest free
passage is 1.01 m (gs-l1 → gs-f2)". At that joint 0.15 m is behind `FW-16.0` and 0.15 m behind the kerb:
0.97 m, as the stair table says. The check measures the joint as 1.36 m where the edge is 1.27 m, because it
also counts points round the corners. And the porch steps reach their foot joint between the house's wall and
the cheek wall, 0.89 m apart; the check counts neither there (the house wall is not in its list, and the
cheek wall ends on the joint line). So its "at least 0.9 m" is not true of the way to that joint.

## 5. Guards (F-06)

- **My re-sampling,** each surface against the guard lines of its own plan, every 0.05 m, probes at 0.3 and
  0.5 m, no wall mask: no drop of 0.6 m or more is left without a guard line. Four short stretches came up
  and each is explained: 0.15 m inside column `C-18/13` (the balcony); 0.85 m on the first flight's east
  side, where the railing is drawn on the wall's centre line 0.175 m from the edge; 0.05 m at a drop of
  exactly 0.60 m; and the porch steps' west side, which is the house's wall. The author's own re-sampling
  reports none.
- **The three gaps of F-06** are closed. The plans' lines now end 0.075 m from the column's face (terrace
  and balcony) or run through the column (porch). `eye-porch.png` shows both railings reaching the column.
- **`_drop_at` and the mask.** Every guard line that differs from the baseline is listed in part 2. None is
  wrong. One runs on too far: the porch's line ends 0.09 m north of the column's north face, 0.06 m inside
  the 1.85 m opening between the porch and the garden terrace (G-09). 1.54 m of the opening stays free.
- **The road stair.** `main.png` now shows a continuous railing on both sides of the first flight. The road
  plan still draws `RW-W3b` and `RW-W3c` dashed, now without a railing, and does not draw the flight. G-02
  is what is left: the corner landing's south wall and its railing.
- **Is any way crossed by a rail?** No. `model3d.blocked_joints` on the model's own rails returns `[]`; with
  one rail added across the head of the road stair and one across the porch and terrace opening it reports
  both. Check 4.11d finds no joint closed by a guard line.

## 6. The wudu room (F-08) and the alcove (F-09)

**Wudu room,** clear floor 1.79 × 1.70 m:

| Stated | Measured |
|---|---|
| seat's front edge to the tap wall 0.45 m | 0.450 m |
| to the trough 0.10 m | 0.100 m; the trough is 0.30 m wide and ends 0.05 m from the wall |
| 0.27 m beside a seat at the narrowest | 0.27 m (west seat to the west wall); 0.29 m between the seats; 0.31 m to the east wall |
| the open leaf passes 0.10 m behind the east seat | the leaf lies along v 8.50 from u 1.25 to 2.00, the seat's back is at v 8.60: 0.10 m |
| 50% of the floor seen from mid-hall, 75% from somewhere | 50.0% and 73.7% on a finer grid; 49 to 55% from points 1 to 6 m in front of the door |

- The door's sweep stays 0.10 m clear of the east seat, 0.30 m of the towel rail and 0.50 m of the trough.
  A 0.7 m square of floor is free of fittings and of the sweep; a 0.8 m square is not.
- "5.8% at 0.50 m" in the README: reproduced (4.3%, 5.8%, 7.2% at 0.45, 0.50, 0.55 m from the tap wall).
- **G-07.** The check's 4.3% is 15 of 347 points. Four of the 15 are in the entry and see a seat through the
  open front door and the wudu room's window, which is frosted with its sill at 1.6 m. And 15 of the 347
  points lie inside furniture, most of them inside the coat cupboard on the hall's north wall beside the
  door, which the check neither removes nor takes as a screen. With the window closed to sight, the cupboard in place and observers on free floor: 1.8% for the
  check's three points per seat, 4.2% for any point of a seat, 2.7% for the head of a person on a seat. The
  east seat is never seen. The west seat is seen from the hall floor between the door and the coat cupboard,
  up to about 0.9 m from the door. "The seats are hidden" is true of the hall as a whole. The check's
  sentence "some part of a seat" is not what it tests; it tests three points on each seat's centre line.

**Alcove.** In `stair-lower.png` and `eye-stair-foot.png` the alcove's floor is level with the second wide
step, the bench stands along the west wall and the block of cupboards behind it, the balustrade on the
flight's side, as on the plan.

- Heights in the model: alcove floor 1670.30; bench top 1670.75; cupboards from 1670.30 to 1671.50, on a
  plinth.
- Above the cupboards: the half-landing's underside is 1671.60 in the model (a 0.20 m slab) and 1671.52 with
  the stair's 0.28 m waist. The first tread of the upper flight has its soffit at 1671.64. So the cupboards
  clear the landing by 0.02 to 0.10 m and the flight by 0.14 m and more. Nothing collides. With a 0.28 m
  waist the 1.2 m of cupboard height has 2 cm to spare.
- The page says what the alcove is in use (0.55 m beside the bench; one block 0.83 × 2.6 m opened from its
  narrow front) in three places, and decision 2 carries it.

## 7. The page

- It opens with a notice, one paragraph of the author's, and the judge's result line, unchanged. Both result
  lines and all eight rows that are not a pass (two in `judge.json`, six in `judge_c14.json`) are on the page
  with the judge's message word for word. It says what the judge covered and what lies outside it.
- The study's own checks: 77 pass, 2 FAIL, 1 target not met, 3 open, 12 judgement in `checks.json`; the page
  says the same and names the two failing checks at the top.
- `drawings/site.png` marks nine cuts, A to I, with the letters of the section sheet. `drawings/supports.png`
  is titled "C15 · What stands on what". `drawings/sections.png` is the same file as before the pass.
- Numbers I checked against `checks.json` and my own measures and found true: grass 115 m² (115.47) and C14's
  99 (98.65); 188 and 174 m² open to the sky, 31 m² of it forecourt; halls and stairs 130 to 139 m²; the
  trees in 0.7 to 1.2 m of fill, the nearest 1.98 m from a wall; the road stair's walls (0.83 to 2.80 m; 0.65
  to 1.39 m; up to 1.95 m); 242 m of guards; 28 claims recomputed, none wrong; the wudu room's figures.

Sentences, labels and numbers that are not true:

| Where | Sentence | What is true |
|---|---|---|
| "Your field and the house on it", caption | "A–{last_cut}: the section cuts." | "A–I". A placeholder left unfilled (G-01) |
| Review, first item; "what I changed" | "The plans now draw every wall on each floor it stands on" | Not the south wall of the road stair's corner landing on the main plan (G-02) |
| Check 4.11d; "Your review", first point | "each with at least 0.9 m free … the narrowest free passage is 1.01 m" | 0.97 m at that joint; 0.89 m on the way to the foot of the porch steps (G-03) |
| Check 4.7c | "of that the forecourt, where the cars turn, is 36 m²" | 31 m² of the 188; 36 m² is its whole area. The field table and the tile say 31 |
| "What you answered before", rooms with water | "you then took that room out (stmt-043)" | The agent took it out on its reading of stmt-043; the same page says so in three other places |
| Judge table, `growth.cut_m3`; my own review | You were told “some digging” | The question recorded with stmt-064 says "a little digging"; check 8.9 quotes it rightly |
| Comparison table against the field table | Planting beds 2 m² and 1 m² | 1.4 m² between the wall faces (2.0 m² on the grid) |
| Stair table, garden stair | "0.97 m and 1.12 m (one figure per flight)" | The upper flight is 1.12 m, the lower 0.97 m |
| My own review, the narrow stairs | "the 1 m strip on the south boundary begins 0.15 m beyond its kerb" | 0.15 m beyond the kerb's centre line; the kerb's outer face stands on the strip's line |
| Check 6.1c | "some part of a seat is seen from 4% of 347 points" | Three points on each seat are tested; see G-07 |
| Review, opening paragraph | "A fourth agent then audited that last pass before you saw this page" | Written before this report (G-08); it says nothing of what the audit found |

Carried over from earlier studies under "What you answered before" and read as present tense: "The lawn is
105 m²", "1.4 m from the boundary", "the house is 20 m² smaller". They are C13's figures under a heading that
says so; I name them only so the owner is not surprised.

**The review summary** (F-01 to F-14 in short) is true of what was done, with the limits above for F-07.

**Decisions 1 to 6.**

1. Fair. Three numbers, each asked on its own (20 rooms, 329 m³, 449.9 m²), and it says that the 450 m²
   allowance rests on the agent's own question.
2. Fair. The cost of A is now right (130 to 139 m²) and it says what the alcove is in use.
3. Fair. The distances are true; "the seats are hidden" holds (G-07); half the floor seen is stated.
4. Fair. B: 115.47 less 4.6 is 110.9, "about 111 m²"; it names the closed way and the added paving. C is a
   reviewer's estimate and is called one.
5. Fair, as in the last audit.
6. Fair. The widths are measured. Option B's 0.15 m and "about 0.5 m² less porch" are called an estimate
   and not drawn; by my arithmetic 0.34 m² for the porch steps and 0.19 m² beside the garden stair. One thing
   it could say: on the lower flight 0.15 m of the narrowing is the porch's front wall, which is drawn
   centred on the porch's edge.

## 8. `targets.yaml`

Three places differ from the copy kept before the pass, all wording:

- the header's paragraph of 2026-12-06;
- the `wet-cluster` line's name, source and note;
- the note of the 450 m² allowance.

No limit, status, number, `required` flag or `confirmed_by` changed. The file validates, and the judge's
reports are byte for byte the same with it.

Against the statements:

- stmt-040: the owner said the main floor's second shower can go. "The owner took out the shower" is true.
- stmt-043: a "yes" to "which of 1, 2 and 3", recorded with the note that "all three" is the agent's
  reading. The new wording says exactly that.
- stmt-063: "There is no wudu room … that is important … should be separate". The file's "the owner said …
  that the wudu room was never meant to go" is a fair paraphrase and not a quote (G-10). The same statement
  says "I don't see a walking pantry", which carries "that reading was wrong for … the pantry", with
  stmt-064 ("b", bring it back).
- stmt-065: "a", leave the road-level WC out. "The owner confirmed it for the road-level WC alone" is true.
- stmt-042 is cited for "the lobby stays out". The owner's words there are that the wudu place and its lobby
  take too much space; stmt-040 says "Could have the lobby, could not have lobby". A reading, not an act.
- Not changed, and of the same kind as F-10: the `wc-road` line still reads "taken out by the owner on
  2026-12-05 (stmt-042, stmt-043)". On that day it was the agent's reading; the owner chose it on
  2026-12-07 (stmt-065), which the line also says.
- The allowance stays `status: preference`, `confirmed_by: stmt-064`. Its note now says the owner has not
  been asked the number on its own. The judge therefore still prints "1 confirmed by the owner", and the
  page explains it. That is the honest state until decision 1 is answered.

## 9. The README files

- **Study `README.md`.** True: the export is the same file with the same digest, both judge reports byte for
  byte, no `reviewed-3/`, one growth allowance, the measures table (115 m², 31 m² of forecourt, 0.89 and
  0.97 m, both checks fail), the checks paragraph, the weak points. "A fourth audited the pass" was written
  before this report (G-08).
- **`HANDOFF.md`.** True: 77 pass, 2 fail, 1 target not met, 3 wait, 12 judgement; the list of what each
  finding got; decision 1 as three numbers; decision 6. Its heading "The fix-round audit's findings: done"
  is too strong for F-07 and F-10 (see the verdict table).
- **This folder's `README.md`,** row by row: F-01, F-05, F-06, F-08, F-09, F-10, F-11, F-12, F-14 and F-15
  are true as written, with these remarks:
  - F-01 "the plinth under the house wall beside a landing": those strips stand 0.15 to 0.46 m above the
    steps and one is drawn half solid (G-05).
  - F-06 "a typed wall's railing is drawn on the plan of every floor that draws a surface beside it": only
    where the surface lies less than 1 m below the wall's top; the corner landing lies 1.5 to 1.95 m below
    (G-02). "The 3D model's rails changed only at the three edges": true, I compared them run by run.
  - F-07 "corrected on the page, the plans and in the checks' evidence": not in check 4.7c's sentence; and
    "Sections A–I" is right under the section sheet and broken under the site plan (G-01).
  - Its last section names this report as done.

## 10. Anything else

- The outputs in the folder are the outputs of the code in the folder (part "How I worked"). The stills were
  taken at 17:08, after `3d.html` was written, and show the current model.
- `__pycache__/` in the study folder holds bytecode from 16:05 to 16:32, from before the pass. It is ignored
  by git and Python does not use bytecode older than its source; it is harmless and stale.
- On the plans the wall bands are now drawn after the columns, so a dashed outline crosses each black column
  square that stands on a foundation wall (G-09). Before, the square lay on top.
- The road plan still shows nothing where the road stair is (round 1's D-07, left open and stated).
- Check 4.11b's sentence explains the narrowest flight with typed words ("the garden stair's second flight
  beside the porch, whose front wall stands 0.15 m into the stair's band"). They are true today and would
  stay if another flight became the narrowest.
- No personal name and no home directory path is in the study folder, this folder or this report;
  `tools/leak_scan.py` is clean.

## What has to change, in order

1. G-01: the `f` in `report.py` line 401; rebuild the page.
2. G-04: the five sentences and numbers in the table of part 7 (check 4.7c's forecourt, "you then took that
   room out", "some digging", the planting beds, the order of the garden stair's two widths).
3. G-02: draw `RW-W4a` and `RW-W4a2`, and their railing, on the plan that draws the corner landing. They are
   in the structure list already; nothing is added to the design.
4. G-03: let check 4.11d count the house's wall and measure a joint by its edge, or let its sentence say
   that the flights' widths are in the stair table; the two must not give different narrowest figures.
5. G-05: one rule for the strips on the house's south face: either they are flush, drawn dashed and not
   counted in the stair's width, or they stand, are drawn solid and counted.
6. G-08: say on the page and in the three README files what this audit found, or take the sentence out.
7. G-06, G-07, G-09, G-10: no change needed for the owner to read the page; name them where the checks'
   limits are listed.

None of these changes a room or an outdoor outline, and none adds paving, wall, floor or digging. After them
`export.py` should write the same file, digest `185d0774…4d28f`; check that and rebuild. The owner's
decisions 1 to 6 can be asked as they stand.
