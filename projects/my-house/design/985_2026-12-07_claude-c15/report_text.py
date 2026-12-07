"""Plain-language text of index.html for C15. Numbers in braces are filled in from the measured model."""

# The owner's review of 7 Dec 2026 (stmt-059), point by point, then the answers of the same day (stmt-060 to stmt-066): (the owner's words, the answer)
ANSWERS = [
    ("“There is glass in front of the stairs. I should be able to walk down there but I don't know why it is blocked.”",
     "You can walk down there. The glass was a fault of C14's 3D model, and behind it stood a fault of my plans. The 3D model drew its glass rails by a rule of its own, apart from "
     "the plans, and that rule put glass across the head of the road stair and across the lawn stair halfway down. When I wrote a check for it, it found more: since C11 the plans "
     "themselves have carried a guard line across the head of the road stair, across the forecourt, and between the garden terrace and the upper lawn, wherever a wall stands under "
     "the edge of a slab. Nobody had seen it, because nothing tested it. Now a check lists every place where two outdoor surfaces meet at one height ({joints} of them) and asks that "
     "0.9 m of each stays free of a rail, of a wall and of furniture. {joints_closed} The fix-round auditor then found that the road-level plan still drew a solid brown wall "
     "across the head of that stair and across the forecourt, and the lower plan a stub at the foot of the porch steps: walls under the paving, with their tops at the surface "
     "you walk on. They are drawn dashed now, like every wall under a floor, and the same check reads the walls the plans draw, so a solid wall across a way fails it. "
     "The 3D model draws only the plans' guard lines. {rails_3d}"),
    ("“Why the porch and forecourt? … I think it's a wooden floor in front of the garage and the entrance. Part of it goes to the garage on the southern side … I don't know the reason for that.”",
     "It is the forecourt, not a deck. The forecourt is the paving between the road and the garage, where the cars turn in and where you walk from the road to the front door and to the "
     "stair. Under its southern {fore_deck:.0f} m² the ground falls away, so that part is a concrete slab on piers instead of paving on fill. I drew that slab as timber, which made it "
     "look like a separate wooden platform with no purpose. It is drawn in the forecourt's paving now. I told you I would cut it back, and I did not: the part in front of the south "
     "garage door is where the second car swings in, and the part in front of the porch is the way to the front door and to the head of the stair."),
    ("“Why is there a big wall that blocks the view down the hill on the stairs? … We don't need a wall there.”",
     "You do not need it. The stair from the road stands up to 3.9 m above the arrival court, so a wall has to hold it from below. But that wall kept the forecourt's height all the "
     "way down, so beside the lower steps it stood up to 3.85 m above them, for no reason. Now its top follows the steps as a kerb, at most {w3_max:.2f} m above any of them, and an "
     "ordinary open railing runs above it, on the east side of the first flight and the north side of the second. Going down, you look over the court and down the hill. "
     "Two walls stay, because they hold ground: the one on the road side, which holds the road, and the one on the south side, which holds the bank. The south one was level too, "
     "up to 2.4 m above the lowest steps; its top now follows the bank it holds, with a railing. Measured: the road-side wall stands {w2_lo:.1f} to {w2_hi:.1f} m above the first "
     "flight's steps; the south wall {w4_lo:.1f} to {w4_hi:.1f} m above the second flight's steps and up to {w4_land:.2f} m above the corner landing. "
     "On 7 December I told you the wall held the edge of the deck. That was wrong: it holds the stair."),
    ("“If you want to go to the upper lawn or just continue, on the lower floor it's blocked … Make sure that people from outside can access the main lawn … Where there is the desk and the chairs outside … They cannot traverse there.”",
     "Two things were wrong. The 3D model put glass across the lawn stair (see your first point). And the design itself was roundabout: the garden walk was 1.1 m wide and ended at a "
     "railing, and the way on led through the sitting place with the table, through a 1.85 m gap, over the garden terrace and down a stair in the middle of the lawn. "
     "In C15 the way down is the garden stair on the south side of the house, where the hill already falls. From the foot of the court stair it goes on in a straight line: 8 steps, "
     "a landing {gs_land:.1f} m long, 8 steps, onto the main lawn's corner. From the road gate that is {steps_road} steps in the open, and it crosses no sitting place. "
     "From the lounge, its south door opens onto a covered porch (the old “loggia”), and 8 steps lead down from there to the same landing: {steps_lounge} steps from the lounge to "
     "the grass. The concrete wall that closed the porch's east side, 3.6 m high, is gone: you asked about it on 6 December (“I see a wall between … the loggia and garden terrace”), "
     "and since the walkway went it carried only the slats. A railing and one post stand there now, and the porch looks over the main lawn. The porch, the garden terrace, the upper "
     "lawn and the guest room's terrace are one level and open to each other, and nothing stands in the ways between them. "
     "What it costs: the porch is {loggia:.0f} m² (C14: 13) and is a way through; the table for four that stood in it has no place at this level now, because the garden terrace is "
     "too narrow for a table beside its two ways (decision 4); and from the foot of the court stair to the porch you now go 8 steps down and 8 up, where C14 had a level walk."),
    ("“I want to have bigger outdoors, not necessarily just a lawn. It could be pavement or whatever … maybe if you can move the house a little bit more towards the west … How possible is that?”",
     "Moving the house west is not possible: the garage's corner already stands 0.6 m from the road line. You then chose to keep the building on its {cover:.0f} m² and only rearrange "
     "the garden (stmt-060), so the open ground of the field as a whole is the same as in C14. What changed is what it is used for. The grass between the garden walls is "
     "{grass:.0f} m² (C14: {grass0:.0f} m², counted the same way), and the largest clear rectangle of the main lawn is {rect_u:.2f} × {rect_v:.2f} m (C14: {rect0_u:.2f} × {rect0_v:.2f} m). "
     "Ground outdoors that you can be on, open to the sky (lawn, beds, courts and terraces, between the wall faces), is {open_sky:.0f} m² (C14: {open_sky0:.0f}); "
     "{forecourt_open:.0f} m² of that are the forecourt, where the cars turn. The gain comes from the lawn stair, its platform and their walls, from the walk's slabs and from the "
     "balcony's corner, which are gone. On 7 December I estimated “about 14 to 17 m² more usable ground”; measured, it is {open_gain:.0f} m², nearly all of it lawn. "
     "Three trees are drawn, at the edges, so the middle stays clear for play."),
    ("“I really don't think that we really need to connect the southern balcony and the eastern balcony … That narrow passage above the loggia … I don't really know why we did that.”",
     "Both are gone: the balcony's corner piece, its column in the lawn, and the walkway. The east balcony ends at the house's corner again, {balc_e:.0f} m². Between it and the south "
     "terrace the slats over the garden steps are whole again; they are not a floor. I added them in C14 on my own reading of a question of yours; that reading was wrong."),
    ("“The main lawn, why didn't you move it? I guess I gave you an explicit command … to be 1 m away from the eastern side, which is fine if that's the reason.”",
     "That is the reason. The outer face of the east garden wall stands 1.05 m from the east boundary, measured square to it. On 7 December I noted that about 0.25 m might still be free "
     "there; measured, it is not."),
    ("“What stands on what is really a mess … digging and filling: you just need to show the field. There are too many bars, too many poles, and too many walls … Bare field: it's a little bit hard to understand.”",
     "{three_d}"),
    ("“Overall if there are other things you think, just use your power, logic power, to improve our next generation.”",
     "What I changed without being asked, each for a stated reason. The foot of the lower stair is pulled {foot_out:.2f} m out towards the hall, with two steps {foot_w:.1f} m wide: "
     "its first step is now seen from {seen_hall:.0f}% of the hall (C14: 58%) and from the southern part of the lounge's opening (C14: not at all). In the boys' room the wardrobe "
     "moved to the east wall, so the way to the desks is no longer 0.5 m wide. The space under that stair's upper flight is an open alcove with a bench, and the flight has a "
     "balustrade on that side instead of a wall. The master bed's head has a panel behind its whole width. The bookcase screen in the living room stands "
     "{way_in:.1f} m inside the opening from the hall (C14: 0.7 m). The strip under the lounge window is a planting bed and is no longer counted as lawn. The drying line stands "
     "on the upper lawn, north-east of the garden terrace's corner. The garden store under the terrace, which was drawn and never counted, is taken out (decision 5). The plans now draw every wall on the floor it "
     "stands on, and dashed where it lies under a floor or under paving that people walk across. And the lawn is measured to the faces of the garden walls, so the number at the top is grass. My checks now test use where the reviewers said they did not: sight "
     "lines to the stair, rails, walls and furniture across ways, door leaves against furniture, sliding doors with a wall to slide on, a clear way through each bedroom, floor that "
     "no door leads to."),
    ("How much of the ground may the building take? You answered “c” (stmt-060).",
     "The building stays on {cover:.0f} m² ({cover_pct:.0f}% of the field) and every room stays where it is. Only the garden is rearranged."),
    ("The guest room's dressing room. You answered “d” (stmt-061).",
     "The guest room's entrance corner is a lobby open to the hall, with one door to the guest room and one to the store behind the lift. That store, {cl_gwalk:.1f} m² with shelves "
     "on two walls, is the household's now: the family reaches it without entering the bedroom. The guest room is the 16.6 m² rectangle it always was without the corner; its wardrobe "
     "stands in the room. The store's door is 0.78 m wide: that is all the wall between the guest room and the lift shaft allows."),
    ("The lift. You answered “a” (stmt-062).", "Unchanged: a 1.10 × 1.40 m car, comfortable for three, close for four, a wheelchair with a helper."),
    ("“There is no wudu room. I don't know why we don't have a wudu room there because that is important. It could be near the toilet but should be separate because we're going to say Bismillah there.” (stmt-063)",
     "It is back, and I was wrong to take it out on my reading of your “yes”. It is its own room at the west end of the hall; its door is the first on your left as you step "
     "into the hall, {wudu_front:.1f} m from the front door. It is {wudu_w:.2f} × {wudu_d:.2f} m inside ({cl_wudu:.1f} m²), with two places side by side: a tap on the wall, a "
     "trough in the floor under it, and a seat built of masonry facing the tap. There is no toilet in it; the guest WC's door is {wudu_wc:.1f} m away, off the entry. The door is "
     "hinged so that, standing open, it hides the seats from the hall; the rest of the room is not hidden: from the middle of the hall you see {wudu_mid:.0f}% of its floor "
     "through the open door, the part where one stands and dries. The room is tight: each seat's front edge is {seat_wall:.2f} m from the tap wall and {seat_trough:.2f} m from "
     "the trough, with {seat_side:.2f} m beside a seat at the narrowest. It stands under the garage's south-west corner, so it adds no ground cover; it adds "
     "{wudu_grid:.1f} m² of floor and most of the {cut_gain:.0f} m³ of extra digging. Two things you should know: its window (frosted, sill 1.6 m) looks into the covered porch "
     "beside the front door, which is open to the arrival court on one side and has a roof, and a visitor waiting at the front door stands a metre from it. Whether that counts "
     "as a window to the outside, and whether the room is big enough, are yours to say (decision 3)."),
    ("The walk-in pantry. You answered “b” (stmt-064).",
     "It is back: {cl_pantry:.1f} m² inside, shelves on three walls, a sliding door across the hall from the kitchen's opening, {pantry_walk:.1f} m away. It stands under the "
     "garage, where the ground is about at floor level already, so it needs about 2 m³ of digging and no ground cover."),
    ("The WC and shower at road level. You answered “a” (stmt-065).", "It stays out. From the office or the garage the nearest WC is the guest WC, one floor down by the stair or the lift."),
    ("May the 3D model use a rendering library? You answered “a” (stmt-066).", "{three_d_lib}"),
]

# The idea in one minute: (bold lead, text)
IDEA = [
    ("The same house on the same ground.", "No room moved, and the building stands on {cover:.0f} m² as in C14 (stmt-060). Kitchen, dining, living room, master suite, children's rooms, lounge, the guest WC and the garage are exactly C14's."),
    ("The lawn is clear.", "The lawn stair, its platform and their walls are gone from it. Grass {grass:.0f} m² between the walls (C14: {grass0:.0f}); the largest clear rectangle is {rect_u:.2f} × {rect_v:.2f} m (C14: {rect0_u:.2f} × {rect0_v:.2f})."),
    ("The porch at the lounge looks over the lawn.", "The 3.6 m concrete wall on its east side is gone; a railing and one post stand there."),
    ("One open way from the road to the lawn.", "Road stair, arrival court, court stair, and then the new garden stair down the south side: {steps_road} steps, across no sitting place. From the lounge it is {steps_lounge} steps, by the porch."),
    ("The road stair has a railing, not a wall.", "The wall on its court side follows the steps as a kerb, at most {w3_max:.2f} m above them (C14: up to 3.85 m). The forecourt is one paved surface."),
    ("A wudu room and a pantry.", "The wudu room, {cl_wudu:.1f} m², is beside the front door, with two washing places and no toilet in it. The walk-in pantry, {cl_pantry:.1f} m², is across the hall from the kitchen's opening. Both stand under the garage."),
    ("A store the family can reach.", "The room behind the lift, {cl_gwalk:.1f} m², opens from a lobby off the hall, not from the guest room."),
    ("The lower stair shows itself.", "Its foot is pulled out towards the hall, with two wide steps: seen from {seen_hall:.0f}% of the hall (C14: 58%). Beside it, under the upper flight, an open alcove with a bench."),
    ("The balcony's corner is gone,", "with its column in the lawn and the walkway over the garden steps (stmt-059)."),
    ("The 3D model", "{three_d_short}"),
    ("What it costs.", "The house is {gross:.0f} m² (C14: {gross0:.0f}): the wudu room and the pantry. Digging is {cut:.0f} m³ (C14: {cut0:.0f}). The 4 m² walk-in store under the "
                      "stair is gone. The lounge's level has no place for a table outdoors any more. From the foot of the court stair to the porch there are steps now. Halls, stairs "
                      "and lift count {circ:.0f} m² (C14: {circ0:.0f}), because the lobby and the alcove under the stair count as such. There is no store at the lawn's level. Two outdoor flights are narrow: the garden stair's lower "
                      "flight is {gs2_w:.2f} m between its walls and the porch steps {ps_w:.2f} m."),
]

STANDS = [
    ("The garage (road level) stands on the main floor's walls and, in the west, on foundation walls over the hill.",
     "As in C14, with two more rooms under it: the pantry's two walls and the wudu room's walls now carry the garage's floor too. The hill stays under the rest, with a closed, "
     "vented gap of about {undug:.0f} m² under the garage's floor (C14: 47), not a room. "
     "Road floor {s_road_plate[area]:.0f} m²: {s_road_plate[wall]:.0f} m² directly on a wall or beam, {s_road_plate[span]:.0f} m² spanning between them, "
     "{s_road_plate[unsupported]:.0f} m² on nothing."),
    ("The main floor stands on the lower floor's walls and on the ground.",
     "{s_main_plate[ground]:.0f} m² (entry, guest WC, part of the hall, the wudu room and the pantry) stand on the ground: dug for the wudu room, at floor level already under the pantry. "
     "The other {s_main_plate[wall]:.0f} + {s_main_plate[span]:.0f} m² stand on lower walls and beams. {s_main_plate[unsupported]:.0f} m² on nothing. "
     "The wudu room's west and north walls hold 0.8 to 1.8 m of the hill; they are drawn as part of the house, tanked and drained (see the review)."),
    ("The stair.",
     "Four flights between landings, in a box of 0.25 m concrete walls, with two windows in the north wall and one to the east, as in C14. The lowest flight starts "
     "{foot_out:.2f} m further south. On the lower floor the wall between that flight and the space under the upper flight is gone for 1.9 m, as on the two floors above "
     "(stmt-040): the flights span from landing to landing. An engineer has to size all of it: the stair's walls also brace the house."),
    ("The lower floor stands on the ground.",
     "{s_lower_plate[ground]:.0f} m² on dug ground with at most 1.0 m of compacted fill. Where the hill falls away under the lounge's east part, "
     "the slab is suspended between foundation walls over a ventilated crawl void, as in C14. Deepest dig: {deepest:.2f} m."),
    ("Every terrace and balcony.",
     "South terrace ({s_t_south[area]:.0f} m²), as in C13. East balcony ({s_balc_e[area]:.0f} m²): on an edge beam and two columns that stand on the garden terrace's wall, as in C13; "
     "C14's third column in the lawn is gone. Master balcony ({s_balc_m[area]:.0f} m²) and garden terrace ({s_t_low[area]:.0f} m²): as in C14. "
     "The lounge's porch ({s_loggia[area]:.0f} m²) is a slab on foundation walls; the porch steps run down between two of them. Its east foundation wall stops at the floor; "
     "a post at the south-east corner carries the front beam and the slats, where C14 had a concrete wall up to the main floor. The garden stair lies on the ground, at most "
     "0.9 m above the natural slope, with a kerb wall on its south side. The guest terrace and both lawns lie on up to 2.6 m of soil dug on the site, held by garden walls."),
]

# What changed from C14, in words: (where, change)
CHANGES = [
    ("Garden", "The lawn stair, its platform and their walls are gone from the main lawn. The garden stair runs down the south side instead: from the level landing at the foot of the "
               "court stair, 8 steps, a {gs_land:.1f} m landing, 8 steps, onto the lawn's south-west corner; it lies at most 0.9 m above the natural ground. The walk's two "
               "slabs along the children's rooms and the porch are gone. The strip under the lounge window is a planting bed. The garden store under the garden terrace is taken out. "
               "Three trees, at the edges. Grass between the wall faces {grass0:.0f} → {grass:.0f} m²; garden walls of 1 m or more {walls0:.1f} → {walls:.1f} m."),
    ("Lounge porch (the old “loggia”)", "Eight steps lead down from it to the garden stair's landing; they take {ps:.1f} m² of it. The porch is {loggia:.0f} m² (C14: 13), with a bench and no table. "
                                       "Its east side is open to the main lawn: the concrete wall there (3.6 m above the porch's floor) is gone, with a railing on the foundation wall and one "
                                       "post at the corner in its place. Nothing stands on the garden terrace; no table is drawn at this level."),
    ("Road stair and forecourt", "The wall on the court side of the road stair follows the steps as a kerb, at most {w3_max:.2f} m above them, with an open railing above it. "
                                 "The forecourt's southern {fore_deck:.0f} m², a slab on piers, are drawn in the forecourt's paving. Nothing else changed there."),
    ("Main floor", "New: the wudu room ({wudu_grid:.1f} m² on the grid, {cl_wudu:.1f} m² inside) at the west end of the hall, with a window into the covered porch; the walk-in pantry "
                   "({pantry_grid:.1f} m² on the grid, {cl_pantry:.1f} m² inside) across the hall from the kitchen's opening, with a sliding door. Both under the garage. Coats and cleaning cupboards stand on the hall's north "
                   "wall, where C14's larder cupboard stood. The east balcony ends at the corner ({balc_e0:.0f} → {balc_e:.0f} m²); the south terrace is {t_south:.0f} m² (C14: 39) "
                   "without the walkway. Furniture: the bookcase screen 0.3 m further into the living room; a headboard panel behind the master bed."),
    ("Lower floor", "The guest room's entrance corner is a lobby open to the hall ({cl_lobby_g:.1f} m² inside), with a door to the guest room and a sliding door to the household store "
                    "(C14's dressing room, {cl_gwalk:.1f} m²). The guest room is the 16.6 m² rectangle, with its wardrobe in the room and the beds 1.1 m apart. "
                    "The foot of the stair is pulled {foot_out:.2f} m out, with two steps {foot_w:.1f} m wide; the space under the upper flight is an open alcove with a bench and low cupboards, where C14 had a walk-in store. "
                    "The boys' wardrobe stands on the east wall."),
    ("Road level", "No change to the rooms. More of the garage's floor stands on walls: the pantry's and the wudu room's."),
    ("Structure", "C14's balcony corner column and two beams are gone; so are the walk's slab walls and the lawn stair's walls. New: the wudu room's two walls against the hill, the "
                  "pantry's two walls, two foundation walls beside the porch steps, and a post at the porch's south-east corner in place of its concrete east wall. On the lower floor the wall "
                  "beside the stair's lowest flight is 1.9 m shorter. The pile wall's cap under the pantry is lower. Digging {cut0:.0f} → {cut:.0f} m³; fill {fill0:.0f} → {fill:.0f} m³."),
    ("3D model", "{three_d_short}"),
    ("Not changed", "Kitchen, dining, living room, master suite, children's rooms, family bathroom, laundry, lounge, garage, office, plant room, the lift, the arrival court, the court "
                    "stair, the garden walls on the north and east, both lawns' levels and every floor level."),
]


# A reason for every room: (level, room id, why it stands there, why this size)
REASONS = [
    ("road", "garage", "At the road, because the cars are. Its west wall is the only wall the road reaches.", "57 m² on the grid: two cars with their doors open, a 1.2 m aisle to unload, a 2.4 m workbench (your rule 5.5: 55–60 m²)."),
    ("road", "stair-r", "Directly east of the garage, the first place where a floor lies below. It is the same box on all three floors, so one stair serves the house (rule 5.2).", "2.6 × 6.2 m: two flights of 1.2 m, a 1.4 m half-landing and a 1.4 m floor landing."),
    ("road", "lift-r", "Beside the stair and 4.4 m from the garage's door, so shopping goes indoors from the car to the lift (rule 5.1).", "The standard car for a wheelchair and a helper (stmt-054)."),
    ("road", "lobby-r", "Between garage, stair, lift, office and roof terrace: every door of this floor opens off it.", "2.2 m deep: a wheelchair turns in front of the lift."),
    ("road", "hall-r", "From the front door to the lobby, along the garage's south wall.", "2.1 m wide for six lockers along one side. Weak: with the lobby it is 26 m² of hall for a garage and one office. I found no shorter way from the forecourt to the stair."),
    ("road", "plant", "On the south wall beside the gas, the rising main and both risers; you chose to leave it there (stmt-053).", "Boiler, cylinder and ventilation unit in a row with 0.9 m clear in front."),
    ("road", "office", "The quiet room, away from the family floors, with its own door to the roof terrace (rule 5.5).", "A desk, a fold-down bed and shelves."),
    ("main", "entry", "At the arrival court, under the porch, so the front door is seen from the court stair (rule 2.6).", "Small on purpose: it opens 2.2 m wide into the hall, which is the real entrance room."),
    ("main", "wc-m", "At the front door, on the south wall, because that is the only place near the hall where a WC gets a window without taking kitchen or living room frontage (rule 6.9). You said it is perfect there.", "A 1.5 m turning circle for a wheelchair."),
    ("main", "wudu", "At the west end of the hall, its door {wudu_front:.1f} m from the front door and {wudu_wc:.1f} m from the guest WC's door, with no toilet in it (stmt-063): you wash as you come in. It is the one place beside the hall where a room gets a window without taking frontage from the kitchen or the living room. Weak: the window looks into the covered porch, a metre from where a visitor waits, not over open ground.", "{cl_wudu:.1f} m² inside, {wudu_w:.2f} × {wudu_d:.2f} m: two places with a tap, a trough and a seat each, and room to stand and dry. No lobby of its own (stmt-042). Weak: tight for two at once, with each seat {seat_wall:.2f} m from the tap wall; you have not seen its size before."),
    ("main", "pantry", "Across the hall from the kitchen's opening, {pantry_walk:.1f} m away, under the garage, where the ground is about at floor level already (stmt-064).", "{cl_pantry:.1f} m² inside (your rule: 4–5), shelves on three walls, a 1.1 m aisle. Weak: no window; a vent only."),
    ("main", "hall", "The middle of the house: every main room opens off it, none is reached through another (rule 2.1).", "2.2 m deep in the west, 1.45 m in front of the dining. You accepted its length (stmt-052)."),
    ("main", "kitchen", "On the south front with its own door to the terrace and the sink under a south window (rules 1.1, 1.2).", "15.6 m² inside (your rule: 15–17), with an island for three."),
    ("main", "dining", "Between kitchen and living room, open to both, at the south glass (rule 1.4).", "A table for eight with 0.9 m all round, no more (rule 1.5)."),
    ("main", "living", "The south-east end of the floor, with a door to the south terrace and one to the east balcony. Weak: the corner itself is solid wall for the structure, so 3.0 m of its 5.2 m south wall "
                       "and 1.8 m of its 6.5 m east wall are glass; and its own way in from the hall passes a bookcase screen that stands 1.0 m inside the opening (C14: 0.7 m), so most people will still come in through the dining.",
     "5.2 × 6.5 m inside (your rule 3.3: at least 5 m across, about 34 m²)."),
    ("main", "master", "The quiet north-east, away from the day rooms, with its own balcony (rule 6.5). Weak: little winter sun, 0.6 h on its balcony door on 21 December, because the living room's "
                       "wall stands 1.4 m proud to its south (your choice, stmt-046).", "22 m² on the grid (stmt-031)."),
    ("main", "ens", "Between the stair and the bedroom, on the north wall, where it gets a window.", "6.8 m²: shower with bench, WC, basin, towel cupboard."),
    ("main", "dress", "Between ensuite and bedroom, entered from the bedroom (rule 2.5).", "Two walls of wardrobe."),
    ("main", "stair-m", "See road level.", ""),
    ("main", "lift-m", "See road level.", ""),
    ("lower", "boys", "South front, beside each other, as in your own design (rule 6.7).", "Your 4.3 × 4.8 m: two beds, two desks, one wardrobe wall. The wardrobe stands on the east wall now, so the way from the door to the desks and the window is 0.65 m and more (C14: 0.5 m)."),
    ("lower", "girls", "As the boys' room.", "Your 4.3 × 4.8 m."),
    ("lower", "lounge", "The east end, at the garden: its door opens onto the garden terrace and the upper lawn without a step (rules 4.12, 6.6).", "5.2 × 4.5 m inside: a sofa, a TV wall and the tea bar."),
    ("lower", "guest", "The north-east, with the only other outside wall of the floor; its own door to its terrace.", "16.6 m² on the grid, {cl_guest:.1f} m² inside: the rectangle that takes the beds. You chose this with the lobby (stmt-061); your older rule said about 22. Weak: 3.0 m deep inside, and the wardrobe stands 0.73 m from the first bed."),
    ("lower", "gens", "On the guest room's east wall, the one wall where it gets a window (rule 6.9). It is also the floor's second bathroom.", "A level shower with a seat and a 1.5 m turning circle."),
    ("lower", "gwalk", "Behind the lift, where the floor has no outside wall and can be nothing but a store. It is the household's store now, entered from the lobby (stmt-061).", "{cl_gwalk:.1f} m² inside, with shelves on two walls. Weak: its door is 0.78 m wide, all the wall between the guest room and the lift shaft allows, and it slides."),
    ("lower", "lobby-g", "The guest room's old entrance corner, open to the hall: the one place from which both the guest room and the store can have a door (stmt-061).", "{cl_lobby_g:.1f} m² inside: room to open two doors. It counts as hall."),
    ("lower", "hall-l", "Between stair, lift, the children's doors and the lounge's 2.7 m opening.", "As in C14. The stair's first step is now seen from {seen_hall:.0f}% of it, and from the lounge's opening where you stand in its southern part."),
    ("lower", "lav", "The south-west corner: the only outside wall of the service wing, 1.9 m of it. Two rooms side by side there would be 0.9 m wide each, which you rejected.", "{cl_lav:.1f} m² inside, large for a bathroom, because the 5 m from the hall to the windows lie inside it."),
    ("lower", "laundry", "Beside the hall, inside the hill. Weak: no window; you chose a fan (stmt-041).", "{cl_laundry:.1f} m² inside (your rule: 4–6)."),
    ("lower", "stair-l", "See road level. Only the east flight reaches this floor; its foot is pulled {foot_out:.2f} m out towards the hall and its first two steps are {foot_w:.1f} m wide, so the stair is seen from the hall.", "The whole stair box, with the alcove under the upper flight: a bench where the headroom is 2 m and more, low cupboards behind it. Weak: C14 had a walk-in store of 4 m² there; a door into one would open onto the wide steps. Weak: the bench leaves {bench_gap:.2f} m to the balustrade, and the low cupboards are one block {cup_w:.2f} m wide and {cup_d:.1f} m deep, opened only from its {cup_w:.2f} m front: what lies at the back is hard to reach."),
    ("lower", "lift-l", "See road level.", ""),
]

# My own review of C15: what I looked at, and what is weak
REVIEW = [
    "Looked at on the drawings of C15 and in a browser: every plan and its labels, the garden stair and the porch steps in plan, section and 3D, the head of the road stair and its "
    "railing, the forecourt, the wudu room and the pantry, the lobby and the store's door, the foot of the lower stair, and every view of the 3D model.",
    "Weak: the open ground of the field as a whole did not grow, because the building did not shrink (your choice). What grew is the lawn, by {grass_gain:.0f} m² of grass.",
    "Weak: the house is {gross:.0f} m², {gross_gain:.1f} m² more than C14, for the wudu room and the pantry. It is inside the 450 m² you set as the limit on 7 December (stmt-072), with 0.1 m² to spare: the next design has no room to grow. The “about 430” I proposed in December was too low.",
    "Weak: digging grew by {cut_gain:.0f} m³: about 6.5 m³ for the wudu room, which stands in ground 0.9 to 1.9 m above the main floor, about 2 m³ for the pantry, the rest at the lawn's corner. You were told “a little digging”, not a number; you accepted the 329 m³ on 7 December (stmt-070).",
    "Weak: the lounge's level has no outdoor place for a table. C14's stood in the loggia, in the way. The garden terrace is 2.25 m deep and both its ways cross it; a first draw of C15 put the table there and left 0.65 m to pass, which a reviewer caught. Decision 4.",
    "Weak: the wudu room's window looks into the covered porch beside the front door, a metre from where a visitor waits. It is frosted and 1.6 m above the floor. The room is {cl_wudu:.1f} m², tight for two at once. Decision 3.",
    "Weak: the wudu room's west and north walls hold up to 1.9 m of the hill, under the garage's south bay and its drain. You chose to keep the walls that hold the hill apart from the house (stmt-055); for this small room they "
    "are drawn as the house's own walls, tanked and drained. An engineer has to say whether that is enough.",
    "Weak: C14's walk-in store of 4 m² under the lower stair is gone. An open alcove with a bench and low cupboards is there instead. The bench leaves {bench_gap:.2f} m to the balustrade. The low cupboards are one block {cup_w:.2f} m wide and {cup_d:.1f} m deep under the half-landing, opened only from its {cup_w:.2f} m front on the alcove; it holds long things, and what lies at the back is hard to reach. Decision 2 offers the other way.",
    "Weak: in the wudu room each seat's front edge is {seat_wall:.2f} m from the tap wall and {seat_trough:.2f} m from the trough (in the version the reviewers read: 0.40 and 0.05 m), with {seat_side:.2f} m beside a seat at the narrowest, and the open door's leaf passes 0.10 m behind the east seat. Further from the wall the seats would be seen from the hall. With the door open the seats are hidden, but {wudu_mid:.0f}% of the room's floor is seen from the middle of the hall and {wudu_any:.0f}% from somewhere in the hall or the entry. Decision 3.",
    "Weak: halls, stairs and lift count {circ:.0f} m² of the floor ({circ_pct:.0f}%), against {circ0:.0f} m² in C14: {cl_lobby_grid:.1f} m² are the lobby you chose, 5.8 m² the alcove under the stair, which was a store. The judge marks it.",
    "Weak: the lounge's porch lost {ps:.1f} m² to the steps, and it is no longer level with a walk to the arrival court's stair: from the foot of that stair you go 8 steps down and 8 up, or indoors.",
    "Weak: there is no store at the lawn's level for a mower and garden tools since the garden store came out, and every way to the main lawn has 16 steps or more. Decision 5.",
    "Weak, and failing three checks of mine (4.11b and §7.5, which ask for 1.0 m of stair, and 4.11d, which asks for 0.9 m free where two outdoor surfaces meet and finds {joint_min:.2f} m at the foot of the porch steps): between the faces of the walls the plans draw, the porch steps are {ps_w:.2f} m wide and the garden stair's lower flight {gs2_w:.2f} m. Earlier versions of this page gave 1.0 m and 1.10 m: those were typed figures, and the fix-round auditor measured the porch steps on the plan. The house wall is drawn 0.25 m outside its grid line on one side of the porch steps, and beside the garden stair's lower flight the porch's front wall stands 0.15 m into the stair's band. Measured the same way, the garden stair's upper flight is {gs1_w:.2f} m, the court stair {cs_w:.2f} m beside the court's wall and the road stair {rs_w:.2f} m. A handrail takes more. The garden stair cannot grow south: the outer face of its kerb wall stands on the line of the 1 m strip along the south boundary. Wider steps need the porch's outline to move, which a fix round may not do: decision 6.",
    "Weak: the porch steps meet the garden stair's second flight as on a quarter landing: that flight starts at the corner of their foot. And the stair's foot lands on grass, which will wear. A reviewer asked for a longer landing and a paved foot; I drew both and took them back, because they add 1.9 m² of paving and a review round may not add any without your word. Say so if you want them.",
    "Weak: the garden stair's landing stands up to 0.9 m above the natural ground at its east end, on fill behind a kerb wall of about 1.1 m. It brings the rain of 40 steps down to the lawn's corner; the channels are named, not sized.",
    "Weak: the garden stair is now the way for people from outside, and it passes the children's windows. On its first four steps a walker's eyes are above the girls' window sill; from the fifth step down they are below it. You chose curtains or blinds (stmt-051).",
    "Weak: the store's door is 0.78 m wide and slides; about 0.7 m is left to walk through. A hinged 0.9 m door is possible if the lobby takes 0.5 m² from the corner of the guest room behind its door, where no furniture can stand; the guest room would then be 16.1 m². Not drawn: you chose 16.6.",
    "Weak: the guest room is 3.0 m deep inside; its beds stand 1.1 m apart (C14: 1.5 m), the wardrobe 0.73 m from the first bed, and the armchair is gone.",
    "Weak: from the road to the main lawn there are {steps_road} steps, and no way without steps: a wheelchair reaches the lounge's level, the porch, the garden terrace and the upper lawn, not the main lawn. This is as in every design since C12.",
    "Weak: the forecourt is not smaller. I said I would cut it back and found that the cars and the way to the door need it.",
    "Weak: the road stair still has a wall on its south side, which holds the bank, and the parapet wall on the road side. Both follow the ground they hold now, and each carries a railing. The south wall stands {w4_lo:.1f} to {w4_hi:.1f} m above the second flight's steps and up to {w4_land:.2f} m above the corner landing; the road-side wall {w2_lo:.1f} to {w2_hi:.1f} m above the first flight's steps. You named the east and north sides; those are open.",
    "Weak: the lower floor's flight still has no window. Its wall is in the hill. It is open on one side now, not between two walls.",
    "Weak: the pantry has no window, only a vent; it has no tap, so your rule on windows does not cover it. Its floor stands partly on the pile wall's cap and partly on the hill.",
    "Weak: the three trees stand in {tree_fill_lo:.1f} to {tree_fill_hi:.1f} m of filled soil behind retaining walls; the nearest stands {tree_min:.2f} m from a garden wall's face.",
    "Weak: the earthwork totals leave out the fill under the garden stair (about 2 to 3 m³, a reviewer's estimate), as they leave out every outdoor stair.",
    "Not looked at again: fire, structure, drainage falls and services. Nothing here is engineered.",
]

# Decisions for the owner: (title, text with options A. B. ..., recommendation)
DECISIONS = [
    ("What grew for the two rooms you asked for",
     "The wudu room and the pantry add {gross_gain:.1f} m² of floor (the house is {gross:.0f} m²; you chose the pantry with “about 450 m²” in the question), one room to the count "
     "(20 rooms; C14 had 19, and the store under the stair is gone), and {cut_gain:.0f} m³ of digging ({cut:.0f} m³; C14 {cut0:.0f}): about 6.5 m³ for the wudu room, which stands "
     "in the hill under the garage's corner behind two tanked walls, and about 2 m³ for the pantry. The judge marks the rooms and the digging as grown until you accept the numbers. "
     "On 7 December you accepted the 20 rooms (stmt-068) and the 329 m³ of digging (stmt-070: “of course I accept even more”), each asked on its own, and the 449.9 m² of floor (stmt-071), so all three are answered "
     "and the judge no longer marks them as grown. “Even more” names no number, so the limit written is the 329 m³ I asked. You then made the general limit "
     "on the house's size 450 m² (stmt-072; it was 440 m², my reading of your “about 430”), so the judge no longer marks C15's size. "
     "The floor area has the same question behind it: the list of limits holds an allowance of 450 m² for C15, marked as confirmed by you, which rests on the figure in my own "
     "question about the pantry (stmt-064) and not on a number you gave. So I ask three numbers, one at a time: (a) 20 rooms, where C14 had 19; (b) {cut:.0f} m³ of digging, "
     "where C14 had {cut0:.0f}; (c) {gross:.1f} m² of floor, where C14 had {gross0:.1f}. "
     "A. Accept the number. "
     "B. Not accepted: I look again. I found no other place beside the hall for the wudu room that has a window and needs less digging.",
     "A, for each of the three."),
    ("The foot of the lower stair",
     "To make the lower stair easy to find, its first two steps are {foot_w:.1f} m wide and stand {foot_out:.2f} m nearer the hall, and the space under the upper flight is an open "
     "alcove with a bench and low cupboards. C14's walk-in store there (4.0 m²) is gone, because its door would open onto those steps. In use the alcove is a seat beside the stair, "
     "with {bench_gap:.2f} m between the bench and the balustrade, and one deep block of low cupboards ({cup_w:.2f} m wide, {cup_d:.1f} m deep) opened from its narrow front: less "
     "useful storage than the 4 m² store was. The alcove's floor counts with the stair, "
     "and with the lobby you chose it makes the judge's count of halls, stairs and lift grow from {circ0:.0f} to {circ:.0f} m². "
     "A. Keep the wide steps and the open alcove. "
     "B. Steps 1.7 m wide instead of {foot_w:.1f}, and a narrow walk-in store under the stair again, entered by a 0.6 m door beside them. A reviewer measured what that costs: the "
     "first step is then seen from 81% of the hall instead of {seen_hall:.0f}%, and at best 60% of it instead of 70% from the lounge's opening. "
     "You chose B on 7 December (stmt-073), and said the whole stair will probably be a little wider. This page still shows A: B is drawn with the next design. "
     "Two things come with it and I will ask them first: how wide the stair should be, and one more room in the count (21, where you accepted 20), because the store is a room.",
     "B, since you asked that every space have a use (stmt-069): a store in place of a seat nobody asked for. Before that I had recommended A."),
    ("The wudu room: its window and its size",
     "Your rule says every place with running water has a window to the outside. The wudu room's window looks into the covered porch beside the front door: open air, open to the "
     "arrival court on the south side, closed on the other three, under a roof 3.9 m up, and a metre from where a visitor waits at the door. The room is {wudu_w:.2f} × {wudu_d:.2f} m "
     "inside, with two places: each seat's front edge is {seat_wall:.2f} m from the tap wall and {seat_trough:.2f} m from the trough, and there is {seat_side:.2f} m beside a seat "
     "at the narrowest. With the door open the seats are hidden from the hall, and {wudu_mid:.0f}% of the room's floor is seen from the middle of the hall. "
     "A. The window counts, and the size is enough. "
     "B. The window counts, but make the room bigger: say for how many at once. It costs floor and digging. "
     "C. The window does not count. Then the only other place is on the north wall under the garage, about 5 m from the hall along a passage, with a high window 1 m from the neighbour. "
     "You chose B on 7 December (stmt-074): the window counts, and the room is to be bigger. You also said that the house may grow west, into the hill, as much as it needs, "
     "and not east. You then said it is for two people at once, comfortably (stmt-075): about 2.4 × 2.0 m inside by my estimate. This page still shows the room as it was: the bigger "
     "room is drawn with the next design. You also noted an idea for later: to shift the main and the lower floor a little to the west, by digging, and take the sunlight "
     "from the south. It is written into your rules as a note and is not drawn.",
     "A if one person washes at a time, B if two wash together: only you know which."),
    ("A table outdoors at the lounge's level",
     "C14 had a table for four in the loggia, where it stood in the way. In C15 the porch is a way down to the lawn, and the garden terrace, 2.25 m deep, is crossed by two ways; a "
     "table fits in neither without blocking one. So no table is drawn at this level. Tables outdoors: the south terrace at the kitchen and the east balcony, one floor up. "
     "A. Leave it so. "
     "B. A paved place of about 2 × 2.3 m on the upper lawn beside the garden terrace. It takes about 4.6 m² of grass, which would bring the lawn to about {grass_b:.0f} m². I drew one in the fix round and took it out: where I put it, it closed the terrace's way to the upper lawn, and it adds paving, which a review round may not do without your word. It needs your yes and a better place. "
     "C. Keep the porch whole with its table, and start the family's way down further east, round the porch's corner. A reviewer of C14 estimated about 5 m² less lawn and more wall; it would also give back the level walk from the court stair to the porch. Not drawn. "
     "You answered on 7 December (stmt-077): grass is not your priority, you want the best combination, and you left the choice of the three to me. I take B for the next "
     "design: a paved sitting place at the lounge's level, beside the tea bar, big enough for a table, placed so that it closes no way. This page still shows no table.",
     "B, by your leave: it costs no wall and no digging, and with C's unknown walls I could not promise a better result."),
    ("A store for garden tools",
     "C11 to C14 drew a garden store of about 3 m² under the garden terrace, with a door from the main lawn. It was never in the floor area and you never asked for it, so C15 "
     "takes it out. The mower and the tools then have no place at the lawn's level; the nearest store is in the garage, 64 steps up. "
     "A. No garden store. "
     "B. Put it back as a real room: about 3 m² under the garden terrace, door from the lawn. The house is then about 453 m² and has one more room. "
     "You chose B on 7 December (stmt-078): the garden store comes back as a real room, with the next design. This page still shows the garden without it.",
     "B, if someone will mow that lawn."),
    ("Two narrow outdoor stairs",
     "Measured between the faces of the walls the plans draw, the porch steps are {ps_w:.2f} m wide and the garden stair's lower flight {gs2_w:.2f} m. My own checks ask for 1.0 m "
     "of stair and for 0.9 m free where a stair meets a landing, and three of them fail on these two flights. On the lower flight 0.15 m of the narrowing is the porch's front "
     "wall, which is drawn centred on the porch's edge. One person walks them easily; two pass only sideways, and a handrail on each side takes about 0.1 m more. Neither can be made wider in a fix round, because "
     "the porch's outline would move. "
     "A. Leave them as drawn. "
     "B. Widen both to 1.0 m or more between the walls in the next design: the porch steps take about 0.15 m from the porch east of them, and the porch's front wall moves about "
     "0.15 m north beside the garden stair. About 0.5 m² less porch; an estimate, not drawn, and it is a new round for the judge. "
      "You chose B on 7 December (stmt-079): both are widened with the next design. This page still shows them as they are, and the three checks stay failed.",
     "B, with the next design: these are the family's and the visitors' way to the lawn."),
    ("The spaces whose reason I find weak",
     "You asked that every space can be reached and has a reason (stmt-069). The table “Every space” above goes through all of them. Every room and every outdoor place "
     "can be reached. But I could not give a good reason for the size of the arrival court (41 m², dug and walled) and of the roof terrace (37 m², nothing drawn on it); "
     "the garden terrace is a 10 m² passage; the porch has a dead end beside its steps; the main lawn is reached only by stairs and has no store at its level; two roofs "
     "are planted that nobody enters; and {leftover:.0f} m² of the field ({leftover_pct:.0f}%) is strips behind walls that no way leads onto. "
     "A. Go through them with me one by one, and the next design is drawn from your answers. "
     "B. Leave them as they are. "
      "We are going through them (7 December). The arrival court (stmt-080): it stays dug as far as the land allows and is never left as undug hill; it gets a use of "
      "its own, or the house moves west into it; you left that to me, and the next design shows it. The roof terrace (stmt-081): it keeps its size and gets uses and shade: "
      "a pergola, a place for guests in the evening, a place to sleep outdoors in summer, and a drying place. The garden terrace: it becomes the covered edge of the "
      "sitting place of decision 4. The cistern under it (stmt-082): the next design shows it both ways, with and without, as versions you switch with a button on the page. The porch's dead end (stmt-083): the steps take the "
      "porch's whole width, about 2.2 m, and the dead end is gone. The main lawn (stmt-084): reached by stairs only, as drawn; no ramp. "
      "The planted roof over the master suite (stmt-085): it stays planted, for its look from the roof terrace and the office. "
      "The small roof outside the entrance hall's window (stmt-086): the hall is built over it, about 3.4 m² more floor, with a south window and a big vase or planter for greenery. "
      "The open slats (stmt-087, stmt-088): the next design shows two versions, the slats as now, and one wide floor in their place that joins the south terrace to the east "
      "balcony round the corner, as wide as they are; the lounge's south door then has less winter sun, which the versions show. "
      "The leftover strips (stmt-089, stmt-090): at least 1 m stays free on every side, so the strips stay, with walls where they make sense. Only the north side is "
      "flexible: where the north wall has no window, the house may stand on the boundary. In C15 the garage's north-west corner stands 0.53 m from the road boundary, "
      "which is less than your 1 m; the next design corrects it.",
     "A. Each of them is money spent, and for several I could not tell you what for."),
    ("The other questions of C11 (Q1–Q15)",
     "Gatherings, the road-floor level, the street gate, the footpath fence and the rest are unchanged. They are listed on the C11 page. "
     "Asked again on 7 December, the four that shape the next design. Q1, the wudu (stmt-093): the feet are washed, so each place has a low tap, a seat and a floor trough. "
     "Q2, gatherings (stmt-094): 15 seated stays the design size; 30 to 35 on the floor now and then is enough. "
     "Q7, the field's closure (stmt-095): the field is closed and every reachable door and window is secured as well; the 1 m along the south boundary is half of a 2 m alley, "
     "so the wall stands on its inner line, with a gate near the south-east corner; and you asked for a security review. A fresh agent made one of this design the same day (projects/my-house/reviews/c15-security-review-2026-12-07): 13 findings, the worst being that the field is open on three sides and the children's windows stand 0.5 to 0.9 m above a stair beside the alley. It is an agent's review, not a professional's. Your nine answers to it (stmt-099 to stmt-107) are in your rules under 6.16: roller shutters on the lower floor and the south terrace, a lockable lounge door, an alarm and cameras, walls of about 2.2 m, a family gate to the alley, the guest room's garden door a window, and three more choices shown as versions. "
     "Q12, prayer (stmt-096): a place in the master bedroom and in the lounge, the living room when more people pray together, and a small room only for prayer "
     "shown as a version if one can be found; the hill under the garage beside the wudu room has room for one.", "No change."),
    ("Your review of 7 December (stmt-076): what the next design takes from it, and what I still have to ask",
     "Nothing of this is drawn in C15. Taken as said: the toilets are Iranian (squat) toilets, with a seated one as an extra where the room is big enough, "
     "and never with the back to the door; every basin, pan and shower is drawn so that it can be read; every door looks like a door, on the plans and in the 3D model "
     "(this model draws sliding doors and the screen at the road-level stair as plain sheets of glass); the dining has no door to the south terrace; the kitchen's "
     "door to the terrace is narrower than 2.0 m; the TV's place is found by its glare; the plant room names what stands in it; the stair is wider, with light from "
     "the roof if its north windows cannot stay; the north windows count as light only; the store under the lower stair comes back. "
     "Answered since, on 7 December: the hall is built over the small roof (stmt-086); the south terrace and the east balcony are shown both ways, slats or one wide "
     "floor (stmt-088); the screen at the road-level stair is shown both ways, the screen or a closed lobby on the garage's side, and never in glass that can fall down the "
     "stair (stmt-091). Shown as versions you switch with a button (stmt-082): the stair's width, the lift's size, the master's dressing room or a wardrobe wall, the dining "
     "joined to the living room, and the main and lower floors shifted west into the arrival court (stmt-080). The kitchen's terrace door (stmt-092): you left it to me; I take one hinged glass door about 1.0 m wide with a window over a worktop beside it. "
     "You also asked that security be considered in the whole house: the next design lists how every outside door and every reachable window is secured.",
     "Draw the open choices as options side by side, with pictures of each, as you asked."),
]

REVIEW_PREV = [
    'Looked at on the drawings: every window of a room with water is on an outside wall and is drawn in the plan; no door opens onto furniture; the pan of every WC is out of sight of the halls (check §7.17).',
    'Weak: four rooms with a toilet serve eight people. The four children and the lounge share one family bathroom, one person at a time; C12 had the WC apart from the shower. Two rooms, each with a window, do not fit in 1.9 m of outside wall without being as tight as the ones you rejected. The room is 11.9 m², large for a bathroom, because the way to its windows is inside it.',
    'Weak: no WC at road level. From the office or the garage the nearest is the guest WC, one floor down by the stair or the lift.',
    "Weak: the space under the garage is a closed void of about 37 m² (the pantry and the wudu room took 10), up to 4 m high, over the natural ground. It needs vents, a drain and an access hatch, and the main hall's north wall stands against that ground. It saves the floor, the finishes and the digging of the rooms, not the garage's own walls.",
    'Weak: the laundry has a tap and no window. You chose to leave it there with a fan (stmt-041).',
    "Weak: the family bathroom's two windows are high (sills 1.9 m and 2.2 m) and face the court stair, about 0.5 m above its steps (you accepted this for the WC's window).",
    "Weak: the grandparents' ensuite window faces their own terrace (you accepted it).",
    "Weak: the stair's two north windows are 0.85 m from the neighbour's boundary, on the side that gets no sun. Whether windows may stand there, and whether they need fire-resisting glass, is not known; the master ensuite has the same question.",
    "Weak: the stair's north wall has openings over most of two storeys and the wall between the flights is gone. The stair's walls brace the house; an engineer has to say whether the openings can be this wide.",
    "Weak: the lower floor's flight has no window of its own. Its wall is in the hill; it gets daylight down the stair from the windows above.",
    'Weak: the main floor has no shower outside the master suite. Someone staying on that floor uses the family bathroom below.',
    "Weak: a tank in the garage needs frost protection, and it still needs its pump, because it stands only 3.9 m above the main floor's taps. It stands over the main hall, on a slab an engineer has to design for about 1.7 t. Its size (1.5 m³, about one day for eight people) is my assumption.",
    'Weak: the entry is 3.5 m² and has no window of its own; it takes its light through a glazed front door and from the hall.',
    "Weak: the grandparents' bedroom is 3.0 m deep inside; the way from their door to the garden door passes the foot of both beds with 1.0 m clear.",
    'Not looked at again: fire, structure, drainage falls and services. The WC stacks moved; the risers did not. An engineer has to route the new drains.',
    'Carried over from C12, not fixed: the walks are measured from the middle of a room, not from the bed; the walk limits are mine.',
]
ANSWERED = [
    ("Store on the lower floor", "You chose to keep the laundry as its own room and to accept the smaller store (stmt-033). The other way was the washing machine and the dryer in the family wash room. "
                                 "I asked again after your new rule; see “The laundry” below."),
    ("Water tank", "You said: “we can use a water tank but somewhere where we can fix it, swap it, maintain it” (stmt-034) and “if we have a water tank it should be in garage level” (stmt-035). "
                   "This is rule 6.10. The first draft of C13 had two tanks under the stair; they are gone, and the place for one tank is in the garage. "
                   "Still open: whether the water main is reliable enough to do without a tank. Nobody has asked the water company."),
    ("The family WC's window over the garden stair", "You accepted it: frosted glass, opening inwards at the top, bars outside (stmt-036). The family bathroom's two windows are of that kind."),
    ("The grandparents' ensuite on their east wall", "You chose to keep it there, with its window to their own terrace and the 20 m² bedroom that comes with it (stmt-037)."),
    ("Showers", "You said: “make sure the showers also have window” (stmt-038). Rule 6.9 covers showers."),
    ("The entry and the front door", "You accepted the smaller entry and the front door in the porch (stmt-039), and you said the guest WC is perfect there (stmt-040)."),
    ("The main floor's shower", "You asked for it on the north side with a window (stmt-039). When you saw it drawn you found it long and too thin, and said the floor does not need "
                                "a second shower: “two showers on the same floor, I don't think we need that” (stmt-040). It is gone. The master keeps its own shower."),
    ("Rooms with water", "You said: “Every place with water running, it needs to have a window outside” (stmt-040). The wudu first moved to the north wall, with a window; I then took that room out on my reading of your “yes” (stmt-043), which was wrong: it is back (stmt-063). "
                         "The lower wash room, WC and shower are one bathroom with two windows. The laundry is the one room left."),
    ("The laundry", "It has a washing machine and a sink and lies inside the hill, with no outside wall. You chose to leave it where it is, with a fan to the outside (stmt-041). "
                    "The other ways were the machines in the family bathroom, or a place on an outside wall that I could not find on the lower floor."),
    ("The family WC and shower", "You said they were too tight and asked for their sizes (stmt-040). They were 0.88 × 1.39 m and 0.92 × 2.39 m inside: you were right. "
                                 "They are now one room, 1.9 m wide."),
    ("The stair", "You asked for a stair that is beautiful to look at, more open, with a window if an engineer could build it, and a chandelier (stmt-040). "
                  "It has three windows, no wall between the main floor's flights, and a place for the chandelier. An engineer still has to confirm the openings."),
    ("Kitchen to dining", "You asked for the opening closer to the south wall (stmt-040). It is there."),
    ("The size of the house", "I proposed about 430 m² and you accepted it; I was wrong, and C12 reached 468 m². After the small rooms came out C13 is 445 m². "
                              "The cuts left were the office and plant room at road level, a 40 m² garage without the workbench, or a living room 4.4 m wide. "
                              "You accepted 445 m² (stmt-044)."),
    ("The lawn and the garden walls", "The lawn is 105 m² (target 110–120). It needs a {wall_22:.1f} m wall between the two lawns, one of up to {wall_e:.1f} m on the east, "
                                      "1.4 m from the boundary, and one of up to {wall_n:.1f} m on the north, 0.5 m from the boundary. A soft bank on the east would have left about "
                                      "78 m² of lawn. You chose to keep the walls (stmt-045), faced in the stone of the house base. Whether walls this high may stand "
                                      "this close to the boundaries is still not known."),
    ("Winter morning sun in the two north bedrooms", "The 1.4 m recess of the north-east corner shades their east glass. On 21 December (flat horizon) the sun on the glass is: "
                                                     "{sun_text}; with no recess (C11) it was 3.4 h. A 0.7 m recess would give the garden doors about {sun_half:.1f} h, with bigger bedrooms, "
                                                     "a house about 7 m² bigger and a lawn about 4 m² smaller. You chose to keep the 1.4 m recess (stmt-046)."),
    ("The size of the lift", "You asked that it be no bigger than it needs to be (stmt-040). Its shaft was 1.80 × 2.64 m inside, for a car that takes a stretcher, a bed or a sofa. "
                             "You first chose to keep it (stmt-047), then said “the lift seems too big, should be standard” (stmt-054). It is now a standard home lift: "
                             "a car of about 1.1 × 1.4 m (630 kg, a wheelchair and one helper) in a shaft 1.80 × 1.89 m inside. The 0.75 m strip it gave up went to the master "
                             "ensuite (a towel cupboard) and the room behind the lift on the lower floor (the household store since C15). A stretcher, a bed or a sofa now goes by the stair. The sizes are typical figures, not a supplier's."),
    ("The two balconies", "You asked why the east balcony and the master balcony are not joined (stmt-040). A link would let anyone on the living room's balcony walk "
                          "to the bedroom's glass door, it would hang over the lounge's east window and its planting bed, and C12's reviewers had the east balcony cut back so "
                          "nothing hangs over the lawn. You chose to leave them apart (stmt-048)."),
    ("The grandparents' room", "You said: “probably we never get a grandparent living with us so it could be a guest room, could be a place of culture with books or whatever, "
                               "or a playroom” (stmt-049). I advised one plan for all of these, and you agreed (stmt-050): it is the guest room now, with its ensuite, which is also "
                               "the lower floor's second bathroom; for books, shelves go on the walls; for play, the beds go. No second version is drawn."),
    ("Privacy along the garden walk", "The walk from the court to the garden passes the children's windows at their floor level and the family bathroom's two high frosted windows. "
                                      "I proposed translucent glass up to 1.75 m and a gate at the head of the court stair. You chose to leave it as it is, with curtains or blinds "
                                      "when needed (stmt-051)."),
    ("The main family hall", "It is 10.4 m long inside (19.3 m²), from the entry to the living room, open 2.2 m to the entry, 2.6 m to the stair, 1.6 m to the dining "
                             "and 1.2 m to the living room, with no row of closed doors. You accepted it (stmt-052)."),
    ("The plant room", "It stands on the road level's south wall, 5.0 × 1.7 m, between the entrance hall and the office, beside the gas, the rising main and the risers. "
                       "That wall looks over the south terrace one floor down; the office and the entrance hall keep their south windows. You chose to leave it there (stmt-053)."),
    ("The walls that hold the hill", "Three C11 reviewers asked that they stand apart from the house frame, so the hill pushes on them and not on the house. "
                                     "I advised waiting for an engineer; you chose to draw it now (stmt-055). The pile wall now runs round the north and west of the lower floor "
                                     "with a drained gap. An engineer still sizes the piles after the boreholes."),
    ("Too many small rooms", "You said: “We have a lot of small rooms here and there, which I don't think we really need” and asked whether all the toilets, bathrooms, "
                             "pantries and laundries are needed (stmt-042). I named three that could go: the wudu room with its lobby, the pantry, and the road-level WC + shower. "
                             "You answered “yes” (stmt-043), and I took that as all three. They are out; the house is 20 m² smaller. If you meant only some of them, say which comes back."),
    ("Showers: half wall, bench, valves", "You asked for a half wall against splashing, a bench built of the wall, and thought about where the valves go (stmt-040). "
                                          "The family bathroom's shower and the master's have them."),
    ("The balcony round the south-east corner (7 December)",
     "C14 joined the east balcony to the south terrace, on my reading of a question of yours. You said the link is not needed (stmt-059). It is gone, with its column and the walkway."),
    ("The three small rooms (7 December)",
     "I had taken out the wudu room with its lobby, the pantry and the road-level WC on my reading of your “yes” (stmt-043). You said the wudu room is important and must be separate "
     "from the toilet (stmt-063), chose to bring the pantry back (stmt-064), and chose to leave the road-level WC out (stmt-065). The wudu room's lobby stays out (stmt-042)."),
]

LIMITS = [
    "Exploratory concept. Nothing is stored in the project record, and nothing is validated.",
    "The site is unconfirmed (UTM zone, datum, legal boundary). Heights come from a 27-point survey TIN; true north and the qibla are inferred from the owner-supplied point.",
    "Not engineered. The structure shown (columns, beams, RC, retaining and garden walls, spans up to 7 m, the openings in the stair's walls, the two rooms under the garage) is a "
    "geometric consistency check for an engineer to design, after boreholes, a frost-depth, groundwater and radon survey, and a road survey. Seismic design (Standard 2800) is not done.",
    "Not permit-ready, not construction-ready, not code-checked. The permit regime, coverage and height rules are unknown (F5). "
    "Whether garden walls of about 2 m may stand 0.5 m from the north boundary and on the line of the 1 m strip on the east is not known. "
    "Whether windows may stand 0.85 m from the north boundary (the master ensuite and the stair) is not known.",
    "The judge covers size, garden, rooms and growth only. Structure, ground, guards and routes lie outside it; my own checks of those are below and are mine.",
    "The lift's car, its 630 kg rating and the 8 people on its plate are typical figures for that size, not a supplier's. The stair's clear width assumes 0.25 m walls and 5 cm handrails.",
    "The outline specification of C11 still applies, with the changes listed in the README files of C12, C13, C14 and C15.",
    "The foul sewer outfall is unknown: space is reserved for a pumped connection to the road, a gravity drain downhill, or a holding tank.",
    "Earthwork volumes are inferred from the TIN, without footings, batters or bulking. Walk-through distances are straight lines from door to door, and outdoors from the middle of "
    "one surface to the next. Sun hours assume a flat horizon. The other ways named in the decisions are estimates: none of them is drawn.",
    "The lawn is measured to the faces of the garden walls: the typed walls at their own thickness, the others 0.30 m thick, and the house's outer wall. The plans' labels, this page and the judge's input use that one number. C14's page gave 107 m² to the walls' centre lines; counted like C15's it was 99 m². The judge compares C15's grass with C14's 107 m², which is not in C15's favour.",
    "The open slats over the garden steps are drawn on the main floor's plan and are not in the judge's input, because they are not a floor. The judge therefore lists them as gone.",
    "The sight lines to the lower stair and into the wudu room are drawn on the plan, at floor level, through door openings and past tall cupboards; other furniture and people are not in them.",
    "The length of garden walls of 1 m or more counts a wall by the highest top and lowest foot of each run, as in C14. Beside a sloping stair that is more than its height at any one point: the garden stair's kerb wall stands at most about 1.1 m above the ground next to it.",
    "The earthwork totals leave out the ground under outdoor stairs, as in every study before.",
]


# Rule 2.7 (stmt-069): what every outdoor surface is for. id -> (name on the page, verdict, what it is for, what is weak about it and what it costs).
# Verdict: "ok" | "weak" | "ask" (a choice of the owner's, with a cost) | "roof" (not meant to be entered). These are the author's judgement.
OUTDOOR_USE = {
    "fore": ("Forecourt, the part on the ground", "ok", "The cars turn in from the road; you walk to the front door and to the head of the road stair.", ""),
    "fore-deck": ("Forecourt, the part on a slab", "ok", "The second car's swing, and the way to the front door and the stair. A slab on piers, because the ground falls away under it.",
                  "Under the slab is a closed hollow, up to 2.8 m high at its south end, that nothing uses."),
    "porch-r": ("Entrance porch (road level)", "ok", "A dry place at the front door while you find the key.", ""),
    "deck-r": ("Roof terrace", "weak", "Your roof deck beside the office (rule 5.5), with the best view on the field. It is the roof of the living room.",
               "37 m² of paving and about 14 m of railing, one floor above the kitchen, with no shade, and nothing is drawn on it but planters. I cannot say what you will do there. A smaller deck at the office's door with plain roof beyond it would cost less."),
    "green-r": ("Green roof", "ask", "The roof over the master suite. It has to be a roof. It is planted so that the office and the roof terrace look onto green, and to keep the bedroom cooler in summer.",
                "Nobody goes onto it; a locked gate is for upkeep. The planting is looks and some cooling: it costs soil on the roof, a root-proof membrane and upkeep. A gravel roof does the roof's job."),
    "roof-wc": ("Small roof over the guest WC", "weak", "A roof, 3.4 m², that has to be there.", "Drawn planted, and nobody can reach it or see it from a room but the entrance hall's window. It should be a plain roof."),
    "t-south": ("South terrace", "ok", "The kitchen's, the dining's and the living room's terrace: the outdoor table (rule 1.1).", ""),
    "pergola": ("Open slats over the porch", "ask", "Not a floor. They leave the lounge's south glass its winter sun, where a terrace slab would shade it, and give the porch some summer shade.",
                "They do not keep rain off: the porch's south part and the steps under them get wet. Without them the lounge has more sun and the house one frame less. Looks and shade are the reason; it is a choice."),
    "balc-e": ("East balcony", "ok", "The living room's balcony over the garden: a table and two chairs.", ""),
    "balc-m": ("Master balcony", "ok", "The bedroom's own outdoor seat, 2.35 × 3.6 m.", "Nothing is drawn on it; two chairs fit."),
    "porch": ("Porch at the main floor's front door", "ok", "A dry place at the family's front door.", "The wudu room's window looks into it (decision 3)."),
    "court-w": ("Arrival court", "weak", "Where you arrive on foot from the road, at the main floor's front door; the only outdoor way from the road to the garden; a tap and a place to cook outdoors are noted on it.",
                "41 m² of paving in a pit: about 32 m³ dug, walls up to 3.9 m on two sides, open to the west and south only. You asked for it as big as the land allows (rule 4.10, in October). The family will mostly arrive by car at road level and come down indoors, and nothing is drawn on the court. I would ask what it is for before building it this size."),
    "rs-head": ("Road stair", "ok", "The outdoor way from the road down to the arrival court (rule 4.11): 24 steps.", ""),
    "rs-f1": ("Road stair", "ok", "See above.", ""), "rs-l1": ("Road stair", "ok", "See above.", ""), "rs-f2": ("Road stair", "ok", "See above.", ""),
    "cs-f1": ("Court stair", "ok", "The outdoor way from the arrival court down to the lower floor's level: 24 steps along the south side.", ""),
    "cs-l1": ("Court stair", "ok", "See above.", ""), "cs-f2": ("Court stair", "ok", "See above.", ""), "cs-l2": ("Court stair", "ok", "See above.", ""), "cs-f3": ("Court stair", "ok", "See above.", ""),
    "walk-s": ("Landing at the foot of the court stair", "ok", "Where the court stair ends and the garden stair begins.", "It leads nowhere else: the lower floor has no door on this side."),
    "gs-f1": ("Garden stair", "ok", "The way to the main lawn for the family and for people from outside (stmt-059): 16 steps.", "Its lower flight is 0.97 m wide (decision 6)."),
    "gs-l1": ("Garden stair", "ok", "See above.", ""), "gs-f2": ("Garden stair", "ok", "See above.", ""),
    "ps-f1": ("Porch steps", "ok", "The lounge's way down to the garden stair and the lawn: 8 steps.", "0.89 m wide (decision 6)."),
    "loggia": ("Lounge porch", "weak", "The lounge's south door opens onto it; it leads to the steps and to the garden terrace. A bench stands on it.",
               "Its part beside the steps, about 1.1 × 2.2 m, is a dead end with nothing on it. Under the slats it is not dry. If the steps took the porch's whole width, the dead end would be gone and the steps would be wide (not drawn; it moves the porch's outline)."),
    "t-low": ("Garden terrace", "weak", "The lounge's east door opens onto it; from it you step onto the upper lawn and into the porch.",
              "10 m² of slab on walls, 2.25 m deep, crossed by two ways: nothing can stand on it (decision 4). It is a covered passage. A rainwater cistern of about 9 m³ lies under it: a reviewer's proposal of November, which you never asked for."),
    "pad-g": ("Guest terrace", "ok", "The guest room's own terrace: two chairs.", ""),
    "lawn-up": ("Upper lawn", "ok", "Grass level with the lounge, reached without a step (rule 4.12); the drying line stands on it.", ""),
    "bed-l": ("Planting bed under the lounge's window", "ok", "Planting, for looks, where the lounge's window stands over the grass.", ""),
    "lawn": ("Main lawn", "weak", "The big grass for play and trees.",
             "Reached only by stairs: 16 steps from the lounge, 64 from the road. No way without steps, and no place at its level for a mower or tools (decision 5). Everything for it is carried down."),
}

# Rule 2.7: spaces that are made and that nobody enters: (what, size, why it is there, what I would ask). Sizes are filled in from the model.
HIDDEN = [
    ("The hollow under the garage", "{undug:.0f} m², closed", "It is the hill, left undug, between the garage's foundation walls. Digging it out would cost more than leaving it.",
     "You asked about it on 6 December. The wudu room and the pantry took 10 m² of it. The rest has no outside wall for a room. It needs a hatch to look into."),
    ("The hollow under the forecourt's slab", "{fore_deck:.0f} m², up to 2.8 m high", "The ground falls away there, so the forecourt stands on piers.",
     "Closed and unused. It lies behind the arrival court's north wall: a door in that wall could make it the store for garden tools that the lawn lacks (decision 5). Not drawn, and it needs digging at its low end."),
    ("The cistern under the garden terrace", "about 9 m³", "Rainwater for the garden, proposed by a reviewer of C11.", "You never asked for it. Say if you want it."),
    ("The crawl space under the lounge's east part", "under about 12 m² of floor", "The hill falls away under the lounge, so its floor spans between foundation walls.", "Needed by the structure; it needs a hatch and vents."),
]
INDOOR_WEAK = [
    "Road level: the entrance hall and the core lobby are {halls_road:.0f} m² of hall for a garage, a plant room and one office.",
    "Lower floor: the alcove under the stair. A bench {bench_gap:.2f} m from the balustrade, in a stair, on the bedroom floor: I cannot say who will sit there. The cupboards behind it are {cup_d:.1f} m deep and opened from a {cup_w:.2f} m front.",
    "Lower floor: the family bathroom is {cl_lav:.1f} m², because the 5 m from its door to its windows lie inside it.",
    "Lower floor: the guest room has a corner of about 0.65 m² behind its door where nothing can stand.",
    "Main floor: the wudu room works for one person at a time; for two it is tight (decision 3).",
]
