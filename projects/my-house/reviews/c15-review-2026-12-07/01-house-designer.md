# C15 review 1: a house designer's read (2026-12-07)

Judge result reviewed: `projects/my-house/design/985_2026-12-07_claude-c15/reviewed-1/judge.json`,
`export_sha256` = `6de4628581866102fb5f56ed41c934488cfe445e7b14f79e2ea0cbe83ac04928`

Result line, unchanged: *"c15: 3 FAIL, 97 pass, 2 not checked. Limits: 2 confirmed by the owner, 27 agent inferences, 2 agent assumptions. Growth: checked against c14. Exploratory study: size, garden, rooms and growth only; no engineering check."*

Independent reviewer agent, read-only, briefed as a residential architect who did not draw the plan. Reviewed: `projects/my-house/design/985_2026-12-07_claude-c15/` (`design.py`, `report_text.py`, `index.html`, `checks.py`, `checks.json`, the drawings `road`, `main`, `lower`, `sections`, `site`) against `projects/my-house/design/OWNER_DESIGN_RULES.md` and the owner's statements stmt-056 to stmt-066. The 3D model (`3d.html`, `views/`) was being rebuilt during this review and is **not** reviewed.

Nothing in this report is an approval. C15 is a concept study: not engineered, not permit-ready, not code-checked.

## How to read the evidence

- **Measured**: I computed it from the study's own model in scratch scripts outside the repository (`design.build()`, `engine.GroundModel`, `engine.clear_geom`, `engine.walls`, `engine.zg_safe`, `checks.guards`, `structure.site_walls`, with shapely), or read it off `checks.json` / `judge.json`.
- **Judgement**: my opinion as a designer.
- **Estimate**: a number I worked out for something that is not drawn.
- Plan frame: u = metres east, v = metres south. Levels: road 1677.50, main 1673.60, lower 1670.00, main lawn 1667.60.
- I changed no file except this report. I did not run `build.py`.

## The worst problem

The south-east corner of the lower floor (the lounge's porch, the porch steps, the garden terrace) is what C15 is about, and it is the place the owner complained about twice (stmt-058: *"I see a wall between ... the loggia and garden terrace"*; stmt-059: *"Where there is the desk and the chairs ... It's blocked"*). On the lower-floor plan this corner is wrong in three ways at once:

1. A solid brown wall is drawn across the head of the new porch steps. There is no wall there above the floor (D-01).
2. The concrete wall that stands 3.6 m high along the porch's east side is not drawn at all. The plan shows the porch open to the lawn, with a 2.38 m drop and no guard (D-01).
3. The table and bench that moved to the garden terrace stand in the one opening between the porch and the terrace. 0.65 m of it is left. The page says the two are "open to each other" (D-02).

The big moves of C15 are sound: the garden stair on the south side, the clear lawn, the balcony corner taken back, the lobby with the household store. The page's main numbers are true (see "Sentences I checked and found true"). The faults are at the joints.

---

## A. The owner's points of 7 December, one by one

| Owner's point | Verdict | What I measured |
|---|---|---|
| A way from the road to the main lawn: open, easy to see, across no sitting place (stmt-059) | **Done** | Road stair 12 + 12, court stair 24, garden stair 8 + 8: 64 steps. From the foot of the road stair's second flight the court stair and the garden stair lie on one straight line along the south side, about 22 m long (judgement: very easy to find). No guard line crosses it (`checks.guards`, lower plan). It touches none of the porch, the terraces or the balconies. Width: 1.40 m, 1.27 m, then 1.27 m on the plan and 1.15 m between the house wall and the kerb wall's drawn face on the garden stair (D-06). No way without steps, as before; the page says so. |
| The same, for the **upper** lawn (*"If you want to go to the upper lawn or just continue"*) | **Half done; in one way worse** | From the foot of the court stair to the upper lawn: 8 steps down, 8 up the porch steps, across the porch, through the gap to the garden terrace, past the new table (0.65 m free), across the terrace. C14 had a level walk to the porch. The page names the 8 down and 8 up; it does not name the table (D-02). |
| The road stair's wall (stmt-059) | **Done, with a leftover** | The top of the wall on the court side stands 0.02 to 0.89 m above the step beside it (C14: up to 3.85 m). The page's "at most 0.89 m" is right. The top is stepped in runs of four steps, so at the low end of each run 0.75 to 0.89 m of solid wall is left, and "a 1.1 m railing stands on it" would put the rail's top up to 2.0 m above that step (D-07). |
| The forecourt (*"a wooden floor ... I don't know the reason"*) | **Answered; drawn right; not smaller** | One paved surface: 17.1 m² on fill and 19.4 m² on a slab on piers. Unchanged in size. The page says it was not cut back and why. Judgement: the reason holds (the south shutter is at v 5.35–8.7; the slab south of it is the way to the front door and the stair head). |
| The balcony corner taken back (stmt-059) | **Done** | The east balcony ends at v 13.0, 11.3 m² (C14: 14.2). The corner column is out of the structure list. The south terrace is 35.4 m² without the walkway. A guard runs along the terrace's east edge (u 15.4, v 13.3–16.4). The balcony and the terrace share 0 m of edge. |
| More outdoor area (stmt-058, stmt-059; the owner's choice C, stmt-060) | **Done within choice C** | Grass between the wall faces: 112.4 m² by my own count (page: 112; C14: 99). Largest clear rectangle of the main lawn 4.50 × 6.75 m; largest circle 6.2 m across. "Open-air ground to be on" 227 m² (C14: 214): right as defined, but it counts the lawn to the walls' centre lines and the 36 m² forecourt where the cars turn; with the lawn between the wall faces it is 219 m². The gain is 13 m², against the "14 to 17" the owner was told; the page says so. The building still covers 230 m², by the owner's choice. |
| A wudu room separate from the toilet (stmt-063) | **Done as a room; not finished as a design** | Its own room, 1.79 × 1.70 m inside (3.04 m²), own door from the hall, no pan; the guest WC's door is 3.0 m away. But the taps are drawn on the seat, the door stands on the hall's axis, and the window is beside the front door (D-04, D-05). The rules file says to ask the owner for its size with the drawing; the page does not ask. |
| The walk-in pantry (stmt-064) | **Done** | 4.41 m² inside (rule 1.5: 4–5), door exactly opposite the kitchen's opening, 2.20 m across the hall. Small faults in D-08. |
| The lobby with the household store, option D (stmt-061) | **Done** | Lobby 1.63 × 1.74 m (2.8 m²), open 1.0 m to the hall. Store 6.9 m². Guest room 16.64 m² on the grid, 14.55 m² inside. The store's door is 0.78 m (D-09). |
| The lift unchanged (stmt-062) | **Done** | Same shaft and car as C14 in `design.py` (no line changed). |
| No road-level WC (stmt-065) | **Done** | No wet room on the road level. |

---

## Findings

### D-01 · blocker · Lower floor plan, lounge porch, u 15.4–18.0, v 10.95–16.0 · the plan draws a wall that is not there and leaves out one that is

- **Measured: a wall drawn across the head of the porch steps.** `drawings/lower.png` draws a solid brown wall at v 13.76 from u 15.4 to 16.7, across the top of the 8 porch steps. It is `PS-N`, the wall under the edge of the porch slab; its top is at the porch floor (1669.95–1670.00). People walk over it. The plan's own legend says solid brown is a retaining or site wall and dashed brown is a foundation under the floor. It is drawn solid because `structure.draw_on_plan` draws every derived site-wall run solid unless its name starts with `RW-`, `FW-` or `RC-`. A second stub (`SW-31`, 0.36 m high) is drawn 0.26 m into the foot of the same steps at v 16.0.
- **Measured: a 3.6 m wall not drawn.** `RC-18L` runs along the porch's east side, u 18.0, v 12.8–16.0, from 1666.6 up to 1673.60. That is 3.6 m above the porch floor and 6.0 m above the main lawn. Section G–G shows it. The lower plan does not: `structure.plan_for` puts a wall on the plan of the floor at its **top**, so this wall appears only on the main-floor plan, dashed, under the open slats. On the lower plan the porch's east edge shows no wall and no guard, with the lawn 2.38 m below and a bench standing in front of it. `checks.guards` draws no guard there because it counts `RC-18L` as a wall that rises.
- **So** the plan tells the owner the porch is open to the lawn on the east, and that the steps are walled off at the top. The model says the opposite in both places. The check "4.11d no rail closes a way" passes because it tests guard lines only, not walls drawn on the plan.
- **Measured: the same fault on the main floor.** `RC-0`, the west wall of the main-floor porch (u 0.0, v 9.5–11.6), runs up to the road slab in the structure list. The main plan shows a blue guard line there, not a wall. This matters for the wudu room's window (D-05).
- **Judgement: the wall itself has no reason left.** In C14 `RC-18L` carried the terrace and the walkway. In C15 there is a column on its line at (18.0, 13.0); south of it the wall carries only the frame of the open slats. The page says one thing about it: "Its east concrete wall ends at the garden stair." The owner asked about exactly this wall (stmt-058), and rule 7.5 says a design should not put a solid wall between two outdoor places that belong together without saying why. With it, the porch is a slot 2.6 m wide between two solid walls that looks at the south boundary and never sees the lawn it now leads to.
- **What I would do.**
  1. Draw every wall on the plan of each floor it stands above, and draw a wall whose top is at the floor dashed. Then look at all three plans again.
  2. Keep the column at (18.0, 13.0). South of it, replace the wall by a 1.1 m guard, or say on the page why it must stay. An engineer decides; the page must not be silent.
  3. Extend check 4.11d: no wall drawn solid may cross a joint either.

### D-02 · major · Lower floor, garden terrace, u 18.0–20.25, v 8.3–12.8 · the table that left the porch now blocks the porch's only opening to the terrace

- **Measured.** The opening between the porch and the garden terrace is on u 18.0 between the column at v 10.95 and the wall end at v 12.8: 1.85 m on the grid, 1.675 m clear of the column. The new bench stands at u 18.20–18.65, v 10.95–12.15, 0.20 m in front of that opening, and the table beside it at u 18.78–19.58. Free passage left: v 12.15–12.80, **0.65 m**, against the terrace's south guard.
- **Measured.** Past the table to the east there is 0.67 m to the guard. The "table for four" has a bench for two and one chair: three seats. No chair fits on its east or south side (0.67 and 0.65 m to the guards).
- **The page says** "The porch, the garden terrace, the upper lawn and the guest room's terrace are one level and open to each other" and check 4.12 lists "loggia → t-low, on paving only" as the wheelchair's way. 0.65 m is not a way for a wheelchair, and it is a squeeze on foot. The code comment calls the bench "built against the house wall": there is no house wall there, only the opening.
- **Why it matters (judgement).** This opening is the only outdoor link between the two lawns: upper lawn → terrace → porch → porch steps → main lawn. It is also the owner's own complaint moved one bay: *"Where there is the desk and the chairs outside ... They cannot traverse there."*
- **Measured: it is not only the furniture.** The terrace is 2.25 × 4.5 m. The lounge's east door takes v 9.0–10.8 and the opening to the porch v 11.1–12.8. Only 0.7 m of its length is in front of neither. A table for four cannot stand on this terrace and leave both ways clear.
- **What I would do.** Say so on the page, then let the owner choose (it belongs in decision 4): (1) the table back in the porch, which is covered and 13 m² when whole, with the family's steps outside it (decision 4, option B); (2) a paved sitting pad of about 5 m² on the upper lawn's strip north of the terrace (estimate, not drawn; the owner allows paving, stmt-059); (3) a bench only on the terrace, no table. Whichever it is, keep 0.9 m clear through the opening, and make the route check walk it with the furniture in place.

### D-03 · major · Lower floor, stair, u 6.8–8.0, v 1.1–5.9 · a closed, unused space, which rule 2.3 forbids; the flight beside it is still a tunnel

- **Measured.** The space under the upper flight is walled in: 5.76 m² on the grid, about 4.0 m² inside. The page calls it "closed and unused". Rule 2.3: "No voids, leftover holes ... Every square metre belongs to a usable room." The rules file says a design that breaks a rule is not shown as an option or a compromise.
- **Measured.** The author's check "2.3 no leftover holes · lower" passes because the space was merged into the room called STAIR (`R(*STAIR)`). The check cannot see it. The judge sees it as 5.8 m² more circulation and fails that row.
- **Measured: what the wide steps bought.** First step seen from 84–86 % of the hall (my grid and the author's), from the lounge's opening 0 to 70 % of the riser depending on where you stand, from the girls' door 80 %, the boys' door 95 %. From in front of the lift and from the lobby: 0 %. From inside the lounge: 31 % of the floor sees some of it. The page's sentences on this are true.
- **Measured: what option B would cost.** With steps 1.7 m wide (the author's option B, decision 2): hall 81 %, lounge's opening 0 to 60 %. So "seen less well" means three points less in the hall and ten at the best spot in the opening. Pulling the foot 0.62 m south did most of the work, not the last 0.6 m of width.
- **Judgement.** Above the two wide steps the lowest flight still climbs 10 risers between two solid walls about 1.15 m apart, with no window. The owner's words were "very dark ... seems narrow" (stmt-056). The road and main floors have no wall between the flights (stmt-040); the lower floor has a 0.25 m wall with a sealed space behind it. Also, the west 1.2 m of the two wide steps leads up to a blank wall.
- **What I would do.** Not a sealed void. Either (1) option B: the store back, and state the measured cost above; or (2) take out the wall on the flight's west side (a balustrade instead), so the lowest flight is open to the space under the upper flight and reads 2.3 m wide, with low shelves or a bench in the alcove. An engineer says whether that wall is needed. Put (2) to the owner beside A and B.

### D-04 · major · Main floor, wudu room, u 0.0–2.0, v 7.5–9.5 · a room is drawn, a washing place is not

- **Measured: the fixtures.** The bench is on the west wall (u 0.30–0.75, v 7.85–9.25). The two taps are drawn at u 0.52, in the middle of the bench's own depth. A line stands 0.10 m in front of the bench (u 0.85); the code calls it a floor channel and draws it in the style of a shower's splash wall. As drawn, a person sits on the taps. A wudu place needs the tap on a wall with a trough or channel under it, and the seat 0.5–0.6 m in front, facing it. The owner has already said this about showers: *"I don't think you have thought about ... the placement of the valves or faucets"* (stmt-040).
- **Measured: privacy.** The door (0.8 m, u 2.0, v 8.35–9.15) is in the end wall of the family hall, on the hall's axis. With the door open, a point in the middle of the hall sees 56 % of the wudu room's floor and 9 of 14 points along the bench; the foot of the stair sees 48 % and 7 of 14; the dining's opening sees 32 %; the front door's threshold sees 5 of 14 bench points. People bare their arms and feet here, and guests stand in this hall.
- **Measured: the door's sweep** leaves a free floor of 1.09 × 1.70 m between the channel line and the east wall, of which the leaf takes a quarter circle of 0.8 m. It hits nothing. Tight for two people.
- **Measured: "4 m from the front door"** (three places on the page, and REASONS). The wudu door and the front door are in the same wall line, 1.70 m apart centre to centre, about 2.0 m to walk round the corner. The 4.0 m is the walk to the middle of the room. Say "its door is the first on your left, 2 m from the front door". The position itself is good (judgement): wudu at the entrance is right.
- **Not asked.** The rules file (6.1) says: ask the owner for its size with the drawing. None of the four decisions does.
- **What I would do (estimate, not drawn).** Taps and channel on the south wall under the window, the seat facing them. The door at the north end of the east wall, hinged on its south jamb, so the open leaf stands between the hall and the washing place; move the coat cupboard 0.4 m east for it. Ask the owner: one place or two, and is 3 m² enough.

### D-05 · minor · Main floor, wudu room's window and the porch, u 0.0–2.0, v 9.5–11.6 · inside the letter of rule 6.9; the costs are not all named

- **Measured.** The window (0.70 m wide, sill +1.6 m) is in the back wall of the covered porch. The porch is 2.0 × 2.1 m, with a roof 3.9 m up, closed on the east by the front-door wall and on the west by a full-height wall (`RC-0`, not drawn as a wall on the plan, D-01). It is open to the court only on its south side, 1.95 m from the window. So the window gets second-hand light across a covered recess. Rule 6.9 as written (a window in an outside wall, paving in front below the sill) is met. The agent's own reading there ("open air over the ground or a terrace") is met weakly. The page is honest that this is the owner's to decide (decision 3).
- **Measured: not named on the page.** The window is in the wall that meets the front door's wall at the porch's corner, 0.55 to 1.25 m from that corner, with its sill at head height. Whoever waits at the front door stands about a metre from it. Judgement: frosted glass keeps eyes out; it does not keep sound in or steam off the visitor.
- **Measured: option B of decision 3 is real.** On the north wall under the garage the ground is 0.2 to 0.6 m above the floor at u 5.5–6.5, so a high window is possible there, and only there (further west it is 1.7 to 3.5 m above the floor). "About 5 m from the hall along a passage" is fair.
- **Measured: the walls.** Ground behind the north wall 0.9 to 1.7 m above the floor, behind the west wall 1.4 to 1.9 m. The page's "up to 1.8 m" is right. The room lies under the garage's south bay and under the shutter line where the page puts the garage's trench drain. An engineer's matter; the page should name it.
- **What I would do.** Keep the question as it is, and add the front-door cost to it.

### D-06 · minor · Garden, garden stair and porch steps, u 9.74–18.98, v 13.76–17.27 · comfortable steps, tight at three points

- **Works (measured).** 16 risers of 149 mm with 320 mm goings (2 × rise + going = 0.617 m) and a 2.70 m landing. The stair lies 0.0 to 0.92 m above the natural ground (highest at the landing's east end); the page's "at most 0.9 m" is right. The kerb wall stands at most 1.06 m above the ground just south of it at any one point; the page's "up to 1.5 m" is the whole run's top against its lowest foot, so it overstates. Headroom is not a problem anywhere: 3.07 m under the beam at v 13.0, more elsewhere; the south terrace overhangs the first flight by 0.4 m at 3.2 m. Judgement: this stair is on the sunny side, which matters for ice.
- **Measured: the corner.** The porch steps arrive on the landing between u 15.4 and 16.7. The second flight of the garden stair starts at u 16.74. So its top riser is 0.04 m from the corner of the porch steps' east wall. Someone coming down the east side of the porch steps and turning left steps straight onto a nosing, and a handrail cannot turn there. The landing in front of the porch steps is 1.27 m deep on the plan (1.15 m to the kerb wall).
- **Measured: the width.** The band is 1.27 m; between the house wall and the kerb wall's drawn face 1.15 m (author: 1.12 m, "1.10 m clear"); between two handrails about 1.0 m (estimate). The porch steps are 1.075 m between walls. Two people cannot pass comfortably. The south envelope line is at v 17.42, 0.15 m beyond the kerb, so it cannot grow south.
- **Measured: the foot.** The last riser is at u 18.98 and you step onto grass in a tail of lawn 1.27 m wide. Judgement: grass at the foot of the only stair to the lawn becomes mud; it needs a paved apron of about 2 m² (estimate), which comes off the 112 m².
- **Measured: the windows.** The first flight runs 0 to 1.15 m from the girls' window (u 11.45–14.75). On the top landing and the first four treads a walker's eyes (1.6 m) are above the sill; from the fifth riser on they are below it. The court stair's last flight passes the boys' window 0.41 m above their floor. The page states this, and the owner chose curtains (stmt-051). New in C15 (judgement): this is now the main way for people from outside, not a family walk.
- **Drainage (judgement).** 40 steps in one line bring the court's and the stairs' rain to the landings against the children's wall and on to the lawn's corner. The page lists channels and catch pits in words; none is sized. For the engineer.
- **What I would do.** Start the second flight one going (0.32 m) further east, or end the porch steps one going further west, so the corner has a landing. Pave the foot. Ask for 1.2 m between handrails on the porch steps at least, by taking 0.15 m from the porch's dead east strip.

### D-07 · minor · Road stair and its wall, u -9.0 to -3.0, v 11.6–17.1 · the view is open; the wall top and the drawings need one more pass

- **Measured.** The six runs of the wall stand 0.02–0.89 m above the steps (check 4.11c is right). The wall's face towards the court is 0.75 to 4.0 m high, as it must be: it holds the stair.
- **Judgement.** The top is stepped every four risers. A top that follows the pitch would be a constant low kerb of about 0.15 m with the rail at one height above the nosings: that is the "regular thing that people use" the owner asked for. As described, a 1.1 m rail on a stepped wall ends up between 1.2 and 2.0 m above the steps.
- **Measured: the plans.** On the main plan the north side of the second flight is drawn as three brown walls side by side, each with its own blue guard line (`RW-W3d–f` at v 15.545, and the derived `SW-5` at v 15.37 and `SW-20` at v 15.72). It is one wall with one railing. On paper this side looks heavier than before, at the place the owner named. The road-level plan shows the stair's walls and not its steps, although that is the floor you take it from.
- **What I would do.** Rake the wall's top. Draw one wall and one rail. Draw the first flight on the road plan too.

### D-08 · minor · Main floor, pantry, u 4.6–6.8, v 4.8–7.3 · right size and place; the inside can hold more

- **Measured.** Clear 1.92 × 2.29 m, 4.41 m². Shelves on two walls: 3.4 m run, 0.4 m deep. Free floor 1.35 × 1.75 m, of which the 0.9 m door leaf sweeps a quarter circle. The door hits nothing. The west shelf is drawn 0.13 m off its wall (u 4.88; the wall face is at 4.75).
- **Measured.** Island to the middle of the pantry: 4.9 m (page: 5.2 m), across the hall, no door on the kitchen side.
- **Measured: "where the ground is at floor level already".** The natural ground is 0.2 m above the floor at the west wall and 0.5 to 0.8 m below it at the east. Near enough. Its dig is 1.8 m³.
- **Judgement.** With a sliding door, or one hinged to open against the hall's cupboards, shelves go on three walls with a 1.1 m aisle: about 5.6 m of run instead of 3.4 m (estimate). No vent is drawn; the page says so. The slab stands partly on the pile wall's cap, partly on the hill, partly over the drained gap: one line in the limits should say that.
- **What I would do.** Sliding door, U-shaped shelves, a vent to the gap under the garage.

### D-09 · minor · Lower floor, lobby, household store and guest room, u 9.4–16.6, v 1.1–6.2 · works; the 0.78 m door can be wider for 0.6 m² of dead corner

- **Works (measured).** The lobby is open 1.0 m to the hall. The guest door opens into the guest room and clears the wardrobe (0.03 m) and the first bed (0.15 m). The store's leaf has 0.78 m of wall to slide along and stays 0.58 m clear of the riser box. No room is reached through another.
- **Measured.** The store's opening, v 4.365–5.145, is the whole clear length between the guest room's wall and the lift shaft's wall: no jamb on either side. A leaf and frame leave about 0.70–0.75 m to walk through (estimate). It is cut in `LW-11.4`, which the structure list names as a bearing wall.
- **Measured.** In the guest room the corner u 11.46–12.15, v 3.30–4.24 (0.65 m²) lies behind the door's swing and beside the wardrobe: nothing can stand there. The page says a wider store door "would make the bedroom smaller than the 16.6 m² you chose". True by 0.6 m² of that corner only.
- **Measured: the guest room.** 4.99 × 2.92 m inside. Beds 1.10 m apart (C14: 1.5 m), wardrobe 0.73 m from the first bed, 0.99 m at the beds' feet. The armchair of C14 is gone. The page states all of this.
- **What I would do.** Give that corner to the lobby (the wall steps 0.9 m north between u 11.4 and 12.1): a hinged 0.9 m store door fits. Tell the owner it costs 0.6 m² that no furniture can use.

### D-10 · minor · `index.html` / `report_text.py` · sentences that are not true of C15

| Where on the page | Sentence | What is true (measured or read) |
|---|---|---|
| "What you answered before", winter morning sun | "A 0.7 m recess would give the garden doors about **0.0 h**" | `report.py` sets `sun_half=0.0`. C13's and C14's pages say 2.0 h, and this page's own check 4.1b says "about 2 h". |
| "Weak points carried over" | "Sacks and bulk goods go to the store under the stair on the lower floor, by lift." | C15 closed that store. |
| Reasons, Living | "its own way in from the hall meets the bookcase screen after 0.7 m, so in use people come in through the dining" | The screen stands 1.04 m from the wall face (1.10 m on the grid); the same page says 1.0 m four times. |
| "What you answered before", the grandparents' room | "shelves go on the walls and in the dressing room" | The dressing room is the household store now. |
| Answers, IDEA, REASONS, main-floor note | the wudu room "4 m from the front door" | Door to door 1.70 m (D-04). |
| Lower plan label and page | garden terrace "table for four" | Three seats drawn (D-02). |
| Answers and lower-floor note | porch, terrace and upper lawn "open to each other" | 0.65 m at the table (D-02). |
| Review, garden stair | kerb wall "up to 1.5 m high" | At most 1.06 m above the ground beside it at any point (D-06). An overstatement. |
| `drawings/site.png` legend | "A–A to D–D: the four section cuts" | Eight cuts, A to H, are drawn. The site plan shows three trees; the lower plan four. |
| Outdoor stairs table | court stair "→ garden walk" | No place on the C15 plans has that name. |
| Decision 1 | the 9 m³ "are for the wudu room" | Main-floor digging 8.0 → 16.3 m³: about 6.5 m³ for the wudu room, 1.8 m³ for the pantry; the lawn adds 0.8 m³. The review's "nearly all" is closer. |

The page's sentences about the 3D model ("drawn with the project's own renderer", "0.0 MB", "every view was looked at again in a browser") were not checked here. The owner chose three.js (stmt-066); whoever rebuilds the model should read those sentences again.

### D-11 · minor · `checks.py` · checks that pass without testing the thing

- **2.3 no leftover holes**: cannot see a void that is merged into a room polygon (D-03).
- **4.11d no rail closes a way**: tests blue guard lines only. A wall drawn solid across a joint (D-01) and furniture in a joint (D-02) pass.
- **4.12 "loggia → t-low, on paving only"**: tests a shared edge of 0.9 m at one level, not what stands on it (D-02).
- **8.10 every outdoor sitting place fits a table**: the lounge's porch was taken off the list, though a bench is drawn in it. The garden terrace passes on area (9 m²) while its table blocks a way.
- **§7.7 "furniture within 0.6 m of a guard: none"**: true, and it is why the table stands where it does. A rule on guards was met by blocking a way.
- **§7.20 text matches the geometry**: 16 numbers; it does not include "4 m from the front door" or the sun hours.
- **§7.3 one set of supports in plans, sections and 3D**: counts `RC-18L` and `RC-0` as drawn because they appear on some plan, not on the plan of the floor they stand on (D-01).
- **Earthworks**: `engine.earthworks` skips every region of kind stair, so the garden stair's fill (up to 0.92 m deep, about 2–3 m³ by my estimate) is in neither total. Small; say so.
- What I checked myself and agree with: the 14 hinged doors (no leaf meets furniture or a wall), the sliding doors, the sight lines (D-03), the guard lines (no drop of 0.6 m is left open **on the edges the check can see**), the road stair's wall heights, the lawn numbers.

### D-12 · minor · Decisions 1 to 4 at the end of the page · are the options fair and the costs true?

1. **The digging for the wudu room.** Numbers true: 329 against 320 m³. Fair, with two additions: the split in D-10, and that the cost is not only cubic metres but two tanked retaining walls holding 0.9 to 1.9 m under the garage's car bay. Option B ("I found none") I could not better: I found no other place beside the hall with an outside wall.
2. **The stair's foot or the store.** Option A's cost is stated ("closed and unused") but not that it breaks rule 2.3. Option B's cost ("seen less well") is true and small: 81 % against 84 % of the hall, 60 % against 70 % at the best place in the lounge's opening (measured, D-03). A third way is missing: open the flight's side wall. As written the question leans to A.
3. **The wudu room's window.** Fair. "Under a roof 3.9 m up" and "open to the arrival court on the south side" are true. Add that the porch is closed on its other three sides and that the window is a metre from where a visitor stands (D-05).
4. **The lounge's porch.** Not fair to A. "The table stands on the garden terrace, 3 m away" leaves out that it stands in the opening between the two places, that it seats three, and that no position on that terrace clears both ways (D-02). B's "about 5 m² less lawn and more wall" is an earlier reviewer's estimate and is labelled so; B would also give back the level walk from the court stair to the porch, which the page counts as a cost elsewhere and not here.
- **Questions that are missing.** The wudu room's size (rule 6.1). The garden store: the C14 review said the owner should see that choice first; C15 took the store out and says so in one sentence. The lawn mower and garden tools now have no place at the lawn's level, and every way to it has 16 steps or more. And the wall `RC-18L` (D-01).

### D-13 · note · Things that got worse than C14, in one list

All measured or read; most are stated on the page, the two marked * are not.

- From the foot of the court stair to the porch, the terrace and the upper lawn: 8 steps down and 8 up, where C14 had a level walk.
- The porch: 13.1 → 10.2 m², of which 5.3 m² is under the living room; the 2.9 m² east of the steps is a dead end 1.05 m wide with a bench.
- \* The opening between porch and terrace: 1.675 m → 0.65 m free (D-02).
- Storage on the lower floor: the store under the stair (4.0 m²) and the garden store (3 m², never counted) are gone. The household gains the 6.9 m² room behind the lift; the guest loses it and has a 2.0 m wardrobe.
- \* Outdoor tools: no store at the lawn's level any more.
- Guest room: beds 1.5 → 1.1 m apart; one armchair less.
- Boys' wardrobe: 2.0 → 1.8 m long; its south end stands 0.55 m in front of the last 0.3 m of the window.
- Floor area +9.5 m², digging +9 m³, halls and stairs +9.1 m² (the judge's three FAIL rows; the page explains each).

Better than C14 and worth saying: the lawn (99 → 112 m², rectangle 3.25 × 6.25 → 4.50 × 6.75 m), no column in the lawn, the opening over the porch whole again so the lounge's south glass gets its sun back, the drying line 16 m from the laundry instead of 19 m, the stair's foot, the household's access to its store.

### D-14 · note · Smaller items I looked at and accept

- **Boys' room.** The way from the door past the bed to the desks is 0.65 m at its narrowest (bed corner to wardrobe corner) and 1.25 m beside the bed. The wardrobe clears the column by 0.07 m. Works.
- **Master bed's panel.** A fin 0.08 m thick and 0.89 m long (u 13.24–13.32, v 3.46–4.35) carries the dressing wall's line behind the bed's south 0.45 m and its table. The dressing door, open, stands 0.29 m in front of it and does not touch it. It works on paper; built, it should be a stub wall of 0.10–0.12 m, not a panel standing free at a room's entrance (judgement).
- **Bookcase screen.** 1.04 m inside the opening, 1.6 m long, covering the whole 1.2 m opening; 1.0 m to pass on the north, open on the south. A deliberate screen for rule 3.1; acceptable. The stale sentence is in D-10.
- **Trees.** Trees 1 and 2 stand 1.8 and 1.9 m from the east garden wall, tree 4 1.4 m from the wall between the lawns, all in 1.3 to 2.6 m of fill behind retaining walls (the code comment says "2 m or more"; the page does not). Tree 4 stands 4.2 m in front of the guest room's garden door, which already has 1.2 h of December sun. For the engineer and the gardener.
- **Front door.** Open at 90°, its leaf stands 0.45 m in front of the west half of the opening to the hall and leaves 0.90 m to the shoe bench. Carried over from C13; with the wudu door round the same corner it is worth one look.
- **Rules.** Apart from 2.3 (D-03) and the notes of 7.5 (D-01) I found no owner rule that C15 breaks. Rule 6.9 for the wudu room is the owner's call (D-05). Rule 8.9: the growth in digging and circulation is shown as FAIL and asked, as it should be.

---

## Sentences I checked and found true

Measured unless marked. Grass between the wall faces 112 m² (mine: 112.4). Largest rectangle 4.50 × 6.75 m. 64 steps from the road, 16 from the lounge. Landing 2.7 m. Garden stair at most 0.9 m above the ground (0.92). Road stair's wall at most 0.89 m above a step. East garden wall's outer face 1.05 m from the east boundary. Building 230 m². Floor 449.9 m² (124 + 163 + 163). East balcony 11.3 m², south terrace 35.4 m², porch 10.2 m², steps 2.9 m². Wudu 1.79 × 1.70 m, 4.0 m² on the grid; guest WC's door 3.0 m away. Pantry 4.4 m², 2.2 m across the hall. Store 6.9 m², lobby 2.8 m², guest room 16.6 / 14.5 m². Stair foot 0.62 m out, two steps 2.3 m wide; seen from 86 % of the hall and from the southern part of the lounge's opening. Boys 0.65 m. Guest beds 1.1 m apart, wardrobe 0.73 m. Gap under the garage 37 m². Lift, road level and every room named "not changed": no line changed in `design.py`. "The garage's corner stands 0.6 m from the road line": 0.60 m along the wall line, 0.53 m square to the boundary, 0.31 m from the wall's outer face; the conclusion (the house cannot move west) holds. The judge's result line and its five rows on the page match `reviewed-1/judge.json`.

---

## The three most valuable improvements, in order

1. **Make the lower plan's south-east corner tell the truth, then decide about the wall.** Draw each wall on the floor it stands above, and a wall under the floor dashed (D-01). Then the owner can see that a 3.6 m concrete wall closes the porch from the lawn, and can be asked whether it stays: south of its column it carries only slats. This is the place the owner has asked about twice.
2. **Give the lower floor's outdoor table a place that is not a way.** The garden terrace cannot hold it (D-02). Put decision 4 again with that fact and three real choices: the table back in a whole porch with the family's steps outside it, a small paved pad beside the terrace, or no table on this level. Keep 0.9 m clear between the porch and the terrace in every case, and fix the corner where the porch steps meet the garden stair (D-06).
3. **Finish the two small rooms the owner asked for, and do not leave a sealed void.** The wudu room needs a real washing place and a door out of the hall's line (D-04); the pantry can hold two thirds more shelf with a sliding door (D-08); the space under the lower stair should be a store again or be opened to the flight (D-03). Correct the eleven sentences in D-10 on the same pass.
