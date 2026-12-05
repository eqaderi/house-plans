# Replay: the judge on the stored design studies

Stage S13 (ADR 0036). This folder runs `house-ai study check` on the design studies that are already stored, to show that the judge fails each one for the reasons the owner rejected it.

Nothing here is a design. Nothing is stored in the project record. The studies are exploratory, and the judge covers **size, garden, rooms and growth only**: it says nothing about structure, ground, guards or routes (tracker ISS-69).

## Run it again

From the repository root:

```bash
.venv/bin/python projects/my-house/design/replay/replay.py
```

It rewrites `exports/`, `reports/`, [RESULTS.md](RESULTS.md) and [FEASIBILITY.txt](FEASIBILITY.txt). A second run must change no file.

| File | What it is |
|---|---|
| `export_study.py` | Reads one study with that study's own code and writes its study export. Usable for a new study. |
| `mapping_c11.yaml` | Which target each C11 room answers to. Written for this replay, not by C11's author. |
| `exports/<id>.json` | The study export of each study option (`StudyExport`). |
| `reports/<id>.json` | The judge's report on it (`StudyReport`). |
| `RESULTS.md` | Generated: what was measured, and every row that did not pass. |
| `FEASIBILITY.txt` | Generated: the feasibility sheet of `../targets.yaml`, with every export as a study on record. |

## The limits used

`../targets.yaml`. **Every line in it is an agent's inference** from `OWNER_DESIGN_RULES.md` and the owner's statements; the owner has confirmed none of them as written there. The two site limits:

- Floor area at most 440 m². The owner accepted "about 430 m²" (stmt-031); 440 is the agent's reading of "about".
- Lawn at least 110 m². The owner accepted "about 110–120 m²" (stmt-031).

## What the replay shows

Numbers are the judge's, taken from the polygons of each study. "Recorded" is what the rules file or the reviews said at the time.

| Study | Owner's or reviewers' finding | Judge's check | Measured | Result |
|---|---|---|---|---|
| C08-1, C08-2, C08-3 | Too big: 525–553 m² gross (rule 4.7, stmt-023) | `site.gross_floor_area_m2` | 525.0, 523.85, 553.43 m² | FAIL |
| C08-1, C08-2, C08-3 | East lawn only 35–43 m² | `site.lawn_m2` | 35.46, 42.62, 35.46 m² | FAIL |
| C08-1, C08-2, C08-3 | The SE garden terrace and path crossed the boundary | `export.inside_parcel` | `t-low` and `walk-s`: 4.23, 2.20, 4.23 m² outside | FAIL |
| C08-1, C08-2, C08-3 | About 50% ground coverage | measured, no limit | cover 296, 288, 307 m² (49%, 48%, 51%) | no check: the owner gave no number |
| C10 | Floor 459 m², lawn 74 m² (C10 review) | `site.gross_floor_area_m2`, `site.lawn_m2` | 459.16 m², 73.4 m² | FAIL, FAIL |
| C11 | "A little bit too big … a small garden" (stmt-030) | `site.gross_floor_area_m2`, `site.lawn_m2` | 510.29 m², 55.35 m² | FAIL, FAIL |
| C11 | The review round grew the house: 459 → 510 m², lawn 74 → 57 m², digging up 74% | `growth.*` against C10 | floor 459.16 → 510.29 m²; built and paved 364.12 → 412.36 m²; rooms 24 → 29; cut 228 → 397 m³ (author's number); lawn 73.4 → 55.35 m² | 5 FAIL |
| C11 | Stores and plant far above the program | `program.unlisted` | `tanks`, `bulk`, `store-s`, `gwalk` answer to no target | FAIL |
| C11 | Bedrooms too large for "about 22 m²" (stmt-031) | `space.master.area`, `space.grandparents.area` | 29.52, 29.86 m² to the grid lines | FAIL, FAIL |

C09-1 and C09-2 were not rejected by the owner for size. The judge fails them too: floor 451.8 and 463.02 m², lawn 109.08 m² (0.92 m² under the limit).

## What the judge cannot check yet

Each row of "Rejected designs" in `OWNER_DESIGN_RULES.md`, and where it stands:

| Rejected | Main reasons | Checked here? |
|---|---|---|
| Codex C01–C03 | Kitchen without a south terrace; voids and little hallways; frontage wasted; unreasonable digging | No. Needs doors, façade use and a digging limit (ISS-69). Their folders use another format and were not exported. |
| Claude C04-A | No indoor garage-to-lift route; hidden stair; no cozy corner; narrow workshop; odd store; overlapping labels | No. Needs routes and sightlines (ISS-69). |
| Claude C05 A, B, C | Kitchen on the west court; living room reached only through kitchen and dining | No. The files were deleted. |
| Claude C08-1, 2, 3 | Too big; small lawn; terrace and path over the boundary | **Yes**, see above. The lower floor's east extent (u 21.6–22.2) is not checked. |
| Gemini C07 | "Robotic, unfinished, childish" | No. A judgement; numbers for it are part of ISS-69. |
| Gemini C07, first draft | Reused C06's floor plates | No. |

Also not checked in any study: every engineering matter the C10 and C11 reviews raised (support, guards, route continuity, drainage).

## Notes for a reader who checks this

- **C12 is not replayed.** Its folder was uncommitted in the main checkout when this stage was written. `replay.py` lists it and will export it once the folder and a `mapping_c12.yaml` exist here.
- **Rooms were mapped for C11 only.** C08, C09 and C10 have no mapping, so their room checks show "not checked". That is the judge reporting a gap, not a pass.
- **Clear floor exists only in C11's code.** The earlier studies drew no wall thickness, so `export.clear_inside_grid` is "not checked" for them.
- **Digging and wall length are the author's numbers**, read from each study's own `checks.json`. The judge labels them `inferred` and does not re-measure them.
- **The "unlisted" rooms of C11** are rooms for which this first targets file has no line. Whether the owner wants them is for the owner to say.
- **The feasibility sheet finds no conflict by sums and says "UNPROVEN".** With every room at its smallest and the least circulation any stored study reached, the rooms need about 416 of the 440 m² allowed, and no stored study meets the floor and lawn limits together. The sheet cannot show *why* C12 stopped at 468 m²: that came from how the rooms line up along the south front (C12 `HANDOFF.md`), which this arithmetic does not model.
