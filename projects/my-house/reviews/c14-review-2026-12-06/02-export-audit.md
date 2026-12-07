# C14 export audit, review round 1

Date: 2026-12-06. Auditor: a fresh agent (`agent:claude-code`) that did not write C13 or C14.
Job: step 6 of `.agents/skills/design-study/SKILL.md` (export auditor) and ADR 0036.

What was audited:

- `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-1/study.json` (the study export)
- `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-1/judge.json` (the judge's report)

| | |
|---|---|
| `export_sha256` | `4240126db662af1bc67909dce40d0e736f7d1070abed5f2c2f3890532d52f476` |
| `previous_sha256` | `948a448d85f2c72a8cc4f96ef8cbacd832ff41da706cc4a02450723eee2de372` |
| Judge's result line | `c14: 4 FAIL, 88 pass, 2 not checked. Limits: 0 confirmed by the owner, 25 agent inferences, 2 agent assumptions. Growth: checked against c13. Exploratory study: size, garden, rooms and growth only; no engineering check.` |

I recomputed both digests with `StudyExport.digest`: the first is the kept export, the second is
`projects/my-house/design/987_2026-12-05_claude-c13/study.json`. I ran the judge again with the same
arguments into `/tmp`: the report is byte for byte the kept `judge.json`.

## Summary

No row of the judge changes its mark because of what I found: the four FAILs stay FAILs and the growth rows
stay passes. Three findings are major, because they change a number the page shows the owner or a claim the
page makes:

- the floor area leaves out a garden store that the drawings show (A-01);
- the lawn is counted to the centre lines of the garden walls, about 8 m² more than the grass (A-02);
- the page says the south terrace and the east balcony are connected, and on the reviewed drawings they
  meet only across the pergola's open slats (A-03).

The change to `targets.yaml` does loosen the judge's list in the author's favour: three rooms that were
required are no longer required. The owner's words support it in substance, through a one-word answer
whose reading is the agent's (A-06).

| Id | Severity | One line |
|---|---|---|
| A-01 | major | Garden store (3 m²) under the garden terrace is drawn and is in neither export; floor area is about 443.4 m², not 440.39 |
| A-02 | major | Lawn pieces run to wall centre lines and under the lounge wall; grass to the wall faces is about 99 m², not 106.79 |
| A-03 | major | Check 4.3b and the page say terrace and balcony are joined; they meet only at the pergola's open slats |
| A-04 | minor | `pergola` is exported as a `terrace`; the drawing says open slats, not a floor |
| A-05 | minor | C13's export counts `bed-l` as `lawn`; C13's own data calls it a planting bed (C13 lawn 103.18, not 105.17) |
| A-06 | minor | `targets.yaml`: three required rooms made not required on the owner's "yes" (stmt-043); the reading "all three" is the agent's |
| A-07 | minor | `porch-r`: plan and 3D show a roof, section A-A shows none; this relabel is what lets `growth.circulation_m2` pass |
| A-08 | minor | Check 5.3b: the 2.15 m opening is on the grid lines; between the wall faces it is 1.99 m, under the check's own 2.0 m |
| A-09 | minor | Check 5.2 / §7.6: four of its seven conditions compare the stair calculation with itself and cannot fail |
| A-10 | minor | Check 5.4b: the people stand 1 cm from the car walls and 4 cm apart; "room to spare" is not shown |
| A-11 | minor | Check 8.6 tests only the largest size; the guest room passes it while the judge fails it as too small |
| A-12 | minor | Check 4.12 dropped C13's paved wheelchair way together with the path |
| A-13 | note | Check 8.9 can fail, with 0.5 m² of slack; it does not look at halls and stairs |
| A-14 | note | Checks 4.7 / 8.7 and 4.7b can only be "MISS", never "FAIL"; one sentence of 4.7b is wrong; 4.1b is a typed `True` counted as measured |
| A-15 | note | Stairs, landings and the main lawn are listed under a level they do not stand on; their own `level_m` is right |
| A-16 | note | Reported quantities match `checks.json`; wall length 93.1 against the study's own 93.0 is rounding |
| A-17 | note | Bins and LPG tank are drawn on ground that has no surface in the drawings or the export |
| A-18 | note | C13's mapping sends two stores to one target; `store-u` in C14 has low headroom over part of its floor |
| A-19 | note | `design/README.md` and `OWNER_DESIGN_RULES.md` say "lawn 106 m²"; the page and the judge say 107 (106.79) |
| A-20 | note | The study folder was changed during the review (22:35); the export in the folder no longer matches the drawings on disk |

## How I worked

- Read the five drawings (`drawings/road.png`, `main.png`, `lower.png`, `site.png`, `sections.png`) as they
  stood at 22:19, and C13's drawings.
- Ran `projects/my-house/design/replay/export_study.py` on both study folders into `/tmp`: both outputs are
  byte for byte the files under audit (C14's `reviewed-1/study.json`, C13's `study.json`).
- Imported each study's `design.py` in its own Python process and compared every room and outdoor polygon
  of `design.build()` with the export using shapely: 72 of 72 (C14) and 73 of 73 (C13) agree; the largest
  difference is 0.006 m² (rounding of the main lawn's corners).
- Because the drawings and the export come from the same typed geometry, the polygons agree by construction.
  The differences below are therefore of three kinds: something the drawings show that is no room or
  terrace in `design.py` (A-01, A-17), a label (A-04, A-05), or an outline typed to a line that is not the
  edge of the thing (A-02).
- Wrote nothing outside `/tmp` and this report. I did not run `build.py`.

## Part 1. The export against the drawings

### A-01 (major) A garden store is drawn and is not in the export

- Drawn: `drawings/lower.png` carries the label "GARDEN STORE UNDER / door from the lawn" at about
  u 19.15, v 13.6, and the garden terrace is labelled "covered by the balcony · cistern under". Section A-A
  shows the closed space under the garden terrace between the walls `FW-18L` and `FW-20.25`.
  `design.py` (structure element `FW-12.8T`): "garden terrace south wall with the garden store's door from
  the lawn; store 3 m² at the south end, cistern beyond (floor 1667.7, about 9 m³, 0.6 m hatch)".
- Export: no space for it on any level. `t-low` (u 18.0-20.25, v 8.3-12.8, level 1669.98) is the only
  thing there. The store's floor is about 2.3 m below the terrace, so the judge's overlap rows would not
  object to it.
- Effect: a store is a room. With it the floor area is about 443.4 m² (judge: 440.39), the room count 20
  (judge: 19), and `program.unlisted` names two rooms, not one. `site.gross_floor_area_m2` FAILs either
  way, but the page's note "0.4 m² over the limit" would read about 3.4 m². C13's export leaves the same
  store out (same label, same wall note), so no growth row changes. The gap is known:
  `projects/my-house/design/replay/README.md` records it for C11.
- The cistern is a tank, not a floor; I do not count it.
- To change: type the store as a room in `design.py` (its own outline and floor height) so that the drawings
  and the export carry it, or take it out of the drawings. Do the same for C13's export while it is the
  baseline. Until then the page says that the floor area leaves out about 3 m² of garden store.

### A-02 (major) The lawn is counted to the wall lines, not to the grass

- Export: `lawn` 79.60 m², `lawn-up` 28.20 m², `bed-l` 1.99 m²; the judge takes off 3.01 m² under the
  balcony's new corner and reports 106.79 m².
- Drawn: the garden walls stand on the edges of these polygons, half of each wall on the lawn side. The
  study's own check 4.7 / 8.7 says it: "Measured to the lines of the garden walls; to their faces it is
  about 99 m²" (`checks.json`, `land.c14.wall_m2` = 8.25 m²).
- My recount from `checks.json` `site_walls`, each 0.30 m thick: 8.14 m² of the counted lawn lies under
  walls. Main lawn 5.85 m² (east wall `GW-E` 2.82, north wall `SW-44` 0.84, lawn stair's wall `SW-48` 0.68,
  south wall `SW-38` 0.50, others 1.01); upper lawn 2.14 m² (`GW-22` 1.08, north wall `SW-27` 0.62, `SW-22`
  0.46); `bed-l` 0.14 m². Counting only the walls typed in `design.structure()` it is 2.04 m², so the true
  figure lies between 2 and 8 m²; the study's own figure is 8.
- `bed-l` (u 18.0-18.95, v 6.2-8.3) starts on the lounge's grid line. The lounge's outer wall reaches
  0.25 m beyond that line (`lawn-up` itself starts at u 18.25), so 0.53 m² of `bed-l` is inside the wall.
- Effect: the judge's 106.79 m² is up to about 8.8 m² more than the grass. `site.lawn_m2` FAILs either way,
  by about 11 m² instead of 3.2. C13 is drawn the same way (its `checks.json` gives `wall_m2` 8.21), so
  `growth.lawn_m2` still passes. The page's headline "107 m² of lawn" and the owner's "105 m²" for C13
  (stmt-045) are both wall-line figures; the 99 m² appears only inside the evidence text of one check.
- To change: draw the lawn pieces to the faces of the walls (and `bed-l` from u 18.25), so the export holds
  the grass only; or, until then, put the wall-face figure beside the 107 m² at the top of the page. Use
  the same basis for C13.

### A-03 (major) The balcony meets the pergola's slats, not the terrace

Listed here because it is also an export matter (A-04). Details in Part 5, check 4.3b.

### A-04 (minor) `pergola` is in the export as a terrace

- Export: `pergola`, kind `terrace`, 8.84 m², u 15.4-18.0, v 13.0-16.4, `level_m` 1673.58.
- Drawn: `drawings/main.png` labels it "PERGOLA / open slats over the loggia" and draws it faint and dashed,
  outside the south terrace's edge at u 15.4. The study treats it as no floor: `checks.py` leaves "pergola"
  out of `WALKABLE`, and `model3d.py` builds no slab for it.
- Effect on the judge: none today. It lies over the loggia, which is hard, and it answers no target. But a
  surface is in the export that the drawings do not show as a floor, and a later deck built on it cannot
  show in `growth.built_and_paved_m2`.
- To change: the export script maps the engine kind "pergola" to `terrace`
  (`projects/my-house/design/replay/export_study.py`, `OUTDOOR_KINDS`). Open slats are not an outdoor
  surface; leave them out of the export.

### A-05 (minor) `bed-l`: a planting bed in C13, grass in C14

- C13's `design.py` line 498: `Terrace("bed-l", "", planting, Z_TLOW, "lawn", note="planting bed")`. The
  engine kind "lawn" was used for the colour; the data says it is a planting bed. C14's page says the same:
  "the planting bed beside it [is] grass".
- C13's export gives it kind `lawn`. A planting bed is `planted`. C13's lawn by the judge's rule is then
  103.18 m², not 105.17.
- C14: `design.py` types it "grass under the lounge window", and `drawings/lower.png` shows it in the lawn's
  colour, joined to the upper lawn with no edge now that the path is gone. Kind `lawn` agrees with C14's
  drawings (apart from the 0.53 m² under the wall, A-02).
- Effect: `growth.lawn_m2` passes either way (103.18 or 105.17 against 106.79). It is not in the author's
  favour: the gain is 3.6 m², not 1.6. But the page's C13 column ("Upper Lawn 24, Bed-L 2, Main Lawn 79 =
  105 m²") counts a planting bed as lawn, and one sentence of the page's decisions still speaks of the
  lounge window's "planting bed" as if it were there.
- To change: `planted` for `bed-l` in C13's export, or a line on the page that C13's 105 m² held 2 m² of
  planting bed. Remove the stale sentence.

### A-07 (minor) `porch-r`, the new entrance porch

- Export: `porch-r`, kind `terrace`, 4.20 m², u 0.0-2.0, v 9.5-11.6, listed under `road`, `level_m` 1677.47.
  `hall-r` is 14.04 m² (C13: 18.24).
- Drawn: `drawings/road.png` shows "ENTRANCE PORCH / covered" with a dashed "ROOF OVER", the front door at
  u 2.0, an outer wall between the porch and the hall, and the porch open to the forecourt deck on the west.
  The garage's clear floor fell from 53.00 to 52.83 m² because its wall to the porch is now drawn as an
  outer wall. So the plan does draw the porch as outdoors, and the kind agrees with the plan. It stands
  on the slab over the main floor's porch, 3.87 m above it: two real places, not one drawn twice.
- Difference inside the drawings: section A-A (v 10.4) draws the roof from u 2.0 to u 12.6 only; over the
  porch (u 0-2) it shows the floor slab and no roof. The plan and the 3D view (`views/house-road.png`) show
  a roof there.
- What rests on it, said plainly: the 4.2 m² taken out of the hall is the whole fall in floor area
  (444.59 to 440.39), and it is what lets `growth.circulation_m2` pass. Halls, stairs, lift and shafts are
  130.24 m² (C13: 130.38). The lower hall and stair grew by 4.05 m²; with the porch still counted as hall
  the figure would be 134.44 m² and the row would FAIL. The page says this openly ("They are a porch now
  ... halls, stairs and lift take no more floor than in C13, although the lower hall grew").
- The page's "Ground under the building 234 to 230 m²" follows from the same relabel; the slab and the
  roof cover the same ground as in C13.
- To change: make the sections show the porch's roof (or drop "covered" from the plan). Say on the page that
  the roofed outline of the house is the same as C13's. If a later round closes the porch in, it is floor.

### A-15 (note) Outdoor surfaces listed under another level

- Under `main` (1673.60): `rs-head` and `rs-f1` at 1677.47, `rs-l1` and `rs-f2` at 1675.50.
- Under `lower` (1670.00): `lawn` at 1667.60; `cs-f1` at 1673.60, `cs-l1` and `cs-f2` at 1672.393, `cs-l2`
  and `cs-f3` at 1671.186; `ls-l1` and `ls-f2` at 1668.79.
- Each carries its own `level_m`, and the judge uses that, so no row is affected. The heights are the ones
  drawn (plans: "ROAD STAIR 1677.47 → 1675.50", "8 STEPS 1672.39 → 1671.19", "16 STEPS 1668.79 → 1667.60",
  "MAIN LAWN 1667.60"; sections E-E and H-H). A flight's `level_m` is its top; the judge sees a flight at
  one height.

### A-17 (note) Bins and gas tank

`drawings/road.png` draws "BINS" (u 0-2.4, v 0.05-1.05) and "LPG" (u 2.6-3.4, v 0.1-0.7) as dashed boxes in the
1.1 m strip north of the garage. No surface is drawn under them and the export has none. If they get a slab,
it is paving (about 3 m²) and it stands in the 1 m strip of rule 4.7.

### Checked and found correct

- **Parcel**: the export's parcel is the targets' parcel (difference 0.003 m², 600.00 m²).
- **Levels**: road 1677.50, main 1673.60, lower 1670.00, as on the plans and in every section.
- **Every room and terrace** of the drawings other than A-01 is in the export, and nothing but the pergola
  (A-04) is in the export without being drawn. The areas printed on the plans equal the export's clear
  polygons to 0.1 m² (every labelled room, hall and lift, 27 labels) and the outdoor areas to 1 m².
- **Holes and notches**: garage, plant room, main hall, kitchen, laundry and bathroom each have one hole,
  and the master ensuite and the guest dressing room one notch. Each is one of the three risers (`riser-w`
  0.45 m², `riser-k` 0.36 m², `riser-e` 0.24 m²), drawn as a grey box on the plan at that place. No shaft
  touches another; none is above 1 m². No hole or notch without a drawn riser.
- **Kinds of spaces**: halls, entry, core lobby, stairs and lift are `circulation`; the stores, the plant
  room and the dressing rooms are `room`. `entry` and the hall bays hold cupboards but are the way through.
- **Kinds outdoors**: paving, decks, slabs and stairs are `paved`, `terrace` or `stair`; no paving is `lawn`
  or `planted`. The three lawn pieces are discussed in A-02 and A-05. The judge already leaves out the
  3.01 m² of main lawn under the balcony's new corner (u 18.25-20.4, v 12.8-14.2).
- **Drawn twice**: the pairs that share a footprint are real pairs, 3.6 m or more apart, and each shows in a
  section: `porch` / `porch-r`, `pad-g` / `balc-m`, `t-low` / `balc-e`, `loggia` under the living room,
  `deck-r` over the living room.
- **Heights outdoors**: roof terrace and green roofs 1677.48, forecourt 1677.47, balconies and south terrace
  1673.58, court 1673.60, upper lawn, terraces and garden walk 1669.98, main lawn 1667.60, as labelled.
- **Reported quantities** (A-16): `cut_m3` 320.0 and `fill_m3` 138.0 are `checks.json`
  `earthworks.total_cut_m3` and `total_fill_m3`. `retaining_wall_m` 93.1 is the sum of `checks.json`
  `site_walls` of 1.0 m or more (93.06 m). The same file's `walls_m.c14` says 93.0: rounding. Three wall
  runs 0.97 to 0.99 m high (4.2 m together) fall just under the 1.0 m line, in C13 too.

## Part 2. The mapping (`mapping.yaml`)

| Space | Label on the drawing | Target | Verdict |
|---|---|---|---|
| `store-u` | "STORE UNDER THE STAIR 4.0 m²" | `household-store` ("Household store beside the core") | Right room: it is the one store left, and it is in the core. The target has no size limit, so no size row rests on it. Remark (A-18): by the stair's own numbers about 2.2 m of its 4.8 m length has under 2.0 m of headroom (under the half-landing and the low end of the flight) |
| `guest` | "GUEST ROOM" | `grandparents` | Right: the target was renamed for it (stmt-049, stmt-050). The row FAILs (19.97 m² against 21-23) and is shown |
| `lav` | "BATHROOM · WC + SHOWER 11.9 m²" | `bathroom-lower` | Right |
| `wc-m` | "GUEST WC 3.5 m²", at the front door | `guest-wc` | Right |
| `gwalk` | "DRESSING · STORE 6.9 m²" | none | Right to leave unmapped: no target asks for it. `program.unlisted` FAILs and the page shows it |
| the other 15 | as labelled | as named | Right; `court-w` is the arrival court, `t-south` the terrace at the kitchen |

All 19 rooms are mapped or listed for the owner. A-01's garden store would be a second unlisted room.

## Part 3. `revises`, `--previous`, and C13's export

- **Right study**: C14's title, its page and stmt-056 (the owner's review of C13) all make C13 the study
  revised. `revises: c13` is right.
- **Right file**: C13 has no `reviewed-<n>/` folder, so by step 5 of the skill its `study.json` is the file
  to pass. `previous_sha256` is that file's digest.
- **Is C13's export fair?** C13's code is the committed one (only `HANDOFF.md` differs from `HEAD`; the
  export and the mapping are new files). Re-running the export script on it gives the same file. Its
  numbers are C13's own: floor 444.59 m² (C13's `checks.json`: 444.6), built and paved 394.92, lawn 105.17,
  cut 320.0, fill 138.0, walls 93.1. C13's drawings show what the export holds: `path-g` as paving across
  the upper lawn, `store-s` ("STORE 2.0 m²") behind the laundry, the hall from u 0.0 with the door on the
  west face. Differences: A-05 (`bed-l`), A-01 (the same garden store left out), A-02 (the same walls),
  A-04 (the same pergola). None of them helps C14 in a growth row.
- **A-18 (note)**: C13's mapping sends `store-u` and `store-s` both to `household-store`. Judged alone,
  C13 would fail that target's count. No growth row reads the mapping.
- **`growth.removed`**: `path-g` is gone from `drawings/lower.png` (the upper lawn is one green field; C13's
  plan shows the paved strip at u 18.95-20.15, v 4.8-8.3). `store-s` is gone: its place (u 4.6-6.0,
  v 7.3-9.8) is inside the laundry, which now reaches from u 4.6 to 7.25. Both are gone from the drawings.
- Nothing else of C13 is missing. New in C14: `porch-r` only.

## Part 4. The change to `targets.yaml`

`git diff HEAD -- projects/my-house/design/targets.yaml`, line by line. The file validates
(`house-ai validate design_targets`). Statements read with `house-ai statement list projects/my-house`.

| Changed line | What changed | Owner's words | Verdict |
|---|---|---|---|
| Header comment, `notes` | Says what was updated; says stmt-030 to stmt-057 are on record | They are on record | Correct |
| `gross_floor_area_m2` | Note only. Limit still 440 | stmt-044: "a" (accept 446 m² for C13) | Not loosened, although the owner accepted 446 m² for C13 |
| `lawn_m2` | Note only. Limit still 110 | stmt-045: "a" (keep the walls, lawn 105); stmt-056: "we need a bigger lawn" | Not loosened |
| `wc-road` | `required: false` | stmt-042, stmt-043 | **Loosened**, see A-06 |
| `pantry` | `required: false` | stmt-042, stmt-043 | **Loosened**, see A-06 |
| `wet-cluster` | `required: false` | stmt-040 for the shower; stmt-042, stmt-043 for the wudu room and lobby | **Loosened**, see A-06 |
| `guest-wc` | New required line, planning size 3.5 m², no size limit | stmt-040: "I think the WC is perfect there"; stmt-056: "the toilet is also in a good place" | Supported. It takes `wc-m` off the list of rooms nobody asked for, and the owner did ask for it |
| `grandparents` | Name and note. Limits still 21-23 m² | stmt-049, stmt-050 | Not loosened. The owner chose a 20 m² room twice (stmt-037, stmt-046) and the line still fails C14 for it |

### A-06 (minor) Three required rooms were made not required

- What the change does: judged against the targets as committed, the same export gets 8 FAILs. Three of
  them are `space.wc-road.present`, `space.pantry.present` and `space.wet-cluster.present` ("required, and
  no space in the export answers to it"); a fourth is the unknown target `guest-wc`. With the changed file
  those rows are gone and the result line reads 4 FAIL. The feasibility sheet also stops counting about
  18.6 m² of planning area for the three rooms (and starts counting 3.5 m² for the guest WC). That is in
  the author's favour.
- What the owner said:
  - The shower on the main floor: plain. stmt-040: "you probably can remove that shower altogether ... two
    showers on the same floor, I don't think we need that."
  - The wudu room and its lobby, the pantry, the road-level WC and shower: stmt-042 asks a question ("The
    wudu place in the lobby is just taking too much space, isn't it? ... Do you think all these toilets and
    bathrooms and pantries and laundries and all of these are needed for this house?"). The agent then
    asked "Which of 1, 2 and 3 should I take out and redraw?" and the owner answered "yes" (stmt-043). The
    record itself says: "the reading 'all three' is the agent's and is put to the owner with the redrawn
    plan". In stmt-040 the owner had said "we just need a wudu place".
  - After that the owner saw C13 without the three, accepted its size (stmt-044) and wrote "I think I like
    this latest version, C13" (stmt-056), asking for none of them back. The same statement asks about the
    "huge wasted space under the garage", which is where two of them stood.
- Verdict: the owner's words support a smaller house with fewer small rooms, and the owner has lived with
  C13 without these three. No recorded statement says "all three" in the owner's words. The lines are
  marked as the agent's `inference` and cite their statements, as the skill asks.
- To change: one plain question to the owner, recorded with `statement add`: are the wudu room and lobby,
  the pantry, and the road-level WC and shower all out for good? Until the answer is on record, the page
  says that three required rooms were taken off the judge's list on the agent's reading of "yes".

## Part 5. The study's own checks (`checks.py`, `checks.json`)

I read `checks.py` as it stood at 22:18 and `checks.json` as it stood at 22:19.

### 5.2 / §7.6 "one stair, same flights on every floor" (A-09, minor)

- Can fail on three conditions:
  - a riser above 0.175 m or `2 × rise + tread` outside 0.60-0.66 m (for example a landing of 1.2 m gives a
    tread of 0.345 m and 0.67 for the upper flights);
  - less than 0.9 m between handrails (a stair box under 2.45 m wide);
  - headroom under 2.1 m.
- Cannot fail on four: "the flights join end to end", "each fits its lane", "east flights climb north" and
  "treads drawn = treads calculated". Each compares `indoor_stair()` with itself or with the constant it
  was built from (`going` is defined as the lane length divided by 11, then tested against the lane
  length; the plan draws `STAIR_RISERS` lines per lane and the check counts `STAIR_RISERS` per lane). The
  evidence prints them as `True`.
- Headroom is "one storey less 0.25 m" (3.35 and 3.65 m), a formula, not a measurement of anything drawn. It
  can only fail if a storey is under 2.35 m.
- Evidence against geometry: rises 150.0 and 162.5 mm, 11 treads of 309 mm, landings 1.40 m, flight 1.20 m
  on the grid, 1.08 m wall to balustrade, 0.97 m between handrails: all follow from the box u 6.8-9.4,
  v 1.1-7.3 and the floor heights. Correct. "Same box on all floors" is typed text; on the lower floor
  `stair-l` is the east lane and the landing only (10.36 m², not 16.12).
- To change: say in the evidence which three conditions are tests. A real test of "one calculation feeds
  plans, checks and 3D" needs a second source: step count and step positions read back from the 3D model.

### 5.4b "the lift's car fits its shaft, and the people drawn fit the car" (A-10, minor)

- Can fail: a car larger than the clear shaft (1.80 × 1.89 m), a person outside the car, two people
  overlapping, or a list that is not four long.
- Evidence against geometry: car 1.10 × 1.40 m, shaft 1.80 × 1.89 m clear, four ellipses of 0.52 × 0.32 m:
  correct. I measured the gaps: 0.01 m from each side wall of the car and 0.04 m between the two people of
  a row; 0.20 m between the rows.
- The body size is the author's. With shoulders 0.60 m wide two people do not stand side by side in a
  1.10 m car. The page's "Four with room to spare" is not what the check shows.
- To change: give the gaps in the evidence and drop "with room to spare", or name the source of the body
  size.

### 5.3b "the lower stair opens onto the hall" (A-08, minor)

- Can fail: opening under 2.0 m (laundry wall east of u 7.40), a door in it, or a landing narrower than
  the stair box.
- Evidence against geometry: "opening 2.15 m" is the door's typed width, which equals the shared edge of
  `hall-l` and `stair-l` on the grid lines (u 7.25 to 9.40). The walls at both ends are drawn with
  thickness: the laundry's partition has its face at u 7.31 and the lift shaft's wall at u 9.30 (measured
  on `engine.walls` of the lower floor, 0.1 m either side of v 7.3). Between the faces the opening is
  1.99 m, under the 2.0 m the check itself asks for and under rule 5.3's "at least 2 m" (the agent's
  reading). "Landing 2.60 m, the full stair box" is correct on the grid lines.
- To change: test and state the opening between wall faces. The page's "opens 2.15 m onto the hall" needs
  "on the grid lines; 1.99 m between the walls".

### 4.3b "south terrace and east balcony are joined" (A-03, major)

- Can fail: it needs 1.0 m of shared edge, and C13's balcony (to v 13.0) would fail it.
- It tests the wrong pair. It measures the edge the balcony shares with `pergola`, not with `t-south`. On
  the reviewed drawings `t-south` ends at u 15.4 and `balc-e` begins at u 18.0: 2.6 m apart, with the
  pergola bay between them. The pergola is "open slats over the loggia": not walkable in the study's own
  route check (`WALKABLE` has no "pergola"), no slab in the 3D model, and check 4.11 has no route from
  `t-south` to `balc-e`.
- Evidence against geometry: "share 1.22 m of edge". The edge is 1.20 m (v 13.0-14.2 on u 18.0); the extra
  0.02 m is the 0.01 m buffer in the test.
- The page says "They are connected now" and "you walk from the kitchen's terrace round to the living
  room's balcony without going indoors". The reviewed drawings do not show that.
- State of the fix: at 22:35, after `reviewed-1` was kept, the author's `design.py` was changed to carry a
  1.2 m walkway across the pergola bay (`t-south` 35.44 to 38.56 m², `pergola` 8.84 to 5.72 m²) and the
  check now measures `t-south`. That is a fix-round change. It is not in `reviewed-1`, not in the judged
  export and not on the page as reviewed. Because of A-04 the 3.12 m² of new deck would not show in a
  growth row.

### 8.9 "editor's pass: rooms, floor, built ground and digging did not grow" (A-13, note)

- Can fail: a room id C13 did not have; floor area, built and paved ground or digging more than 0.5 above
  C13's. The judge allows 0.01.
- It does not look at halls and stairs. They are covered by 8.6 as two stated exceptions and by the judge's
  `growth.circulation_m2`.
- Evidence against geometry: rooms taken out "Store" (`store-s`), floor 445 to 440, built and paved 395 to
  394 (394.92 to 393.60: minus 4.20 path, plus 2.88 balcony), digging 320 to 320, walls 93 to 93, fill 138
  to 138: correct. "New paving: Entrance Porch 4 m²" is correct and is the hall's old floor (A-07).

### 4.12 "terraces and upper lawn without a step" (A-12, minor)

- Can fail: any of its four routes missing or stepped.
- Changed from C13: C13's check was "... ; a paved wheelchair way between the terraces" and also needed a
  paved route `pad-g` to `t-low` at least 1.0 m wide. C14 removed the path, and the route and the width test
  were removed from the check with it. The docstring still says "the two wheelchair routes". Owner rule
  4.12 does not ask for the paved way, and the evidence text says openly that a wheelchair now goes
  indoors.
- Evidence against geometry: `pad-g` and `t-low` each touch `lawn-up` at 1669.98; `loggia` reaches `walk-s`
  over `walk-e` and `walk-m`; all at 1669.98. Correct.
- To change: correct the docstring, and list the removed paved way on the page as a cost, next to the
  lost store room.

### 8.6 "every room inside its size limit" (A-11, minor)

- Can fail: a room above its typed maximum, above its C13 size plus 0.05 m², or a new room id.
- It tests the largest size only. The guest room shows as "20.0 of 23.0" and passes; the judge FAILs the
  same room for being under 21 m². The check's name says more than it tests.
- The two rooms that grew have limits typed to fit: `hall-l` 19.8 (drawn 19.75) and `stair-l` 10.4 (drawn
  10.36). The reasons are given in the evidence. The laundry grew from 5.50 to 6.18 m² on the grid under a
  typed limit of 6.5; its clear floor (4.77 m²) is inside the owner's 4-6 m².
- Evidence against geometry: the eight sizes quoted equal the export's grid areas. Correct.
- To change: name it "no room above its largest size", or add the smallest sizes.

### 4.7 / 8.7 "garden: lawn on real ground, open to the sky" (A-14, note)

- It cannot be a FAIL. Under 110 m² it is marked "MISS" and the page counts it as "2 targets not met",
  beside "0 fail". The same holds for 4.7b (house size). The misses are shown, and the judge's FAIL rows
  stand at the top of the page, so nothing is hidden; but "0 fail" is true by construction for these two.
- Evidence against geometry: lawn 107 (28, 2, 77), C13 105, path +4, balcony corner 3 (2.58), wall faces
  about 99, 7 m² within 0.5-1.0 m of the north boundary (6.88), building 230, built and paved 394: all
  agree with the export and the judge.
- Not on my list but beside it: 4.7b says "Halls 72 m², stair and lift 55 m² are unchanged". Halls went
  from 74.25 to 72.42 m² and stair and lift from 53.22 to 54.90 m². Only their sum is nearly unchanged.
- Also: 4.1b (winter sun) is a typed `True` without the "designer's judgement" label, so one of the "70
  pass · measured" is not a test. The 10 checks that are labelled designer's judgement are not in the
  page's count line.

## Part 6. The numbers on the page (`index.html` as it stood at 22:20)

| On the page | Source | Agrees |
|---|---|---|
| Result line | `reviewed-1/judge.json` `result_line` | Yes, word for word |
| Rows listed: 4 FAIL and 2 not checked | `judge.json` | Yes, all six, with the judge's messages unchanged |
| "judged for size, garden and rooms, and for growth against C13"; structure, ground, guards and routes outside | Result line says "Growth: checked against c13" | Yes |
| Floor "440 m² (road 124, main 154, lower 163); C13: 445" | 440.39 (123.84, 153.50, 163.05); C13 444.59 | Yes. Without the garden store (A-01) |
| "0.4 m² over the limit of 440 m²" | 440.39 | Yes by the judge; about 3.4 m² with A-01 |
| Lawn "107 m² (C13: 105)"; "+4.2 for the path, −2.6 under the balcony's new corner" | 106.79; 105.17; 4.20; 2.58 | Yes. To wall lines (A-02); C13's figure holds a planting bed (A-05) |
| "2.15 m the lower stair's opening onto the hall (C13: 1.20 m)" | `checks.json` 5.3b | Yes, on the grid lines; 1.99 m between wall faces (A-08) |
| "320 m³ to dig; 138 m³ of fill" | Export and `checks.json` | Yes |
| "70 pass of my own checks; 0 fail, 2 targets not met, 1 wait" | `checks.json`: 70 pass, 2 MISS, 1 open, 10 designer's judgement | Yes; see A-14 |
| "Both are gone from the drawings" (`path-g`, `store-s`) | Drawings | Yes (Part 3) |
| "They are connected now" (terrace and balcony) | Drawings | No (A-03) |

**A-19 (note)**: outside the page, `projects/my-house/design/README.md` and
`projects/my-house/design/OWNER_DESIGN_RULES.md` (both edited today) say "lawn 106 m²". The judge's 106.79
rounds to 107, as on the page.

## Part 7. State of the folder during the review

**A-20 (note)**. `reviewed-1/` did not change: both files have the same content at the end of the audit as
at the start. Around it, another session changed the study while I worked:

- 22:35-22:36: `design.py`, `checks.py`, `report.py`, `report_text.py`, `checks.json` and four of the five
  drawings were rewritten (the pergola walkway of A-03). `study.json`, `judge.json` and `index.html` in the
  study folder are still those of 22:20-22:21. Exported again into `/tmp` at 22:36, the design differs
  from the kept export in `t-south` (38.56 against 35.44 m²) and `pergola` (5.72 against 8.84 m²).
- 22:26: the replay reports under `projects/my-house/design/replay/` were regenerated against the changed
  targets.

Everything in this report is about `reviewed-1` and the drawings of 22:19. The changed design is round 2:
export it, judge it against `reviewed-1/study.json`, keep it as `reviewed-2/`, and have a fresh agent audit
it against the fixed drawings (skill, step 7). Until then the export in the study folder is not a picture
of the drawings on disk.

## Part 8. An owner statement recorded during the review

stmt-058 was recorded at 22:35, after `reviewed-1` was kept. It is not part of what was judged, and it
touches four findings:

- "is the lift really comfortable for 3 people ... or for 4 people to go up and down comfortably?" The
  check behind the page's "Four with room to spare" shows four small figures 1 cm from the walls (A-10).
  It does not show comfort.
- "the house building is taking so much of this 600 m. If we could make that take less on the actual
  ground". The page's fall in "ground under the building" from 234 to 230 m² is the porch relabel; the
  slab and roof cover the same ground as in C13 (A-07).
- "By lawn I don't mean just the lawn (the grass). I just meant the outdoor area." The judge's `lawn_m2`
  limit rests on stmt-031 and stmt-056. A limit on outdoor ground would be a new line in `targets.yaml`,
  citing stmt-058, before the next study is drawn. The lawn figure still has to be the grass (A-02).
- The pergola and the loggia: "If they are supposed to be connected I don't see them" in the 3D model. The
  owner read the same gap as A-03 and A-04 from the other side.

## What has to change, in order

1. A-01: the garden store is a room in the data and the export, or it leaves the drawings.
2. A-02: lawn pieces to the wall faces, or the wall-face figure at the top of the page.
3. A-03 and A-04: the terrace-to-balcony link is a floor in the drawings and the check measures floor to
   floor; the pergola is no longer exported as a terrace. Both go through a kept round 2.
4. A-06: one recorded question to the owner about the three rooms.
5. A-05, A-07 to A-12: the corrections named under each.
