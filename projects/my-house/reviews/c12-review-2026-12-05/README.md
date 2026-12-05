# C12 review, 2026-12-05: what two reviewers found and what was done

Two independent reviewer agents checked the first draft of C12 (`projects/my-house/design/988_2026-12-05_claude-c12/`). Their reports are kept as written:

- [01-house-designer.md](01-house-designer.md): a designer's read of the changed parts.
- [02-check-and-wording-audit.md](02-check-and-wording-audit.md): can the checks fail, do the numbers and words hold.

The 28 specialists who reviewed C11 have not reviewed C12. Concept stage only: nothing is engineered, permit-ready or code-checked.

## What was done with each finding

Status: **fixed** (changed in `design.py` or `checks.py` and rebuilt), **disclosed** (left as it is, stated on the page as the owner's decision), **open** (not done).

| Finding | Status | What changed |
|---|---|---|
| Size check could never fail (audit 1) | fixed | New status `MISS` ("TARGET NOT MET"); the page says the 430 m² was the agent's estimate; the 13.6 m + 2.4 m split is stated; no single option reaches 430 |
| Lawn counted generously (audit 2) | fixed | `land_use_items` counts lawn only where nothing hard lies on it or hangs over it; threshold 110; result 105 m², a miss; C11 by the same count 55 m² |
| Lawn in the north strip, 0.5 m from the boundary (audit 2) | disclosed | Decision 2 on the page; 7 m² |
| Title "garden twice the size" (audit 3) | fixed | Title gives the numbers; planted ground 91 → 105 m² is stated |
| Wheelchair path 0.6 m wide beside a column (designer 2, audit 4) | fixed | Straight path 1.2 m wide; new check `paved_route_width`; paved-only route in `step_free` |
| "Nothing added" was selective (audit 5) | fixed | Check renamed "editor's pass"; lists new paving, wall length 77 → 93 m, fill 51 → 138 m³ |
| Walk-throughs do not discriminate (audit 6) | disclosed | Labelled "the limits are mine"; the washing walk now needs a step-free route to the drying line; walks still start in the middle of the room |
| Table fit passed only at 1.98 m (audit 7) | fixed | Master balcony and grandparents' terrace 2.1 m deep; test is 2.0 × 2.0 m net of columns |
| Limits fitted to C12 (audit 8) | fixed | Shower/WC split back to C11's; only the pantry has a stated exception |
| Lawn stair landed in the narrow south tip (designer 1) | fixed | Stair runs north along the wall between the lawns and lands in the wide part; costs about 3 m² of lawn |
| East balcony hung over the lawn (audit 2) | fixed | Balcony ends on the south façade line: 19 → 10 m² |
| Grandparents' room: armchairs in the way (designer 3) | fixed | One armchair in the nook by the door |
| Grandparents' beds 1.15 m apart (designer 3) | disclosed | Decision 4: give up the walk-in closet to get 1.75 m again |
| Winter sun lost in the two north bedrooms (designer 4) | disclosed | Measured by `winter_sun`: garden doors 3.4 → 0.6 h (master) and 0.0 h (grandparents) on 21 December, flat horizon; corner window added to the master; decision 3 offers a 0.7 m recess |
| Booster on the boys' wall; no kerb or gully (designer 5) | fixed | Tanks on the boys' wall, pump on the earth wall, kerb and gully noted |
| Void under the garage; no tie between foundations (designer 6) | fixed | Tie beams `GB-2.8`, `GB-4.3`; void described on the page and in the C12 README |
| Trees in 2 m of fill beside the east wall (designer 7) | fixed | Trees moved to where little soil is added, 2 m or more from the wall |
| East and north walls high and close to the boundaries (designer 7) | disclosed | Decision 2; heights and distances stated |
| Paving on 1.3–2.0 m of fill (designer 8) | disclosed | README: flexible pavers on a geogrid base, not a rigid slab |
| No garden store (designer 9) | fixed | 3 m² under the terrace's south end, door from the lawn; cistern about 9 m³ |
| Drying line beside the wall guard, no screen (designer 10) | fixed | Moved 1 m west, screen drawn |
| Nine checks typed `True` (audit 10) | open | Still "designer's judgement"; see the app audit in `docs/research/2026-12-05-output-quality-audit.md` |
| Halls, stair and lift 29% of the floor (audit 1) | disclosed | Decision 1 says the agent found nothing to cut there |

## Final measured state of C12 after the fix round

- Floor 468 m² (C11 510). Target about 430: not met.
- Lawn 105 m² (C11 55, same strict count). Target about 110–120: not met.
- Checks: 63 pass, 0 fail, 2 targets not met, 3 owner decisions, 9 designer's judgement.
