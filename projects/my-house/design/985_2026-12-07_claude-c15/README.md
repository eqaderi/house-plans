# Claude C15: C14 after the owner's review and answers of 7 December

The owner walked through C14's 3D model and said (stmt-059): glass stands in front of the road stair; what is the wooden floor in front of the garage for; *"why is there a big wall that blocks the view down the hill on the stairs?"*; the way to the lawns looks blocked, *"make sure that people from outside can access the main lawn"*; *"bigger outdoors, not necessarily just a lawn"*; the balcony round the corner and the passage over the loggia are not needed; "what stands on what" is a mess and the digging view should show the field alone. The owner then answered seven questions (stmt-060 to stmt-066): the building stays on 230 m² of ground and only the garden is rearranged; a lobby with the household's store at the guest room; the lift as it is; a wudu room on the main floor, separate from the toilet; the walk-in pantry back; no WC at road level; the 3D model may use a rendering library.

C15 is one revised design, not options. It is an exploratory concept: nothing is stored in `ProjectStore`, the site is still `SITE_NEEDS_CONFIRMATION`, and nothing is engineered, permit-ready or code-checked.

Open `index.html`. The 3D model alone is `3d.html`. To continue this design in a new session, start with [`HANDOFF.md`](HANDOFF.md).

## The judge's result

C15 went through one review round and one fix round. The export is `study.json`, the report `judge.json`; `reviewed-<n>/` holds what each round saw. After the fix-round audit the drawings, the checks and the page were corrected once more (see "Review"); no room and no outdoor outline changed, so the export is the same file as `reviewed-2/study.json` (digest `185d0774…4d28f`) and both judge reports came out byte for byte as before. That pass is not a judged round and has no `reviewed-3/`.

Result line of the fix round (`reviewed-2/judge.json`, growth against `reviewed-1/study.json`), which is what `index.html` shows first:

> c15: 0 FAIL, 101 pass, 1 not checked. Limits: 4 confirmed by the owner, 26 agent inferences, 2 agent assumptions. Growth: checked against c15. Exploratory study: size, garden, rooms and growth only; no engineering check.

(The kept `reviewed-2/judge.json` reads "1 confirmed": on 2026-12-07, after it was kept, the owner accepted 20 rooms, 329 m³ of digging and 449.9 m² of floor for C15, each asked on its own (stmt-068, stmt-070, stmt-071), and then set the general size limit at 450 m² (stmt-072; it was 440, the agent's reading). `targets.yaml` holds all four, so the size row passes now. `feasibility_after.txt` is the sheet run again with that limit and C15 on record.)

| Row | Mark | Measured |
|---|---|---|
| `site.circulation_share` | not checked | not checked: 139.32 m² of the floor (31.0%) is labelled hall, stair, lift or shaft, and the targets set no limit on it; the label is the author's |

The same export against C14 (`judge_c14.json`, growth against C14's `reviewed-2/study.json`), the page's second table:

> c15: 1 FAIL, 99 pass, 2 not checked. Limits: 4 confirmed by the owner, 26 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.

| Row | Mark | Measured |
|---|---|---|
| `growth.circulation_m2` | FAIL | circulation_m2 was 130.24 m² in c14 and is 139.32 m² now; it may not rise without the owner's word |
| `growth.removed` | not checked | not checked: 8 of the spaces and outdoor surfaces of c14 are not in this export: ls-f1, ls-f2, ls-l1, ls-top, pergola, store-u, walk-e, walk-m. Whether each is gone from  |

Result line of round 1, the version two reviewers read (`reviewed-1/judge.json`; it was judged with a room-count allowance that the auditor found unsupported and that is gone):

> c15: 3 FAIL, 97 pass, 2 not checked. Limits: 2 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.

Judged for size, garden and rooms, and for growth. Structure, ground, guards and routes lie outside the judge. The feasibility sheet (`feasibility.txt`) says "No conflict found by arithmetic" and "UNPROVEN: None of the 9 studies on record meets all the site limits together", so the size and lawn limits stay untested together.

`../targets.yaml` was updated before drawing from the owner's answers of 7 December: a limit on the ground under the building (at most 230 m², stmt-060), a required wudu room (stmt-063), the pantry required again (stmt-064), the guest room's lower limit at 16 m² instead of 21 (stmt-061), and one growth allowance for C15 alone (floor area up to 450 m², from the figure in the question the owner answered with stmt-064; an allowance for 21 rooms stood beside it in round 1 and was taken out, audit A-01). The limits for size (440 m²) and lawn (110 m²) did not change. On 2026-12-07 the header and the `wet-cluster` line were reworded after the fix-round audit (F-10): they had given the agent's reading of stmt-043 as the owner's act. No limit changed.

The owner accepted 20 rooms and 329 m³ of digging on 2026-12-07 (stmt-068, stmt-070), so `growth.room_count` and `growth.cut_m3` pass; the owner also accepted 449.9 m² of floor (stmt-071), and the floor allowance cites that. The site limit of 440 m² is unchanged. The same day the owner asked that every space be reachable and have a reason (stmt-069, rule 2.7): `index.html` has the section "Every space", checks 2.7 and 2.7b measure the ways in and the ground left over (97 m², 16% of the field, is strips no way leads onto), and the spaces whose reason is weak are decision 7.

## What changed from C14

| | C14 | C15 | Status |
|---|---|---|---|
| Ground under the building | 230 m² (38%) | 230 m² (38%) | measured; the owner's choice (stmt-060) |
| Grass between the faces of the garden walls | 99 m² | 115 m² (judge: 115.47) | measured; target 110–120 met |
| Largest clear rectangle of the main lawn | 3.25 × 6.25 m | 4.25 × 7.50 m | measured on a 0.25 m grid |
| Ground outdoors to be on, open to the sky | 174 m² | 188 m² | measured; 31 m² of it are the forecourt |
| House | 440 m² | 450 m² | measured; target about 430 **not met**; the wudu room and the pantry |
| Building plus every paved or slab surface | 394 m² | 380 m² | measured |
| Halls, stairs, lift and shafts | 130.2 m² | 139.3 m² | judge; the lobby (3.3) and the alcove under the stair (5.8) |
| Rooms | 19 | 20 | judge; + wudu room, + pantry, − store under the stair |
| Digging / fill | 320 / 138 m³ | 329 / 142 m³ | inferred |
| Garden walls of 1 m or more | 93.1 m | 91.5 m | inferred |
| Steps from the road to the main lawn | 64, through the loggia | 64, across no sitting place | measured (check 4.11b) |
| Road stair's wall above the steps, court side | up to 3.85 m | at most 0.60 m | measured (check 4.11c) |
| Narrowest outdoor flights, between the wall faces the plans draw | not measured | porch steps 0.89 m, garden stair's lower flight 0.97 m | measured (`checks.flight_clear`); under the 1.0 m that checks 4.11b and §7.5 ask for, and under the 0.9 m check 4.11d asks for at the foot of the porch steps: **all three fail** |

- **Garden.** `gs-f1`, `gs-l1`, `gs-f2`: the garden stair on the south band (v 16.00–17.27), 8 + 8 risers of 148.75 mm with a 2.7 m landing at 1668.79, from the level landing `walk-s` at the foot of the court stair to the main lawn. `ps-f1`: eight steps from the lounge's porch (`loggia`, named "LOUNGE PORCH") down to that landing. The porch's east wall above its floor is gone (`FW-18P`, post `C-18/15.85`). Gone: the lawn stair (`ls-*`), the walk's slabs (`walk-m`, `walk-e`), the garden store under the garden terrace. `bed-l` is a planting bed. Three trees (`TREES`).
- **Road stair and forecourt.** `design.road_stair_inner_wall()`: the wall W3 in runs of two risers whose tops follow the steps (`RW-W3a` to `RW-W3k`); the south wall W4 in six runs that follow the bank (`RW-W4a` to `RW-W4b3`). `fore-deck` has `finish="court"`.
- **Main floor.** Rooms `wudu` (`WUDU`) and `pantry` (`PANTRY`) under the garage; `UNDUG` is smaller. `BALC_S = 13.0`: the balcony's corner, its column and the walkway are gone; `pergola` (named "OPEN SLATS") is whole again.
- **Lower floor.** `lobby-g` (hall) with doors to `guest` (16.6 m²) and to `gwalk` (the household store; the id stays so that the judge sees the same room). `stair-l` is the whole stair box: the lowest flight starts `STAIR_FOOT_OUT` goings further south and its first steps are `STAIR_FOOT_WIDE` wide; the space under the upper flight is an open alcove (`STAIR_ALCOVE_N`, landing `alcove-lower`; `store-u` is gone).
- **Checks.** `checks.py` compares with C14 (`extras["prev"]`, read by `prev_dump.py`). New: 2.3b (`closed_spaces`), 4.7c (the field piece by piece, reported), 4.7d (trees), 4.11b (road to lawn across no sitting place), 4.11c (the road stair's wall), 4.11d (`blocked_joints`: no rail, wall or furniture across a way), 4.10b, 5.3c (`stair_foot_seen`: sight lines), 6.1b and 6.1c (wudu room; `wudu_privacy`), 6.9c (open), 6.7c (`bedroom_ways`), a wall for every sliding door (`sliding_doors`), hinged leaves at stairs tested like any other. `wall_lines_of` and `wall_bodies` are the one rule for garden walls. `guards()` no longer draws a guard where people walk across a wall's top at one height. After the fix-round audit: `walked_across` is that test as one function, and the plans draw those parts of a wall dashed (`structure.plan_walls`, F-01); check 4.11d reads the walls the plans draw and fails on a solid wall across a joint; `flight_clear` measures every outdoor flight between the drawn wall faces (F-05); `guards()` takes a wall as a barrier only where its foot is at the surface, re-samples floor by floor, and puts a wall's railing on the plan that draws the flight beside it (F-06); `wudu_privacy` also reports what of the room's floor is seen (F-08).
- **Export.** `export.py` is C15's own (lawns to the wall faces, the open slats left out, the planting bed as `planted`, each outdoor surface under the level it stands on).
- **3D model.** `model3d.py`, `viewer_template.html` and `shots.py` are rebuilt on three.js 0.187.0 (stmt-066; `vendor/README.md` has source, licence and sha256). Rails are drawn only on the plans' guard lines; `model3d.blocked_joints` reports any joint a rail closes, and `model3d.standing_on_surfaces` reports anything solid of the model that stands on a surface where people walk (added after the owner saw the main floor's plinth drawn as walls in the lounge's porch in the closed view; that plinth is gone). Modes: house, road, main, lower, stair, field, structure (one floor at a time, `floor=road|main|lower`), dig (the field alone). 23 stills, four of them at eye height. The second agent of the session wrote it; the author looked at every view in Chrome.

## The small rooms, inside sizes (rule 6.13)

| Floor | Room | Inside | Area inside |
|---|---|---|---|
| Main | Guest WC | 2.19 × 1.59 m | 3.5 m² |
| Main | Wudu room (two places, no WC) | 1.79 × 1.70 m | 3.0 m² |
| Main | Walk-in pantry | 1.92 × 2.29 m | 4.4 m² |
| Main | Master ensuite | 1.81 × 3.90 m | 6.8 m² |
| Main | Master dressing | 1.68 × 2.09 m | 3.5 m² |
| Lower | Family bathroom (WC, shower, two basins) | 3.31 × 5.74 m | 11.9 m² |
| Lower | Laundry | 2.37 × 2.24 m | 4.8 m² |
| Lower | Household store | 1.88 × 3.83 m | 6.9 m² |
| Lower | Lobby at the guest room (hall) | 1.63 × 1.74 m | 2.8 m² |
| Lower | Guest room's ensuite | 3.24 × 1.74 m | 5.6 m² |
| Road | Plant room | 4.88 × 1.49 m | 6.7 m² |
| Each floor | Lift shaft (car 1.10 × 1.40 m) | 1.80 × 1.89 m | 3.4 m² |

L-shaped rooms are given by their bounding box.

Taken out in C15: the store under the stair (an open alcove with a bench and low cupboards now) and the garden store under the garden terrace. Added on the owner's word: the wudu room (stmt-063) and the pantry (stmt-064). The guest room's dressing room is the household store (stmt-061).

## What it costs

- The house is 450 m² (C14: 440); digging 329 m³ (C14: 320); one room more. The judge fails all three as growth until the owner accepts the numbers (decision 1); the floor has an allowance from stmt-064.
- The lounge's level has no outdoor place for a table (decision 4). The porch is 10 m² (C14: 13) and is a way down to the lawn.
- From the foot of the court stair to the porch there are 8 steps down and 8 up, where C14 had a level walk.
- C14's walk-in store under the lower stair (4.0 m²) is an open alcove with a bench and low cupboards; the garden store under the garden terrace is taken out (decision 5).
- The wudu room's window looks into the covered porch at the front door (decision 3); its two walls against the hill hold up to 1.9 m.
- The guest room is 16.6 m² with its wardrobe in the room and the beds 1.1 m apart.
- Between the wall faces the plans draw, the porch steps are 0.89 m wide and the garden stair 1.12 m, 0.97 m on its lower flight beside the porch; three checks of the study fail on that (decision 6). The garden stair's foot lands on grass.
- The wudu room is tight: each seat's front edge is 0.45 m from the tap wall and 0.10 m from the trough; with the door open half of the room's floor is seen from the middle of the hall, the seats are not.
- The alcove's bench leaves 0.55 m to the balustrade; the low cupboards are one block 0.83 m wide and 2.6 m deep, opened from its narrow front.
- Everything listed under "What it costs" in the README files of C13 and C14 that C15 did not change still holds.

## Review

Two agents that did not draw C15 read round 1: a house designer (14 findings, one blocker) and an export auditor (17 findings, one major). A third audited the fix round (16 findings, two major). A fourth audited the pass that fixed those (`04-second-fix-audit.md`: no blocker, no major, five minor findings, all corrected the same day; nobody but the author has read those last corrections). Their reports are in [`../../reviews/c15-review-2026-12-07/`](../../reviews/c15-review-2026-12-07/); what was done with each finding, and what is left, is in its `README.md` and on the page under "Review".

## Specification

[`../989_2026-11-22_claude-c11/SPECIFICATION.md`](../989_2026-11-22_claude-c11/SPECIFICATION.md) and the changes in the README files of C12, C13 and C14 still apply, with these changes. All figures are concept targets and `assumption`.

- **Garden stair and porch steps:** in-situ concrete steps on compacted fill of at most 0.9 m between the house's south wall (tanked plinth) and a kerb wall on the line v 17.27, about 1.1 m above the ground beside it; handrails on both sides; a channel on the south edge of each landing and a catch pit at the foot of each flight. The porch steps run between the foundation walls `LW-15.4` and `PS-E`; a slot drain at their head.
- **Road stair:** the wall W3 on the court side is a stepped retaining wall whose top stands at most 0.6 m above a step, with an open metal railing following the pitch 1.0 m above the nosings (posts and rails, no glass, no solid infill). The wall W4 on the south side follows the bank it holds, with the same railing. No canopy over the stair.
- **Forecourt:** the suspended slab on piers carries the same paving as the forecourt on fill; a movement joint between them.
- **Wudu room:** tanked RC walls on the west and north (0.45 m, holding 0.9 to 1.9 m of ground), drained at the heel; two places on the south wall, each a wall tap at 0.6 m, a floor trough with a trapped gully, and a masonry seat 0.45 m high and 0.30 m deep facing it, its front edge 0.45 m from the tap wall; mechanical extract as well as the window; non-slip tiles. The engineer decides whether the two walls need the drained cavity of stmt-055.
- **Pantry:** ground-bearing slab on the natural ground and the pile wall's cap (formation 1673.0), insulated; no tap; a sliding door on the hall side; a vent to the closed gap under the garage and an extract to riser `SH-W`.
- **Lower stair:** the first two steps are 2.3 m wide in the stair's finish; a wall light beside them on a presence sensor. The second step runs on as an alcove 1.9 m long under the upper flight, with a bench built along the wall; behind it one block of low cupboards 1.2 m high, 0.83 m wide and 2.6 m deep, opened from the alcove. An open balustrade between the flight and the alcove; the flights span from landing to landing, as on the floors above.
- **Lounge porch:** its east foundation wall stops at the floor, with a 1.1 m open railing; a 0.30 m post at the south-east corner carries the front beam and the slats.
- **Master bedroom:** the headboard panel behind the bed's south part is built as a 0.10 m stub wall.
- **Household store:** a 0.78 m sliding door on the store's side of wall `LW-11.4`.
- **For an engineer:** all of the above.

## Files

| File | What it is |
|---|---|
| `design.py` | the geometry and the structure; `indoor_stair()`, `road_stair_inner_wall()`, `outdoor_stairs()` |
| `engine.py`, `structure.py`, `sitemap.py` | from C14; `engine.Terrace` has a `finish` |
| `model3d.py`, `viewer_template.html`, `shots.py`, `vendor/` | the 3D model, its viewer, the stills, and the library with its licence |
| `checks.py`, `checks.json` | the author's own checks, C14 as the baseline |
| `export.py`, `mapping.yaml`, `study.json`, `judge.json`, `feasibility.txt`, `reviewed-<n>/` | the judge's input and output (design-study skill) |
| `compare.py`, `prev_dump.py` | the C14 ↔ C15 comparison (rule 8.5); C14 is read with its own code in a separate process |
| `report.py`, `report_text.py` | `index.html` |
| `drawings/`, `views/`, `compare/` | generated output |

Rebuild from the repository root (the 3D stills need Chrome):

```bash
D=projects/my-house/design; N=$D/985_2026-12-07_claude-c15
.venv/bin/python $N/build.py --plans-only     # plans, sections, checks.json
.venv/bin/python $N/export.py                 # study.json
.venv/bin/house-ai study check $N/study.json --targets $D/targets.yaml \
  --previous $N/reviewed-1/study.json --project my-house --out $N/judge.json
.venv/bin/python $N/build.py                  # the page, with the judge's result first
```
