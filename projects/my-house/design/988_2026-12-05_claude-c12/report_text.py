"""Plain-language text of index.html. Numbers in braces are filled in from the measured model."""

IDEA = [
    ("The house you liked, with a lawn of {lawn:.0f} m² instead of {lawn11:.0f} m².",
     "An upper lawn level with the lounge ({lawn_up:.0f} m²) and a main lawn ({lawn_main:.0f} m²) that now runs to a garden wall on the east side, "
     "where C11 had a sloping bank of 36 m². So the flat grass almost doubles, but the planted ground in all grows only from {planted11:.0f} to {lawn:.0f} m²."),
    ("The garden has three levels that follow the hill.",
     "At the lounge door there is a small covered terrace ({t_low:.0f} m²; C11 had 30 m² of slab). The grandparents have their own terrace. Both open onto the upper "
     "lawn without a step, and a paved path joins them. Sixteen easy steps run down along the garden wall and land in the wide part of the main lawn. "
     "Soil dug for the house raises the lawns."),
    ("Nothing is dug under the west half of the garage.",
     "The water-tank room and the bulk store are gone: 28 m² less floor, {cut_saved:.0f} m³ less digging, and the pile wall on the north boundary is {piles_saved:.0f} m shorter. "
     "The garage slab spans between foundation walls over the hill. The water tanks stand in the lower store, on the ground. From outside the house looks the same size: "
     "the building still covers {cover:.0f} m² of the field (C11: {cover11:.0f})."),
    ("Two bedrooms at a standard size.",
     "The master bedroom and the grandparents' room are {master:.0f} and {guest:.0f} m² on the grid lines, about 20 m² clear inside the walls (C11: 30 m² on the grid). "
     "Their east wall moves back 1.4 m, and that corner of both floors is given back to the garden. This has a price: see the winter sun below."),
    ("Daily life was walked through and measured.",
     "The drying line moved from the road-level roof to the upper lawn, on the laundry's own floor. The east balcony is 2.15 m deep, so a table fits, "
     "and it no longer hangs over the lawn."),
    ("Two targets are not met.",
     "The house is {gross:.0f} m², down from {gross11:.0f}, not about 430. The lawn is {lawn:.0f} m², not 110–120. My estimates were too high: the kitchen, "
     "the dining table for 8 and the living room need the whole south front, so the east wall cannot move. Decisions 1 to 3 below are yours."),
]

STANDS = [
    ("The garage (road level) stands on the main floor's walls and, in the west, on foundation walls over the hill.",
     "C11 dug a service room under the west half of the garage only to give it walls. C12 leaves the hill there. The garage slab spans from the road-side "
     "foundation wall (u 0) and the north foundation wall (v 1.1) to the main floor's own walls (u 2.0, v 2.8, v 4.3) and the stair core, with two tie beams, at most 6.8 m, "
     "inside the 7 m limit. The space left under it is a closed, vented void up to 3.8 m high, not a room. "
     "Road floor {s_road_plate[area]:.0f} m²: {s_road_plate[wall]:.0f} m² directly on a wall or beam, {s_road_plate[span]:.0f} m² spanning between them, "
     "{s_road_plate[unsupported]:.0f} m² on nothing. The roof terrace and the green roof stand on the master and living walls."),
    ("The main floor stands on the lower floor's walls and on dug ground.",
     "{s_main_plate[ground]:.0f} m² (wet cluster, pantry, entry, part of the hall) stands on ground dug into the hill. The other {s_main_plate[wall]:.0f} + {s_main_plate[span]:.0f} m² "
     "stand on lower walls and beams, as in C11: the master suite has the grandparents' walls under it, wall over wall, both now ending at u 16.6; "
     "the whole south façade (v 13.0) sits on a beam carried by five continuous columns; glass is never counted as a wall. {s_main_plate[unsupported]:.0f} m² on nothing."),
    ("The lower floor stands on the ground.",
     "{s_lower_plate[ground]:.0f} m² on dug ground with at most 1.0 m of compacted fill. Where the hill falls away under the lounge's east part, "
     "the slab is suspended between foundation walls over a ventilated crawl void, as in C11. Deepest dig: {deepest:.2f} m."),
    ("Every terrace and balcony.",
     "South terrace ({s_t_south[area]:.0f} m²): unchanged. East balcony ({s_balc_e[area]:.0f} m²): on an edge beam and two columns that stand on the garden terrace's wall. "
     "Master balcony ({s_balc_m[area]:.0f} m²): on an edge beam and two columns at the edge of the grandparents' terrace. "
     "Garden terrace ({s_t_low[area]:.0f} m²): a suspended slab on four walls with the rainwater cistern and a small garden store under it. "
     "The grandparents' terrace, the path and both lawns lie on up to 2 m of soil dug on the site, held by garden walls: flexible paving, not rigid slabs."),
]

CHANGES = [
    ("Garden", "Slab terrace 30 → {t_low:.0f} m². New upper lawn {lawn_up:.0f} m² at the lounge level. Main lawn {lawn11:.0f} → {lawn_main:.0f} m², to an east garden wall; "
               "the sloping tree bank (36 m²) became lawn. The lawn stair now runs along the wall between the two lawns and lands in the wide part of the main lawn. "
               "Three trees stand where little soil is added."),
    ("Under the garage", "Water-tank room (17 m²) and bulk store (11 m²) removed; the hill stays. Pile wall on the north boundary 16.0 → {piles:.1f} m."),
    ("Bedrooms", "Master 29.5 → {master:.1f} m² and grandparents 29.9 → {guest:.1f} m² (grid). The children's rooms keep your 4.3 × 4.8 m. "
                 "The master gets a corner window at the north end of its east wall."),
    ("Balconies", "East balcony 1.60 → 2.15 m deep, in front of the living room's door only (C11: 19 m² along the whole front, now {s_balc_e[area]:.0f} m²). "
                  "Master balcony 1.60 → 2.10 m deep, in the north-east recess, hidden from the east balcony by the living room's side wall."),
    ("Daily life", "Drying line on the upper lawn (was the road-level roof). Water tanks in the lower store, on the wall of the boys' room, the pump on the earth wall. "
                   "Grandparents: twin beds 1.15 m apart (was 1.75 m), their own door to their own terrace and the grass. A cleaning cupboard in the main hall replaces the bulk store."),
    ("What C12 adds", "Garden and site walls of 1 m or more: {walls11:.0f} → {walls12:.0f} m. Fill: 51 → {fill:.0f} m³. New paving at the lounge level: "
                      "the grandparents' terrace and the path, {paving_new:.0f} m². Green roof 42 → {green:.0f} m²."),
    ("Not changed", "Garage, stair and lift, kitchen, dining, living room, halls, children's rooms, lounge, laundry, the arrival court and the stairs to it."),
]

DECISIONS = [
    ("NEW · Size: {gross:.0f} m², not about 430 m²",
     "I proposed about 430 m² and you accepted it. I was wrong: C12 reaches {gross:.0f} m² (C11: {gross11:.0f}). On the south front the kitchen, the dining table for 8 "
     "and the living room need 13.6 m, and the entry with the front door needs 2.4 m more. Halls, stair and lift are {circ:.0f} m², {circ_pct:.0f}% of the floor: "
     "I called them fat, and I found nothing to cut there without changing your stair core or the road-level entrance. What is left, with what each gives: "
     "(a) a living room 4.4 m wide instead of 5.4 m: about 12 m² less floor, about 11 m² more garden; it breaks your rule 3.3 (at least 5.0 m). "
     "(b) no office, WC and plant strip at road level: about 23 m² less floor, no more garden; it breaks rules 5.5 and 6.7. "
     "(c) a garage of 40 m² without the workbench bay: 17 m² less floor, no more garden; it breaks rule 5.5. "
     "No single one reaches 430 m²: (a) gives about {opt_a:.0f}, (b) {opt_b:.0f}, (c) {opt_c:.0f}; (b) and (c) together give about {opt_bc:.0f}.",
     "Accept {gross:.0f} m². Only (a) would add garden, and it costs the living room you sized."),
    ("NEW · Lawn: {lawn:.0f} m², not 110–120 m², and three garden walls",
     "The lawn is {lawn:.0f} m², counted strictly: grass on real ground with nothing built over it (C11 by the same count: {lawn11:.0f} m²). Measured to the faces of the "
     "garden walls it is about {lawn_net:.0f} m². It needs walls: {wall_22:.1f} m between the two lawns, up to {wall_e:.1f} m on the east side above the downhill neighbour "
     "(with its guard, about 3.3 m seen from below, 1.4 m from the boundary), and up to {wall_n:.1f} m on the north side, 0.5 m from the boundary, where C11 kept 1.0 m. "
     "{north_strip:.0f} m² of the lawn lies in that north strip. Without the east wall the main lawn would end in a bank again, at about {lawn_bank:.0f} m² of lawn in all.",
     "Keep the walls and the strip, and face the walls in the same stone as the house base. If you prefer the soft bank on the east, say so: the lawn is then about {lawn_bank:.0f} m²."),
    ("NEW · Winter morning sun in the two north bedrooms",
     "Moving their east wall back 1.4 m puts the living room's side wall on their sunny side. On 21 December (flat horizon, simple geometry) the sun on the glass falls: "
     "{sun_text}. With a recess of 0.7 m instead of 1.4 m the garden doors would keep about {sun_half:.1f} h; the bedrooms would be about 26 m², the house 7 m² bigger "
     "and the lawn about 4 m² smaller. With no recess (C11) they had 3.4 h.",
     "Keep the 1.4 m recess if size and garden come first, as you said. If the grandparents sit in their room on winter mornings, choose 0.7 m."),
    ("NEW · Grandparents' beds 1.15 m apart",
     "Their room is 3.0 m wide inside, so the two beds stand against the side walls with 1.15 m between them (C11: 1.75 m). "
     "Giving the 3 m² walk-in closet to the room would give 5 m of width and 1.75 m again; the wardrobes on the lounge wall would then be their only storage.",
     "Keep the walk-in unless one of them uses a wheelchair daily."),
    ("Privacy along the garden walk (open since C11)",
     "The walk from the court to the garden still passes the children's windows at their floor level.",
     "Translucent glass from the sill to 1.75 m on those two windows, and a gate at the head of the court stair."),
    ("The front door: in the porch's side wall, or on the entry's south wall facing the court? (open since C11)",
     "Now it opens from the covered porch. On the south wall it would face the court and lead straight to the hall, but it would lose the cover.",
     "Move it to the south wall under a 1.5 m canopy, if you prefer a door you see as you come down the stair."),
    ("Main family hall, 10.6 m long (rule 2.2, open since C10)",
     "Unchanged: open 2.6 m to the stair, 2.2 m to the entry, 1.6 m to the dining.", "Accept it."),
    ("Road level: the plant room and the WC stand on the south front",
     "I listed this as a weakness of C11. I left it: moving them would mean a longer road-level hall, and the office already has the south-east corner.",
     "Leave it."),
    ("Should the walls that hold the hill stay part of the house? (open since C11)",
     "Three C11 reviewers asked for the earth-holding walls to be separated from the house frame. C12 holds less hill (nothing under the garage), which makes this easier.",
     "Ask a structural engineer after the boreholes."),
    ("The other questions of C11 (Q1–Q15)",
     "Wudu, gatherings, the road-floor level, the street gate, the footpath fence and the rest are unchanged. They are listed on the C11 page.",
     "No change."),
]

REVIEW = [
    "The size check could never fail: it now shows TARGET NOT MET, and the page says the 430 m² was my estimate.",
    "The lawn was counted generously (110 m², with 7 m² under a balcony): it is now counted strictly, {lawn:.0f} m², and a slab drawn over a lawn takes it away.",
    "The east balcony hung over the lawn south of the living room: cut back to the façade line (19 → {s_balc_e[area]:.0f} m²).",
    "The lawn stair landed in the narrow south tip of the lawn: it now runs along the wall between the lawns and lands in the wide part.",
    "The path for a wheelchair was 0.6 m wide beside a column: it is now straight, 1.2 m wide, with a measured check.",
    "The grandparents' room had armchairs in the way from the door to the garden door: one armchair now, in the nook by the door.",
    "The trees stood in 2 m of new soil beside the east wall: moved to where little soil is added.",
    "The pump stood on the wall of the boys' room: moved to the earth wall; kerb and gully added.",
    "The garage's shallow west foundations were not tied to the deep east walls: two tie beams added.",
    "No garden store was left: 3 m² under the terrace's south end, with a door from the lawn.",
    "The recess takes winter morning sun from the two north bedrooms: measured, a corner window added to the master, and left to you as decision 3.",
    "Not fixed: the lawn stair and the paved path cost lawn; the walks are measured from the middle of a room, not from the bed; the walk limits are mine.",
]

LIMITS = [
    "Exploratory concept. Nothing is stored in the project record, and nothing is validated.",
    "The site is unconfirmed (UTM zone, datum, legal boundary). Heights come from a 27-point survey TIN; true north and the qibla are inferred from the owner-supplied point.",
    "Not engineered. The structure shown (columns, beams, RC, retaining and garden walls, spans up to 7 m) is a geometric consistency check for an engineer to design, "
    "after boreholes, a frost-depth, groundwater and radon survey, and a road survey. Seismic design (Standard 2800) is not done.",
    "Not permit-ready, not construction-ready, not code-checked. The permit regime, coverage and height rules are unknown (F5). "
    "Whether garden walls of about 2 m may stand 0.5 m from the north boundary and 1.4 m from the east boundary is not known.",
    "C12 was checked by two independent reviewers, not by the 28 specialists who reviewed C11. The outline specification of C11 still applies, with the changes listed in README.md.",
    "The foul sewer outfall is unknown: space is reserved for a pumped connection to the road, a gravity drain downhill, or a holding tank.",
    "Earthwork volumes are inferred from the TIN, without footings, batters or bulking. Walk-through distances are straight lines from door to door. "
    "Sun hours assume a flat horizon.",
]
