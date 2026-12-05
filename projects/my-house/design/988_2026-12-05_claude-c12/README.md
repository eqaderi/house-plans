# Claude C12: C11 made lighter (510 → 468 m²), lawn 55 → 105 m²

The owner liked C11 and said it was "a little bit too big" with "a small garden", and asked for plans that are more logical (stmt-030). The owner then accepted the agent's recommendations (stmt-031): a house of about 430 m² with a lawn of about 110–120 m², the master and grandparents' rooms at about 22 m², an upper lawn level with the lounge, and five quality steps (`OWNER_DESIGN_RULES.md` rules 8.6–8.10).

C12 is one revised design, not options. It is an exploratory concept: nothing is stored in `ProjectStore`, the site is still `SITE_NEEDS_CONFIRMATION`, and nothing is engineered, permit-ready or code-checked.

Open `index.html`. The 3D model alone is `3d.html`. To continue this design in a new session, start with [`HANDOFF.md`](HANDOFF.md).

## Result against the targets

| Target (stmt-031) | C11 | C12 | Status |
|---|---|---|---|
| Lawn about 110–120 m² | 55 m² | 105 m² (upper 24 + main 79 + a 2 m² planting bed) | measured, **not met** |
| House about 430 m² | 510 m² | 468 m² | measured, **not met** |
| Master and grandparents about 22 m² (grid) | 29.5 / 29.9 m² | 22.4 / 22.7 m² | measured, met |
| Grass without a step from the lounge | none | upper lawn at 1669.98 | measured, met |

Lawn is counted strictly: grass on real ground with nothing built over it (C11's lawn polygon was 61 m², 6 m² of it under a balcony). Both targets were the agent's estimates, accepted by the owner, and both were too high.

The house cannot reach 430 m² under the present rules. The kitchen, the dining table for 8 and the 5 m wide living room (rules 1.5 and 3.3) stand in a row on the south front and need 13.6 m of it, and the entry with the front door 2.4 m more; rule 4.2 puts the lower floor under them; the stair and lift (rule 5.2) and the 55–60 m² garage (rule 5.5) are fixed. The choices are decisions 1 to 3 on the page. Decision 3 is a cost of C12: the recess in the north-east corner takes winter morning sun from the two north bedrooms (estimated 3.4 h → 0–0.6 h at their garden doors on 21 December, flat horizon).

## What changed from C11

- **Under the garage:** the water-tank room (17 m²) and the bulk store (11 m²) are gone. The hill stays, and the garage slab spans between foundation walls. Digging 397 → 336 m³ (inferred). Pile wall on the north boundary 16.0 → 12.0 m.
- **Bedrooms:** the east wall of the master bedroom and the grandparents' room moves from u 18.0 to u 16.6.
- **Garden:** slab terrace 30 → 10 m²; a new upper lawn at the lounge level; the main lawn runs to an east garden wall where C11 had a bank; the lawn stair runs along the wall between the lawns and lands in the wide part of the main lawn. Garden and site walls of 1 m or more: 77 → 93 m. Fill 51 → 138 m³.
- **Balconies:** east balcony 1.60 → 2.15 m deep, in front of the living room's door only (19 → 10 m²); master balcony 2.10 m deep in the north-east recess.
- **Daily life:** drying line on the upper lawn; water tanks and booster in the lower store; a paved 1.2 m path between the grandparents' terrace and the garden terrace.
- **Not changed:** road level, garage, stair and lift, kitchen, dining, living room, halls, children's rooms, lounge, laundry, arrival court and its stairs.

## Review

Two independent reviewer agents checked the first C12 draft (a house designer's read, and an audit of the checks and wording). Their findings and what changed are listed under "Review" in `index.html`. The 28 specialists who reviewed C11 have not reviewed C12.

## Specification

[`../989_2026-11-22_claude-c11/SPECIFICATION.md`](../989_2026-11-22_claude-c11/SPECIFICATION.md) still applies, with these changes. All figures are concept targets and `assumption`.

- **North pile wall (GEO-01):** runs N1–N3 (u 0–6.2) are not needed. A return `PW-W` of secant piles (u 6.2, v 0.4–2.6) holds the hill on the west side of the stair pit. The garage's north and west walls stand on stepped strip footings about 0.9 m below the natural ground.
- **Void under the garage:** 28 m², up to 3.8 m high, closed on four sides, vented on two faces with 3 mm mesh, access hatch from the porch side, a drain at the low point; 100 mm insulation under the garage slab over the void as well. Tie beams `GB-2.8` and `GB-4.3` join the shallow west foundations to the main floor's walls. The west face of the stair pit is cut with a temporary batter or the pile return, and backfilled before the garage slab is cast.
- **Water tanks:** two slim 1.5 m³ tanks (0.7 × 1.15 × 1.9 m) on the boys' wall and the booster on the earth wall of the lower store, on the ground slab, with a 100 mm kerb at the door and a floor gully. Pump on anti-vibration mounts. Filling pipe from the road in riser SH-K.
- **Garden walls (new):** `GW-22` between the lawns (2.4 m seen), `GW-E` on the east side (up to 2.2 m seen, 0.4 m inside the buildable envelope, 1.4 m from the boundary) and the north lawn walls (up to 2.1 m seen, 0.5 m from the boundary): drained RC or reinforced masonry on footings below the natural ground, heel drain, weep pipes, a 1.1 m guard on top. To be designed by an engineer after boreholes. Whether a wall of this height may stand 1 m from the east boundary is unknown.
- **Lawns:** raised with selected soil dug on the site, compacted in layers, 300 mm of topsoil. Slot drain behind each wall; heel drains piped to the outfall, never weeping onto a neighbour; overflow to the level spreader (WAT-07). The grandparents' terrace and the path lie on up to 2 m of fill: flexible pavers on a geogrid base, not a rigid slab.
- **Cistern (WAT-07):** under the garden terrace, about 9 m³, with a 3 m² garden store at its south end (door from the lawn).
- **Trees (LND-04):** three medium deciduous trees on the main lawn where little or no soil is added, 2 m or more from the east wall.

## Files

| File | What it is |
|---|---|
| `design.py` | the geometry and the structure |
| `engine.py`, `structure.py`, `model3d.py`, `sitemap.py`, `shots.py`, `viewer_template.html` | copied from C11; only the trees on the lawn and captions changed |
| `checks.py`, `checks.json` | the owner's rules, the 22 checks of C10's review, and the quality steps (`land_use_items`, `quality`, `walkthroughs`, `step_free`, `paved_route_width`, `winter_sun`) |
| `compare.py`, `c11_dump.py` | the C11 ↔ C12 comparison (rule 8.5); C11 is read with its own code in a separate process |
| `report.py`, `report_text.py` | `index.html` |
| `drawings/`, `views/`, `compare/` | generated output |

Rebuild from the repository root: `.venv/bin/python projects/my-house/design/988_2026-12-05_claude-c12/build.py` (`--plans-only` skips the site plan, the 3D stills and the page).
