# C14 review 1: a house designer's read (2026-12-06)

Judge result reviewed: `projects/my-house/design/986_2026-12-06_claude-c14/reviewed-1/judge.json`,
`export_sha256` = `4240126db662af1bc67909dce40d0e736f7d1070abed5f2c2f3890532d52f476`
(result line: 4 FAIL, 88 pass, 2 not checked).

Independent reviewer agent, read-only, briefed as a residential architect who did not draw the plan. Reviewed: `projects/my-house/design/986_2026-12-06_claude-c14/` (`design.py`, `report_text.py`, `checks.json`, the five drawings, five 3D stills) against `projects/my-house/design/OWNER_DESIGN_RULES.md` and the owner's statements stmt-056 and stmt-057. The owner's stmt-058 was recorded while this review ran; where it changes a finding, the finding says so.

Concept stage only: nothing here is engineered, permit-ready or code-checked.

**How to read the evidence.** "Measured" means I computed it from the study's own model (`design.build()`, `engine.clear_geom`, `engine.zg_safe`) with shapely, in scratch scripts outside the repository, or read it off `checks.json` / `judge.json`. "Judgement" means my opinion as a designer. "Estimate" means a number I worked out for something that is not drawn. Plan frame: u = metres east, v = metres south. I changed no file except this report and did not run `build.py`.

**Worst problem.** The page tells the owner the south terrace and the east balcony are now connected. They are not: 2.6 m of open slats over the loggia lie between them (D-01). The second: the page says the lawn cannot grow inside the rules, and it can (D-02, D-03).

---

## Findings

### D-01 · blocker · Main floor, south-east corner, u 15.4–20.4, v 13.0–14.2 · the "connection" does not connect

- **Measured.** The east balcony `balc-e` now ends at v 14.2 and touches the bay called `pergola` (u 15.4–18.0, v 13.0–16.4) along 1.22 m. The south terrace `t-south` ends at u 15.4. Distance between the balcony and the south terrace: **2.60 m**, all of it the pergola bay.
- **Measured.** The pergola bay is not a floor. `model3d.py` builds a slab only for the kinds `terrace`, `deck` and `green`; `pergola` gets none. `drawings/main.png` draws a guard along the south terrace's east edge (u 15.4). `views/open-main.png` shows the loggia's table one floor down through the bay. The bay was opened on purpose in C11 so that winter sun reaches the lounge's south glass (C11 review SUN-N01: +81 % sun on that glass).
- **Measured.** The author's check "4.3b south terrace and east balcony are joined" passes because it only measures the edge shared with the pergola bay. It does not walk the route.
- **So:** the page's answer ("They are connected now … you walk from the kitchen's terrace round the corner to the living room's balcony") is not true of the drawings. What C14 added is a dead-end piece of balcony, 2.9 m² (measured), in front of the living room's blind corner. It stands on a new column in the lawn at (20.25, 14.05) with 5.5 m free height (measured; lawn 1667.60, beam soffit 1673.13), 1.26 m from tree 3 (measured). It takes 2.6 m² of grass out of the count.
- **Judgement.** Stmt-058 shows the owner is already confused by this corner ("Perloga … is it going to be connected to the loggia? … I see a wall"). The word "pergola" for a hole with slats, level with a floor, is part of the problem.
- **What I would do.** Choose one and say which:
  1. *Take the corner piece back* (C13's balcony) and give the owner the real reason the two are apart: the gap between them is the opening that gives the lounge below its winter sun; indoors the two are 5 m apart through the living room. This also returns 2.6 m² of lawn and removes a column.
  2. *Make a real link:* a 1.2 m gallery along the living room's south wall (u 15.4–18.0, v 13.0–14.2), with a slatted or grating floor, joining the terrace to the corner piece. Then show the cost with the study's own sun routine. My rough geometry (estimate, 33.6° noon sun on 21 Dec): the lit height of the lounge's south glass at noon falls from about 1.7 m to about 1.2 m.
  - Either way: rename the bay on the drawings ("opening over the loggia"), and make check 4.3b walk from the kitchen's slider to the living room's east slider over walkable surfaces only.

### D-02 · major · Garden, east of u 18 · a clearly bigger garden inside the rules was missed

- **Measured.** The lawn stair, its platform and their walls take **14.0 m²** out of the main lawn, in its widest part (stair u 22.0–23.6, v 2.6–8.3; platform u 20.25–23.6, v 8.3–9.9). With them the main lawn's largest clear rectangle is 3.25 × 6.75 m and its largest circle is 5.3 m across. Without them: 4.5 × 7.75 m and 6.5 m.
- **Measured.** The stair makes a 2.38 m drop that the hill already makes for free on the south band. Natural ground along v 16.6 (survey TIN): 1669.52 at u 11.8, 1668.79 at u 14.0, 1668.32 at u 15.4, 1667.45 at u 18.0. The garden walk crosses this fall on a suspended slab at 1669.98, then the lawn stair goes down 2.38 m on its own walls 5 m further north.
- **Estimate (not drawn).** Two ways to use that:
  1. *An L-shaped stair at the east end of the garden walk* (first flight in front of the loggia's east part, second flight north along the loggia's concrete wall, landing on the lawn near the garden store's door). It uses about 5 m² of the lawn's south tail. Net **about +9 m²: lawn about 116 m²**, in the 110–120 target, with every outdoor link kept. Check the garden store's door and move tree 3.
  2. *Let the walk itself step down with the hill* from u 11.8 (16 risers, a landing in the middle). The stair then lies within 0.5 m of natural ground all the way (measured against the TIN). Net **about +14 m²: lawn about 121 m²**, and less wall. Cost: the loggia loses its level link to the walk, so the lounge needs another way down to the lawn.
  - Add D-01's 2.6 m². The author tried only one other position ("beside the garden terrace", +2 m²).
- **Measured, for stmt-058** ("by lawn I mean the outdoor area … places to plant trees, for kids to play"). Of the 600 m², 393.6 m² is built or paved (`judge.json`). Of the 206 m² left, 110 m² is grass and **about 96 m² is strips**: the ground outside the garden walls along the east (about 1 m wide, at the foot of a wall of 1.6–2.1 m), the south and the north, and the wedge at the road. It is hard to reach and too narrow to use (judgement). The grass itself is in three pieces; the upper lawn is two strips at most 3.05 m wide (largest rectangle 2.75 × 7.75 m).
- **What I would do.** For C15, report "open ground you can use" and "largest clear rectangle of each piece" beside the lawn area, and design the garden to those two numbers. Start with the stair.

### D-03 · major · `report_text.py` DECISIONS 1 and ANSWERS 1 · the lawn options are mis-stated

- **C is understated (measured).** The lawn's east edge is 19.1 m long. Moving the garden wall from 1.4 m to 0.5 m off the east boundary adds 0.9 m × 19.1 m = **17 m²**, not "about +10 m²". The "about 0.3 m higher" wall is right (0.9 m on a 38 % slope).
- **The reason given against C is not applied evenly (measured from the rules file).** The page says rule 4.7 "keeps a 1 m strip free along the east boundary". Rule 4.7 names "house, terraces, paths". The north garden wall already stands 0.5 m from the north boundary, inside the same 1 m strip, by the owner's choice (stmt-045). The owner asked for exactly this in stmt-056 ("why didn't you push it all the way down to the eastern edge?"). The honest wording is: "you asked for this; it gives 17 m²; the north wall already does it; what is unknown is the permit office."
- **B checks out (measured).** Moving the wall between the lawns 2.7 m west: about 34 m³ less fill and 16 m³ more digging in that strip by my sampling of the TIN (page: 30 and 15). One piece of about 100 m²: yes (79.6 + 21). Total unchanged: yes.
- **D is the land, not the lawn (judgement).** 3 m × 16.8 m is 50 m² of ground east of the house. After the terraces, walls and stair move with the house, the lawn gain is nearer 35–40 m². I agree with the author, and with "Why the east wall cannot move" in the C12 handoff, that D is a new design: the south row of entry 2.4 + kitchen 5.0 + dining 3.2 + living 5.4 m really is 16.0 m.
- **ANSWERS 1 and IDEA 2 are too strong.** "I could add only 4 m² without breaking one of your rules" does not hold: D-02 (about +9 to +14), D-01 (+2.6). With C (+17) that is a lawn of **about 135 m²** without touching the house or the two-lawn idea (estimate).
- **What I would do.** Rewrite decision 1 with these numbers. My recommendation for the garden: stair off the lawn first; then ask C with its real number; B only if the owner gives up rule 4.12.

### D-04 · major · Lower floor, stair foot, u 6.8–9.4, v 5.9–7.3 · wider, but not "seen from the lounge's opening"

- **What works (measured).** The opening to the hall is 2.15 m (C13: 1.20 m). From the bathroom door, the laundry door and the hall's west bay the whole first riser is in view.
- **Measured.** The first riser stands at v 5.9, 1.4 m north of the opening and behind the lift's south-west corner (9.3, 7.4). From the lounge's opening (u 12.6, v 8.0–10.7) **0 %** of the first riser is visible, from any point of it; from anywhere in the lounge, 0 %. From the girls' door 5 %, from the boys' door 59 %, from in front of the lift door 0 %. Over the hall's floor, 58 % of points see some of it.
- **So** the sentence "You see the first steps from the hall and from the lounge's opening" (ANSWERS 6, the lower floor's note 4, REASONS `hall-l`) is wrong for the lounge and half right for the hall. Coming out of the lounge you see the lift's wall and a gap beside it.
- **Dark (judgement).** The page is honest that the flight has no window. "Across the hall from the lounge's glass" is optimistic: the landing is about 10 m from that glass, which sits under a 2.15 m balcony. Expect electric light by day at the foot. The climb does lead towards light: the main floor's lower north window is over the half-landing.
- **What I would do.** No flight lies under the lowest one, so its foot is free. Pull the first two risers 0.6 m south onto the landing and make them the full width of the box (u 7.05–9.25, first riser at about v 6.5). **Measured** on that sketch: the first riser is then seen from the lounge's opening (41–63 % of it), the girls' door (73 %), the boys' door (90 %) and 84 % of the hall. Headroom under the flight above stays about 3.0 m (estimate). Give the foot a lit wall or a lit handrail, and correct the three sentences.

### D-05 · major · Lower floor, store under the stair and the landing's west bay, u 6.8–8.0, v 1.1–7.3 · hard to use as drawn

- **Measured.** The store's door (0.8 m, hinged at u 7.8, opening north into the store) hits the shelves: the shelf corner (7.35, 5.7) lies 0.49 m from the hinge. The door opens about 24°. The author's checks "§7.10" and "doors.clear.lower" report "blocked: none".
- **Measured.** The new bench in the landing's west bay (u 6.95–7.40, v 6.05–7.15) stands 0.15 m in front of the west half of that door (door u 7.0–7.8).
- **Measured.** Inside, the store is 0.88 m clear wide; with 0.40 m shelves the aisle is 0.53 m wide and 4.4 m long, and the north 1.25 m is under the half-landing with 1.55–1.6 m headroom (the page states the headroom honestly).
- **Judgement.** The store lost 1.1 m² and the store behind the laundry (2.0 m²) is gone, and what is left cannot be entered properly. A bench in a dark bay at the foot of a stair, facing a store door, will not be sat on. The "full-height glazed panel in the store's wall so the store's light shows" (`design.py`) is not a reason for anything.
- **What I would do.** Take the bench out. Use a sliding or outward-opening door, or stop the shelves 0.9 m short of it. Better: with D-04's wider foot, give the landing's west bay to the stair and make the under-stair space a row of full-height cupboards opening sideways off the landing. Fix the door check so a leaf that hits furniture fails.

### D-06 · major · Lower floor, `gwalk` "DRESSING · STORE" (u 9.4–11.4, v 1.1–5.25) and `guest` · the floor's largest store is behind a bedroom

- **Measured.** `gwalk` is 6.9 m² clear, with no window, entered only through the guest room. The store under the stair is 4.0 m², the hall cupboard 0.4 m². So 61 % of the lower floor's storage for a family of eight is reached through a guest's bedroom. The judge fails it as a room no target names.
- **Measured.** The guest room's "20 m² on the grid" includes its entrance neck (u 11.4–13.15, v 4.3–6.2, 3.3 m²). The part that takes beds is 5.2 × 3.2 m = 16.6 m² on the grid, 3.0 m deep inside. Rule 6.8 says about 22 m².
- **Judgement.** REASONS is honest that `gwalk` is weak, but decision 2 offers only A keep, B move a wall 0.25 m, C take the wall out. None of them fixes who walks through whom.
- **What I would do.** Add a fourth choice: the neck becomes a small lobby off the hall, with one door to the guest room (on v 4.3) and one to the store. The store then serves the household without entering a bedroom; the guest room is the same usable rectangle it is now, stated honestly as 16.6 m². This is the owner's decision (rules 6.8, 6.12, 6.13).

### D-07 · minor · `report_text.py` REASONS · rows whose reason is weak, flattering or wrong

Rows I checked and accept: garage, stair, lift, core lobby, plant room, office, entry, guest WC, main hall, kitchen, dining, ensuite, dressing, girls, lounge, seated ensuite, bathroom, laundry (weak and said so). The rest:

| Room | Problem | Basis | A better plan, inside the rules |
|---|---|---|---|
| `living` | "The south-east corner: south sun, the east view." The corner itself is solid wall (1.4 m on the east, 1.6 m on the south). Of 6.55 m of east wall, 1.8 m is view glass plus a 0.6 m high strip; of 5.2 m of south wall, 3.0 m is glass. | measured | Put the glass at the corner and the solid bracing wall behind the sofa, where the wall is already closed below the high window. An engineer decides. |
| `living` | Its "own entry from the hall" (rule 2.1) is a 1.2 m opening that meets the back of the bookcase screen 0.74 m in; the way north of the screen is 0.70 m. In use the room is entered through the dining. | measured | Shorten the screen to the TV's width or turn the opening into a clear 1.2 m path. |
| `master` | "With the morning sun": 0.6 h on the garden door on 21 Dec (`checks.json`). The owner chose the recess (stmt-046); the row should say "little winter sun, your choice". | measured | Wording only. |
| `guest`, `gwalk` | See D-06. | measured | See D-06. |
| `hall-l` | "So the stair is seen from the hall": from 58 % of it, and not from the lounge. | measured | See D-04. |
| `store-u` | "Good for shelves": 0.53 m aisle, door hits the shelves. | measured | See D-05. |
| `stair-l` | "Landing 2.6 × 1.4 m": the west 1.0 m of it holds a bench and a store door. | measured | See D-05. |
| `hall-r` | Weak, and said so: 26 m² of hall and lobby for one office. | agree | Only if the owner reopens stmt-053: hall on the south wall with the windows, plant room against the garage. |
| `boys` | "Two beds, two desks, two wardrobes": one wardrobe is drawn, and see D-10. | measured | See D-10. |

### D-08 · minor · Lower floor, laundry, u 4.6–7.25, v 7.3–9.8 · the door cannot open fully; a dead pocket

- **Measured.** The 0.9 m sliding door is at v 8.10–9.00 in a wall that runs v 7.50–9.74 inside. It has 0.60 m of wall to slide into on the north and 0.74 m on the south. It cannot open fully either way.
- **Measured.** The pier under column C-6.8/9.5 (u 6.8, v 9.2–9.8) stands 0.35 m clear of the east wall: a pocket 0.35 × 0.54 m beside the door (the author names it).
- **Judgement.** Otherwise the room works: machines and sink in a row on the north wall, 0.7 m to stand in. It is deeper in the hill than in C13 and still has no window; the owner's choice (stmt-041) was about C13's position, and rule 6.9 asks a new layout to look for a window. I found no outside wall for it either.
- **What I would do.** Move the opening 0.5 m north (v 7.6–8.5) so the leaf slides south. Close the pocket into the wall.

### D-09 · minor · Road level, entrance hall, u 2.0–6.5, v 9.5–11.6 · the porch is good, the hall behind it got tighter

- **Works (judgement).** A covered porch 2.0 × 2.1 m at the road door is good practice. The door (u 2.0, v 10.1–11.1) faces west and is seen square-on from the forecourt; the author's "weak" on this is too modest. The main floor's porch below is unchanged.
- **Measured.** The six lockers (u 2.9–6.5) moved east and a bench (u 2.5–3.9) was added opposite. Between them: **1.10 m**, right inside the 1.0 m door. East of u 4.4 the hall is 1.68 m clear and the lockers leave **1.24 m** for 2.1 m. C13 had 1.44 m and 1.68 m. This is the step-free route from the road to the lift.
- **Stated reason (measured).** `design.py` gives the porch's reason as "so the house's halls, stairs and lift take no more floor than in C13". The page gives the weather. Both are true; the page should give both.
- **What I would do.** Drop the bench or two lockers so 1.4 m stays clear.

### D-10 · minor · Lower floor, boys' room, u 9.75–10.25, v 11.95–13.1 · the way in is 0.50 m wide (carried over; C14 lists the room as "not changed")

- **Measured.** The door is at u 9.95–10.85. The wardrobe (u 10.25–10.85, v 11.95–13.95) stands 0.94 m in front of it. The only way to the desks and the window is between bed 2 (east edge u 9.75) and the wardrobe: 0.50 m wide for 1.15 m. Hinged wardrobe doors cannot open into it.
- **Measured, same kind.** Master bedroom: the bed's head (v 2.05–3.85) runs 0.4 m past the end of the dressing-room wall it leans on (wall ends v 3.46), and the south bedside table stands free in the room's entrance.
- **What I would do.** Boys: wardrobe to the east wall south of v 13.4, or along the north wall west of the door. Master: bed 0.5 m north. Add a check: 0.7 m clear from every room door to its window and its beds.

### D-11 · minor · The stair in numbers (`design.indoor_stair()`, ANSWERS 4 and 6) · right, with three small corrections

- **Right (measured).** Four flights of 12 risers and 11 goings; going 30.9 cm; rise 15.0 cm (lower to main) and 16.25 cm (main to road); 2 × rise + going 0.609 and 0.634 m; pitch 25.9° and 27.7°; flights meet end to end from 1670.00 to 1677.50; each lane's flights are a full storey apart, so headroom is not a problem anywhere. The plans draw 12 riser lines per flight. The 3D still agrees.
- **Corrections (measured).**
  1. "Each flight … 1.08 m wall to balustrade, 0.97 m between handrails" is not true of one flight in four. The west flight from the lower half-landing to the main floor runs beside the lower storey's 0.40 m wall (face at u 7.00, not 6.925): 1.00 m and about 0.90 m. Still a good house stair.
  2. "Half-landings 1.40 m deep" is on the grid; clear of the 0.25 m north wall it is 1.275 m.
  3. Headroom "one storey less the 0.25 m waist" (3.35, 3.65 m): measured vertically the waist is 0.28 m, so 3.32 and 3.62 m. The still `views/stair.png` says "0.97 m clear between wall and handrail"; the page says "between handrails". Use one wording.
- **Judgement.** Two riser heights in one stair (15.0 and 16.25 cm) change at a floor, which is acceptable; say it in the table.

### D-12 · note · The lift (`lift_car_rect()`, `LIFT_PEOPLE`, ANSWERS 3) · right in substance; "room to spare" is too generous

- **Right.** A 1.10 × 1.40 m car is 1.54 m² (measured), the usual 630 kg car, and such a car is rated for 8 persons (630 ÷ 75 kg; from my memory of the lift standard's tables, a supplier confirms, as the page says). The car fits the 1.80 × 1.89 m shaft with 0.35 m each side and 0.25 m behind (measured). Pit 1.2 m and 4.1 m over the top floor are drawn.
- **Measured.** The four people drawn are 0.52 m wide, two abreast in a 1.10 m car: 1 cm to each wall and 4 cm between them. The room to spare is front to back only (0.40 m at the door).
- **For stmt-058 (judgement).** Three adults: comfortable (0.51 m² each). Four: they fit two by two with shoulders at the walls, fine for a family for one or two floors, snug with guests or coats. Eight is a rating, not a way to travel. I would keep this car: the next size down loses the wheelchair with a helper (rule 5.4). Say "four fit, shoulder to shoulder; three are comfortable", and call it a passenger lift, not a home lift.

### D-13 · minor · Garden, upper lawn, u 16.85–22.0, v 0.5–8.3 · the path became grass; three loose ends

- **Works (measured).** Rule 4.12 still holds: both terraces and the upper lawn are at 1669.98. Lawn +4.2 m².
- **Measured.** The strip `bed-l` (u 18.0–18.95, v 6.2–8.3, 2.0 m²) is counted as lawn. It is 0.95 m wide, against the lounge's wall, under its window, at floor level. In C13 it was a planting bed.
- **Measured.** The drying line (u 19.3–20.7, v 1.3–2.7) is now reached over 6 m of grass, 19 m from the laundry, and stands in front of the guest room's terrace and window.
- **Judgement.** Count `bed-l` as planting, not lawn (or say so). Put the drying line where a paved edge reaches it: the east end of the garden terrace. The upper lawn is too narrow to play on; under stmt-058 it is a place for trees and beds, and the count should not pretend otherwise.

### D-14 · note · Drawings and 3D model (change e; stmt-057, stmt-058)

- **Works (judgement).** The plans now draw every tread, the direction of climb, the car and four people. Floor views show one floor only; the beams and bars are gone. The stair-and-lift view explains the stair well. The model is honest: it shows the hole at the pergola bay that the page's text denies (D-01).
- **Not yet what stmt-057 asks (judgement).** It is a clean massing model: no window frames or sills, one wall colour, no stone on the base the text describes, block people, low-polygon trees. The stills do not show the two things the owner asked about: the lower stair's foot seen from the hall at eye height, and the south-east corner at eye height from the south terrace.
- **Naming (stmt-058).** "Pergola", "loggia", "garden terrace", "guest terrace", "garden walk" are five names within 6 m. The loggia's east side is a solid concrete wall 3.6 m long, so the loggia and the garden terrace join only through a 1.85 m gap; the owner saw this as "walls". Say on the plan what joins what, and consider opening that wall with a column and a beam (an engineer decides).

---

## The three most valuable improvements for the next round, in order

1. **Design the garden as open, usable ground, and start by taking the lawn stair off the lawn.** Bring the way down to the main lawn to the south band, where the hill already falls (D-02). Take back the balcony's corner piece or make it earn its column (D-01). Put the east-wall question to the owner with its real number, +17 m² (D-03). Report usable open ground and the largest clear rectangle of each piece, not only square metres of grass (stmt-058). Estimate: lawn about 116–119 m² inside the rules, about 135 m² if the owner accepts the east wall at 0.5 m.
2. **Make every sentence on the page true of the drawings, and make the checks test use, not adjacency.** Three claims fail today: terrace and balcony "connected" (D-01), the lower stair "seen from the lounge's opening" (D-04), "no door blocked" (D-05). A route check must walk on floors; a visibility check must draw sight lines; a door check must fail when a leaf meets furniture.
3. **Rework the foot of the stair and the storage on the lower floor as one piece.** Pull the first two steps out to the hall at full width and light them (D-04). Replace the store under the stair by cupboards that open off the landing (D-05). Give the household a store it can reach without crossing the guest room (D-06). Fix the laundry door and the boys' room on the way (D-08, D-10).
