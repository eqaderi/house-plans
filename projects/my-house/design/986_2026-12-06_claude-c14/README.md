# Claude C14: C13 after the owner's review of 6 December

The owner read C13 and said (stmt-056): the lawn should be bigger and the house further west; the 3D view is hard to read because beams and bars stand in the way; there is a wasted space under the garage; *"how many people can be inside the lift? Can you draw them actually there?"*; the stair's drawing and calculations should make sense; *"I don't know why the South Terrace and East Balcony are not connected"*; the lower floor's stair is hard to find and seems dark and narrow; and does the lower bathroom have a shower and a toilet. Later the same day (stmt-057): *"a reason for everything"* and a 3D picture of the highest quality that is also fast.

C14 is one revised design, not options. It is an exploratory concept: nothing is stored in `ProjectStore`, the site is still `SITE_NEEDS_CONFIRMATION`, and nothing is engineered, permit-ready or code-checked.

Open `index.html`. The 3D model alone is `3d.html`. To continue this design in a new session, start with [`HANDOFF.md`](HANDOFF.md).

## The judge's result

C14 is the first study marked by the project's judge (`house-ai study check`, ADR 0036). The export is `study.json`, the report `judge.json`; `reviewed-<n>/` holds what each review round saw.

Result line of round 1, the version two reviewers read (`reviewed-1/judge.json`, growth against C13's export):

> c14: 4 FAIL, 88 pass, 2 not checked. Limits: 0 confirmed by the owner, 25 agent inferences, 2 agent assumptions. Growth: checked against c13. Exploratory study: size, garden, rooms and growth only; no engineering check.

Result line of the fix round (`reviewed-2/judge.json`, growth against `reviewed-1/study.json`), which is what `index.html` shows:

> c14: 4 FAIL, 89 pass, 1 not checked. Limits: 0 confirmed by the owner, 25 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check.

The four FAIL rows are the same in both rounds:

| Row | Mark | Measured | Note |
|---|---|---|---|
| `site.gross_floor_area_m2` | FAIL | 440.39 m², limit 440 | C13 was 444.59 m². A 3 m² garden store under the garden terrace is drawn and not exported (audit A-01): with it about 443 m² |
| `site.lawn_m2` | FAIL | 106.79 m², limit 110 | to the garden walls' centre lines; about 99 m² between the wall faces (audit A-02) |
| `space.grandparents.area` | FAIL | guest room 19.97 m² on the grid, limit 21–23 | as C13 drew it; the owner's second decision |
| `program.unlisted` | FAIL | `gwalk`, the guest room's dressing room | no line in `targets.yaml`; the owner's second decision |
| `site.circulation_share` | not checked | 130.24 m² (29.6%) | the owner gave no limit |
| `growth.removed` | not checked in round 1, pass in round 2 | `path-g`, `store-s` | both are gone from the drawings (confirmed by the auditor) |

Judged for size, garden and rooms, and for growth against C13. Structure, ground, guards and routes lie outside the judge. Every limit is the agent's reading until the owner confirms it. The feasibility sheet says "No conflict found by arithmetic" and "UNPROVEN: None of the 9 studies on record meets all the site limits together", so the size and lawn limits are untested.

`../targets.yaml` was updated before drawing from the owner's statements of 5 December: the pantry, the road-level WC and the main floor's wet cluster are `required: false` (stmt-040, stmt-043), and a line for the guest WC came in. The auditor's finding A-06: this removes three FAIL rows (8 against the committed file, 4 now), and for three of the rooms it rests on the agent's reading of the owner's "yes" (stmt-043). The page tells the owner. No limit for size, lawn or the guest room was changed.

The judge exports the pergola's open slats as terrace, so the 3.1 m² walkway added in the fix round does not show in a growth row. The halls, stairs and lift pass the growth row (130.24 against 130.38 m²) only because the first 2 m of the road-level hall became the entrance porch.

## What changed from C13

| | C13 | C14 | Status |
|---|---|---|---|
| Ground under the building | 234 m² (39%) | 230 m² (38%) | measured; the owner asked for less (stmt-058); the 4 m² are the entrance porch, still a slab |
| Lawn on real ground, open to the sky | 105 m² | 107 m² (judge: 106.79) | measured to wall centre lines; target 110–120 **not met** |
| House | 445 m² | 440 m² | measured; target about 430 **not met** |
| Lower stair's opening onto the hall | 1.20 m | 2.15 m on the grid, 1.95 m between wall faces | measured (check 5.3b) |
| South terrace and east balcony | meet at a point | share 1.20 m of edge, floor to floor | measured (check 4.3b); round 1 was wrong here |
| Halls, stairs, lift and shafts | 130.4 m² | 130.2 m² | judge, measured |
| Store rooms on the lower floor (clear) | 5.1 + 2.0 m² | 4.0 m² and a hall cupboard | measured |
| Digging / fill | 320 / 138 m³ | 320 / 138 m³ | inferred |

- **Lower floor.** The stair's landing is the full width of the stair box (`stair-l` is L-shaped) and opens 2.15 m onto the hall; the hall reaches west to u 7.25 (`LAU_E`). The laundry stands at u 4.6–7.25 (4.8 m² clear); the store behind it is gone; the store under the stair is 4.0 m² clear. The bathroom's label says "WC + shower".
- **Main floor.** `BALC_S = 14.2`: the east balcony (14 m²) runs 1.2 m round the south-east corner on a third column in the lawn (`C-B/14.05`) and beam `BB-14.2`. A 1.2 m walkway of `t-south` crosses the pergola bay along the living room's south wall (beam `LB-14.2`); the pergola's open slats start south of it (`pergola = R(15.4, BALC_S, EAST, 16.4)`).
- **Road level.** `hall-r` starts at u 2.0, over the main floor's west wall; the slab west of it is the covered entrance porch `porch-r`. Road floor 128 → 124 m².
- **Garden.** `path-g` is gone; `bed-l` is grass. The lawn stair, the garden walls and the terraces did not move. Moving the lawn stair beside the garden terrace was drawn and dropped: 2 m² more lawn for 13 m more counted wall and 1 m³ more digging.
- **Stair.** `design.indoor_stair()` is the one calculation: four flights of 12 risers (150.0 mm lower ↔ main, 162.5 mm main ↔ road), 11 treads of 309 mm, landings 1.40 m, flights 1.20 m on the grid, 1.00–1.08 m wall to balustrade, 0.90–0.98 m between handrails. `stair_plan()` draws the plans from it, check §7.6 tests it, `model3d.py` builds the steps from it.
- **Lift.** `lift_car_rect()` and `LIFT_PEOPLE`: a 1.10 × 1.40 m car with four people (comfortable for three, close for four), on the plans (`lift_plan()`) and in the 3D model; check 5.4b tests that they fit. The 630 kg rating and its 8 people are typical figures.
- **3D model.** `model3d.py` and `viewer_template.html` are rebuilt: WebGL 2 in one offline file; floor views without anything of the floors above; the hill under the garage as ground; the stair step by step; a "Stair and lift" view; sun with soft shadows, ambient occlusion, procedural materials. It was looked at in Chrome on this machine. It uses no library; physically based lighting would need one.
- **Page.** The judge's result first; the owner's nine points answered; "A reason for every room" (`report_text.REASONS`; the build fails if a room has no row).

## The small rooms, inside sizes (rule 6.13)

| Floor | Room | Inside | Area inside |
|---|---|---|---|
| Road | Plant room | 4.88 × 1.49 m | 6.7 m² |
| Main | Guest WC | 2.19 × 1.59 m | 3.5 m² |
| Main | Master ensuite | 1.81 × 3.90 m | 6.8 m² |
| Main | Master dressing | 1.68 × 2.09 m | 3.5 m² |
| Lower | Family bathroom (WC, shower, two basins) | 1.9 m wide, 5.7 m long | 11.9 m² |
| Lower | Laundry | 2.37 × 2.24 m | 4.8 m² |
| Lower | Store under the stair | 0.88 × 4.59 m | 4.0 m² |
| Lower | Guest room's ensuite | 3.24 × 1.74 m | 5.6 m² |
| Lower | Guest room's dressing room and store | 1.88 × 3.83 m | 6.9 m² |
| Each floor | Lift shaft (car 1.10 × 1.40 m) | 1.80 × 1.89 m | 3.4 m² |

Taken out in C14: the store behind the laundry (1.12 × 2.24 m).

## What it costs

- **C14 does not give the owner more outdoor area** (stmt-058): the building stands on 230 m² of the 600 m², and 394 m² with paving and slabs. The lawn is almost C13's. Decision 1 on the page is the brief for C15: how much ground the building may take. A reviewer found 9 to 14 m² more lawn inside the rules by bringing the lawn stair down the south side (not drawn).
- About 3 m² less store room on the lower floor.
- The balcony's corner piece stands on a column in the lawn and takes 2.6 m² out of the counted lawn (the grass stays).
- The road-level front door stands 2 m back from the forecourt.
- The washing's way from the laundry to the drying line is 19.2 m (C13: 18.2).
- Everything listed under "What it costs" in [`../987_2026-12-05_claude-c13/README.md`](../987_2026-12-05_claude-c13/README.md) still holds.

## Review

Two agents that did not draw C14 read round 1: a house designer (14 findings, one blocker) and an export auditor (20 findings). A third audited the fix round (11 findings, two major: the store's door and a gap in the balcony's guard; both corrected after it, with no change to any room or outdoor outline). Their reports are in [`../../reviews/c14-review-2026-12-06/`](../../reviews/c14-review-2026-12-06/); what was done with each finding, and what is left for C15, is in its `README.md` and on the page under "Review". The owner's own review of C14 is stmt-058.

## Specification

[`../989_2026-11-22_claude-c11/SPECIFICATION.md`](../989_2026-11-22_claude-c11/SPECIFICATION.md) and the changes in the README files of C12 and C13 still apply, with these changes. All figures are concept targets and `assumption`.

- **East balcony's corner piece:** uninsulated slab 1.2 × 2.4 m, 1:60 to the edge gutter; beam `BB-14.2` from the loggia's east wall `RC-18L` to column `C-B/14.05`, footing below the natural ground (`assumption` 1666.0). A 1.1 m guard on every open edge of the corner piece and the walkway (check §7.7, corrected after the fix-round audit F-02: a wall counts as a guard only if it rises 1 m above the floor).
- **Lower floor:** beam `LB-7.3` over the stair's opening from the laundry wall to the lift shaft; wall `LW-7.3` ends at u 7.25; walls `LW-7.0` (laundry/hall) and `LW-8.2` (v 9.8–10.95). Pier `LW-6.8P` stands 0.45 m inside the laundry's east wall. The stair's west wall on this floor ends at v 5.9; the store's hinged door opens onto the landing's west bay, which stays empty.
- **Road level:** the entrance porch is the suspended slab over the main floor's porch (as C13's hall floor was), covered by the roof, with a 1.1 m guard on its south edge and a slot drain at the door; beam `MB-11.6` carries its front.
- **For an engineer:** all of the above.

## Files

| File | What it is |
|---|---|
| `design.py` | the geometry and the structure; `indoor_stair()`, `stair_plan()`, `lift_plan()` |
| `engine.py`, `structure.py`, `sitemap.py` | copied from C13 |
| `model3d.py`, `viewer_template.html`, `shots.py` | the rebuilt 3D model, its viewer and the stills |
| `checks.py`, `checks.json` | the author's own checks, C13 as the baseline; new: §7.6 from `indoor_stair()`, 5.4b, 5.3b, 4.3b |
| `mapping.yaml`, `study.json`, `judge.json`, `reviewed-<n>/` | the judge's input and output (design-study skill) |
| `compare.py`, `c13_dump.py` | the C13 ↔ C14 comparison (rule 8.5); C13 is read with its own code in a separate process |
| `report.py`, `report_text.py` | `index.html` |
| `drawings/`, `views/`, `compare/` | generated output |

Rebuild from the repository root: `.venv/bin/python projects/my-house/design/986_2026-12-06_claude-c14/build.py` (about 100 s; `--plans-only` skips the site plan, the 3D stills and the page). Then export and judge:

```bash
D=projects/my-house/design
.venv/bin/python $D/replay/export_study.py $D/986_2026-12-06_claude-c14 $D/986_2026-12-06_claude-c14/study.json \
  --mapping $D/986_2026-12-06_claude-c14/mapping.yaml --id c14 --revises c13
.venv/bin/house-ai study check $D/986_2026-12-06_claude-c14/study.json --targets $D/targets.yaml \
  --previous $D/987_2026-12-05_claude-c13/study.json --project my-house --out $D/986_2026-12-06_claude-c14/judge.json
```
