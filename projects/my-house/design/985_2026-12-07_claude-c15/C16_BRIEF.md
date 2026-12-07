# Brief for C16: everything the owner decided on 2026-12-07

Written at the end of the session of 2026-12-07, at the owner's request (stmt-108), for the session that draws C16. It gathers the owner's answers to C15's page, the owner's own review of C15 (stmt-076), the triage of C11's old questions, and the answers to the security review. Nothing of it is drawn: C15 is unchanged.

How to read it:

- The owner's words are the statements (`.venv/bin/house-ai statement list projects/my-house`, stmt-059 to stmt-108). The options the owner chose between are in each statement's channel text. This file is the agent's summary; where the two differ, the statement wins.
- The rules are in `projects/my-house/design/OWNER_DESIGN_RULES.md`. Every item below is written there too, under the rule named.
- "Agent's choice" means the owner left the choice to the agent: the owner may overrule it on seeing it drawn.
- Every size below is the agent's estimate until it is drawn. `targets.yaml` keeps its numbers: a design over a limit is drawn, shown as over, and the owner is asked each figure on its own (stmt-074: sizes and room count "are not really hard boundaries").
- Unknown and unconfirmed things are listed at the end. Do not turn any of them into a fact.

## 1. The base design

### The field and its edges

- At least 1 m stays free on every side; only the north side is flexible (stmt-089, rule 4.7). C15 breaks this at the road: the garage's north-west corner stands 0.53 m from the road boundary (grid line, measured square to it). Correct it.
- The 1 m along the south boundary is half of a 2 m alley, with the neighbour's 1 m; people walk down it from the road. The field's wall stands on the strip's inner line (stmt-095).
- The house may grow west into the hill by digging, not east (stmt-074). Grass is not the owner's priority; the best combination of outdoor places is (stmt-077). Outdoor area may be paved (stmt-059).
- Every space can be reached if it is meant to be, is useful, and has a reason (stmt-069, rule 2.7). No outdoor floor is narrowed without a stated reason (stmt-088).

### Security (rule 6.16; the review is `projects/my-house/reviews/c15-security-review-2026-12-07/01-security-review.md`, findings S-01 to S-13)

- The field is closed, and every door and window that can be reached is secured as well (stmt-095). Every way from the road, the alley or a neighbour passes a wall or a locked gate first.
- Boundary walls about 2.2 m or more seen from outside, on every side, smooth outside, with nothing that works as a ladder (stmt-106).
- A gate in the south wall near the south-east corner: a family gate used daily, self-locking, key or keypad from both sides, a lit path to the garden stair, as high as the wall, in view of a camera (stmt-095, stmt-107). The review advises a second gate at the head of the court stair.
- Roller shutters on every opening of the lower floor and on the south terrace's doors and windows; laminated security glass and an alarm elsewhere (stmt-099). A specialist checks that a way out in a fire remains.
- A lockable door between the lounge and the lower hall, closed at night, open by day (stmt-101).
- An alarm with a night setting, cameras on the ways in, outdoor lighting; draw where the cameras look, the panel and the cable ways (stmt-103).
- The guest room has a window to the garden, not a door; the lounge keeps its two garden doors, hinged with a fixed pane, behind the shutters (stmt-105; the door type is the agent's choice). The guest room's step-free way to the upper lawn is through the hall and the lounge. Its old terrace (`pad-g`) has no door and needs a reason or goes.
- The ways off the forecourt are closed in every version: the north strip gated or fenced, the bins enclosed, the porch railing unclimbable (stmt-102).
- No glass that can fall down a stair: laminated safety glass or a solid screen with a pane beside and above every stair (stmt-091).
- A security review by a fresh agent with every design, before the owner sees it (stmt-095).

### Road level

- The entrance hall is built over the guest WC's small roof: about 3.4 m² more floor, a south window, a big vase or planter for greenery (stmt-086).
- The roof terrace keeps its size (37 m² in C15) and gets shade and uses: a pergola, a place for guests in the evening, a place to sleep outdoors in summer, a drying place (stmt-081). The review: make the roof unreachable from outside first.
- The roof over the master suite stays planted, for its look (stmt-085).
- The plant room's drawing names each thing in it; C15 has a fourth box with no name (stmt-076, rule 7.7).
- No WC at road level (stmt-065, unchanged).

### Stair and lift

- The stair is a place people enjoy being in: wider than C15's (1.20 m on the grid lines, 0.90 to 0.975 m between handrails), never tight (stmt-073, stmt-076, rule 5.3). Three flights are "very hard" in the owner's own words. The width is a button (below).
- At the foot of the lower stair: steps about 1.7 m wide and a narrow walk-in store under the stair again (stmt-073; the owner repeated in stmt-076 that the store must come back).
- A rooflight over the stair's well (stmt-076, stmt-090). North windows are light only (rule 6.9).
- The lift must be comfortable, not too small (stmt-076), and not enormous (stmt-058); the car chosen so far is 1.10 × 1.40 m (stmt-062). The size is a button.

### Main floor

- Toilets: Iranian (squat) toilets are the main type everywhere; a seated one is an extra where the room is big enough (stmt-076, rule 6.15). The pan never has its back to the door. Before drawing, research the pan's orientation (door, qibla, wall distances) and name the sources: two web searches on 2026-12-07 found no published rule. On C15's grid every wall stands about 45° off the qibla (an inferred bearing). Someone who cannot squat needs a seated toilet reached without a stair: the guest room's ensuite is the agent's assumption for that.
- The wudu room: bigger, for two people at once, comfortably (about 2.4 × 2.0 m inside is the agent's estimate); its window into the covered porch counts; the feet are washed, so each place has a low tap, a seat and a floor trough (stmt-074, stmt-075, stmt-093, rule 6.14).
- The kitchen's door to the south terrace: one hinged glass door about 1.0 m wide with a window over a worktop beside it (stmt-092; agent's choice). The dining has no door to the terrace (stmt-076).
- The TV's place is found by a study of glare, sun, reflections and privacy, for every version (stmt-076, stmt-094, rule 3.4). `tv_places.py` in this folder does it. On C15: the west side facing east is the best place in the living room, better 0.5 m further north with the window over the sofa made a high window; in the lounge the north wall's west end.
- The house is designed for 15 people seated; 30 to 35 on the floor now and then is enough (stmt-094).
- Prayer: mats on the qibla in the master bedroom and in the lounge; the living room keeps a clear floor for a larger group (stmt-096, rule 3.6). A prayer room is a button.
- The guest WC's sound: the agent proposed a hinged solid door with seals, a dense wall and a quiet fan; the owner has not chosen (stmt-076).

### Lower floor

- The family bathroom and every toilet as above; every basin, pan, shower and tap drawn so that it can be read (stmt-076).
- The lounge's lockable door and the guest room's window: see Security.

### Garden and outdoors

- A paved sitting place for a table at the lounge's level, on the upper lawn beside the tea bar, at least 2.0 × 2.0 m clear, closing no way (stmt-077; agent's choice). The garden terrace is its covered edge.
- A store for garden tools at the lawn's level: about 3 m² under the garden terrace, door from the main lawn, counted as a room and in the floor area, and locked (stmt-078).
- Every outdoor flight at least 1.0 m between the faces of its walls (stmt-079). The porch steps take the porch's whole width, about 2.2 m; the porch keeps its covered part by the lounge's door (stmt-083).
- The main lawn is reached by stairs only; no ramp (stmt-084).
- The arrival court's ground is dug as far as the land allows and never left as undug hill; the road stair stays easy to use (stmt-080). What happens on it is a button.
- The leftover strips stay as the owner's 1 m margin, walled or planted as makes sense (stmt-089).

### Drawings, 3D model and interior (rules 7.7 to 7.9)

- A door looks like a door on the plans and in the 3D model: frame, leaves, handle, one leaf open, named with its width. Every glazed opening has a stated reason. C15's model draws sliding doors, glass doors and the stair's screen as one sheet of glass (stmt-076).
- Everything drawn inside the house is as detailed and real as it can be made, "not just some rectangles or cubes or circles" (stmt-098).
- The agent designs the interior: every room furnished for the people who live there, everything in its place, with a sentence per room on what stands where and why (stmt-098). Colours and materials are proposals.
- With every design: the judge's result line with every FAIL and not-checked row; a table of every space with its access and reason (rule 2.7); the table of secured openings (rule 6.16).

## 2. The buttons

The owner asked for versions in one design number, switched with a button on the page (stmt-082), bundled this way (stmt-097): one base design with the agent's best pick for each open choice; one button per choice that changes that one thing against the base; then one final house built from the buttons the owner liked, drawn and judged as a whole. Each version is exported and judged on its own; the page shows the result line of the version that is switched on; a mix that was never drawn is never shown as drawn. Thirteen choices, so fourteen judged versions. The base picks below are the agent's proposal; the next session may change a pick and must say why.

| # | Choice | Proposed base | The button shows | Source |
|---|---|---|---|---|
| 1 | Rainwater cistern under the garden terrace (about 9 m³) | without | with | stmt-082 |
| 2 | The arrival court | the court with a use (the agent proposes a sitting place with shade and the outdoor cooking place) | the main floor's south front moved west into part of it | stmt-080 |
| 3 | Between the south terrace and the east balcony | one wide floor, as wide as the terrace and the balcony, round the south-east corner | the open slats as in C15 | stmt-087, stmt-088 |
| 4 | Protection of the stair at road level | a small closed lobby with two doors on the garage's side, the stair open | a screen at the stair, in safety glass or solid with a pane | stmt-091 |
| 5 | The stair's width | wider than C15 (the agent proposes about 1.10 m between handrails) | wider still (about 1.25 m) | stmt-073, stmt-076 |
| 6 | The lift's car | 1.10 × 1.40 m | one size larger, about 1.35 × 1.40 m | stmt-062, stmt-076 |
| 7 | The master's wardrobes | the dressing room (3.5 m² inside in C15) | a wardrobe wall in a bigger bedroom | stmt-076 |
| 8 | The dining | its own place, open to the living room | joined to the living room, the corner of wall between them gone (not structural as drawn: beam `MB-12.6`) | stmt-076 |
| 9 | The north wall | 1 m from the boundary, its windows light only | on the boundary with no window; the master ensuite's window solved another way (rule 6.9) | stmt-089, stmt-090 |
| 10 | A room only for prayer | without | with: about 6 to 9 m² in the hill under the garage beside the wudu room, off the hall, no window | stmt-096 |
| 11 | The south wall at the children's windows | a solid wall about 2.2 m above the alley | the south side redrawn so the children's windows are not beside the alley (raise the sills, or move the stair) | stmt-100 |
| 12 | The forecourt | open to the road, every way off it closed | the same, with a fence and a sliding gate on the road boundary | stmt-102 |
| 13 | A dog | no dog | a kennel, a run, dog-proof fences and gates, away from guests and the prayer places | stmt-104 |

For each version state what it costs (floor, rooms, digging, wall, sun) beside its button. For button 3 compute the lounge's sun properly (the agent's rough figure: 4.4 h on 21 December on the lounge's south door with the slats, 2.4 h under a floor) and run the security walk from the terrace to the balcony. For buttons 8 and 9 run `tv_places.py` again.

## 3. Numbers to ask the owner when they are drawn

- Floor area: the agent's running sum is about 456 m² before any button (449.9 in C15, plus the garden store and the hall over the small roof, plus a bigger wudu room), against the limit of 450 m² (stmt-072).
- Rooms: 22 before any button (C15's 20, the store under the stair, the garden store), against the 20 accepted (stmt-068).
- Digging: more than C15's 329 m³ (stmt-070 accepted "even more", with no number).
- The stair's width and the lift's size, after the owner has seen the buttons.
- The lawn: under the target once the sitting place is paved; the figure keeps its number until the owner gives one.

Ask each on its own, record each answer with `house-ai statement add`, and only then write it into `targets.yaml`.

## 4. Settled without a change, and old questions

- C11's Q3, Q9, Q10, Q13, Q15 keep the earlier "no" (no extra study or play room; no direct stair from the main terraces to the garden; no doors to close the kitchen; the house does not grow upward; no third children's room). The owner was told and did not object.
- Q6 (raising the road floor for drainage) waits for a survey of the road's edge. Q8 (the south footpath) is overtaken by the alley of stmt-095; its ownership is still undocumented.

## 5. Unknown or unconfirmed: do not treat as fact

- What the municipality requires or allows: a strip inside the boundary, building on the north boundary, wall heights, a fence at the road. The owner expects it to allow the fence (stmt-102); nobody has confirmed anything.
- The alley on the south: who owns it and how wide it will be.
- The site's coordinate system, so also true north and the qibla bearing; the site is `SITE_NEEDS_CONFIRMATION`.
- Digging and building at a boundary: an engineer's matter.
- Shutters and grilles against a way out in a fire: a specialist's matter.
- Lift, shutter, glass and camera products: typical figures only.
- Nothing is engineered. The security review is an agent's design-stage review, not a professional's assessment.

## 6. Before the owner sees C16

- Have the unreviewed parts of C15 reviewed first, because C16 starts from C15's code: the corrections after the fourth audit (G-01 to G-10), the fix of the 3D model's plinth in the porch, the "Every space" section and checks 2.7 and 2.7b, and `tv_places.py`.
- Follow the `design-study` skill from step 1, in folder `projects/my-house/design/984_<YYYY-MM-DD>_<tool>-c16`.
- Draw and review the base design first and show it; then the buttons. Fourteen versions on a base the owner dislikes would be wasted.
- For every version: the judge both ways, the author's look at the page and the 3D model in a browser (into every outdoor place from its own level), a fresh agent's review, an export audit, and a security review.
- Do not commit until the owner says so.

## 7. Prompt to start the session that draws C16

> Read `docs/AGENT_CONTRACT.md`, then `projects/my-house/design/985_2026-12-07_claude-c15/C16_BRIEF.md` and `HANDOFF.md` in the same folder, `projects/my-house/design/OWNER_DESIGN_RULES.md`, the security review in `projects/my-house/reviews/c15-security-review-2026-12-07/`, and my statements stmt-059 to stmt-108 in full (`.venv/bin/house-ai statement list projects/my-house`).
>
> Then make the next design, C16, with the design-study skill, from everything in the brief:
>
> - First the base design, complete: every floor, the garden, the 3D model, with real detailed furniture and fixtures and a designed interior, doors that look like doors, the security measures, and the TV study. Have it reviewed by fresh agents (a house designer, an export audit and a security review), look at the page and the 3D model in the browser yourself, and show it to me with the judge's result line and every FAIL and not-checked row.
> - Then the thirteen choices as buttons on the same page, each changing one thing against the base, each judged on its own, with what it costs beside it.
> - Before you draw, do the research the brief asks for (the position of an Iranian toilet) and tell me if anything in the brief contradicts itself or one of my rules.
> - Ask me one question at a time when you need a number or a choice, and record each answer with `house-ai statement add`.
> - Do not change my limits in `targets.yaml` without my words. Do not commit anything until I say so.
