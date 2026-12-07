# C15 security review: burglary and intrusion

Date: 2026-12-07. Reviewer: a fresh AI agent (`agent:claude-code`) that did not draw C15.

## 1. What this is

I reviewed the design study `projects/my-house/design/985_2026-12-07_claude-c15/` as it is drawn: `design.py`, `engine.py`, `structure.py`, `checks.py`, the five drawings and the 3D stills. I also read the owner's rules (`design/OWNER_DESIGN_RULES.md`, rule 6.16) and the brief for C16 in the study's `HANDOFF.md`. The owner asked for this review in stmt-095, and chose to close the whole field and also to secure every reachable door and window. This is a design-stage review by an AI agent. It is not a professional security assessment, and nothing in it is engineered, certified or approved. C15 is an exploratory concept on a site that is not yet confirmed, so every level below comes from the survey as extracted. Numbers are measured from the study's data unless I say otherwise; "how hard" is my judgement.

The most serious findings:

- **The field is open on three sides.** From the south alley, the north strip and the forecourt, a stranger reaches every door of the main floor and the lower floor without climbing anything (S-01, S-03, S-06).
- **The children's windows and the family bathroom's windows stand 0.5 to 0.9 m above a stair** that anyone in the alley can step onto (S-02).
- **Nothing inside stops an intruder.** The stair is open on all three floors. From the lounge's garden door to the girls' door is about 5.4 m of open hall (S-04).
- **The house has 16.6 m of sliding glass doors in nine doors,** and the best hidden one, the lounge's south door, is next to the children's rooms (S-05).

## 2. Ways in

Grades, my judgement: **open** = walk in, nothing to climb. **Easy** = step or climb over something up to about 1.2 m. **Climb** = 1.2 to 2.5 m, or higher with handholds; a fit person does it without tools. **Hard** = needs a ladder or real skill.

Frame as in `design.py`: u = metres east, v = metres south. Levels: road floor 1677.50, main floor 1673.60, lower floor 1670.00, main lawn 1667.60.

### 2.1 The road and the forecourt (west)

- **The forecourt is open to the road.** It meets the road along about 13.2 m (the boundary from v 0 to v 11.6) at the road's own level (1677.47 against 1677.3 to 1677.5). No fence or vehicle gate is drawn.
- **Garage shutters:** two, 3.35 m wide each. Their centres are 1.5 m and 3.4 m from the road boundary. Open. They are the house's outer line here. Seen from the road.
- **Road-level front door:** hinged, 1.0 m, at (2.0, 10.6), 2 m back in the covered entrance porch, 6.9 m from the road boundary. Open. Seen from the road when one looks straight in; the porch walls hide a person from the north and the east.
- **Entrance hall's south window, by the small roof:** the porch's south-east corner (2.0, 11.6) touches the flat roof over the guest WC (2.4 x 1.4 m, same level, 1677.48). A person climbs round the porch's 1.1 m guard and stands at a window 1.2 m wide with its sill 0.92 m up. Easy, with a 3.9 m fall to the court beside it.
- **Up to the roof:** the top roof is 3.3 m above the forecourt (1680.80, `structure()`). Two aids are drawn: the bins against the garage's north wall (u 0 to 2.4), and the porch's 1.1 m guard under the roof's edge. From either, a tall person's hands reach about 3.3 m. Climb to hard.
- **From the roof:** the rooflight over the entrance hall (1.4 x 1.9 m, drawn dashed on the road plan); and the "ladder and anchor line from the roof terrace" (`design.py`, `WATER["roof"]`), which leads down to the roof terrace, its office door (sliding, 1.8 m) and its lobby door (glass, 1.0 m). From the roof terrace a 1.1 m guard with a "locked gate" leads to the green roof and the stair's east window (2.4 m wide, sill 0.92 m).
- **The stair gate** stands in the forecourt's south-west corner. See 2.2.
- **The north strip** starts at the garage's north-west corner. See 2.4.

### 2.2 The road stair and the arrival court

- **The gate** is a text label ("GATE 1.2 · INTERCOM · PARCELS"; on the road plan "SLIDING GATE"). It has no height in the data and is not in the 3D model.
- **Three ways round it:**
  - Over the road-edge wall W2. Its top is 1678.30, which is 0.8 to 0.9 m above the road, with a rail on it. The drop inside is nothing at the stair's head and grows to 1.9 m at the corner landing. Easy.
  - From the forecourt, over the open railing beside the stair's head. Easy.
  - From the alley, over the south wall W4. Its top is drawn 0.1 m above the bank, with a railing; the stair lies 0.4 to 2.2 m below. Easy.
- **The arrival court** (41 m², 1673.60) is a pit with walls up to 3.9 m on two sides. It cannot be seen from the road.
- **Main-floor front door:** hinged, 1.0 m, at (2.0, 10.45), inside the covered porch: a recess 2.0 x 2.1 m, open only to the south, under the entrance porch's slab. Open. This is the best hidden door of the house on the road side. The wudu room's window (0.7 m wide, sill 1.6 m) is in the same recess.
- **Guest WC window:** 0.8 m wide, 0.6 m high, sill 1.6 m above the court. Climb with anything to stand on.
- **Kitchen side:** the court and the south terrace are one level (1673.60 and 1673.58) and meet along 3.0 m (u 4.6, v 13.0 to 16.0). No gate, no step. From there: the kitchen's sliding door (2.0 m), the sink window (1.2 m, sill 0.92 m), the dining's sliding door (1.35 m) and window (0.9 m), the living room's sliding door (2.4 m). Open.

### 2.3 The south alley

The owner's 1 m strip (v 17.42 to 18.42) will be half of a public alley. Nothing is drawn between it and the house's stairs, which run along it in the band v 16.00 to 17.27. I sampled the natural ground in the middle of the strip (v 17.9) and the finished level just inside:

| Stretch (u) | Alley ground | What lies inside | Inside is |
|---|---|---|---|
| -9.5 to -3 | 1677.4 to 1674.3 | road stair, 1675.50 to 1673.60 | 0.4 to 1.7 m lower |
| -3 to -0.4 | 1674.3 to 1673.4 | arrival court, 1673.60 | 0 to 0.7 m lower |
| -0.4 to 9.7 | 1673.4 to 1670.0 | court stair, 24 steps | within 0.3 m: level |
| 9.7 to 14.0 | 1670.0 to 1668.6 | landing and garden stair, 1669.98 to 1668.79 | 0 to 0.5 m higher |
| 14.0 to 19.0 | 1668.6 to 1666.9 | landing 1668.79, stair down to the lawn | 0.2 to 1.1 m higher, guard from u 15.2 |
| 19.0 to 21.6 | 1666.9 to 1666.1 | main lawn, 1667.60 | 0.7 to 1.5 m higher, 1.1 m guard |

So along about 10 m (u -0.4 to 9.7) a person steps sideways from the alley onto the court stair. From there:

- **Up** the court stair, or straight in at its head (at u -0.4 to 0 the alley and the court are level): the court, the main front door, the south terrace and its three sliding doors. Open.
- **Family bathroom windows** (lower floor, u 4.95 to 5.55 and u 6.0 to 6.6): each 0.6 x 0.6 m, sills 0.55 to 0.86 m and 0.71 m above the steps and the landing in front of them. A slim person fits. Easy.
- **Boys' window** (u 8.9 to 10.7, 1.8 m wide, 1.3 m high): sill 0.50 m above the step at its west end, 0.92 m above the landing. Easy.
- **Girls' window** (u 11.45 to 14.75, 3.3 m wide): sill 0.92 m above the landing at its west end, 2.1 m at its east end. Easy at the west end.
- **Down** the garden stair to its middle landing, then 8 porch steps up to the lounge's porch and the lounge's south door (sliding, 1.8 m). Open.
- **On** through the 1.85 m gap to the garden terrace and the lounge's east door (sliding, 1.8 m) and window; then the upper lawn, the guest terrace and the guest room's door (sliding, 1.8 m). Open, all one level.
- **Down** to the main lawn. Open.

The owner's own example (lowest lawn, then the main-floor terrace) is true of C15, and shorter than the owner described: near u 0 the alley is level with the court, and the terrace is about 5 m away across it, with no step.

### 2.4 The north side

- **The north strip** is 0.85 m wide between the house's outer face and the boundary. Its ground is the natural hill: 1677.3 at the garage's corner, 1674.0 at u 6, 1670.0 at u 17. That is steep (about 55% for the first 6 m, 43% on average) but walkable. Nothing closes it at the road. The bins and the LPG bottles stand in its mouth. A person in it is seen from the neighbour's plot only.
- **The stair's lower north window** (main floor, u 7.4 to 8.8): fixed, obscured, 1.4 m wide, 1.1 m high. Its sill (1674.10) is 0.6 to 1.1 m above the strip's ground (1673.5 to 1673.0). Easy. Inside, the lower half-landing lies 2.3 m below the sill, between the two bedroom floors.
- **Master ensuite's window** (u 10.0 to 10.6, 0.6 x 0.6 m): sill 2.6 to 2.8 m above the ground. Climb with a boost; hard without.
- **The stair's upper north window** and **the master's north window:** 3.0 to 4.0 m above the ground. Hard.
- **The upper lawn's north-west corner:** at u 17 the strip's ground is 1670.00 and the lawn is 1669.98. A person walks from the strip onto the upper lawn. The guard there starts only at u 19.0. Open. From the upper lawn everything on the lower floor's east side is level and open (2.3).
- **The main lawn's north edge:** from u 22 to 26 the ground outside is within 0.6 m of the lawn, and no guard is drawn there. Open from the strip or from the neighbour's plot.
- What stands on the neighbour's plot, and whether a wall will stand on that boundary, is unknown.

### 2.5 The east side

- **The east garden wall GW-E** holds the main lawn. The ground outside it is 1665.2 to 1665.9, so the wall shows 1.7 to 2.4 m, and a 1.1 m open railing stands on it: 2.8 to 3.5 m in all. It is to be faced in stone (rule 4.7). Climb: stone joints are footholds and the railing is a handhold.
- It is the only real barrier C15 has. From the main lawn the garden stair and the porch steps (16 steps) lead to the lounge's doors.

### 2.6 The balconies, from below

- **East balcony** (floor 1673.58): 3.6 m above the garden terrace. Its two columns (0.30 m, at u 20.25, v 8.45 and 12.65) stand on the terrace's edge, and the terrace's 1.1 m guard runs past both. Standing on the guard and holding a column, a tall person's hands reach about 3.3 m: the slab's edge and the feet of the balcony's bars. Climb, for a fit person. Then the living room's east door (sliding, 1.8 m) and east window.
- **Master balcony** (same level, over the guest terrace): columns at u 18.8, v 2.75 and 6.05, with no railing beside them and 3.15 m of bare column to the beam. Hard without a ladder or a chair-and-boost. Then the master bedroom's door (sliding, 1.8 m).
- **Between the two balconies** is a 2.1 m gap (v 6.2 to 8.3) over a 3.6 m drop. They overlap by 0.95 m in u. A plank bridges it; a leap is possible.
- **The open slats** (u 15.4 to 18.0) lie between the south terrace's east end and the balcony's corner. Whether they carry a person is not in the data. If they do, the balcony is reached from the terrace in a few steps.
- **Trees:** the tree at (22.7, 10.6) stands 2.3 m from the east balcony's edge and the tree at (20.6, 14.9) stands 1.9 m from its corner. Their feet are 6 m below the balcony floor, so they are no help today. In ten years a branch may be.
- **Roof terrace** (1677.48): 3.9 m above the south terrace and the east balcony. Hard. A 1.0 m canopy over the south glass is noted; its height and strength are not in the data. If it carries a person, it is a step halfway up.

## 3. Doors and windows that can be reached

Kind and width are from `design.py`. Window heights use the study's rule (head at 2.2 m, or 0.6 m of glass over a high sill). "Seen" means: can a passer-by or a neighbour see a person working on it. The neighbours' buildings are unknown, so "east neighbour" means only "faces that plot".

| # | Level | Room | Kind, width | Faces | Reached by | Grade | Seen from |
|---|---|---|---|---|---|---|---|
| 1 | road | garage, north bay | shutter 3.35 | west | forecourt | open | road |
| 2 | road | garage, south bay | shutter 3.35 | west | forecourt | open | road |
| 3 | road | entrance hall | door 1.0 | west, in a 2 m porch | forecourt | open | road, straight on only |
| 4 | road | entrance hall | window 1.2, sill 0.92 | south | porch guard, then the roof over the guest WC | easy | road stair, court, alley |
| 5 | road | core lobby | glass door 1.0 | east | roof terrace | hard (roof or ladder) | east neighbour only |
| 6 | road | office | sliding 1.8 | east | roof terrace | hard | east neighbour only |
| 7 | road | stair | window 2.4, sill 0.92 | east | green roof, over the 1.1 m guard | hard | hidden |
| 8 | road | stair | fixed window 1.4 x 3.6 | north | north strip, 3.0 to 3.5 m up | hard | north neighbour only |
| 9 | road | entrance hall | rooflight 1.4 x 1.9 | up | top roof | hard | hidden |
| 10 | main | entry | door 1.0 | south, in a covered recess | court | open | hidden from the road; alley |
| 11 | main | wudu | window 0.7, sill 1.6 | into the same recess | court | climb | hidden |
| 12 | main | guest WC | window 0.8, sill 1.6 | south | court | climb | alley, road stair |
| 13 | main | kitchen | window 1.2, sill 0.92 | south | south terrace | open | alley |
| 14 | main | kitchen | sliding 2.0 | south | south terrace | open | alley |
| 15 | main | dining | sliding 1.35 | south | south terrace | open | alley |
| 16 | main | dining | window 0.9, sill 0.92 | south | south terrace | open | alley |
| 17 | main | living | sliding 2.4 | south | south terrace | open | alley |
| 18 | main | living | window 0.6 | south, beyond the terrace's end | across the slats, 4.5 m drop | hard | alley |
| 19 | main | living | sliding 1.8 | east | east balcony | climb | east neighbour |
| 20 | main | living | window 1.8, sill 0.92 | east | from the east balcony's north end | climb | east neighbour |
| 21 | main | master | sliding 1.8 | east | master balcony | hard | east neighbour |
| 22 | main | master | window 1.05 | east, 0.1 m north of the balcony | leaning from the master balcony | hard | east neighbour |
| 23 | main | stair | fixed window 1.4 x 1.1, sill 0.6 to 1.1 above the ground | north | north strip | easy | north neighbour only |
| 24 | main | ensuite | window 0.6, sill 2.6 to 2.8 above the ground | north | north strip | climb | north neighbour only |
| 25 | main | master | window 1.2, 3.6 to 4.0 above the ground | north | north strip | hard | north neighbour only |
| 26 | lower | lounge | sliding 1.8 | south | lounge porch | open | hidden: 5 m back under cover |
| 27 | lower | lounge | sliding 1.8 | east | garden terrace | open | east neighbour; under the balcony |
| 28 | lower | lounge | window 1.8, sill 0.92 | east | upper lawn | open | east neighbour |
| 29 | lower | guest room | sliding 1.8 | east | guest terrace | open | east neighbour; under the balcony |
| 30 | lower | guest room | window 0.65, sill 0.8 | east | upper lawn | open | east and north neighbours |
| 31 | lower | guest ensuite | window 0.65, sill 1.6 | east | guest terrace | climb | east neighbour |
| 32 | lower | boys | window 1.8, sill 0.5 to 0.9 | south | court stair and its landing | easy | alley |
| 33 | lower | girls | window 3.3, sill 0.9 to 2.1 | south | landing and garden stair | easy | alley |
| 34 | lower | bathroom | window 0.6 x 0.6, sill 0.71 above the landing | south | court stair | easy | alley |
| 35 | lower | bathroom | window 0.6 x 0.6, sill 0.55 to 0.86 above the steps | south | court stair | easy | alley |

Not reachable as drawn: the office's south window (4.8 m above the south terrace).

Count: the table has 35 openings: 14 outside doors, 20 windows and one rooflight. A stranger reaches 20 of them from public ground at grade "open" or "easy", 6 more at "climb", and 9 are "hard". The sliding glass doors are nine, 16.55 m wide in all.

A point about "seen": the wall the owner has chosen for the south side will hide the court, the terrace and the stairs from the alley. That is good for privacy. It also means that a person who does get in is seen by nobody outside. So the wall needs light, an alarm and cameras behind it (S-12).

## 4. Inside the house

**If one opening fails, the whole house is open.** The stair has no door on any floor: its mouth is 2.6 m wide on the main floor and 2.15 m on the lower floor. At road level it has a glazed screen with a self-closing glass door, which is there for fumes and cold, not for security. The lift serves all three floors.

- **Through a lower-floor garden door** (26, 27): the lounge opens to the hall through a 2.7 m opening with no door. From the lounge's south door to the girls' door is about 5.4 m, to the boys' door about 6.5 m (my measure along the plan).
- **Through the stair's north window** (23): onto the half-landing, 12 steps above the children's hall and 12 below the parents' hall.
- **Through a south terrace door** (14, 15, 17): kitchen, dining and living room are open to the hall. The master bedroom's door (hinged, 0.9 m) is about 7 m from the living room's sliding door.
- **Through the garage:** one door, the fire door (1.0 m) into the core lobby, then the stair and the lift. It is 4.4 m from that door to the lift (the study's own figure).
- **Through the roof terrace** (5, 6): into the core lobby, at the head of the stair.

**Second lines today:** the bedroom doors and the garage's fire door. Nothing else.

**Can the bedroom floors be locked off at night?** No. On the main floor only the master's own door closes. On the lower floor nothing stands between the lounge's two garden doors and the children's doors.

**Parents and children sleep on different floors.** The master suite is on the main floor; the children and the guest room are on the lower floor, which has the garden doors. If something happens at night, the way from the parents to the children is the open stair, the same way the intruder uses. This is the owner's own arrangement (rule 6.5) and I do not question it. It means the lower floor needs the strongest shell and an alarm the parents hear.

**The garage** holds two cars, a 2.4 m workbench, bikes and the place for a water tank. Tools on a workbench are what a burglar needs for the next door. Once the shutter is down behind him, nobody sees him work on the fire door. The garage has no window, which is good.

## 5. Findings

"Drawing" means the next design must change geometry. "Specification" means products and details chosen later. Costs are in plain words, not prices.

**S-01. The south side is open to the alley along its whole length.**
- Where: v 17.27 to 17.42, u -9.5 to 21.6 (table in 2.3).
- Why: it gives a stranger the court, the south terrace, both stairs, the lounge's porch and the lawns without climbing.
- Measures: the wall the owner has chosen, on the strip's inner line, with no gap at the road end (joined to the road-edge wall) and none at the east end (joined to the east garden wall). It should stand about 2.2 m or more above the alley's ground at every point, stepping down the hill, with a smooth outer face and nothing to hold at its top. Where the garden is higher than the alley (u 14 to 21.6), the retaining wall counts from the alley's side, but its top must not be a railing one can grab. The 2.2 m is a common-practice figure, not a rule I can cite; what the municipality allows is unknown.
- Cost: large. About 31 m of stepped wall.
- Drawing.

**S-02. The children's windows and the family bathroom's windows open onto the stairs beside the alley.**
- Where: openings 32 to 35; `Win(8.9, 15.75, ...)`, `Win(11.45, 15.75, ...)`, `Win(6.0, ...)`, `Win(4.95, ...)`.
- Why: these are the bedrooms of the children, 0.5 to 0.9 m above a public-side stair, with clear glass (stmt-051). After S-01 they are still on the way that anyone uses who comes in by the south gate or the road stair.
- A conflict the next design must solve: the south wall will stand about 1.4 m in front of this glass. At the boys' window a wall 2.2 m above the alley tops out about 1.4 m above the sill. A solid wall there takes sun and view and goes against rule 4.8 (2 m of open ground in front of every bedroom window). See question Q2.
- Measures: on the two bathroom windows a fixed steel grille (cost: small). On the children's windows laminated glass, locking handles, and a roller shutter or a hinged grille that opens from inside (cost: medium, four to six metres of opening). Better still, raise the children's sills or move the stair's landing away from the glass.
- Drawing (wall, sills) and specification (glass, shutters).

**S-03. The north strip is an open, hidden way from the road to the stair window and the garden.**
- Where: v 0 to 0.85 from u 0 to 16.6; the window `Win(7.4, 1.1, 8.8, 1.1, sill=0.5, head=1.6)`; the upper lawn's corner near (17, 0.5); the main lawn's edge u 22 to 26.
- Why: it is the one approach nobody on the owner's side can see, and it ends at a fixed pane 0.6 m above the ground that drops into the middle of the house.
- Measures: a full-height gate (about 0.85 m wide, 2.2 m high, locked) at the garage's north-west corner; the strip closed again where it meets the upper lawn; a guard or fence along the lawns' whole north edge; a fixed grille or laminated glass of a hammer-tested class on the stair window, or the window replaced by the rooflight the owner has already asked for (stmt-090). The LPG bottles in a locked, ventilated cage; the bins in a store away from the wall.
- Cost: small to medium.
- Drawing (gate, fence, window) and specification.

**S-04. There is no second line inside, and the bedroom floors cannot be closed at night.**
- Where: `Door("hall-l", "lounge", ..., 2.7, "open")`, `Door("hall-l", "stair-l", ..., "open")`, `Door("hall", "stair-m", ..., 2.6, "open")`.
- Why: one failed door gives every room. The children are 5.4 m from a garden door.
- Measures, in order of effect:
  - A lockable door set in the lounge's 2.7 m opening, closed at night. Then the lounge's two garden doors are outside the children's night zone. It touches rule 2.4 (no unnecessary doors); the owner decides (Q3). Cost: small.
  - Solid bedroom doors with a bolt or lock inside. Cost: small.
  - An alarm with a "night" setting: contacts on every outside door and reachable window, sensors in the halls and day rooms, a keypad and sounder in the master bedroom. Cost: medium.
  - The lift switched off or key-locked at night. Cost: small.
- Drawing (the lounge door) and specification.

**S-05. Nine sliding glass doors, 16.55 m, and the lower floor's are hidden.**
- Where: openings 6, 14, 15, 17, 19, 21, 26, 27, 29. The lounge's south door (26) stands 5 m back under the living room's overhang, one floor below the terrace, out of sight of the road, the alley and the rooms above.
- Why: a sliding door is the weakest kind unless it is specified with care, and the owner's "hammer" is exactly the test.
- Measures: laminated security glass in every one (it cracks but stays in the frame); frames with anti-lift blocks and multi-point hook locks; a contact on each for the alarm. Ordinary laminated glass delays a hammer; it does not stop it. For the three lower-floor doors and the three south terrace doors add a roller shutter or a folding grille for the night (Q1). As a way to ask suppliers: European classes EN 356 P6B to P8B are tested with a hammer and an axe, and EN 1627 RC2 or RC3 rate a whole door or window. Whether products with these marks are sold locally I could not check.
- Cost: medium to large; shutters on six doors are the big item.
- Specification. Whether the lounge needs both garden doors is a drawing question (Q7).

**S-06. The court joins the south terrace with no gate, and the main front door is hidden in a pit.**
- Where: the joint at u 4.6, v 13.0 to 16.0; the porch `R(0.0, 9.5, 2.0, 11.6)`.
- Why: whoever passes the stair gate, or comes up the court stair, stands at three sliding doors. The front door's recess cannot be seen from the road.
- Measures: a gate or a planted screen with a gate across the 3.0 m joint, so that the court is the visitors' place and the terrace is the family's. A light with a motion sensor and a camera on the porch and the court. A solid front door with a multi-point lock; a grille on the wudu and guest WC windows.
- Cost: small to medium.
- Drawing (the gate) and specification.

**S-07. The road stair's gate can be walked round on three sides.**
- Where: W2 (`RW-W2`, top 1678.30); the railing on `RW-W3a` beside the stair's head; W4 (`RW-W4a` to `c`).
- Why: a gate is only as good as what stands beside it.
- Measures: draw the gate as an element with a height (about 2.2 m, with fixed panels beside it of the same height); carry a tall, open, vertical-bar fence along the road-edge wall from the gate to the south-west corner, and along the forecourt's edge beside the stair's head. Bars keep the view down the hill that the owner asked for (rule 4.11, which is about the court side) and let the road see the stair. S-01's wall closes the alley side.
- Cost: medium.
- Drawing.

**S-08. The garage is on the road, and one fire door separates it from the house.**
- Where: `Door("garage", "ext", 0.0, 3.075, 3.35, "v", "shutter")` and its twin; `Door("garage", "lobby-r", ..., "fire")`.
- Why: a shutter left open, forced, or opened with a copied remote gives cars, tools and a private place to work on the inner door.
- Measures: shutters of a tested security class with motors that lock when closed and a rolling-code remote; the inner door treated as an outside door (steel-faced fire door, deadlock that opens from inside without a key); a contact on both shutters and the inner door; tools in a locked cabinet. The owner's version C of stmt-091 (a small closed lobby with two doors) is the better one for security.
- Cost: medium.
- Specification; the lobby is drawing.

**S-09. The roofs can be reached from the forecourt, and they lead to a rooflight and the roof terrace.**
- Where: bins at `rect(0.0, 0.05, 2.4, 1.05)`; the entrance porch's guard on v 11.6; the rooflight `rect(7.6, 9.6, 9.0, 11.5)`; the ladder in `WATER["roof"]`; the roof over the guest WC `R(2.0, 11.6, 4.4, 13.0)` and opening 4.
- Why: the roof terrace's doors are the least protected on the plan, and the owner wants to sleep there in summer.
- Measures: no fixed outside ladder; reach the top roof by a hatch from inside or a ladder kept locked away. Bins away from walls. Rooflights with a laminated inner pane, not openable from outside, with a steel grille under them. Nothing climbable at the porch's roof edge. The window on the WC roof goes when the hall is built over that roof (stmt-086).
- Cost: small.
- Drawing (ladder, bins, hall) and specification (rooflights).

**S-10. The balconies can be climbed, and the two are 2.1 m apart.**
- Where: columns `C-B/8.45`, `C-B/12.65` beside the garden terrace's guard; `C-M/2.75`, `C-M/6.05`; the gap v 6.2 to 8.3; `TREES`.
- Why: the master bedroom's door and the living room's east door are treated as safe because they are upstairs. They are not out of reach.
- Measures: treat both balcony doors like ground-floor doors (S-05). Balcony fronts that give no grip from below (glass or solid panels, not bars to the floor). A screen 1.8 m high at the east balcony's north end and the master balcony's south end. Trees at least 4 m from any balcony edge; garden furniture not left under a balcony.
- Cost: small to medium.
- Drawing (trees, screens) and specification.

**S-11. The east wall is topped by a handhold, and the garden's north edge has gaps.**
- Where: `GW-E` with its 1.1 m railing; the lawns' north edge, v 0.5.
- Why: the east wall is high enough, but stone joints and a railing make it a ladder. On the north the fence simply stops where the drop is small.
- Measures: flush joints or a smooth face on the outside; in place of the 1.1 m railing a fence about 1.8 m high above the lawn with vertical bars and no top rail to grab, or thorny planting along the foot and top; the same fence along the whole north edge of both lawns.
- Cost: medium.
- Drawing (fence heights) and specification (facing, planting).

**S-12. No lighting, alarm, camera or safe is in the design.**
- Why: after the walls are built, the court, the terraces and the garden are hidden from outside (section 3).
- Measures: lights with motion sensors at the forecourt, the court and its porch, the south gate, the court stair, the lounge's porch, the garden terrace and the north gate. An alarm (S-04). Cameras, if the owner wants them (Q5), looking at: the shutters and the road-level door; the stair gate; the court and the main front door; the south gate; the lounge's porch and the garden terrace; the north gate; the roof terrace. No camera should look into a neighbour's plot or a bedroom. A safe bolted to concrete in the master's dressing room or the household store. Ducts for all of this go into the walls before they are plastered.
- Cost: medium.
- Specification; the ducts need a place on the drawings.

**S-13. Grilles and shutters must not trap the family.**
- Why: every measure above closes an opening. In a fire or after an earthquake the same openings are ways out, and the lower floor's bedrooms have only one inside way, the hall.
- Measures: in every bedroom at least one window whose grille or shutter opens from inside by hand, without a key and without electricity. Gates and shutters with a manual release. An escape engineer or the fire service should check this; I cannot.
- Cost: small, if decided before the products are ordered.
- Specification.

## 6. The planned changes

| Planned for C16 | Effect | What to add so it is not a new gap |
|---|---|---|
| Road stair's gate with intercom stays | Better only with S-07 | A drawn height, fixed panels beside it, a tall bar fence on the road-edge wall. An intercom with a camera. |
| South wall inside the 1 m strip, with a lockable gate near the south-east corner | Much better: closes S-01 | The gate is the weak point: it is the lowest, darkest place, furthest from the road, and no main-floor window sees it. Make it as high as the wall, solid or closely barred with no footholds, self-closing and self-locking, hinges on the inside, a lock that cannot be reached through the bars, a light and a camera. Inside it the lawn is 0.7 to 1.5 m above the alley, so steps are needed. A second gate at the head of the court stair (the owner's choice C in stmt-095 includes one where the court stair meets the garden) keeps a breach of the south gate out of the court and the terrace. Solve the children's windows first (S-02). |
| Kitchen's terrace door hinged, about 1.0 m, with a window beside it | Better: 1 m of door with a multi-point lock in place of 2 m of sliding glass | The new window over the worktop is reached from the terrace: laminated glass, locking handle, and it shares the door's shutter or gets a grille. |
| No door from the dining to the terrace | Better: one opening fewer | If a window takes its place, treat it like opening 16. |
| One wide balcony floor joining the south terrace to the east balcony (a version) | Worse, moderately | It adds the living room's east door and window to what is reached on foot, and brings a walking person to within 2.1 m of the master balcony. It also makes the lounge's porch below darker and more hidden, and its new columns are new things to climb. Add: the gate between court and terrace (S-06), so the whole terrace-and-balcony floor is behind one more line; the screen at the balcony's north end (S-10); the east door specified like the south ones; the tree at (20.6, 14.9) moved, because the new floor's edge would be next to it; a light under the floor at the lounge's porch. The joined floor does not create the owner's worry: the terrace's three doors are already reached in C15. It widens it. |
| Porch steps as wide as the porch | Neutral | None. The lounge's south door stays the hidden door (S-05). |
| Garden store, 3 m², under the garden terrace, door from the main lawn | Worse unless specified | It will hold a ladder, spades and bars in the least seen corner of the field: tools for the doors above and a way up to the balconies (3.6 m). Add: a steel-faced door with a good lock and hinge bolts, no window, a contact on the alarm, the ladder chained inside, and no opening from the store into the house or the cistern. |
| Paved sitting place on the upper lawn | Neutral | Chairs and a table are things to stand on and to throw. Keep it away from the foot of the master balcony's columns and from the guest room's glass. |
| Roof terrace for guests in the evening and for sleeping outdoors in summer | Worse unless S-09 is done | People will sleep there with the lobby door open behind them, so the terrace's edge becomes the house's shell. Add: no outside ladder; the pergola's posts and beams placed so that they do not make a way up from the east balcony or down from the top roof; the 1.1 m guard to the green roof kept, though the green roof itself is 4.7 m and more above the ground; a light and an alarm zone. |
| Rooflight over the stair | Neutral if specified | A laminated inner pane (this also answers the owner's worry about glass falling down the stair, stmt-091), not openable from outside, a grille under it. If it replaces the low north window, it removes opening 23: better. |
| Iranian (squat) toilets | No effect | None. |
| Garage's north-west corner moved to keep 1 m from the road boundary | Neutral | The mouth of the north strip gets wider. Draw the north gate (S-03) and a closed bin and gas store in the same change. |

Two things in the brief that the list above does not name:

- **The entrance hall built over the guest WC's roof** (stmt-086): better. It removes opening 4; the new south window is 4.8 m above the terrace.
- **A north wall on the boundary** (stmt-090, a version): better for the strip, which disappears. But if the neighbour later builds against it, his roof may become a way onto the green roof, the roof terrace and the rooflights. Unknown; ask before choosing.

## 7. Questions for the owner

Each can be answered with a letter.

- **Q1. What closes the reachable glass at night?** A: roller shutters on every opening of the lower floor and on the south terrace's doors and windows; laminated glass and alarm elsewhere. B: fixed or hinged steel grilles on the windows, shutters on the doors only. C: laminated security glass, strong locks and an alarm, no shutters or grilles. D: A for the lower floor only, C for the main floor. I would take A or D: the children sleep on the lower floor.
- **Q2. The south wall in front of the children's windows (about 1.4 m from the glass).** A: solid, about 2.2 m above the alley: full privacy, less sun and view. B: solid to about 1 m, vertical bars above: light and view stay, people in the alley can look in. C: bars only. D: redraw so that the children's windows are not beside the alley (raise the sills, or move the stair). I would ask for B and D to be drawn side by side.
- **Q3. A lockable door between the lounge and the lower hall, closed at night.** A: yes. B: no; rely on shutters and the alarm. I would take A; it is one door.
- **Q4. The forecourt.** A: open to the road as drawn; the shutters and the front door are the line. B: a fence and a sliding gate on the road boundary. With only 1.5 to 3.4 m between the boundary and the shutters, B means two gates to open for every car. Whether the municipality allows it is unknown.
- **Q5. Alarm and cameras.** A: both. B: an alarm only. C: neither.
- **Q6. A dog.** A: yes, and the garden is planned for one (a run, a kennel, fences a dog cannot pass). B: no.
- **Q7. The lower floor's garden doors.** A: keep all three sliding doors. B: the lounge's hidden south door becomes a window with a high sill, and the porch steps are reached from the garden terrace. C: keep all three, but hinged doors with a fixed pane beside them, as chosen for the kitchen.
- **Q8. How high may the boundary walls and fences be, seen from outside?** A: about 2.2 m or more everywhere, if the municipality allows. B: about 1.8 m with thorny planting. C: as the neighbours have them.
- **Q9. The south gate.** A: used daily by the family: self-locking, opened by a keypad or key from both sides. B: a service gate, kept deadlocked and opened a few times a year. C: with an intercom, as a second visitors' entrance. A or B decide the lock, the light and whether a path to the house is drawn.

## 8. What I could not check

- Local crime patterns, and which methods are common in the area.
- The municipality's rules on wall and fence heights, on building on a boundary, on spikes or wire, and on a gate onto the alley.
- The neighbours' buildings on the north, east and south: their heights, windows and roofs, and whether anything of theirs helps a climber or watches the owner's walls.
- The alley: whether it is lit, who uses it, where it leads below, and its real ground levels once it is built.
- The road's real edge and level; the site is unconfirmed, so every level here is from the survey as extracted.
- Products: which doors, glass, shutters, grilles, locks and alarms are sold locally, and their tested classes.
- Details the study does not hold: the gate's design, railing designs (the 3D model shows vertical bars, which is a picture, not a choice), the canopy over the south glass, whether the open slats carry a person, the top roof's edge, hatches into the closed spaces under the forecourt slab and the garage, the lift's controls.
- Escape in a fire or an earthquake with shutters and grilles in place (S-13): this needs a specialist.
- Electrical design: there is none yet, so lights, alarm and cameras are only named here.

## How I measured

From the study folder, without running `build.py` or `export.py` and without changing any file:

- `design.build()` for rooms, doors, windows and terraces; `design.structure()` for wall tops and feet.
- `engine.GroundModel(opt)` and `engine.zg_safe(u, v)` for the natural ground and the finished levels, sampled along v 0.45 (north strip), v 17.9 (alley), 0.6 m outside `GW-E` (east), and at the road boundary.
- `structure.site_walls(gm, elements)` for the height of every garden and site wall; `checks.guards(opt, gm, elements, walls)` for where a 1.1 m guard is drawn and where it is not.
- Sill heights: each window's sill level less the level of the surface 0.8 m outside it.
- Distances to the road boundary are square to it (`design.bline`). Indoor distances are my own measure along the plan.
- Reach figures (a person's hands at about 2.2 m above the feet) and all grades are my judgement, not measured.
