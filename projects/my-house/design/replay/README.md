# Replay: the judge on the stored design studies

Stage S13 (ADR 0036). This folder runs `house-ai study check` on the design studies that are already stored. It shows which of the reasons a study was rejected or criticised for the judge finds, and which it cannot check yet. Some FAILs are against limits written after the study (stmt-031, 2026-12-05): those are not findings anyone made about that study at the time, and the table says so.

Nothing here is a design. Nothing is stored in the project record. The studies are exploratory, and the judge covers **size, garden, rooms and growth only**: it says nothing about structure, ground, guards or routes (tracker ISS-69).

## Run it again

From the repository root:

```bash
.venv/bin/python projects/my-house/design/replay/replay.py
```

It rewrites `exports/`, `reports/`, [RESULTS.md](RESULTS.md) and [FEASIBILITY.txt](FEASIBILITY.txt). A second run must change no file.

Each report is the file the command line writes, byte for byte. For C11:

```bash
.venv/bin/house-ai study check projects/my-house/design/replay/exports/c11.json \
  --targets projects/my-house/design/targets.yaml \
  --previous projects/my-house/design/replay/exports/c10.json \
  --project my-house --out /tmp/c11.json
cmp /tmp/c11.json projects/my-house/design/replay/reports/c11.json
```

The other studies take no `--previous`. `FEASIBILITY.txt` is the output of `house-ai study feasibility` on the targets with every export as a `--precedent` and `--project my-house`.

| File | What it is |
|---|---|
| `export_study.py` | Reads one study with that study's own code and writes its study export. Usable for a new study. |
| `mapping_c11.yaml` | Which target each C11 room answers to. Written for this replay, not by C11's author. |
| `exports/<id>.json` | The study export of each study option (`StudyExport`). |
| `reports/<id>.json` | The judge's report on it (`StudyReport`). |
| `RESULTS.md` | Generated: what was measured, and every row that did not pass. |
| `FEASIBILITY.txt` | Generated: the feasibility sheet of `../targets.yaml`, with every export as a study on record. |

## The limits used

**Updated 2026-12-06.** `../targets.yaml` was brought up to the owner's statements of 2026-12-05 (stmt-040 to stmt-055) before C14 was drawn, and this replay was run again. The pantry, the road-level WC and the main floor's wet cluster are `required: false`; the guest WC at the front door is a new required line, so C11, which has none, now fails `space.guest-wc.present` (11 FAIL, before 10). That row is against a limit written after C11. The statements stmt-030 and stmt-031 are on `main` now. C13 and C14 are not in this replay: their exports are `study.json` in their own folders.

**Updated 2026-12-07.** `../targets.yaml` was brought up to the owner's answers of 2026-12-07 (stmt-059 to stmt-066) before C15 was drawn, and this replay was run again. New: a limit on the ground under the building (at most 230 m², stmt-060), which every study in this replay fails (237 to 307 m²); a required wudu room of its own (stmt-063), which C11 fails because its wudu place is one compartment of the wet cluster and answers to that line; the pantry is required again (stmt-064), which C11 passes. The guest room's lower limit is 16 m² (stmt-061); C11's room is over the upper limit, as before. C11 now has 13 FAIL (before 11). All of these rows are against limits written after the studies. C15's export is `study.json` in its own folder.

`../targets.yaml`. **Every line in it is an agent's inference or assumption**; the owner has confirmed none of them as written there, and every report says so ("0 confirmed by the owner"). On 2026-12-05 the owner accepted, in chat, the agent's two readings that `targets.yaml` names (tracker DEC-17); that answer is not a recorded statement yet.

The two site limits, and what they rest on:

- Floor area at most 440 m². `targets.yaml` cites stmt-031 ("about 430 m²"); 440 is the agent's reading of "about".
- Lawn at least 110 m². `targets.yaml` cites stmt-031 ("about 110–120 m²"); 110 is its low end.

**stmt-030 and stmt-031 are not on this branch.** They were recorded on 2026-12-05 in the main checkout by the session that designs the house, and that work is not committed yet. The newest statement here is stmt-029. So for the four lines that cite them (both site limits, the master bedroom, the grandparents' room) a reader of this branch cannot check the owner's words. The lines are marked `inference`, not the owner's, and `study check --project my-house` does not treat them as the owner's.

Also in `targets.yaml`, as the agent's assumptions:

- The parcel polygon: the boundary of the stored site model in the studies' plan frame, 600.0 m². Every stored study draws exactly this parcel (`export.parcel` passes on all seven).
- Where wall faces lie, 0.05 to 0.225 m inside the grid lines: taken from C11, the only study that draws wall faces, so C11 meeting the bounds shows nothing about C11.

## What the replay shows

Numbers are the judge's, taken from the polygons of each study.

| Study | Finding, and whose it is | Judge's check | Measured | Result |
|---|---|---|---|---|
| C08-1, C08-2, C08-3 | Owner (stmt-023, rule 4.7): too big, 525–553 m² gross | `site.gross_floor_area_m2` | 525.0, 523.85, 553.43 m² | FAIL |
| C08-1, C08-2, C08-3 | Owner (rule 4.7): east lawn only 35–43 m² | `site.lawn_m2` | 35.46, 42.62, 35.46 m² | FAIL |
| C08-1, C08-2, C08-3 | Owner (rule 4.7): the SE garden terrace and path crossed the boundary | `export.inside_parcel` | `t-low` and `walk-s`: 4.23, 2.20, 4.23 m² outside | FAIL |
| C08-1, C08-2, C08-3 | Owner (rule 4.7): about 50% ground coverage | measured, no limit | cover 296, 288, 307 m² (49%, 48%, 51%) | no check: the owner gave no number |
| C10 | None at the time. The C10 review passed C10 on rules 4.4 to 4.7 ("151 m² garden; 459 m² gross", `reviews/c10-expert-review-2026-11-22/07-rooms-and-owner-rules.md`), and no owner statement rejects C10 for size. It FAILs only against the limits of stmt-031, written after it | `site.gross_floor_area_m2`, `site.lawn_m2` | 459.16 m², 73.4 m² | FAIL, FAIL |
| C11 | `targets.yaml` cites stmt-030 (not on this branch): "a little bit too big … a small garden" | `site.gross_floor_area_m2`, `site.lawn_m2` | 510.29 m², 55.35 m² | FAIL, FAIL |
| C11 | Output-quality audit: the review round grew the house, 459 → 510 m², lawn 74 → 57 m² | `growth.*` against C10 | floor 459.16 → 510.29 m²; built and paved 364.12 → 412.36 m²; rooms 24 → 29; cut 228 → 397 m³ (author's number); lawn 73.4 → 55.35 m² | 5 FAIL; `growth.retaining_wall_m` and `growth.removed` not checked (Notes) |
| C11 | Output-quality audit: stores and plant far above the program | `program.unlisted` | `tanks`, `bulk`, `store-s`, `gwalk` answer to no target | FAIL |
| C11 | `targets.yaml` cites stmt-031 (not on this branch): bedrooms of "about 22 m²" | `space.master.area`, `space.grandparents.area` | 29.52, 29.86 m² to the grid lines | FAIL, FAIL |

C09-1 and C09-2 were not rejected by the owner for size. The judge fails them too: floor 451.8 and 463.02 m², lawn 109.08 m² (0.92 m² under the limit).

How the judge's numbers differ from the numbers in the studies and reviews:

- **Floor area is to the grid lines** the studies draw their rooms on (wall centre lines inside, the footprint line outside). The C11 review measured 552 m² to the outer wall faces; the judge's 510.29 m² is the sum of C11's own room outlines.
- **C11's lawn is 55.35 m², not the study's 57.** C11 draws a lawn of 61.11 m²; 5.76 m² of it lies under the balcony `balc-e`, and the judge counts lawn only where nothing is built over it. C10 is the same: it draws 74.36 m² and 0.96 m² lies under its `balc-e`, so 73.4 m² counts.
- **C10's garden path `path-s` (11.4 m²) is counted as planted ground**, not paving, because C10's own engine defines the kind `path` as "natural ground, untouched". Counted as paving it would add 11.4 m² to C10's built-and-paved area and make C11's growth in that row smaller by as much.

## What the judge cannot check yet

Each row of "Rejected designs" in `OWNER_DESIGN_RULES.md`, and where it stands:

| Rejected | Main reasons | Checked here? | Tracked by |
|---|---|---|---|
| Codex C01–C03 | Kitchen without a south terrace; voids and little hallways; south and east frontage wasted; unreasonable digging | No. Needs doors, façade use and a digging limit. Their folders use another format and were not exported. | ISS-69 (kitchen terrace, façade use, digging); ISS-75 (voids and little hallways) |
| Claude C04-A | No indoor garage-to-lift route; stair not reaching the road level and hidden in a corner; living room too open with no cozy corner; narrow workshop; odd store; overlapping labels | No. Routes and the stair need ISS-69's checks; a living room with no cozy corner, a narrow workshop, an odd store and overlapping labels need checks no stage has planned. | ISS-69 (routes, stair); ISS-75 (cozy corner, workshop, store, labels) |
| Claude C05 A, B, C | Kitchen on the west court side with no south terrace; living room reached only through kitchen and dining; house narrow towards the east | No, and it cannot be replayed: the files were deleted. The same reasons need doors, orientation and routes on a new study. | ISS-69 |
| Claude C08-1, 2, 3 | Too big; small lawn; terrace and path over the boundary; about 50 % ground coverage | **Partly.** Size, lawn and the boundary, see above. Ground coverage is measured with no limit (the owner gave no number), and the lower floor's east extent (u 21.6–22.2) is not checked. | ISS-69 (east extent); ISS-75 (a ground-coverage limit needs the owner's number) |
| Gemini C07 (final A, B, C) | "Robotic, unfinished, childish" | No. A judgement; no measure that stands for it is defined or planned. | ISS-75 |
| Gemini C07 (first draft) | Reused C06's floor plates and room arrangement | No. Needs a comparison of one study's plates with another's. | ISS-69 |

Also not checked in any study: every engineering matter the C10 and C11 reviews raised (support, guards, route continuity, drainage), and whether the house keeps out of the 1 m setbacks (the site record's setback envelope; ISS-69).

## Notes for a reader who checks this

- **C12 is not replayed.** Its folder was uncommitted in the main checkout when this stage was written. `replay.py` lists it and will export it once the folder and a `mapping_c12.yaml` exist here.
- **Rooms were mapped for C11 only.** C08, C09 and C10 have no mapping. Each of their reports has one "not checked" row per required target (20 since 2026-12-06, when the owner's statements of 5 December took three rooms off the list and added the guest WC; 22 before) and says "Rooms: not compared with the targets" in its result line. That is the judge reporting a gap, not a pass. Mapping them is tracked as ISS-76.
- **Each report names the export it judged** by the SHA-256 of its content (`export_sha256`, and `previous_sha256` for C11), so a reader can tell which file a result belongs to. It is the hash of the export as the judge reads it, not of the file's bytes, so `shasum` gives another value. Recompute it with:

  ```bash
  .venv/bin/python -c "import sys; from pathlib import Path; from house_ai.domain.study import StudyExport; print(StudyExport.model_validate_json(Path(sys.argv[1]).read_text()).digest())" projects/my-house/design/replay/exports/c11.json
  ```
- **Clear floor exists only in C11's code.** The earlier studies drew no wall thickness, so `export.clear_inside_grid` and `export.clear_floor` are "not checked" for them. In C11 every room's clear polygon lies 0.05 to 0.225 m inside its grid outline, so each clear size is judged on the polygon as drawn.
- **No limit on halls and stairs.** The owner gave no number, so every report has a "not checked" row with the floor each study labels as hall, stair, lift or riser shaft (27.3% in C11, 31.6 to 34.7% in the others).
- **The room sizes are judged to the grid lines where `targets.yaml` says `area_basis: grid`** (garage, master bedroom, grandparents' room, boys' and girls' rooms). The rules do not say whether those sizes are clear floor. On clear floor C11's children's rooms are shapes of 8 and 7 corners (19.0 and 18.48 m²) that span at most 4.14 × 4.59 m and 4.05 × 4.59 m, and would fail "4.3 × 4.8 m". The owner accepted the grid-line reading in chat (DEC-17); it is not a recorded statement yet (`targets.yaml`, question 1).
- **Digging and wall length are taken from each study's own `checks.json`**, and the judge labels them `inferred` and does not re-measure them. Cut is the study's own number. Retaining-wall length is this replay's sum of the walls the study lists as 1.0 m high or more (`export_study.py`): 77.3 m for C11, where the C11 review counts 158 m of walls. C10's `checks.json` lists no site walls, so C10's export reports no wall length and C11's `growth.retaining_wall_m` row is "not checked".
- **`growth.removed` on C11** names the five places of C10's export that C11's lacks: `gs-court`, `gs-lawn`, `gstair`, `mlob` and `path-s`. The row is "not checked" by design: only the drawings can say whether a place was taken out of the design or only out of the export. C11 is a new study after the C10 review, not a fix round of C10: it draws outdoor stairs (`rs-*`, `ls-*`, `cs-*`), a garden walk (`walk-*`) and a lobby (`wlob`) under other ids, and whether each of the five is one of them is for a reader of the drawings.
- **The "unlisted" rooms of C11** are rooms for which this first targets file has no line. Whether the owner wants them is for the owner to say.
- **C11 notes a cistern and a garden store under the garden terrace `t-low` and draws no room for them.** The export holds what the study draws, so that floor is in none of the judge's numbers.
- **The feasibility sheet finds no conflict by sums and says "UNPROVEN".** With every room at its smallest and the least circulation any stored study reached, the floor needs about 418 of the 440 m² allowed (the rooms alone 304 m²), and no stored study meets the floor and lawn limits together. The sheet cannot show *why* C12 stopped at 468 m²: that came from how the rooms line up along the south front (C12 `HANDOFF.md`), which this arithmetic does not model.
