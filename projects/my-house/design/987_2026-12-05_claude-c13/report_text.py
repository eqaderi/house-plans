"""Plain-language text of index.html. Numbers in braces are filled in from the measured model."""

IDEA = [
    ("Every room with a toilet, a shower or a basin has a window that opens to the outside air.",
     "C12 had ten such rooms, and eight of them had no window. C13 has four rooms, and every one has a window. A script measures each window against the "
     "ground outside it; the table is below. The laundry has a tap and no window: you chose to leave it where it is, with a fan (stmt-041)."),
    ("Fewer small rooms: the house is {gross:.0f} m² (C12: {gross11:.0f}).",
     "You said there are too many small rooms (stmt-042). Four are gone: the main floor's wudu room and its lobby, the pantry, and the WC + shower at road level. "
     "With the main floor's second shower, which you took out earlier, the house has four rooms with a toilet or a shower instead of seven. "
     "Dry food goes into tall larder cupboards in the kitchen and the hall. For wudu there is a low tap at the shower bench of the family bathroom and of the master ensuite."),
    ("Nothing is dug under the garage north of the main hall any more.",
     "The pantry and the wudu were the only rooms there. The hill under the garage stays as it is. The space between the hill and the garage floor is still there, "
     "as a closed, empty void: it is not a room, it has no floor and no heating, and nobody cleans it. The garage's own walls still go down to the ground."),
    ("The stair has windows now, and no wall between its flights.",
     "The north wall of the stair is above the ground from the main floor up, so it takes two windows, one at each half-landing; the upper one is about "
     "3.5 m high. A third window faces east over the green roof and brings the morning sun into the stair. A chandelier can hang over the upper "
     "half-landing, in front of the tall window. The lower floor's flight gets its light from above: the wall beside it is in the hill."),
    ("Lower floor: one family bathroom with two windows.",
     "The WC and the shower of the first draft were 0.88 m and 0.92 m wide: too tight, as you said. Their walls are gone. The WC, the shower and the two basins "
     "stand in one room, 1.9 m wide, {cl_lav:.1f} m² inside, with two high frosted windows above the stair that runs down from the arrival court. "
     "The shower has a half wall against splashing and a bench built of the wall."),
    ("The guest room (the grandparents' room of C12): the ensuite stands on its east wall.",
     "It has a window to their own terrace, and it lies between their beds and the lounge. Their beds stand {gap:.2f} m apart (C12: 1.15 m), and their garden door "
     "gets about {sun_gdoor:.1f} h of winter morning sun (C12: 0 h). The old ensuite is their dressing room. Their bedroom is {guest:.0f} m² on the grid lines (C12: 23). "
     "You said grandparents will probably not live there (stmt-049): it is now the guest room, and it can become a library or a playroom with furniture only (stmt-050)."),
    ("What it costs.",
     "Four bathrooms serve eight people, and the four children share one of them, one person at a time. The larder cupboards hold about two thirds of what the pantry held. "
     "Nobody at road level has a WC on that floor: the nearest is one floor down. There is no room set apart for wudu. The main floor has no shower outside the master suite. "
     "The lower floor has 4 m² less store room than C12."),
    ("Everything else is C12.",
     "Garden, garage, kitchen, dining, living room, master bedroom, children's rooms, lounge and terraces did not change. The two targets of C12 are "
     "still not met: the house is {gross:.0f} m², not about 430, and the lawn is {lawn:.0f} m², not 110–120."),
]

STANDS = [
    ("The garage (road level) stands on the main floor's walls and, in the west, on foundation walls over the hill.",
     "As in C12, nothing is dug under the west half of the garage. C13 leaves the whole hill north of the main hall: the pantry and the wet rooms that stood there are gone. "
     "The garage slab spans from the road-side foundation wall (u 0) and the north foundation wall (v 1.1) to the stair's wall and the main hall's north wall, on a beam "
     "with a pier in the middle and one tie beam, every span inside the 7 m limit. The space left under it is a closed, vented void of about 47 m² (C12: 28), not a room. "
     "Road floor {s_road_plate[area]:.0f} m²: {s_road_plate[wall]:.0f} m² directly on a wall or beam, {s_road_plate[span]:.0f} m² spanning between them, "
     "{s_road_plate[unsupported]:.0f} m² on nothing. The roof terrace and the green roof stand on the master and living walls."),
    ("The main floor stands on the lower floor's walls and on dug ground.",
     "{s_main_plate[ground]:.0f} m² (entry, guest WC, part of the hall) stands on ground dug into the hill. The other {s_main_plate[wall]:.0f} + {s_main_plate[span]:.0f} m² "
     "stand on lower walls and beams, as in C12. One lower wall changed: the wall under the kitchen (u 6.8) is opened for the laundry and for the way into the family bathroom, "
     "so a beam spans the two openings and a pier stays under the column. {s_main_plate[unsupported]:.0f} m² on nothing."),
    ("The stair's walls with their new windows.",
     "The stair's north wall keeps a 0.6 m pier on each side of the windows, a 1.3 m deep concrete band between the lower and the upper window, and a beam over "
     "the upper one. A beam also spans the east window. The two flights on the main floor span from landing to landing, without the wall that stood between them. "
     "An engineer has to size all of this: the stair's walls also brace the house."),
    ("The lower floor stands on the ground.",
     "{s_lower_plate[ground]:.0f} m² on dug ground with at most 1.0 m of compacted fill. Where the hill falls away under the lounge's east part, "
     "the slab is suspended between foundation walls over a ventilated crawl void, as in C12. Deepest dig: {deepest:.2f} m."),
    ("Every terrace and balcony.",
     "Unchanged from C12. South terrace ({s_t_south[area]:.0f} m²). East balcony ({s_balc_e[area]:.0f} m²): on an edge beam and two columns that stand on the garden terrace's wall. "
     "Master balcony ({s_balc_m[area]:.0f} m²): on an edge beam and two columns at the edge of the grandparents' terrace. "
     "Garden terrace ({s_t_low[area]:.0f} m²): a suspended slab on four walls with the rainwater cistern and a small garden store under it. "
     "The grandparents' terrace, the path and both lawns lie on up to 2 m of soil dug on the site, held by garden walls: flexible paving, not rigid slabs."),
]

CHANGES = [
    ("Main floor", "Guest WC: from the wet cluster under the garage to the south end of the entry, {cl_wc_m:.1f} m² clear, with a 0.8 m window to the court (sill 1.6 m). "
                   "Entry 7.2 → {cl_entry:.1f} m² clear. Gone: the shower (2.7 m² on the grid), the wudu and its lobby (6.4 m² in C12), the pantry (5.4 m²). "
                   "In their place: 1.85 m of tall larder cupboards on the kitchen's east wall and 1.7 m on the hall's north wall. The island moved 0.25 m west and its "
                   "three stools stand on one side. Kitchen to dining: the opening moved 1.35 m south, to the south wall. "
                   "Coats go into the hall's cupboard; a 0.7 m shoe cabinet stays in the entry."),
    ("Road level", "The WC + shower (3.4 m²) is gone. Its place is a small flat roof over the main floor's guest WC, and the entrance hall has a 1.2 m south window there. "
                   "The office, the plant room and the garage did not change."),
    ("Stair", "North wall: a window 1.4 m wide and 1.1 m high under the upper half-landing, and one 1.4 m wide and about 3.5 m high over it, both of obscured, fixed glass. "
              "East wall at road level: a window 2.4 m wide over the green roof, clear glass. The wall between the two flights on the main floor is gone. "
              "The flight between the lower and the main floor keeps the store's wall beside it."),
    ("Under the garage", "No room north of the main hall: the hill stays. "
                         "Main floor 172 → {main_a:.0f} m²; digging {cut11:.0f} → {cut:.0f} m³ (rooms only; the strip for the new pile walls is extra, below)."),
    ("Lower floor, service wing", "One family bathroom in the south-west corner, 1.9 m wide and 5.7 m long from its neck to the windows, {cl_lav:.1f} m² clear "
                                  "(C12: three rooms without a window; on the grid lines 9.2 m² then, 14.3 m² now). Two windows 0.6 m wide; their sills are 1.9 m and 2.2 m above the floor, "
                                  "because the court stair outside is 1.2 to 1.7 m above the floor. "
                                  "Laundry {cl_laundry:.1f} m² clear, beside the hall (C12: 5.2). Store {cl_store_s:.1f} m² behind the laundry (C12: 6.0, with the tanks in it). "
                                  "The household store under the stair is unchanged (5.1 m²)."),
    ("Showers and wudu", "The family bathroom's shower and the master ensuite's shower each have a half wall against splashing, a bench built of the wall with a low tap "
                         "for wudu, and the valve at the entry, so the water is set before you step under it. The grandparents' shower is level with the floor and has a seat."),
    ("Water tank", "C12 had two tanks of 1.5 m³ in the lower store. C13 has none on the lower floor and keeps a place for one 1.5 m³ tank with its pump in the garage, "
                   "on the south wall beside the rising main, 0.86 m clear in front, 3.35 m shutter to the road. The workbench is 4.1 → 2.4 m."),
    ("Guest room (grandparents' room of C12)", "Ensuite {cl_gens:.1f} m² clear on the east wall, with a 0.65 m window (sill 1.6 m). Bedroom {guest:.1f} m² on the grid, {cl_guest:.1f} m² clear "
                     "(C12: 22.7 and 20.3). Dressing room {cl_gwalk:.1f} m² clear (C12: walk-in 3.0). Beds {gap:.2f} m apart (C12: 1.15). "
                     "Garden door 1.8 m wide (C12: 2.0), 1.05 m further north."),
    ("Structure", "Lower wall under the kitchen (u 6.8): a pier under the column and a beam over two openings. Under the garage: one beam from the road-side foundation wall "
                  "to the stair's wall, with a pier on the hill, and one tie beam; the main hall's north wall now stands against the hill. "
                  "Over the guest WC a beam carries the road-level hall's south wall. The stair's north and east walls have window openings with beams over them."),
    ("Lift", "A standard home lift (stmt-054): shaft 1.80 × 2.64 → 1.80 × 1.89 m inside on every floor, car about 1.1 × 1.4 m (630 kg), doors unchanged on the south face. "
             "The master ensuite and the guest room's dressing room are each 0.75 m longer."),
    ("Walls that hold the hill", "They now stand apart from the house on both buried sides of the lower floor (stmt-055). C12 already had a pile wall along the north "
                                 "boundary with a 0.2 m drained gap to the house. It now runs on round the west side: down the west side of the stair pit, along the north side "
                                 "of the laundry wing and down its west side to the court stair, 15.9 m more of piles, {piles:.1f} m in all (C12: 12.0). The house's own walls "
                                 "behind them no longer hold the hill: they are lined, with the drained gap outside. Digging is about 35 m³ more for the gap and the piles "
                                 "(my estimate, not in the {cut:.0f} m³). The two short walls of the main floor that touch the hill (the hall's north and west walls, under 1 m "
                                 "of ground) stay part of the house, tanked and drained."),
    ("Not changed", "Garden, lawns, garden walls, terraces, balconies, garage, dining, living room, master bedroom, "
                    "children's rooms, lounge, loggia, the arrival court and every outdoor stair."),
]

DECISIONS = [
    ("The other questions of C11 (Q1–Q15)",
     "Gatherings, the road-floor level, the street gate, the footpath fence and the rest are unchanged. They are listed on the C11 page.",
     "No change."),
]

REVIEW = [
    "Looked at on the drawings: every window of a room with water is on an outside wall and is drawn in the plan; no door opens onto furniture; the pan of every WC is out of sight of the halls (check §7.17).",
    "Weak: four rooms with a toilet serve eight people. The four children and the lounge share one family bathroom, one person at a time; C12 had the WC apart from the shower. "
    "Two rooms, each with a window, do not fit in 1.9 m of outside wall without being as tight as the ones you rejected. The room is {cl_lav:.1f} m², large for a bathroom, "
    "because the way to its windows is inside it.",
    "Weak: no WC at road level. From the office or the garage the nearest is the guest WC, one floor down by the stair or the lift.",
    "Weak: the larder cupboards (3.55 m of wall, 0.5 to 0.55 m deep) hold about two thirds of what the pantry's shelves held. The one in the hall is 3 m from the kitchen's door. "
    "Sacks and bulk goods go to the store under the stair on the lower floor, by lift.",
    "Weak: no room is set apart for wudu. The low taps are inside two bathrooms; a guest uses the guest WC's basin.",
    "Weak: the space under the garage is now a closed void of about 47 m², up to 4 m high, over the natural ground. It needs vents, a drain and an access hatch, and the "
    "main hall's north wall stands against that ground. It saves the floor, the finishes and the digging of the rooms, not the garage's own walls.",
    "Weak: the laundry has a tap and no window. You chose to leave it there with a fan (stmt-041).",
    "Weak: the family bathroom's two windows are high (sills 1.9 m and 2.2 m) and face the court stair, about 0.5 m above its steps (you accepted this for the WC's window).",
    "Weak: the grandparents' ensuite window faces their own terrace (you accepted it).",
    "Weak: the stair's two north windows are 0.85 m from the neighbour's boundary, on the side that gets no sun. "
    "Whether windows may stand there, and whether they need fire-resisting glass, is not known; the master ensuite has the same question.",
    "Weak: the stair's north wall has openings over most of two storeys and the wall between the flights is gone. The stair's walls brace the house; an engineer has to say "
    "whether the openings can be this wide.",
    "Weak: the lower floor's flight has no window of its own. Its wall is in the hill; it gets daylight down the stair from the windows above.",
    "Weak: the main floor has no shower outside the master suite. Someone staying on that floor uses the family bathroom below.",
    "Weak: a tank in the garage needs frost protection, and it still needs its pump, because it stands only 3.9 m above the main floor's taps. It stands over the main hall, "
    "on a slab an engineer has to design for about 1.7 t. Its size (1.5 m³, about one day for eight people) is my assumption.",
    "Weak: the entry is {cl_entry:.1f} m² and has no window of its own; it takes its light through a glazed front door and from the hall.",
    "Weak: the grandparents' bedroom is 3.0 m deep inside; the way from their door to the garden door passes the foot of both beds with 1.0 m clear.",
    "Not looked at again: fire, structure, drainage falls and services. The WC stacks moved; the risers did not. An engineer has to route the new drains.",
    "Carried over from C12, not fixed: the lawn stair and the paved path cost lawn; the walks are measured from the middle of a room, not from the bed; the walk limits are mine.",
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
    ("Rooms with water", "You said: “Every place with water running, it needs to have a window outside” (stmt-040). The wudu first moved to the north wall, with a window; you then took that room out (stmt-043). "
                         "The lower wash room, WC and shower are one bathroom with two windows. The laundry is the one room left."),
    ("The laundry", "It has a washing machine and a sink and lies inside the hill, with no outside wall. You chose to leave it where it is, with a fan to the outside (stmt-041). "
                    "The other ways were the machines in the family bathroom, or a place on an outside wall that I could not find on the lower floor."),
    ("The family WC and shower", "You said they were too tight and asked for their sizes (stmt-040). They were 0.88 × 1.39 m and 0.92 × 2.39 m inside: you were right. "
                                 "They are now one room, 1.9 m wide."),
    ("The stair", "You asked for a stair that is beautiful to look at, more open, with a window if an engineer could build it, and a chandelier (stmt-040). "
                  "It has three windows, no wall between the main floor's flights, and a place for the chandelier. An engineer still has to confirm the openings."),
    ("Kitchen to dining", "You asked for the opening closer to the south wall (stmt-040). It is there."),
    ("The size of the house", "I proposed about 430 m² and you accepted it; I was wrong, and C12 reached 468 m². After the small rooms came out C13 is {gross:.0f} m². "
                              "The cuts left were the office and plant room at road level, a 40 m² garage without the workbench, or a living room 4.4 m wide. "
                              "You accepted {gross:.0f} m² (stmt-044)."),
    ("The lawn and the garden walls", "The lawn is {lawn:.0f} m² (target 110–120). It needs a {wall_22:.1f} m wall between the two lawns, one of up to {wall_e:.1f} m on the east, "
                                      "1.4 m from the boundary, and one of up to {wall_n:.1f} m on the north, 0.5 m from the boundary. A soft bank on the east would have left about "
                                      "{lawn_bank:.0f} m² of lawn. You chose to keep the walls (stmt-045), faced in the stone of the house base. Whether walls this high may stand "
                                      "this close to the boundaries is still not known."),
    ("Winter morning sun in the two north bedrooms", "The 1.4 m recess of the north-east corner shades their east glass. On 21 December (flat horizon) the sun on the glass is: "
                                                     "{sun_text}; with no recess (C11) it was 3.4 h. A 0.7 m recess would give the garden doors about {sun_half:.1f} h, with bigger bedrooms, "
                                                     "a house about 7 m² bigger and a lawn about 4 m² smaller. You chose to keep the 1.4 m recess (stmt-046)."),
    ("The size of the lift", "You asked that it be no bigger than it needs to be (stmt-040). Its shaft was 1.80 × 2.64 m inside, for a car that takes a stretcher, a bed or a sofa. "
                             "You first chose to keep it (stmt-047), then said “the lift seems too big, should be standard” (stmt-054). It is now a standard home lift: "
                             "a car of about 1.1 × 1.4 m (630 kg, a wheelchair and one helper) in a shaft 1.80 × 1.89 m inside. The 0.75 m strip it gave up went to the master "
                             "ensuite (a towel cupboard) and the guest room's dressing room. A stretcher, a bed or a sofa now goes by the stair. The sizes are typical figures, not a supplier's."),
    ("The two balconies", "You asked why the east balcony and the master balcony are not joined (stmt-040). A link would let anyone on the living room's balcony walk "
                          "to the bedroom's glass door, it would hang over the lounge's east window and its planting bed, and C12's reviewers had the east balcony cut back so "
                          "nothing hangs over the lawn. You chose to leave them apart (stmt-048)."),
    ("The grandparents' room", "You said: “probably we never get a grandparent living with us so it could be a guest room, could be a place of culture with books or whatever, "
                               "or a playroom” (stmt-049). I advised one plan for all of these, and you agreed (stmt-050): it is the guest room now, with its ensuite, which is also "
                               "the lower floor's second bathroom; for books, shelves go on the walls and in the dressing room; for play, the beds go. No second version is drawn."),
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
]

LIMITS = [
    "Exploratory concept. Nothing is stored in the project record, and nothing is validated.",
    "The site is unconfirmed (UTM zone, datum, legal boundary). Heights come from a 27-point survey TIN; true north and the qibla are inferred from the owner-supplied point.",
    "Not engineered. The structure shown (columns, beams, RC, retaining and garden walls, spans up to 7 m, the openings in the stair's walls) is a geometric consistency check "
    "for an engineer to design, after boreholes, a frost-depth, groundwater and radon survey, and a road survey. Seismic design (Standard 2800) is not done.",
    "Not permit-ready, not construction-ready, not code-checked. The permit regime, coverage and height rules are unknown (F5). "
    "Whether garden walls of about 2 m may stand 0.5 m from the north boundary and 1.4 m from the east boundary is not known. "
    "Whether windows may stand 0.85 m from the north boundary (the master ensuite, as in C11 and C12; the stair, new in C13) is not known.",
    "C13 was not reviewed by anyone but the agent that drew it. C12 was checked by two independent reviewers and C11 by 28 specialists. "
    "The outline specification of C11 still applies, with the changes listed in the README files of C12 and C13.",
    "The foul sewer outfall is unknown: space is reserved for a pumped connection to the road, a gravity drain downhill, or a holding tank.",
    "Earthwork volumes are inferred from the TIN, without footings, batters or bulking. Walk-through distances are straight lines from door to door. "
    "Sun hours assume a flat horizon.",
]
