"""Plain-language text of index.html. Numbers in braces are filled in from the measured model."""

# Your review of 6 Dec 2026 (stmt-056), point by point: (your words, the answer)
ANSWERS = [
    ("“I think we need a bigger lawn … why didn't you push it all the way down to the eastern edge? If we could move the house a little bit towards the west …” "
     "And after seeing this page: “By lawn I don't mean just the grass. I just meant the outdoor area … the house building is taking so much of this 600 m” (stmt-058)",
     "C14 does not give you this. The building stands on {cover:.0f} m² of your 600 m² ({cover_pct:.0f}%) for {gross:.0f} m² of floor, because the three floors step down the hill "
     "instead of standing on top of each other. With every paved or slab surface it is {hard:.0f} m² ({hard_pct:.0f}%). Of the {open_ground:.0f} m² left, {lawn:.0f} m² are lawn "
     "(about {lawn_net:.0f} m² of grass between the faces of the garden walls); a reviewer measured that about 96 m² of the rest are strips outside the garden walls and at the road, "
     "too narrow to use. "
     "Why the house did not move: the garage's north-west corner already stands 0.6 m from the road line, and the east wall stands 18 m from that corner, the line you set on 27 Oct (stmt-024), "
     "because the entry (2.4 m), the kitchen (5.0 m), the dining table for 8 (3.2 m) and the 5 m wide living room (5.4 m) stand in a row on the south front. "
     "The eastern edge: the site record keeps a 1 m strip free along the east boundary (your rule 4.7), and the garden wall stands just inside it. "
     "In C14 the lawn gained only the 4 m² of the paved path. I was wrong to say that nothing more fits inside your rules: the reviewer found that the lawn stair, which takes 14 m² out of "
     "the widest part of the main lawn, could come down along the south side of the house instead, where the hill already falls, for about 9 to 14 m² more (an estimate, not drawn). "
     "Your real wish, less building on the ground, needs the floors stacked more closely. That is a new design, C15, and its first number is yours to give: see your first decision."),
    ("“There's a huge wasted space under the garage. Are you aware of that?”",
     "Yes. It is the hill. When the pantry, the wudu room and the shower came out (stmt-040, stmt-043), nothing was left to dig for, so the ground stays as it is under the west "
     "and north of the garage. It is solid earth with a gap of 0 to about 3 m under the garage's floor, closed and vented: no room, no floor, no heating, nothing to clean. "
     "It cannot take a room from the east end of the house: it has no outside wall except 2 m of north wall, 1 m from the neighbour, and a bedroom or a day room there would have no window. "
     "The plans and the 3D model now show it as ground."),
    ("“How many people can be inside the lift? Can you draw them actually there?”",
     "Three comfortably, four standing close without touching, and four are drawn in the lift on every plan and in the 3D model. The car is 1.10 × 1.40 m inside (1.54 m²), "
     "the standard 630 kg size: three people have about 0.5 m² each, four about 0.4 m². Its plate says 8 people: that is eight adults shoulder to shoulder, two abreast in four rows. "
     "It is the smallest size that takes a wheelchair with a helper, so it is not an enormous lift. The next size down, about 1.00 × 1.25 m, is comfortable for three, tight for four, "
     "takes a wheelchair alone, and would save about 0.6 m² on each floor. The sizes are typical figures; a supplier confirms them."),
    ("“Can you pay more attention to the stairs … how they go down, how they come up, and all the calculations should make sense there?”",
     "One calculation now feeds the plans, the checks and the 3D model, and the table “The stair in numbers” below prints it. Four flights of 12 steps: "
     "{r_low:.1f} cm high between the lower and the main floor, {r_up:.2f} cm between the main floor and the road, every tread {going:.1f} cm deep. "
     "The step height changes once, at the main floor. From each floor the east flight climbs north to a half-landing at the north wall, 1.40 m deep on the plan and 1.275 m clear; "
     "the west flight climbs back south to the next floor. "
     "The 3D model has a view of the stair and the lift alone, with every step."),
    ("“I don't know why the South Terrace and East Balcony are not connected together. Is there a reason?”",
     "The reason was weak: C12's reviewers wanted nothing hanging over the lawn, so the balcony stopped at the corner. They are connected now, after a mistake of mine: my first drawing "
     "of C14 stopped at the pergola's open slats, which are not a floor. Your question about the pergola and both reviewers caught it. "
     "The east balcony runs 1.2 m round the south-east corner on one more column, and a walkway 1.2 m deep along the living room's south wall joins it to the south terrace. "
     "It costs {link_m2:.1f} m² of counted lawn (the grass under it stays, but I count only grass that is open to the sky). The walkway covers the north 1.2 m of the bay that C11 "
     "opened so that winter sun reaches the loggia and the lounge's south door; how much sun that takes is not measured. "
     "The pergola is on the main floor: open slats that are the roof of the loggia, which is one floor down. Nothing leads from one to the other."),
    ("“On the lower floor, the stairs are just somewhere very hard to find and it seems like it's very dark and it's in the back there … seems narrow.”",
     "You were right about hard to find: the stair opened onto the hall through a gap of 1.2 m in a corner. Its landing is now the full width of the stair, and it opens "
     "{mouth:.2f} m onto the hall ({mouth_clear:.2f} m between the wall faces), which reaches west to meet it. A reviewer measured the sight lines: the first step is seen from "
     "58% of the hall, and still not from the lounge. Pulling the first two steps out into the hall would fix that; it is on the list for C15. "
     "Dark: that flight is inside the hill, so it cannot have a window. Its light comes down the open stair from the two north windows above, and across the hall from the lounge's glass. "
     "Narrow: each flight is 1.20 m wide on the plan, 1.00 to {stair_clear:.3f} m from the wall to the balustrade and 0.90 to 0.975 m between the handrails. A usual house stair is 0.9 to 1.0 m. "
     "This cost the small store behind the laundry (2.0 m²) and 1.1 m² of the store under the stair."),
    ("“The bathroom on the lower floor: do we have a shower there and also a toilet?”",
     "Yes, both, in one room: a WC, a shower 1.9 × 1.1 m with a half wall and a bench, and two basins. {cl_lav:.1f} m² inside, 1.9 m wide, two windows. "
     "Its label on the plan now says so."),
    ("“The 3D view needs a rehaul … a lot of beams and bars, which really block my sight.” And later: “the highest level … but it should be fast and it should be good” (stmt-057)",
     "{three_d}"),
    ("“Significantly increase the quality of the plans and the logic … a reason for everything” (stmt-057)",
     "Below, “A reason for every room” says for each room why it stands where it does and why it has its size. Where the reason is weak, the table says so. "
     "The project's judge, a program I do not control, marked this design; its result is at the top of this page. Two reviewers who did not draw the plan read it and found "
     "three statements of mine that the drawings did not bear out; they are corrected, and their findings are under “Review”."),
]

IDEA = [
    ("C14 is C13 with your review of 6 Dec worked in. The rooms you like did not move.",
     "Kitchen, dining, living room, master suite, children's rooms, lounge, the guest WC and the garage are exactly C13's."),
    ("C14 does not give you more outdoor area. The building still stands on {cover:.0f} m² of the 600 m².",
     "The lawn is {lawn:.0f} m² (C13: {lawn11:.0f}): the paved path across the upper lawn is grass again. Less building on the ground means stacking the floors more closely, "
     "which is a new design (C15). Your first decision asks for its target."),
    ("The lower stair opens {mouth:.2f} m onto the hall on the plan, {mouth_clear:.2f} m between the wall faces (C13: 1.20 m on the plan).",
     "Its landing is the full width of the stair, as on the other two floors. The laundry moved 1.2 m west into the old store's place."),
    ("You can walk from the kitchen's terrace round the corner to the living room's balcony.",
     "The east balcony is {balc_e:.0f} m² (C13: 11). A walkway 1.2 m deep along the living room's south wall joins it to the south terrace; south of it the pergola stays open slats, the roof of the loggia one floor down."),
    ("The front door at road level stands 2 m back, in a covered porch.",
     "The first 2 m of C13's entrance hall held only the door's swing. They are a porch now: dry while you find the key. I also did it for the count: the porch takes 4.2 m² off the "
     "floor area and off the halls, so the house is {gross:.0f} m² (C13: {gross11:.0f}) and halls, stairs and lift take no more floor than in C13, although the lower hall grew by 2.5 m². "
     "The slab and the roof over the porch are still built."),
    ("The lift shows its car and four people; the stair shows every step.",
     "On the plans and in the 3D model, from one calculation."),
    ("What it costs.",
     "The lower floor has 3 m² less store room: the store behind the laundry is gone and the one under the stair is {cl_store_u:.1f} m² (C13: 5.1). A tall cupboard stands in the hall instead. "
     "The road-level hall is 2 m shorter. The balcony's corner stands on one more column in the lawn."),
]

STANDS = [
    ("The garage (road level) stands on the main floor's walls and, in the west, on foundation walls over the hill.",
     "As in C13. Nothing is dug under the west and north of the garage: the hill stays, with a closed, vented gap of about 47 m² under the garage's floor, not a room. "
     "Road floor {s_road_plate[area]:.0f} m²: {s_road_plate[wall]:.0f} m² directly on a wall or beam, {s_road_plate[span]:.0f} m² spanning between them, "
     "{s_road_plate[unsupported]:.0f} m² on nothing. New in C14: the slab over the main floor's porch carries the entrance porch, not a room; the front door's wall stands on the "
     "main floor's west wall (u 2.0)."),
    ("The main floor stands on the lower floor's walls and on dug ground.",
     "{s_main_plate[ground]:.0f} m² (entry, guest WC, part of the hall) stands on ground dug into the hill. The other {s_main_plate[wall]:.0f} + {s_main_plate[span]:.0f} m² "
     "stand on lower walls and beams. New in C14: the wall under the main hall's north side stops at the laundry's east wall, and a beam spans the stair's {mouth:.2f} m opening "
     "to the lift shaft. {s_main_plate[unsupported]:.0f} m² on nothing."),
    ("The stair.",
     "Four flights between landings, in a box of 0.25 m concrete walls, with two windows in the north wall and one to the east, as in C13. On the lower floor the wall beside the "
     "flight now ends where the flight ends, so the landing is open. An engineer has to size all of it: the stair's walls also brace the house."),
    ("The lower floor stands on the ground.",
     "{s_lower_plate[ground]:.0f} m² on dug ground with at most 1.0 m of compacted fill. Where the hill falls away under the lounge's east part, "
     "the slab is suspended between foundation walls over a ventilated crawl void, as in C13. Deepest dig: {deepest:.2f} m."),
    ("Every terrace and balcony.",
     "South terrace ({s_t_south[area]:.0f} m²), as in C13. East balcony ({s_balc_e[area]:.0f} m²): on an edge beam and three columns; two stand on the garden terrace's wall, "
     "the new third one in the lawn south of it, and the corner piece spans from the loggia's concrete wall to that column. "
     "Master balcony ({s_balc_m[area]:.0f} m²) and garden terrace ({s_t_low[area]:.0f} m²): as in C13. "
     "The guest terrace and both lawns lie on up to 2.6 m of soil dug on the site, held by garden walls."),
]

CHANGES = [
    ("Garden", "The paved path across the upper lawn (4.2 m²) and the planting bed beside it are grass. Upper lawn 24 → {lawn_up:.0f} m². The main lawn, the garden walls, "
               "the terraces and the lawn stair did not move. Counted lawn {lawn11:.0f} → {lawn:.0f} m²: +4.2 for the path, −{link_m2:.1f} under the balcony's new corner. "
               "I tried the lawn stair beside the garden terrace: 2 m² more lawn for 13 m more wall and 1 m³ more digging, so it stays where it is."),
    ("Main floor", "East balcony 11 → {balc_e:.0f} m²: it runs 1.2 m round the south-east corner. One more column, in the lawn. A walkway 1.2 m deep crosses the pergola bay "
                   "along the living room's south wall, so the south terrace is 35 → {t_south:.0f} m² and the pergola's open slats over the loggia are 8.8 → {pergola:.1f} m². "
                   "Nothing else changed: kitchen, dining, living room, hall, entry, guest WC, master suite."),
    ("Lower floor, stair and hall", "The stair's landing is the full width of the stair box (C13: one flight wide) and opens {mouth:.2f} m onto the hall (C13: 1.20 m). "
                                    "The hall reaches 0.95 m further west to meet it: 17.4 → {hall_l:.1f} m² on the grid. A tall cupboard stands in the hall's west bay."),
    ("Lower floor, laundry and stores", "The laundry moved west into the old store's place: {cl_laundry:.1f} m² inside (C13: 4.7), washing machine, dryer and sink on the north wall, a hinged door, still no window "
                                        "(your choice, stmt-041). The store behind the laundry (2.0 m²) is gone. The store under the stair is {cl_store_u:.1f} m² (C13: 5.1), with a sliding door and shelves 0.3 m deep. "
                                        "The guest room's dressing room is labelled “dressing · store”: it is the largest cupboard room on the floor."),
    ("Road level", "The entrance hall starts 2 m further east, on the line of the main floor's wall below. The 2 m in front of the door are a covered entrance porch. "
                   "Road floor 128 → {road_a:.0f} m². The six lockers moved along the same wall."),
    ("Stair", "No change to the stair itself: 24 steps between floors, flights 1.20 m wide, half-landings 1.40 m. The plans now draw every tread and say which way is up; "
              "the numbers come from one function, which the checks and the 3D model read too."),
    ("Lift", "No change to the shaft (1.80 × 1.89 m inside). The plans draw the car at its real size, 1.10 × 1.40 m, with four people."),
    ("Structure", "One more balcony column and one beam at the balcony's corner. Lower floor: a beam over the stair's opening; the wall under the main hall's north side is shorter. "
                  "Road level: no room over the main floor's porch. Digging {cut11:.0f} → {cut:.0f} m³; walls of 1 m or more {walls11:.0f} → {walls12:.0f} m."),
    ("3D model", "{three_d_short}"),
    ("Not changed", "Kitchen, dining, living room, master suite, children's rooms, family bathroom, guest room and its ensuite, lounge, loggia, garage, office, plant room, "
                    "the arrival court, every outdoor stair, the garden walls and every level."),
]

# A reason for every room (stmt-057): (floor, room id, why it stands there, why it has this size). Where the reason is weak, it says "Weak".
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
    ("main", "hall", "The middle of the house: every main room opens off it, none is reached through another (rule 2.1).", "2.2 m deep in the west, 1.45 m in front of the dining. You accepted its length (stmt-052)."),
    ("main", "kitchen", "On the south front with its own door to the terrace and the sink under a south window (rules 1.1, 1.2).", "15.6 m² inside (your rule: 15–17), with an island for three."),
    ("main", "dining", "Between kitchen and living room, open to both, at the south glass (rule 1.4).", "A table for eight with 0.9 m all round, no more (rule 1.5)."),
    ("main", "living", "The south-east end of the floor, with a door to the south terrace and one to the east balcony. Weak: the corner itself is solid wall for the structure, so 3.0 m of its 5.2 m south wall "
                       "and 1.8 m of its 6.5 m east wall are glass; and its own way in from the hall meets the bookcase screen after 0.7 m, so in use people come in through the dining.",
     "5.2 × 6.5 m inside (your rule 3.3: at least 5 m across, about 34 m²)."),
    ("main", "master", "The quiet north-east, away from the day rooms, with its own balcony (rule 6.5). Weak: little winter sun, 0.6 h on its balcony door on 21 December, because the living room's "
                       "wall stands 1.4 m proud to its south (your choice, stmt-046).", "22 m² on the grid (stmt-031)."),
    ("main", "ens", "Between the stair and the bedroom, on the north wall, where it gets a window.", "6.8 m²: shower with bench, WC, basin, towel cupboard."),
    ("main", "dress", "Between ensuite and bedroom, entered from the bedroom (rule 2.5).", "Two walls of wardrobe."),
    ("main", "stair-m", "See road level.", ""),
    ("main", "lift-m", "See road level.", ""),
    ("lower", "boys", "South front, beside each other, as in your own design (rule 6.7).", "Your 4.3 × 4.8 m: two beds, two desks, one wardrobe wall. Weak: the way from the door past the second bed is 0.5 m wide, as in C13."),
    ("lower", "girls", "As the boys' room.", "Your 4.3 × 4.8 m."),
    ("lower", "lounge", "The east end, at the garden: its door opens onto the garden terrace and the upper lawn without a step (rules 4.12, 6.6).", "5.2 × 4.5 m inside: a sofa, a TV wall and the tea bar."),
    ("lower", "guest", "The north-east, with the only other outside wall of the floor; its own door to its terrace.", "20 m² on the grid; your rule says about 22. Weak: 2 m² under the rule since C13, when its ensuite moved to the east wall for a window; and 3.3 m² of it is the neck at the door, so the room you furnish is 16.6 m²."),
    ("lower", "gens", "On the guest room's east wall, the one wall where it gets a window (rule 6.9). It is also the floor's second bathroom.", "A level shower with a seat and a 1.5 m turning circle."),
    ("lower", "gwalk", "Behind the lift, where the floor has no outside wall. Weak: it is there because that floor area can be nothing else, and it can be reached only through the guest room.", "6.9 m² inside, more than a guest needs. Weak: it is the floor's largest store, and the household reaches it only through a bedroom. It is your second decision."),
    ("lower", "hall-l", "Between stair, lift, the children's doors and the lounge's 2.7 m opening.", "It reaches west to the stair's landing since C14. Weak: the stair's first step is seen from 58% of it, and not from the lounge."),
    ("lower", "lav", "The south-west corner: the only outside wall of the service wing, 1.9 m of it. Two rooms side by side there would be 0.9 m wide each, which you rejected.", "{cl_lav:.1f} m² inside, large for a bathroom, because the 5 m from the hall to the windows lie inside it."),
    ("lower", "laundry", "Beside the hall, inside the hill. Weak: no window; you chose a fan (stmt-041).", "{cl_laundry:.1f} m² inside (your rule: 4–6)."),
    ("lower", "store-u", "Under the stair's upper flight, where the headroom falls from 3.3 m to 1.6 m: a narrow room of shelves, for nothing else.", "{cl_store_u:.1f} m² inside; shelves 0.3 m deep, an aisle of 0.58 m. Weak: about half its length has under 2 m of headroom."),
    ("lower", "stair-l", "See road level. Only the east flight reaches this floor; the west half above the store is the flight to the main floor.", "Landing 2.6 × 1.4 m on the grid; its west metre is the way to the store's door."),
    ("lower", "lift-l", "See road level.", ""),
]

REVIEW = [
    "Looked at on the drawings of C14 and in a browser: the stair's opening on the lower floor, the laundry's door and machines, the balcony's corner, its column and the walkway, "
    "the entrance porch, the lift's car and people, every label on the three plans, and the 3D model's floor views and stair view.",
    "Wrong in my first draw, found by you and by both reviewers, corrected: the balcony stopped at the pergola's open slats and I called it joined to the terrace.",
    "Weak: more outdoor area is what you asked for, and C14 does not deliver it. The building covers {cover:.0f} m² as in C13 (the 4 m² less is the entrance porch, which is still a slab with a roof).",
    "Weak: the lawn stair still stands in the widest part of the main lawn. A reviewer showed a better place for it, along the south side where the hill already falls; I had tried only one other place.",
    "Weak: the balcony's corner piece puts a column in the lawn and shades the grass under it; the walkway covers 1.2 m more of the loggia, and its cost in winter sun for the loggia and "
    "the lounge's south door is not measured.",
    "Found by the auditor of the fix round and corrected after it: the store's new sliding door had no wall to slide on (it is hinged now and opens onto the landing), and my guard check "
    "let the balcony's new corner go without a guard over a 3.6 m drop, because it took a wall that ends at floor level for a wall that rises (the check now asks for 1 m of wall above the floor).",
    "Weak: store room on the lower floor fell from 7.1 to {cl_store_u:.1f} m², plus one cupboard in the hall. The floor's largest store, the guest room's dressing room, is reached only through the guest bedroom.",
    "Weak: the lower stair's first step is seen from about half of the hall and not from the lounge.",
    "Weak: the road-level front door is 2 m further from the forecourt, and the porch was also a way to keep the count of halls from growing. The 3D model and section A–A draw no roof over the porch yet.",
    "Weak: the laundry has a pier of the house frame standing 0.4 m inside its east wall, with a dead pocket behind it.",
    "Weak: the lower floor's flight still has no window. I did not find one: its wall is in the hill.",
    "Weak: several of my own checks cannot fail, or test a number against itself (the stair), or test a line on the plan instead of the way people walk (the terrace link did). The auditor lists them; C15 has to write checks that test use.",
    "Weak: the 3D model is a clear massing model with shadows and materials, not yet the level you asked for in stmt-057. It uses no rendering library. Outdoor openings (loggia to garden terrace) are hard to read in it.",
    "Not looked at again: fire, structure, drainage falls and services. Nothing here is engineered.",
]

DECISIONS = [
    ("How much of the ground may the building take? (for C15)",
     "You asked for more outdoor area: less building on the ground, more room for trees and play (stmt-058). C14's building stands on {cover:.0f} m² ({cover_pct:.0f}% of the field) and, with all paving "
     "and slabs, on {hard:.0f} m² ({hard_pct:.0f}%). The floor area is {gross:.0f} m². Stacked exactly on top of each other, three floors of this size would stand on about 150–165 m². "
     "Four steps, from small to large; all numbers are estimates until drawn. "
     "A. Inside your rules, no new design: bring the lawn stair down along the south side of the house instead of through the lawn. About +9 to +14 m² of lawn, and a clear field. "
     "B. One lawn instead of two: the wall between the lawns moves about 2.7 m west. One field of about 100 m² in one piece; the grass is then 16 steps below the lounge, so rule 4.12 goes. "
     "C. The east garden wall 0.5 m from the east boundary, as on the north (where the site record has no free strip): about +16 m². It gives up the 1 m strip of rule 4.7 on the east; "
     "whether the permit office allows it is not known. "
     "D. A new design, C15, with a smaller footprint as its first aim: the floors stacked more closely, the main floor about 3 m shorter (kitchen and dining one behind the other), less paving. "
     "It changes the kitchen you love and the lower floor under it.",
     "D, with A and C drawn into it, since you said C15 is coming. Before I draw, give me one number or choose one: the building on at most 200 m² of ground (a third of the field), "
     "or at most 180 m². I will run the arithmetic first and tell you which rooms each number costs."),
    ("The guest room's dressing room, and the guest room's size",
     "Behind the lift the lower floor has {cl_gwalk:.1f} m² with no outside wall, entered from the guest room. C13 drew it as the guest room's dressing room, and the judge reports it as a room "
     "your list does not name. The guest room itself is {guest:.1f} m² on the grid lines; your rule says about 22. "
     "A. Keep both: the dressing room is also the floor's store for bedding and suitcases, reached through the guest room. "
     "B. Move the wall between them 0.25 m: guest room 21 m², dressing room about 6 m². The wall above it on the main floor then no longer stands over it; an engineer has to accept that. "
     "C. Take the wall out: one guest room of 28 m², over your 22 m². "
     "D. Make the guest room's entrance neck a small lobby off the hall, with one door to the guest room and one to the store: the household reaches the store without entering the bedroom. "
     "The guest room is then the 16.6 m² it really is.",
     "D, in C15: a reviewer proposed it, and it gives the family its largest store back."),
    ("The lift: this size, or one size smaller?",
     "You want a small lift that is comfortable for three or four (stmt-058). "
     "A. Keep the 1.10 × 1.40 m car: comfortable for three, close for four, a wheelchair with a helper. "
     "B. One size smaller, about 1.00 × 1.25 m: comfortable for three, tight for four, a wheelchair alone; about 0.6 m² less shaft on each floor.",
     "A: it is already the small one that still takes a wheelchair with a helper."),
    ("The balcony round the south-east corner",
     "I joined the east balcony to the south terrace because you asked why they were apart and I had no good reason. It costs {link_m2:.1f} m² of counted lawn, one column in the lawn, "
     "and 1.2 m more cover over the loggia. "
     "A. Keep it. B. Take it back to C13's balcony.",
     "A."),
    ("The other questions of C11 (Q1–Q15)",
     "Gatherings, the road-floor level, the street gate, the footpath fence and the rest are unchanged. They are listed on the C11 page.",
     "No change."),
]

REVIEW_C13 = [
    "Looked at on the drawings: every window of a room with water is on an outside wall and is drawn in the plan; no door opens onto furniture; the pan of every WC is out of sight of the halls (check §7.17).",
    "Weak: four rooms with a toilet serve eight people. The four children and the lounge share one family bathroom, one person at a time; C12 had the WC apart from the shower. "
    "Two rooms, each with a window, do not fit in 1.9 m of outside wall without being as tight as the ones you rejected. The room is 11.9 m², large for a bathroom, "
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
    "Weak: the entry is 3.5 m² and has no window of its own; it takes its light through a glazed front door and from the hall.",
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
    "Whether windows may stand 0.85 m from the north boundary (the master ensuite and the stair) is not known.",
    "The judge covers size, garden, rooms and growth only (the first version against C13, the fix round against the first version). Structure, ground, guards and routes lie outside it; "
    "my own checks of those are below and are mine, and the reviewers found three of them that could not fail.",
    "The lift's car, its 630 kg rating and the 8 people on its plate are typical figures for that size, not a supplier's. The stair's clear width assumes 0.25 m walls and 5 cm handrails.",
    "The outline specification of C11 still applies, with the changes listed in the README files of C12, C13 and C14.",
    "The foul sewer outfall is unknown: space is reserved for a pumped connection to the road, a gravity drain downhill, or a holding tank.",
    "Earthwork volumes are inferred from the TIN, without footings, batters or bulking. Walk-through distances are straight lines from door to door. "
    "Sun hours assume a flat horizon. The options in decision 1 are estimates: none of them is drawn.",
    "A garden store of about 3 m² under the garden terrace is drawn (a label and a door from the lawn) and is not in the floor area: with it the house is about 443 m², not 440. "
    "The lawn is measured to the centre lines of the garden walls, as in C13; between the wall faces the grass is about 99 m². "
    "The judge counts the pergola's open slats as terrace, so the new 3.1 m² walkway does not show in its growth rows.",
]
