# C14 handoff: start here to talk about the house

**Superseded on 2026-12-07 by C15** ([`../985_2026-12-07_claude-c15/HANDOFF.md`](../985_2026-12-07_claude-c15/HANDOFF.md)): the owner answered C14's decisions (stmt-060 to stmt-066) and C15 was made from them. Start from C15's handoff. The section "Why the lawn did not grow" below still explains why the house cannot move.

Written 2026-12-06 at the end of the session that made C14, for a new session that continues the house design with the owner. Everything below is in files.

## Read these first, in this order

1. `docs/AGENT_CONTRACT.md` (project rules) and the `design-study` skill (`.agents/skills/design-study/SKILL.md`): a study is marked by the judge, not by its author.
2. `projects/my-house/design/OWNER_DESIGN_RULES.md` (the owner's binding rules; new on 2026-12-06: notes under 2.3, 4.3, 4.7, 5.3, 5.4, 7.4 and 7.5).
3. This file.
4. [README.md](README.md) (what C14 is, the judge's rows, what it costs).
5. `index.html` in this folder (the page the owner sees; the judge's result is first, the decisions are last).
6. `projects/my-house/reviews/c14-review-2026-12-06/README.md` (what two reviewers found and what was done).
7. [`../988_2026-12-05_claude-c12/HANDOFF.md`](../988_2026-12-05_claude-c12/HANDOFF.md), section "Why the east wall cannot move": it still holds, and it is the reason the lawn did not grow.

The owner's words are stmt-056 (the review of C13) and stmt-057 (quality of the plans, the logic and the 3D); read both in full (`.venv/bin/house-ai statement list projects/my-house`).

## The owner's review of C14, for C15 (stmt-058): read this before anything else

The owner read C14's page while its independent review was running and said (recorded in full as stmt-058; the notes are in `OWNER_DESIGN_RULES.md` under rules 4.7, 5.4 and 7.5):

1. **"Lawn" meant outdoor area.** *"By lawn I don't mean just the lawn (the grass). I just meant the outdoor area ... the house building is taking so much of this 600 m. If we could make that take less on the actual ground, then we would leave more for outdoor activities, for trees."* Decision 1 below was rewritten for this. The measure is the ground under the building: C14 covers 230 m² (38% of the field) for 440 m² of floor, because the three floors are staggered; building plus paving and slabs is 394 m² (66%). C15's first job is a smaller footprint on the ground: stack more, pave less, plant trees. Ask the owner for a number before drawing, and run the feasibility sheet with it.
2. **The lift:** comfortable for three or four, small, not enormous. C14's 1.10 × 1.40 m car is that; the next size down (about 1.00 × 1.25 m) takes three comfortably and a wheelchair alone. The owner has not chosen.
3. **Pergola, loggia, garden terrace:** the owner could not tell from the 3D model whether they are connected and saw walls between them. They are on two floors (the pergola is the slatted roof of the loggia). The loggia's east side is a 3.6 m solid wall with a 1.85 m gap to the garden terrace. C15: make outdoor places that belong together open to each other, show every opening in the 3D model, and use plain names.
4. The owner said a further review will be pasted in; record it as the next statement and add it here.
5. The owner will say "go ahead and create a new one" to start C15. Until then, draw nothing.

### The owner's second review of C14 (stmt-059, 2026-12-07), added in the next session

The owner walked through C14's 3D model and pasted a review; it is recorded in full as stmt-059 and noted in `OWNER_DESIGN_RULES.md` under rules 4.3, 4.7, 4.11 and 7.5. For C15:

1. **Glass across the head of the road stair.** A fault of the 3D model, not of the plan: `model3d.py` draws glass on every "free edge" of a slab and looks only at surfaces filed under the same floor; `rs-head` is filed under `main`, so `fore-deck` gets 1.7 m of glass across the stair head. The same rule puts 1.55 m of glass across the lawn stair at `ls-l1`. Measured in this session with `model3d.free_edges`. The 3D model must draw the plan's guard lines (`checks.guards`), not its own.
2. **The timber deck south of the garage** (`fore-deck`, 19 m², suspended): the owner does not see what it is for. Cut it back to the way to the front door.
3. **The wall beside the road stair** (`RW-W3`, top 1677.45 all the way down, east of the first flight and north of the second): the owner wants an ordinary open railing and the view down the hill.
4. **The way from outside to the main lawn** reads as blocked: garden walk 1.12 m wide ending at a guard, then through the loggia past its table, a 1.85 m gap, the garden terrace, the lawn stair. C15 needs a direct way that crosses no sitting place (review D-02).
5. **Outdoor area may be paved** ("not necessarily just a lawn. It could be pavement or whatever"). The measure is usable open-air ground, so the "pave less" of point 1 above is no longer part of the brief. The owner accepts the 1 m east strip as the reason the lawn did not move east.
6. **Decision 4 is answered:** the balcony round the south-east corner and the walkway across the opening over the loggia are not needed; take both back.
7. **3D views:** main floor, lower floor, stair and lift are fine; the bare field is a little hard to read; "what stands on what" is not understood; digging and filling must show the field alone, without beams, columns and walls.
8. "Use your logic power to improve our next generation."

The feasibility sheet was run on scratch copies of `targets.yaml` with `building_cover_m2` at most 200, 180 and 165: each time "No conflict found by arithmetic" and UNPROVEN (smallest cover as if the floors were stacked: 153.9 m²). The sheet adds areas only; it does not know that the garage stands at the road or that digging is limited.

**Decision 1 is answered (stmt-060, 2026-12-07): "c".** The building stays on 230 m²; C15 only rearranges the garden (lawn stair to the south side, balcony corner taken back, a direct way to the lawn), and every room stays where it is. The agent had recommended at most 200 m². When C15 starts, add `building_cover_m2` at most 230 to `targets.yaml`, citing stmt-060.

**Decision 2 is answered (stmt-061, 2026-12-07): "d".** The guest room's entrance corner becomes a small lobby off the hall, with a door to the guest room and a door to the store behind the lift, which becomes the household's store. The guest room is stated as 16.6 m². When C15 starts, bring the `grandparents` line and the store's mapping in `targets.yaml` up to this, citing stmt-061 (two stores answering to one target: audit A-18).

**Decision 3 is answered (stmt-062, 2026-12-07): "a".** The lift keeps the 1.10 × 1.40 m car and its shaft.

**The wudu room comes back (stmt-063, 2026-12-07).** Asked whether the "yes" of stmt-043 meant all three rooms, the owner said the main floor must have a wudu room: near the toilet is fine, but separate from it ("we're going to say Bismillah there"). The reading "all three" was wrong for it. Rule 6.1 is corrected. C13's first drawings had it under the garage north of the main hall (1.52 × 3.84 m with a 1.52 × 2.03 m lobby); under the garage it adds floor and digging but no ground cover. It needs a window to the outside (rule 6.9). When C15 starts, give it a required line in `targets.yaml`, citing stmt-063. Whether the pantry and the road-level WC come back is asked next.

**The walk-in pantry comes back (stmt-064, 2026-12-07): "b".** 4 to 5 m², beside the wudu room under the garage, across the hall from the kitchen; the owner accepted about 5 m² more floor (the house about 450 m²). No more ground cover. When C15 starts, make the `pantry` line in `targets.yaml` required again, citing stmt-064. C13's first drawings had it 1.59 × 2.79 m.

**The road-level WC and shower stays out (stmt-065, 2026-12-07): "a".** Audit A-06 is closed: of the three rooms of stmt-043, the road-level WC is out on the owner's word, the wudu room (stmt-063) and the pantry (stmt-064) are back.

**The 3D model may use a rendering library (stmt-066, 2026-12-07): "a".** three.js, packed into `3d.html` so it opens offline; the agent had recommended keeping the hand-written viewer. Record version, source and licence in the C15 folder; check every view again in a browser.

**All questions are answered (stmt-060 to stmt-066). C15 waits only for the owner's "go ahead and create a new one".** C11's Q1–Q15 stay open and do not block it.

Found by the owner's pergola question and fixed in C14: the balcony's corner piece first stopped at the pergola's open slats, which are not a floor. A 1.2 m walkway now crosses the pergola bay along the living room's south wall (`pergola = R(15.4, BALC_S, EAST, 16.4)`, beam `LB-14.2`), and check 4.3b measures floor against floor.

## Where things stand

- C14 is C13 with the owner's review of 6 December worked in (stmt-056, stmt-057). The rooms the owner likes did not move. It went through one review round and one fix round.
- The judge, fix round (`reviewed-2/judge.json`): 4 FAIL, 89 pass, 1 not checked, growth checked against round 1; round 1 (`reviewed-1/`) was checked against C13 with the same four FAILs. My own checks (`checks.json`): 69 pass, 0 fail, 2 targets not met, 1 owner decision, 11 designer's judgement; the auditors showed that several of them cannot fail. A third agent audited the fix round (`03-fix-round-audit.md`); its two major findings (the store's door, a gap in the balcony's guard) were corrected afterwards without changing any room or outdoor outline, so `reviewed-2/` still matches the drawings.
- **The owner asked for more outdoor area and did not get it.** The building stands on 230 m² (38%); built and paved 394 m² (66%); lawn 107 m².
- Exploratory concept: nothing stored in `ProjectStore`, site still `SITE_NEEDS_CONFIRMATION`, nothing engineered.
- Not committed. Uncommitted: this folder, `../987_2026-12-05_claude-c13/study.json` and `mapping.yaml` (C13's export, made so that C14 can be judged against it) and a note in its HANDOFF.md, `../targets.yaml`, `../replay/` (run again after the targets changed), `../README.md`, `../OWNER_DESIGN_RULES.md`, `projects/my-house/reviews/c14-review-2026-12-06/`, the project record (stmt-056, stmt-057, stmt-058).

## The decisions waiting for the owner

Full text with numbers: `index.html`, "Your decisions". Ask them one at a time, in this order. Record each answer with `house-ai statement add`.

1. **How much of the ground may the building take?** This is the brief for C15 (stmt-058). Ask for a number (the page proposes at most 200 m² or at most 180 m²; today 230 m²), run `house-ai study feasibility` with it, and tell the owner which rooms each number costs before drawing. Smaller steps on the way: the lawn stair down the south side (inside the rules, +9 to +14 m² of lawn, a reviewer's estimate); one lawn instead of two (rule 4.12 goes); the east garden wall 0.5 m from the boundary (rule 4.7's strip, about +16 m², permit unknown).
2. **The guest room's dressing room (6.9 m², no window, behind the lift) and the guest room's size (20 m², rule says about 22).** The judge fails both. A reviewer's proposal, option D: make the guest room's entrance neck a lobby off the hall, with a door to the guest room and one to the store.
3. **The lift's size:** keep the 1.10 × 1.40 m car (comfortable for three, close for four, wheelchair with helper) or one size smaller (about 1.00 × 1.25 m).
4. **The balcony round the south-east corner and the walkway across the pergola bay:** keep or take back.
5. C11's Q1–Q15, unchanged.

Also to ask: whether the 3D model may use a rendering library (three.js, about 1.2 MB inside `3d.html`) for physically based light and better furniture and people. The owner asked for "the bleeding edge"; C14's renderer is hand-written and nothing was downloaded. And whether the owner's "yes" of stmt-043 meant all three rooms (pantry, road-level WC, wudu room with lobby): the judge's list rests on that reading (audit A-06).

## What the reviewers found and what is left (read `projects/my-house/reviews/c14-review-2026-12-06/README.md`)

- Fixed in the fix round: the balcony was not joined to the terrace (it met only the pergola's open slats); the store's door hit its shelves; the laundry's sliding door had nowhere to slide; a bench narrowed the road-level hall; three false or too generous statements on the page; five caveats the page did not state.
- Left for C15, all in that README: the lawn stair down the south side (D-02); the lower stair's first two steps pulled out into the hall and lit (D-04); a store the family reaches without crossing the guest bedroom (D-06); the boys' room (D-10); the garden store under the terrace drawn as a room or taken out (A-01); lawns drawn to the wall faces (A-02); checks that test use, not lines: routes that walk on floors, sight lines, door leaves against furniture (A-09 to A-14, D-05).
- The lesson of this round, in the reviewer's words: "make every page sentence true of the drawings".

## Why the lawn did not grow (so nobody promises it again without a rule change)

- East of the house, inside the garden walls, there are about 146 m². The two terraces under the balconies take 18.6 m² (grass under a balcony is not counted), the lawn stair with its platform 14 m², the walls about 8 m².
- The garage's north-west corner stands 0.6 m from the road line, so the house cannot move west as a whole. The road boundary runs at a slant; the wedge it leaves south of the garage is the forecourt and the arrival court (rule 4.10).
- The east wall stands at u 18.0 because entry 2.4 + kitchen 5.0 + dining 3.2 + living 5.4 m stand in a row on the south front from u 2.0 (C12 HANDOFF.md).
- The ground under the garage (`UNDUG`) cannot take a room from the east end: it has 2 m of north wall and no other outside wall.
- A reviewer found what this session missed (D-02): the lawn stair takes 14 m² out of the widest part of the main lawn, and the hill already falls 2 m along the south side of the house between u 11.8 and 18; bringing the descent there gives about 9 to 14 m² more lawn inside the rules. Not drawn.
- Drawn and dropped in this session: the lawn stair beside the garden terrace (+2 m² lawn, +13 m of counted wall, +1 m³ digging); the east garden wall 0.5 m from the boundary (+10 m²; it breaks check §7.13, which reads rule 4.7's 1 m strip as binding for site walls).

## What C14 changed in C13, in code terms

All in `design.py` unless noted. The module docstring lists the same in words.

- `indoor_stair()`, `STAIR_REST`, `STAIR_GAP`, `STAIR_RISERS`; `stair_plan(key)` replaces `engine.stair_dogleg`; `lift_car_rect()`, `LIFT_PEOPLE`, `lift_plan()` replace `engine.lift_car`.
- Road: `hall-r` from u 2.0; terrace `porch-r`; front door at u 2.0; lockers moved; `lv.suspended = [UNDUG]`.
- Main: `BALC_S = 14.2`; column `C-B/14.05`, beam `BB-14.2`; `pergola` starts at v `BALC_S`, so `t-south` has a 1.2 m walkway across the pergola bay (beam `LB-14.2`).
- Lower: `LAU_E = 7.25`; `stair-l` L-shaped, `store-u` to v 5.9, `laundry` at u 4.6–`LAU_E`, no `store-s`, `hall-l` with its west bay; doors and furniture to match; `LW-7.3` shorter, `LB-7.3`, `LW-7.0`, `LW-8.2` shorter. Garden: no `path-g`; `bed-l` is grass.
- `checks.py`: baseline is C13 (`extras["c13"]`, read by `c13_dump.py`); §7.6 reads `indoor_stair()`; new 5.4b, 5.3b, 4.3b; `REASONED` lists `hall-l` and `stair-l`; 4.12 no longer asks for a paved way between the terraces.
- `report.py`: `judge_block`, `stair_table`, `reasons_table` (asserts a row for every room), `review_block` (reads `review/summary.html`).
- `model3d.py`, `viewer_template.html`, `shots.py`: rewritten by a second agent of the same session; `build_model` reads `indoor_stair()`, `lift_car_rect()`, `LIFT_PEOPLE`, `UNDUG`. Modes: house, road, main, lower, stair, field, structure, dig.

Order of a full rebuild: `build.py --plans-only`, then the export, then the judge, then `build.py` (the page prints `judge.json`). Commands: README.md. The 3D stills need headless Chrome and take about 100 s.

## Known weaknesses of C14 that are not fixed

- The lawn (above).
- Everything in C13's list (`../987_2026-12-05_claude-c13/HANDOFF.md` and README.md, "What it costs").
- The costs in README.md, "What it costs", and the lists under "Review" on the page.
- The 3D model: no physically based lighting, low-poly furniture and people, not timed on a slow machine.
- Review findings left open: see the review's README.

## When the owner says "go ahead and create a new one" (C15)

- Folder `985_<YYYY-MM-DD>_<tool>-c15`, added to the top of the table in `design/README.md`.
- Follow the `design-study` skill from step 1: record the owner's words, add the new limit to `targets.yaml` (ground under the building: `building_cover_m2`, and `built_and_paved_m2` or its share; both are quantities the judge knows) as the agent's `inference` citing the statement, run the feasibility sheet, and stop if it says CONFLICT.
- The aim, in the owner's words (stmt-058): the building takes less of the actual ground; more outdoor area for trees and for children to play. Stack the floors more closely before cutting rooms. Keep what the owner said they like in C13 and C14: the kitchen, the guest WC at the front door, the stair with its windows, the open lower stair, the joined terraces.
- Start from this folder's code. Keep `indoor_stair()` as the one stair calculation, the reasons table complete, and the judge's result first on the page.
- Draw the garden first (rule 8.7): usable open ground and the largest clear rectangle of each piece, not only grass area (review D-02).
- Outdoor places that belong together open to each other, with plain names; every opening shows in the 3D model (stmt-058).
- Never loosen a line of `targets.yaml` to make a row pass. A missed target is shown as missed. Every sentence on the page must be true of the drawings: have a reviewer check the page's claims, not only the geometry.
- Look at the page and the 3D model in a browser before showing them (the owner asked for this; Claude in Chrome works on `http://127.0.0.1:<port>/` with `python -m http.server` in the study folder).

## Prompt to start the next session

> Read `projects/my-house/design/986_2026-12-06_claude-c14/HANDOFF.md` and every file it lists, including the three review reports in `projects/my-house/reviews/c14-review-2026-12-06/` and my statements stmt-056, stmt-057 and stmt-058 in full (`.venv/bin/house-ai statement list projects/my-house`). Tell me in plain words what you understood that I want and what the reviewers found, then ask me the first open decision (how much of the ground the building may take). Do not draw anything until I say "go ahead and create a new one"; then make C15 with the design-study skill, look at your own result in the browser before you show it to me, and have it reviewed before I see it.
