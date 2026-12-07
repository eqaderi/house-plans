# C14 fix-round audit (review round 2)

Date: 2026-12-06. Auditor: a fresh agent (`agent:claude-code`) that did not write C13 or C14 and did not
take part in round 1. Job: step 7 ("Fix round") of `.agents/skills/design-study/SKILL.md` and ADR 0036.

What was audited:

- `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-2/study.json` (the fix-round export)
- `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-2/judge.json` (the judge's report on it)

| | |
|---|---|
| `export_sha256` | `6292b57aecfc785235c7c829b286ec723c9406be4346e1503de6de1ddf5a54da` |
| `previous_sha256` | `4240126db662af1bc67909dce40d0e736f7d1070abed5f2c2f3890532d52f476` |
| Judge's result line | `c14: 4 FAIL, 89 pass, 1 not checked. Limits: 0 confirmed by the owner, 25 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.` |

Nothing here is an approval. C14 stays an exploratory concept; nothing is engineered or code-checked.

## Summary

The export is a true picture of the fixed drawings, the judge was run on the right two files, and no row of
the judge changes because of what I found. Two fixes of the drawings are not complete, and both are major
because the page or the review table says they are done:

- the store under the stair now has a sliding door with no wall to slide along (F-01);
- the new walkway and the balcony's corner piece have a 0.8 m gap in their guard, over a drop of 3.6 to 6 m,
  and the study's own guard check cannot see it (F-02).

| Id | Severity | One line |
|---|---|---|
| F-01 | major | D-05 is called fixed, but the store's 0.8 m sliding door has 0.05 m of wall on one side and the foot of the stair flight on the other: it cannot open as drawn |
| F-02 | major | The guard on the line v 14.2 stops between u 17.70 and u 18.50, where the walkway meets the balcony's corner piece; check §7.7 reports "drops without a guard: none" |
| F-03 | minor | "Limits" on the page says the judge covers "growth against C13 only"; the result line says growth was checked against c14 |
| F-04 | minor | The judge section says of round 1 "every growth row passed"; `growth.removed` was `not checked` in round 1 |
| F-05 | minor | That the pergola is exported as terrace is stated only under "Limits" at the foot of the page, not beside the judge's growth claim at the top |
| F-06 | minor | The walkway covers the north 1.2 m of the bay that was opened for the lounge's winter sun; the page gives no sun figure and does not say this cost is unmeasured |
| F-07 | note | The author's table has no row for A-16 and A-20; neither needs a change |
| F-08 | note | Small leftovers on the drawings and the page: "two wardrobes each", 2.15 m without the 1.99 m in two places, 1.27 / 1.28 m and 0.97 / 0.98 m, two stale comments in `design.py` |
| F-09 | note | Tree 3 was moved to 1.07 m from the south garden wall's line and 1.15 m from the lawn's edge at the loggia wall (C13: 1.97 and 2.15 m) |
| F-10 | note | "1.99 m between the wall faces" is typed arithmetic in check 5.3b; the structure list gives the laundry wall as 0.20 m thick, which would make it 1.95 m |
| F-11 | note | The page says "A third agent audited the fix round" and gives none of its findings |

## How I worked

- Read the skill in full, ADR 0036, both round-1 reports and the author's table in `README.md` of this folder.
- Recomputed the digests with `StudyExport.digest`: `reviewed-2/study.json` is `6292b57a…`, `reviewed-1/study.json`
  is `4240126d…`, C13's `study.json` is `948a448d…`.
- Ran the export script into `/tmp`: the output is byte for byte `reviewed-2/study.json`. Ran the judge with the
  author's arguments into `/tmp`: the report is byte for byte `reviewed-2/judge.json`. The copies in the study
  folder (`study.json`, `judge.json`) are the same files as the kept ones.
- Imported the study's `design.py` and `engine.py` in one Python process and compared every room and outdoor
  polygon of `design.build()` with the export using shapely.
- Rendered the three plans again into `/tmp` from `design.py` as it is on disk: the three SVG files are byte for
  byte `drawings/road.svg`, `main.svg` and `lower.svg`. So the plans on disk are the ones this `design.py` draws.
- Read `drawings/road.png`, `main.png`, `lower.png`, `sections.png`, `site.png` and one 3D still
  (`views/open-main.png`).
- Wrote nothing outside `/tmp` and this report. I did not run `build.py`.
- The study's PNG files and `index.html` were rebuilt by the author at 22:50 to 22:51 while I worked. The
  content of the plans did not change (see above). The page I read is the one of 22:51 (119 674 bytes).

## Item 1. The export against the fixed drawings (the whole list of step 6)

Looked first for something that grew on the drawings and is missing from, or smaller in, the export.

- **Grown and in the export**: the one surface that grew is `t-south` (the walkway). It is in the export at
  its drawn size, 38.56 m². Nothing that grew is missing or smaller.
- **Every polygon**: 72 of 72 rooms and outdoor surfaces of `design.build()` are in the export and none is in
  the export that the design lacks. The largest difference between a drawn and an exported polygon is
  0.006 m² (rounding of the main lawn's corners). Every clear polygon equals `engine.clear_geom` of its room.
- **Holes and notches**: garage, plant room, main hall, kitchen, laundry and family bathroom have one hole
  each, and the master ensuite and the guest dressing room one notch, as in round 1. Each is a drawn riser.
- **Kinds**: unchanged from round 1. Stores, plant room and dressing rooms are `room`; halls, entry, lobby,
  stairs and lifts are `circulation`; no paving is `lawn` or `planted`.
- **Levels and heights**: road 1677.50, main 1673.60, lower 1670.00; every outdoor `level_m` equals the
  height in `design.py` and on the plans.
- **Drawn twice**: the new walkway (1673.58) lies over the north 1.2 m of the open part of the loggia
  (1669.98), 3.60 m apart. Section G-G shows both. Two real places.
- **Mapping**: unchanged. `t-south` still answers `terrace-south`; that target has no size limit.
- **Parcel**: the targets' parcel (difference 0.003 m²).
- **Reported quantities**: `cut_m3` 320.0, `fill_m3` 138.0, `retaining_wall_m` 93.1 equal `checks.json`. I
  recomputed them from the fixed design: 320.0, 138.0 and 93.03 m (93.06 m from the rounded coordinates in
  `checks.json`). The 93.0 / 93.1 rounding is round 1's A-16.
- **`revises` and `--previous`**: the export names `c13`; the file passed is `reviewed-1/study.json`, an
  earlier export of C14 itself, as step 7 asks. `growth.previous` passes with that reason.

The three known differences, and whether the page states them (`index.html` of 22:51):

| Known difference | Still true of the fixed drawings | Judge section at the top | "Limits" |
|---|---|---|---|
| Garden store, about 3 m², drawn (label "GARDEN STORE UNDER / door from the lawn" on `drawings/lower.png`; wall note of `FW-12.8T`) and not exported | Yes | Yes, in the note beside `site.gross_floor_area_m2`: "with it the house is about 443 m²" | Yes |
| Lawns drawn to the centre lines of the garden walls | Yes | Yes, beside `site.lawn_m2`: "between the wall faces the grass is about 99 m²"; also in the headline tile | Yes |
| `pergola` (open slats) exported as `terrace` | Yes. The plan now labels it "open slats over the loggia, not a floor" | No (F-05) | Yes |

Round 1's A-15 (stairs and the main lawn listed under another level, with the right `level_m`) and A-17
(bins and gas tank drawn on ground with no surface) are unchanged; the author's table leaves them for C15.

I found nothing else that the drawings show and the export lacks.

## Item 2. What changed between the two kept exports

Compared every space and outdoor surface of `reviewed-1/study.json` and `reviewed-2/study.json`: id, level,
kind, polygon, clear polygon, `level_m`, target, name. Both hold 72 items with the same ids. Top-level
fields (title, frame, `revises`, parcel, reported quantities) are the same. Two items differ, and only in
their polygon:

| Item | Round 1 | Round 2 | On the fixed drawings |
|---|---|---|---|
| `t-south` | 35.44 m², east edge at u 15.4 | 38.56 m², with a strip u 15.4-18.0, v 13.0-14.2 | `drawings/main.png` draws the strip as terrace floor along the living room's south wall, joined to the balcony's corner piece. `design.py`: `t_south = minus(R(4.6, 13.0, 18.0, 16.4), ..., pergola)`. Section G-G (v 14.0) shows the slab running through to u 20.4. The 3D still shows a deck there |
| `pergola` | 8.84 m², v 13.0-16.4 | 5.72 m², v 14.2-16.4 | The faint dashed bay starts south of the walkway. `design.py`: `pergola = R(15.4, BALC_S, EAST, 16.4)` with `BALC_S = 14.2` |

The author's statement holds: `t-south` grew by 3.12 m², `pergola` shrank by 3.12 m², nothing else changed
in the export. `balc-e` and `t-south` now share 1.20 m of edge, floor to floor (u 18.0, v 13.0-14.2);
`balc-e` and `pergola` meet only at a point.

**Does the page tell the owner that the growth rows cannot see the new deck?** Yes, in the last paragraph
of "Limits": "The judge counts the pergola's open slats as terrace, so the new 3.1 m² walkway does not show
in its growth rows." The study's `README.md` says the same. The judge section at the top does not (F-05).
The page does show the deck itself: "South Terrace 35 → 39 m²" and "Main-floor terraces 55 → 61 m²" in the
comparison.

I tested whether the label hides a FAIL. In `/tmp` I took `pergola` out of both exports and ran the judge:
the result line and every `growth.*` row are the same (built and paved 393.6 m² both times), because the
walkway stands over the loggia, which is already hard ground in the count. No growth row measures deck
area. So nothing is hidden; the page's sentence gives a cause that is not the real one, which is harmless.

## Item 3. `growth.removed`

The row is `pass`: "every space and outdoor surface of c14 is in this export". It names nothing. I checked
the ids myself: none of round 1's 72 is missing. Nothing to hold against the drawings.

## Item 4. Digests, result line, growth rows

- `previous_sha256` in `reviewed-2/judge.json` is `4240126d…2f476`, the `export_sha256` both round-1 reports
  quote, and the digest I recomputed for `reviewed-1/study.json`. `reviewed-1/` is unchanged.
- The result line reads `Growth: checked against c14`. `previous_study_id` is `c14`.
- All nine `growth.*` rows are `pass`: `previous`, `gross_floor_area_m2` (440.39 = 440.39),
  `built_and_paved_m2` (393.6 = 393.6), `room_count` (19 = 19), `circulation_m2` (130.24 = 130.24), `cut_m3`
  (320 = 320), `retaining_wall_m` (93.1 = 93.1), `lawn_m2` (106.79 = 106.79), `removed`.
- Against round 1 the only row whose mark changed is `growth.removed` (`not checked` to `pass`), which is why
  the count went from 88 pass and 2 not checked to 89 and 1.

## Item 5. Round 1's findings: fixed, or stated as left open

I checked each row of "Fixed in the fix round" in `README.md` against the drawings and `design.py`.

| Row | What I checked | Verdict |
|---|---|---|
| D-01, A-03 | `t-south` and `balc-e` share 1.20 m floor to floor. Check 4.3b now measures `t-south`, needs 1.0 m and would have failed on round 1 (0 m). Beam `LB-14.2` (u 15.4-18.0, v 14.2) is in `structure()` and on the lower plan. Tree 3 is 2.31 m from the corner column (round 1: 1.26 m). The page says "after a mistake of mine" | Joined: yes. Two things are not as the row and the study's `README.md` say: the guard (F-02) and the sun (F-06). See also F-09 |
| D-05 | Door `stair-l`/`store-u` is kind `slide`, 0.8 m, u 7.05-7.85 on v 5.9. Shelves u 6.95-7.25, v 1.3-5.2: they end 0.70 m short of the door. No bench in the landing's west bay (the only shape there is the stair's well) | Shelves and bench: fixed. The door clears the shelves only because it has no leaf to swing; it has nowhere to slide (F-01). **This row claims more than the drawings show** |
| D-08 | Door `hall-l`/`laundry` is hinged at (7.25, 9.0), 0.9 m, opening west into the laundry. Its quarter circle (u 6.35-7.25, v 8.10-9.00) touches no furniture, no wall and not the pier (which starts at v 9.2); the sink counter's corner is 1.07 m from the hinge | Fixed. The dead pocket beside the pier is still there and the page says so |
| D-09 | Road hall furniture is the six lockers only (u 2.9-6.5, v 9.55-10.0). Clear between them and the south wall's face: 1.45 m. The page says the porch was "also a way to keep the count of halls from growing" | Fixed |
| D-04, text | No sentence on the page or the plans says the steps are seen from the lounge. The page gives 58% (or "about half") and "not from the lounge" in several places | Fixed as text; the design change is stated as left for C15 |
| D-03, text | Decision 1 lists the lawn stair along the south side (+9 to +14 m²) and the east wall at "about +16 m²" (the reviewer measured 17). The page says "I was wrong to say that nothing more fits inside your rules" | Fixed |
| D-07 | The eight rows named are rewritten and say "Weak" where the reviewer asked. One leftover on the plan (F-08) | Fixed |
| D-11, A-09 | `indoor_stair()` returns 1.075 and 1.00 m wall to balustrade, 0.975 and 0.90 m between handrails, 1.275 m clear landing, headroom 3.32 and 3.62 m. Page, check 5.2 and the 3D label use them | Fixed. Rounding differs by 1 cm in two places (F-08) |
| D-12, A-10 | Page, plan notes and check 5.4b say "comfortable for three, close for four" and give the 1 cm and 4 cm gaps | Fixed. One code comment still says "room to spare" (F-08) |
| A-08 | Page gives 2.15 m on the grid and 1.99 m between the faces. Check 5.3b asks for 1.80 m between the faces and can fail | Fixed, with F-10 |
| A-01, A-02, A-04, A-06, A-07 | All five are on the page. A-04 only under "Limits" (F-05) | Stated |
| A-14 | 4.7b prints "Halls 72.4 m², stair and lift 54.9 m² (C13: 74.2 and 53.2)". 4.1b is "designer's judgement"; `checks.json` has 69 pass, 11 designer's judgement, 2 not met, 1 open, and the page says "69 pass" | Fixed |
| A-19 | No "106 m²" left in `projects/my-house/design/README.md` or `OWNER_DESIGN_RULES.md` | Fixed |

"Left for C15": D-02, D-04 (design), D-06, D-10, D-13, D-14, A-01 (as a room), A-02, A-05, A-09, A-11, A-12,
A-13, A-14, A-15, A-17, A-18 are each named in the table. A-03, A-04, A-06, A-07, A-08, A-10 and A-19 are in
the first table. A-16 and A-20 are in neither (F-07).

### F-01 (major) The store under the stair has a sliding door with nowhere to slide

- Drawn: `drawings/lower.png` shows a sliding door (a blue line) across the store's south end. `design.py`:
  `Door("stair-l", "store-u", 7.45, 5.9, 0.8, "u", "slide")`, so the opening is u 7.05-7.85 on v 5.9.
- Measured on `engine.walls` of the lower floor: the store is 0.875 m wide between its wall faces (u 7.00 to
  7.875). West of the opening there is 0.05 m of wall. East of it there is 0.025 m to the face of the spine
  wall, which ends at u 8.125; the stair's first riser stands on the same line, v 5.9, from u 8.2. A 0.8 m
  leaf pushed east would hang across 0.45 m of the 1.2 m flight at its first step.
- This is the fault D-08 named in the laundry ("no wall to slide into"), moved to the store. The study's check
  §7.10 says "43 doors and openings checked with their swings; blocked none": it does not test where a
  sliding leaf goes.
- The author's table says "Sliding door, shelves 0.3 m deep ending short of it, no bench", and the page says
  "The two doors, the shelves and the bench are fixed."
- To change: a door that can open. For example a hinged leaf opening south onto the landing against the
  west wall, or D-05's other proposal (cupboards opening sideways off the landing). Until it is redrawn, the
  page and the table say that the store's door is still open, and the door check tests sliding leaves.

### F-02 (major) A 0.8 m gap in the guard where the walkway meets the balcony's corner

- Measured with the study's own `checks.guards` on the fixed design: on the line v 14.2 the guard runs from
  u 15.44 to u 17.70 and from u 18.50 to u 20.26. Between u 17.70 and u 18.50 there is none.
  `drawings/main.png` shows the same break in the blue line.
- The drop there: 3.60 m to the loggia's floor (1669.98) west of u 18.0, and 5.98 m to the main lawn
  (1667.60) east of u 18.25.
- Cause: `guards()` skips every edge point within 0.40 m of a wall whose id starts with `RC-`, as "a wall
  rises there". `RC-18L`, the loggia's east wall on u 18.0, has its top at 1673.60, the floor level: it does
  not rise above the deck. The test in the code is `e.z_top > 1600`, which every element passes. The
  re-sampling that is meant to catch a missed guard uses the same mask, so check §7.7 cannot fail here; it
  reports "drops without a guard: none".
- The study's `README.md` says of the corner piece "A 1.1 m guard all round".
- Guards lie outside the judge, and the page says so. This is a finding on the drawings and on the study's
  own check.
- To change: draw the guard through, and let the mask take only walls whose top is above the surface being
  tested. Then read the other guard lines again: the same mask applies wherever an `RC-` wall ends at floor
  level.

### F-06 (minor) The walkway's cost in winter sun is not on the page

- D-01 offered the walkway as its second choice and asked to "show the cost with the study's own sun
  routine"; the reviewer's own estimate was that the lit height of the lounge's south glass at noon on
  21 December falls from about 1.7 m to about 1.2 m. The bay was opened in C11 for that sun.
- The walkway covers the north 1.2 m of the bay, the part nearest the glass (3.12 of 8.84 m²).
- The page says "the walkway covers 1.2 m more of the loggia below" and decision 4 lists "1.2 m more cover
  over the loggia". Neither gives a sun figure, nor says that none was measured. `checks.json`
  `winter_sun_h` has no row for the lounge's south glass.
- To change: measure it, or add to decision 4 that the cost in sun on the lounge's south glass is not
  measured and give the reviewer's estimate as an estimate.

### F-07 (note) Two findings without a row

A-16 (reported quantities match; 93.0 against 93.1 is rounding) and A-20 (the folder changed during the
review) are in neither table of `README.md`. A-16 asked for nothing. A-20 asked for a kept round 2 and an
audit, which is this round. One line for each would close the list.

### F-08 (note) Small leftovers

- `drawings/lower.png`, first note: "two beds, two desks, two wardrobes each". The boys' room has one
  wardrobe; the reasons table now says "one wardrobe wall" (D-07).
- The headline tile and the third paragraph of "The idea" give "2.15 m" for the stair's opening without the
  1.99 m; four other places give both (A-08).
- The clear landing is "1.28 m" in the answer on the stair and "1.27 m" under the stair table (1.275 in
  `indoor_stair()`); the handrail width is "0.98 m" in one answer and "0.97 m" in the table and check 5.2
  (0.975).
- `design.py`: the comment above `stair-l` still says the landing "opens 2.4 m onto the hall", and the
  comment above `LIFT_PEOPLE` still says "Four stand with room to spare". Neither is shown to the owner.
- Check 4.3b prints "share 1.22 m" and "touches the pergola's open slats along 0.02 m": the true figures are
  1.20 m and a point; the extra 0.02 m is the buffer in the test (A-03 said so for round 1).

### F-09 (note) Where tree 3 went

Tree 3 moved from (20.4, 15.3) to (19.4, 16.2) to clear the corner column. Its trunk is now 1.07 m from the
line of the south garden wall and 1.15 m from the lawn's west edge at the loggia's concrete wall (C13: 1.97
and 2.15 m). The 1.25 m crown drawn on `drawings/lower.png` crosses the south wall's line and touches the
loggia's corner. A designer's remark for C15: a tree this close to two retaining walls.

### F-10 (note) The 1.99 m is typed, not measured

Check 5.3b computes the clear opening as `mouth.w - 0.06 - 0.10`. On the plan that is right: the laundry's
partition is drawn 0.12 m thick (face at u 7.31) and the lift's wall 0.20 m (face at u 9.30). But
`structure()` lists the same laundry wall, `LW-7.0`, as a bearing wall 0.20 m thick that carries the end of
beam `LB-7.3`. With that thickness the opening is 1.95 m. Plan and structure list disagree by 4 cm on this
wall, as they do on other 0.20 m walls drawn as partitions since C13. The check still passes either way
(it asks for 1.80 m).

## Item 6. The page (`index.html`, as rebuilt at 22:51)

| Checked | Found |
|---|---|
| Opens with the judge's result line, unchanged | Yes. After the title, the menu and the "exploratory concept" notice, the first section is "The judge's result"; one paragraph of the author's comes before the line. The line is word for word `result_line` of the current `judge.json` (which is `reviewed-2/judge.json`). The page is not stale against it |
| Lists every FAIL and not-checked row | Yes: the four FAILs and `site.circulation_share`, each with the judge's message unchanged |
| Says what the judge covered | Yes at the top: "judged for size, garden and rooms, and for growth ... checked against the first version of C14 ... Structure, ground, guards and routes lie outside the judge." Not right under "Limits" (F-03) |
| Floor area | 440 m² (road 124, main 154, lower 163): `judge.json` 440.39 (123.84, 153.50, 163.05). Agrees |
| Lawn | 107 m², "about 99 m² between the wall faces": `judge.json` 106.79; `checks.json` 106.79 less 8.25 under walls = 98.5. Agrees |
| Ground under the building | 230 m² (38%), 394 m² (66%) with paving and slabs, "206 m² left": `judge.json` 229.76, 393.6, 0.656; `checks.json` the same. Agrees |
| Halls, stairs and lift | "134.4 m² against C13's 130.4" with the porch counted: 130.24 + 4.20 = 134.44; C13 130.38. Agrees |
| Lower stair's opening | 2.15 m on the grid, 1.99 m between the faces: `checks.json` 5.3b and my own measure of the drawn walls. Agrees (F-10) |
| Stair widths | "1.00 to 1.07 m wall to balustrade, 0.90 to 0.97 m between handrails", landing 1.27 m clear, headroom 3.32 and 3.62 m: `design.indoor_stair()` gives 1.00 / 1.075, 0.90 / 0.975, 1.275, 3.32 / 3.62. Agrees (rounding, F-08) |
| Own checks | "69 pass; 0 fail, 2 targets not met, 1 wait": `checks.json` has 69, 2 and 1, and 11 marked designer's judgement. Agrees |
| "They are connected now" | True of the fixed drawings (Item 2) |
| "The two doors, the shelves and the bench are fixed" | Not true of the store's door (F-01) |

### F-03 (minor) "Limits" names the wrong study for growth

"Limits of this study" says: "The judge covers size, garden, rooms and growth against C13 only." The result
line of the current `judge.json` reads "Growth: checked against c14". The top of the page explains it
correctly. To change: the sentence under "Limits" says what the top says (growth against the first version
of C14, which was itself checked against C13).

### F-04 (minor) "every growth row passed" is not what round 1's report says

The judge section says the first version "was checked for growth against C13 (4 fails, the same four; every
growth row passed)". In `reviewed-1/judge.json` the row `growth.removed` is `not checked` (it named `path-g`
and `store-s`), and round 1's result line counts 2 not checked. The round-1 auditor found both gone from the
drawings, so the substance is fine. To change: "every growth row passed except `growth.removed`, which the
judge leaves to the auditor: the path and the store it named are gone from the drawings."

### F-05 (minor) The pergola caveat is at the foot of the page only

The garden store and the wall-line lawn are stated beside the judge's rows; the pergola is stated only in
the last paragraph of "Limits". The claim it qualifies ("judged ... for growth") is at the top. As Item 2
shows, no row would change, so one sentence beside the judge's table is enough: the fix round added 3.1 m² of
deck over the loggia; the judge's growth rows do not measure deck area, and the slats beside it are in the
export as terrace.

### F-11 (note) The page speaks of this audit before it was written

Under "Review" the page says "A third agent audited the fix round." To change: add what it found (F-01 and
F-02 at least), or what was done about them.

## Item 7. `targets.yaml`

`git diff HEAD -- projects/my-house/design/targets.yaml` shows what A-06's table lists and nothing more:

- a header comment and one sentence of `notes`;
- notes only on `gross_floor_area_m2` (limit still 440) and `lawn_m2` (limit still 110);
- `required: false`, a name and a basis note on `wc-road`, `pantry` and `wet-cluster`;
- a new line `guest-wc`;
- the name and the note of `grandparents` (limits still 21-23 m²).

The file was last written at 22:13, before round 1 was kept (22:21), and it validates. Run again today with
this file, round 1's judge report comes out byte for byte as kept, so the targets round 2 was judged against
are the ones round 1 was. Against the committed targets the round-2 export gets 8 FAILs, as A-06 says (the
three rooms missing, and `guest-wc` unknown).

The page tells the owner: "What the auditor asked me to tell you ... the pantry, the road-level WC and the
main floor's WC, shower, wudu and lobby are no longer required. Against the list as it stood before, the
judge would give 8 fails, not 4 ... the other three rest on your 'yes' ... which I read as all three. If you
meant only some, say which comes back." The question A-06 asks for is on the page; the owner's answer is
not yet a recorded statement.

## What has to change, in order

1. F-01: a store door that opens, or the page and the table say it is still open.
2. F-02: the guard drawn through on v 14.2, and the mask in `guards()` corrected.
3. F-03, F-04, F-05, F-11: four sentences on the page.
4. F-06: the sun on the lounge's south glass measured, or stated as unmeasured in decision 4.
5. F-07 to F-10: as named under each.

Fixing F-01 and F-02 changes the drawings and not a room or an outdoor polygon, so the export should come
out with the same digest. If it does not, that is round 3, judged against `reviewed-2/study.json`.
