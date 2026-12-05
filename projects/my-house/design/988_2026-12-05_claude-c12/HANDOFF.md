# C12 handoff: start here to talk about the house

**Superseded on 2026-12-05 by C13** ([`../987_2026-12-05_claude-c13/HANDOFF.md`](../987_2026-12-05_claude-c13/HANDOFF.md)): the owner's rule 6.9 (stmt-032) says every toilet has a window to the outside, and C12 breaks it in three rooms. Start from C13's handoff. The section "Why the east wall cannot move" below still holds.

Written 2026-12-05 at the end of the session that made C12, for a new session that continues the house design with the owner. Everything below is in files; nothing depends on the old conversation.

## Read these first, in this order

1. `docs/AGENT_CONTRACT.md` (project rules).
2. `projects/my-house/design/OWNER_DESIGN_RULES.md` (the owner's binding rules; rules 4.7, 4.12, 6.8 and 8.6–8.10 are new from this session).
3. This file.
4. [README.md](README.md) (what C12 is, result table, changes to C11's specification).
5. `index.html` in this folder (the page the owner sees; decisions are at the end).
6. `projects/my-house/reviews/c12-review-2026-12-05/README.md` (what two reviewers found and what was done).

The owner's words are stmt-030 and stmt-031 (`.venv/bin/house-ai statement list projects/my-house`).

## Where things stand

- C12 is built and passes its own checks: 63 pass, 0 fail, **2 targets not met**, 3 owner decisions, 9 designer's judgement.
- House 468 m² (C11 510; target about 430, not met). Lawn 105 m² (C11 55 by the same strict count; target about 110–120, not met). Both targets were the agent's estimates, accepted by the owner in stmt-031, and both were too optimistic.
- The owner has seen a short summary of this. **The owner has not yet answered the four decisions below.** No further design work was asked for.
- Exploratory concept: nothing stored in `ProjectStore`, site still `SITE_NEEDS_CONFIRMATION`, nothing engineered.
- Nothing is committed. Uncommitted: this folder, `projects/my-house/reviews/c12-review-2026-12-05/`, `OWNER_DESIGN_RULES.md`, `design/README.md`, the project record (stmt-030, stmt-031), and `docs/research/2026-12-05-output-quality-audit.md`.

## The four decisions waiting for the owner

Full text with numbers: `index.html`, "Your decisions", items 1–4.

1. **Size.** Accept 468 m²? Agent's recommendation: yes. The only cut that also adds garden is a living room 4.4 m wide (breaks rule 3.3).
2. **Garden walls.** Walls of 2.4 m between the lawns, up to 2.2 m on the east (1.4 m from the boundary), up to 2.1 m on the north (0.5 m from the boundary). Recommendation: keep. With a soft bank on the east the lawn is about 78 m².
3. **Winter sun.** The 1.4 m recess that shrinks the two north bedrooms shades their east glass: on 21 December (flat horizon) the grandparents' garden door gets 0 h (C11 3.4 h), the master's 0.6 h. A 0.7 m recess keeps about 1.6 h, with bedrooms of about 26 m² and about 4 m² less lawn. Recommendation: keep 1.4 m unless the grandparents sit in their room on winter mornings.
4. **Grandparents' beds.** 1.15 m apart (C11 1.75 m). Giving the walk-in closet to the room restores 1.75 m. Recommendation: keep the closet unless one of them uses a wheelchair daily.

Decisions 5–10 on the page are older and unchanged (walk privacy, front door position, hall length, road-level plant room, earth-holding walls, C11's Q1–Q15).

## Why the east wall cannot move (so nobody tries again without a rule change)

The agent first promised to move the east wall about 2.6 m west. It cannot be done under the present rules. The reasoning, worked out in this session:

- The stair (u 6.8–9.4) and lift (u 9.4–11.4) are the owner's fixed core. The master bedroom is on the north side (rule 6.5), so its door needs a hall recess east of the lift (u 11.4–12.6). The living room therefore starts at u 12.6.
- The living room needs a clear 5 × 5 m square and about 34 m² (rule 3.3): 5.4 m on the grid, so it ends at u 18.0.
- Independently, the south front holds entry 2.4 + kitchen 5.0 + dining 3.2 + living 5.4 = 16.0 m from u 2.0, which also ends at u 18.0. Both limits coincide in C11.
- Rule 4.2 puts the lower floor's east edge at least as far east as the main floor's.
- Variants tried on paper and rejected: dining table turned east-west in front of the stair (needs 4.2 m, longer); entry moved into the porch notch at u 0–2 (hall grows to 33 m², dog-leg entry); living room as a bay projecting 1.15 m onto the south terrace (saves 1.4 m but leaves the terrace 2.0 m deep there and gives the same floor area); lift moved north of its place (changes the owner's core on three floors for 1.2 m); main floor oversailing the lower floor on columns (breaks rule 4.2).
- So the building footprint is fixed at about 234 m² unless the owner changes rule 3.3, 1.5, 6.5 or the core.

## What C12 changed in C11, in code terms

All in `design.py` unless noted. Frame: u = metres east (downhill), v = metres south.

- `UNDUG`: the polygon under the garage that is no longer dug; `road.suspended` includes it. Rooms `tanks` and `bulk` are gone. Elements `GF-N`, `MW-0F`, `GB-2.8`, `GB-4.3`, `PW-W`; `PW-N1..N3` removed.
- `EAST_N = 16.6`: east wall of `master` and `guest`. `balc-m` and `pad-g` sit in the recess (`BALC_M`).
- Garden: `t-low` (terrace, v 8.3–12.8), `pad-g`, `path-g`, `bed-l`, `lawn-up` (1669.98), `lawn` (1667.60) to `lawn_edge(v)` = 0.40 m inside the envelope's east edge; walls `GW-22`, `GW-E`; lawn stair `ls-top`, `ls-f1`, `ls-l1`, `ls-f2` along the east face of `GW-22`; `TREES`.
- `balc-e` ends at `BALC_S = 13.0`; columns `C-B/*` stand on `FW-20.25`.
- `checks.py`: `land_use_items`, `OWNER_LIMITS`, `REASONED`, `walkthroughs`, `quality`, `step_free`, `paved_route_width`, `winter_sun`; status `MISS`.
- `engine.py` is C11's with two changes: trees may stand on the terrace with id `lawn`, and `draw_level` also returns `crop_garden`.
- `compare.py` and `c11_dump.py` compare against C11, which is read with its own code in a separate process.

Rebuild: `.venv/bin/python projects/my-house/design/988_2026-12-05_claude-c12/build.py` (about 55 s; `--plans-only` skips site plan, 3D stills and the page).

## Known weaknesses of C12 that are not fixed

- Both targets missed (above).
- Winter sun in the two north bedrooms (decision 3).
- The court-to-garden walk still passes the two children's windows at floor level (decision 5).
- Halls, stair and lift are 136 m², 29% of the floor.
- The grandparents' terrace and the path lie on 1.3–2.0 m of fill.
- Road level: plant room and WC on the south front; 53 m² of hall, stair and lift serve the garage and one office.
- Nine rule checks are the designer's judgement, not measured. The walk-through limits are the agent's own.
- Not reviewed by the 28 specialists; two reviewers only.

## If the owner asks for a next design (C13)

- Folder `987_<YYYY-MM-DD>_<tool>-c13`, added to the top of the table in `design/README.md`.
- Start from this folder's code. Apply rules 8.6–8.10: limits first, garden first, walk-throughs, an editor's pass, tables fit.
- Do the feasibility arithmetic above before promising any size or garden number.
- Record new owner words with `house-ai statement add` and add them to `OWNER_DESIGN_RULES.md`.
- A fix round may not add rooms or raise floor area, built ground or digging without the owner's word (rule 8.9).

## Prompt to start the house session

> Read `projects/my-house/design/988_2026-12-05_claude-c12/HANDOFF.md` and the files it lists. I want to talk about the C12 house design. Start by showing me the four open decisions in plain words, one at a time, and record my answers.
