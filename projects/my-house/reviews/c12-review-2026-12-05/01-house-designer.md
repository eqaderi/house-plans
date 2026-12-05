# C12 review 1: a house designer's read (2026-12-05)

Independent reviewer agent, read-only, briefed as a designer of family houses on steep sites. It reviewed the **first draft** of C12 (`projects/my-house/design/988_2026-12-05_claude-c12/`), before the fix round. Line numbers refer to `design.py` as it was then. "Verified" means measured from `design.py`, `engine.zg` or `checks.json`. What was done with each finding is in [README.md](README.md).

Concept stage only: nothing here is engineered, permit-ready or code-checked.

**Worst problem:** the main lawn has its entrance at the wrong end. The lawn stair lands in the narrow south tip, and the wide lawn is reached through a 1.0 m gap. No outright rule break was found, but items 1–3 strain rules 4.11, 5.4 and 6.7.

1. **MAJOR · lawn stair `ls-f2`, foot at v 15.18.** Verified: the lawn east of the stair is 1.01 m wide at v 15.15, 1.64 m at v 14, and 2.96 m at v 11.6 with tree 3 in the middle. Of 84 m², 52 m² is the wide part, 20 m² this alley, 7 m² under the east balcony. Stair clear width is 1.075 m, not 1.20 (C11: 1.30). Fix: make it a dog-leg. Turn flight 2 back north beside flight 1 (u 21.6–22.95), foot at v 9.5. Costs about 1.5 m² of lawn.

2. **MAJOR · `path-g` at column `C-M/6.05`.** Verified: paved clear width is 0.60 m (column face 18.85 to path edge 19.45). The comment says 1.2 m, "a wheelchair never needs the grass". The check tests adjacency only. Fix: delete the column and land `BB-M` on a 0.7 m wing wall off the lounge's north return.

3. **MAJOR · grandparents' room `guest`.** Verified: 2.99 m clear wide; both beds touch a side wall; 1.15 m between them (C11: 1.75 m, ROOM-11). The east bed lies along the outside wall under the window. The armchairs leave 0.40 m to the wardrobe and 0.25 m to the bed feet, so a wheelchair cannot get from the door to the slider. Fix: remove WALK-IN (3 m²) and widen the bed zone to 5 m.

4. **MAJOR · the recess takes winter sun from both north bedrooms.** Judgement, from the reviewer's own simple calculation (35.5°N assumed, no terrain). The living/lounge wall now stands 1.4 m proud on their sun side. The sight line past its corner is bearing 118°; winter sunrise is 119°. Sun on the glass on 21 December: master 3.0 h → 0.3 h, grandparents 1.7 h → 0.4 h. Fix: move both sliders to the north end of the east wall, or halve the recess (owner's call, +7 m²).

5. **MAJOR · `store-s`.** Verified: the booster stands 0.09 m from the 200 mm wall of the boys' room, with their desks and beds on the other face (C11: under the garage). 3 m³ of water sits on the lowest floor with level thresholds and no kerb or gully drawn. Fix: booster to the south-west corner on the earth wall, tanks on the east wall, 100 mm kerb, floor gully, 0.9 m doors.

6. **MAJOR · `UNDUG`, `GF-N`, `MW-0F`.** Verified: the removed room is now a sealed void of 27.7 m² and 58.6 m³, up to 3.8 m high. `GF-N` is still 4.5 m tall. The footprint fell only 241 → 234 m². Judgement: the owner sees the same house; say so. The garage slab now sits on shallow stepped strips in the west and deep walls in the east, with no tie drawn. Fix: tie beams to `MW-2.0`/`MW-3.8`, plus a hatch, vents and a drain.

7. **MAJOR · `GW-E` and `TREES`.** Verified: the trees stand 1.5–1.6 m inside a 2.2 m wall, in up to 2.15 m of new fill over its heel drain. Wall plus guard is 3.3 m, 1.4 m from the east boundary. The north walls are 1.6–2.1 m high, 0.5 m from the boundary. Judgement: roots and wind load the wall, and weep water runs onto the neighbour; C11 had a soft bank. Fix: move the trees to the south tip and the foot of `GW-22` (cut ground); pipe the heel drain to an outfall.

8. **MINOR · `pad-g`, `path-g`.** Verified: this "paving on the ground" sits on 1.26 m and 1.75 m of fill. The study's own limit is 1.0 m, and §7.4 skips them. Fix: span them as slabs between `FW-16.6`, `FW-6.2N` and `FW-8.3T`.

9. **MINOR · no garden store any more** (C11 had one, LND-03). Verified: the 8 m² lawn pocket west of the stair is walled on three sides, 7 m² of it under the balcony. Fix: pave it, put a door in `FW-12.8T`, and take a 3 m² store from the cistern's south end.

10. **MINOR · small things, verified.** The drying line is 0.3 m from the `GW-22` guard with no screen (C11 had one). The master armchair leaves 0.25 m to the bed's north side. The "16 STEPS" label sits on tree 3.

**Better than C11 (verified):**

- The upper lawn and terraces are at 1669.98, 20 mm below the floor: grass without a step.
- Digging 397 → 336 m³; north pile wall 16.0 → 12.0 m.
- The east balcony is 2.15 m clear from the wall face (C11: 1.6 m).
