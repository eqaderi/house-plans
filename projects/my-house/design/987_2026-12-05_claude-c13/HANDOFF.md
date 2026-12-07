# C13 handoff: start here to talk about the house

**Superseded on 2026-12-06 by C14** ([`../986_2026-12-06_claude-c14/HANDOFF.md`](../986_2026-12-06_claude-c14/HANDOFF.md)): the owner reviewed C13 (stmt-056) and C14 works that review in. Start from C14's handoff. C13 was committed on 2026-12-05; `study.json` and `mapping.yaml` in this folder were added on 2026-12-06 so that C14 can be judged against C13.

Written 2026-12-05 at the end of the session that made C13, for a new session that continues the house design with the owner. Everything below is in files.

## Read these first, in this order

1. `docs/AGENT_CONTRACT.md` (project rules).
2. `projects/my-house/design/OWNER_DESIGN_RULES.md` (the owner's binding rules; new from this session: 1.5 and 1.6, 5.3 to 5.5 additions, 6.1 additions, 6.9 to 6.13).
3. This file.
4. [README.md](README.md) (what C13 is, the rooms with water, what it costs).
5. `index.html` in this folder (the page the owner sees; decisions are at the end).
6. [`../988_2026-12-05_claude-c12/HANDOFF.md`](../988_2026-12-05_claude-c12/HANDOFF.md), section "Why the east wall cannot move": it still holds.

The owner's words are stmt-030 to stmt-055 (`.venv/bin/house-ai statement list projects/my-house`). stmt-040 is the owner's dictated review of C13's main and lower floor and stmt-042 asks for fewer small rooms; read both in full.

## Where things stand

- The owner was being asked C12's four decisions one at a time. Before answering the first, the owner gave rule 6.9 (stmt-032) and asked for a new plan. C13 is that plan. It was changed in place four times on the owner's words (stmt-033 to stmt-039, the review stmt-040, and the small rooms taken out in stmt-042 and stmt-043).
- C13 passes its own checks: 67 pass, 0 fail, 2 targets not met (the same two as C12), 1 owner decision, 10 designer's judgement.
- The owner is answering the decisions one at a time. Record each new answer with `house-ai statement add`.
- Exploratory concept: nothing stored in `ProjectStore`, site still `SITE_NEEDS_CONFIRMATION`, nothing engineered. Nobody but the agent that drew C13 has reviewed it.
- Nothing is committed.

## What the owner has answered

- **Store** (stmt-033): the laundry stays its own room; the smaller lower-floor store is accepted.
- **Laundry** (stmt-041): it has a tap and no window; asked after the wider rule 6.9, the owner chose to leave it where it is with a fan to the outside.
- **Water tank** (stmt-034, stmt-035, rule 6.10): at garage level, where it can be fixed, swapped and maintained. Whether a tank is needed is still unknown (water main, F4).
- **Family WC window over the court stair** (stmt-036): accepted, frosted, opening inwards at the top, bars outside.
- **Grandparents' ensuite on the east wall** (stmt-037): kept, with the 20 m² bedroom.
- **Showers** (stmt-038): every shower needs a window too.
- **Entry, front door, guest WC** (stmt-039, stmt-040): accepted; "the WC is perfect there".
- **The review, stmt-040**, and what was done with each point:
  - Kitchen–dining opening closer to the south wall: done (`Door("kitchen", "dining", 9.4, 12.1, ...)`).
  - Stair beautiful, more open, a window, a chandelier: two north windows and one east window, no wall between the main floor's flights, a chandelier place. The lower floor's flight has no window (its wall is in the hill).
  - Main-floor shower too thin; then "remove that shower altogether": removed.
  - Wudu needs a window on the north side: the wudu took the shower's strip. It was taken out again one answer later (stmt-043).
  - Why the two balconies are not joined: answered; the owner chose to leave them apart (stmt-048).
  - Lift no bigger than it needs to be: the owner first kept the stretcher-sized shaft (stmt-047), then asked for a standard lift (stmt-054); done.
  - Lower WC and shower too tight (0.88 m and 0.92 m wide), wash room without a window, "every place with water running": one family bathroom (`lav`, 1.9 m wide, 11.9 m² clear) with two windows.
  - Showers: half wall, bench, valves: drawn in the family bathroom and the master ensuite (rule 6.11).
  - Grandparents' room may get another use: it is the guest room (stmt-049, stmt-050); no second version is drawn.

- **Too many small rooms** (stmt-042, stmt-043, rule 6.13): the owner asked whether all the toilets, bathrooms, pantries and laundries are needed. The agent named three that could go (the wudu room with its lobby, the pantry, the road-level WC + shower) and asked which; the owner answered "yes". The agent read that as all three and took them out: 465 → 446 m². **The owner has not yet confirmed that reading or seen the result.** The owner also found the lift "very big"; it is now a standard lift (stmt-054).
- **Size** (stmt-044): 446 m² accepted (445 m² after the smaller lift), after the small rooms came out. The 430 m² target stays reported as not met; no more cuts without the owner's word.
- **Garden walls** (stmt-045): the three walls and the 105 m² lawn are kept; the soft bank (about 78 m²) was not chosen. Whether the walls may stand that close to the boundaries is unknown.
- **Winter sun** (stmt-046): the 1.4 m recess is kept.
- **Lift** (stmt-047, then stmt-054): a standard home lift, shaft 1.80 × 1.89 m inside (`LIFT_N = 5.25`), car about 1.1 × 1.4 m; the strip it freed went to the master ensuite and the guest room's dressing room (`REASONED`).
- **Balconies** (stmt-048): the east balcony and the master balcony stay apart.
- **Grandparents' room** (stmt-049, stmt-050): probably no grandparent will live there. It is labelled "Guest room", keeps its ensuite (the lower floor's second bathroom), and becomes a library or a playroom with furniture only. Code ids (`guest`, `gens`, `gwalk`, `pad-g`) and some check texts still say grandparents'.

## The decisions waiting for the owner

Full text with numbers: `index.html`, "Your decisions". Ask them one at a time, in this order.


Every decision new in C13 is answered. Only C11's Q1–Q15 remain on the page. The earth-holding walls are separated from the house (stmt-055). The main hall is accepted (stmt-052); the plant room stays on the road level's south front (stmt-053). Privacy along the garden walk is answered: leave it, curtains or blinds (stmt-051).

## Why each room with water stands where it does (so nobody tries again without a reason)

- **Main floor (guest WC).** The old wet cluster lay under the garage against the hill; its only outside wall is the north wall at v 1.1, 4 m north of the hall, where the ground is 0.4–0.7 m above the floor (u 5.4–6.6). A shower and then a wudu room were drawn there and taken out again (stmt-040, stmt-043). The main floor's other outside walls are the south front (entry, kitchen, dining, living), the east (living, master) and the north from the stair eastwards (stair, master suite). The entry's south end is the only place a hall-side WC reaches a façade without taking kitchen or living frontage.
- **Lower floor, family bathroom.** The service wing (u 4.6–8.2) is buried on the west. Its only outside wall is 2.2 m of south wall at u 4.6–6.8 (1.9 m clear), and the court stair outside is 1.2–1.9 m above the floor there, so only high windows fit. The hall touches the wing only at u 8.2, v 7.3–10.95, so the way to that corner is 5 m long and lies inside the bathroom. Two rooms side by side on that wall are 0.9 m wide each: the owner rejected that. The children's rooms (rule 6.8, 4.3 m each on the structural grid) and the loggia take the rest of the south front.
- **Lower floor, grandparents.** The north wall is against the pile wall; the ground outside is above head height west of u 13.5. The only outside wall is the east wall (v 1.1–6.2). The ensuite takes its south part, so the bedroom keeps the north part, which gets the winter sun.
- **Stair.** Ground at the north wall is 1673.7 (u 7.0) to 1672.8 (u 9.3): at or below the main floor (1673.60). So the north wall takes windows from about 1674.1 up; the lower half-landing (1671.80) is below the ground. At road level the east wall faces the green roof.

## What C13 changed in C12, in code terms

All in `design.py` unless noted.

- Constants `ENS_W`, `LAU_W`. `UNDUG` is the whole ground under the garage north of the main hall.
- Main: `wc-m` is `R(2.0, 11.2, 4.4, 13.0)`; `entry` ends at v 11.2; no `sh-m`, `wudu`, `wlob`, `pantry`; two `LARDER` cupboards (furniture); the island moved 0.25 m west; no spine wall between the flights.
- Lower: `guest`, `gens`, `gwalk` re-cut; `lav` is the family bathroom (neck + the whole strip to the south wall); no `sh-l`, `wc-l`; `laundry` is `R(LAU_W, 7.3, 8.2, 9.8)`; `store-s` behind it. Road: no `wc-r` (terrace `roof-wc` in its place, a south window in `hall-r`); the workbench is shorter, a `TANK` fixture marks the tank's place, and the stair has its upper north window and its east window.
- Windows carry `sill=` and `head=` (`engine.Win`); `model3d.py` draws them at those heights. Structure: `LW-6.8P`, `LW-6.8`, `LB-6.8`, `GB-4.3`, `GP-4.3`, `GB-7.3`, `GF-N`, `MW-4.4`, `MB-11.6S`, `RB-11.6`, `MB-1.1S`, `RB-1.1S`, `RB-9.4S`; pile walls `PW-W` (extended), `PW-L7`, `PW-L4` round the lower floor's west side (stmt-055), drawn on the lower plan only (`structure.elements_on_level`).
- `TAP_ROOMS`: rooms that are not bathrooms but have a tap (kitchen, lounge, laundry).
- `checks.py`: check 1.5 measures the larder cupboards instead of a pantry; check 6.9 (every room of kind `wet`), 6.9b (`TAP_ROOMS`; the laundry is accepted without a window, stmt-041), 6.10, `TOILET_NAMES`; check §7.12 uses each window's sill; baseline is C12 (`extras["c12"]`, read by `c12_dump.py`); `REASONED` lists the rooms that grew.

Rebuild: `.venv/bin/python projects/my-house/design/987_2026-12-05_claude-c13/build.py` (about 60 s on a quiet machine; the 3D stills need headless Chrome and time out when the machine is busy).

## Known weaknesses of C13 that are not fixed

- Everything in C12's list, except the grandparents' beds and part of their winter sun.
- The costs in README.md, "What it costs", and the list under "Review" on the page.
- Not reviewed by anyone else.

## If the owner asks for a next design (C14)

- Folder `986_<YYYY-MM-DD>_<tool>-c14`, added to the top of the table in `design/README.md`.
- Start from this folder's code. Keep checks 6.9, 6.9b and 6.10. Apply rules 8.6–8.10.
- Record new owner words with `house-ai statement add` and add them to `OWNER_DESIGN_RULES.md`.

## Prompt to start the house session

> Read `projects/my-house/design/987_2026-12-05_claude-c13/HANDOFF.md` and the files it lists. I want to talk about the C13 house design. Show me the open decisions in plain words, one at a time, and record my answers.
