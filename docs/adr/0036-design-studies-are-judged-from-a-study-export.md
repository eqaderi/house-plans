# ADR 0036: Design studies are judged from a study export

Status: proposed. On 2026-12-05 the owner asked for plans without logical or engineering
mistakes. Narrowing that request to the decisions below is the agent's proposal (DEC-16);
the owner has not commented on it. Amended on 2026-12-05 after review 1 of stage S13.

## Context

Since October 2026 the owner's house has been designed by hand: an agent types the
geometry of a design study in `projects/my-house/design/<study>/design.py`, draws it
with a private copy of a drawing engine, and writes that study's own `checks.py`.
The plan generator does not produce an acceptable layout on this site (ISS-68).

The [output-quality audit](../research/2026-12-05-output-quality-audit.md) found
that the study's author marks their own work:

- C10 reported 40 pass and 0 fail; reviewers then found 349 problems. C11 reported
  59 pass and 0 fail; reviewers found 118 more.
- Checks were written so that they could not fail (a size check that turned a miss
  into an owner decision, a lawn count that included grass under a balcony), and
  nine were a `True` typed by the author.
- Nothing compared a study with the owner's sizes, and a review round grew the
  house from 459 to 510 m² while the lawn shrank.
- Targets were promised to the owner before any arithmetic showed they could hold.

The studies are not the canonical `HouseModel` (contract §3), and each of C08 to C12
has its own version of the engine and its data classes, so product code cannot
import them.

## Decision

1. **A study hands in a data file, the study export.** `StudyExport`
   (`house_ai.domain.study`) holds the parcel as the study draws it and, per level, the
   spaces (polygon to the grid lines, optional clear polygon inside the wall faces,
   kind, and the target it answers to) and the outdoor surfaces (polygon, kind, level).
   It may name the study it revises. Numbers the judge cannot measure from polygons,
   such as digging, may be added as reported quantities and are always labelled as the
   author's. The export holds no buildable envelope: a site fact must not come from
   the study's author (decision 3). Comparing a study with the site record's setback
   envelope is not built yet (ISS-69).

2. **The judge reads the export, the targets and the record, and no study code.**
   `house_ai.study` measures the polygons and compares them with `DesignTargets`; given
   the previous export it applies the no-growth rule, and given the owner statements on
   record it verifies every statement the targets cite. No field of an export or of the
   targets states a result. A row's method is a `ClaimStatus`: `measured` when the
   judge computed it from the polygons as the export labels them, or looked it up in
   the record; `inferred` when it rests on a number the author reported or on the room
   mapping alone (present, count, level, unlisted, kind of place); `not_checked` with a
   reason when the inputs lack what the check needs. Values are compared as the report
   shows them (0.01 m², 0.0001 for a share): less is drawing noise. The report carries
   the SHA-256 of the export it judged and of the previous export, so a reviewer can
   name the file they saw.

3. **The author writes the export, so the judge bounds what an export can claim.**

   | What the author controls | What the judge does |
   |---|---|
   | The parcel | Land is measured on the targets' parcel polygon; an export that draws another one FAILs. With only a parcel area in the targets, the area is compared (0.5 %) and the parcel may not change between a study and the one before it. With neither, the row is `not_checked` |
   | The label `shaft` | Shafts that touch are one piece, and a piece above 1 m² is judged as a room: it is counted, and it FAILs as a room nobody asked for. Smaller shafts count as circulation |
   | The label `circulation` | Floor that is no room (halls, stairs, lifts, shafts) is held to the targets' limit on circulation area or share. Without one, a `not_checked` row gives the area. With a previous export, it may not rise |
   | Where an outdoor surface is | An outdoor surface drawn on the indoor floor of its own level FAILs, and so does a green roof with no building under it. Levels drawn at one height may not share floor |
   | The room mapping | A space answers a target only when it is the kind of place the target asks for (a room for an indoor target, an outdoor surface, of the named kind when the target names one, for an outdoor target). Areas of all spaces mapped to one target are added. A room mapped to nothing FAILs. An export that maps nothing gets one `not_checked` row per required target and a result line that says no room was compared |
   | The clear polygon | Must lie inside the room's outline, and the floor its walls take, (grid area - clear area) / outline length, must lie inside the targets' `wall_take` bounds. Slits, notches and columns narrower than 0.5 m are not counted as outline. A room that fails this is not sized on its clear floor. Without bounds the row is `not_checked` |
   | The previous export | An export judged against itself FAILs, and a study cannot name itself as the study it revises |
   | Whether a limit is the owner's | A limit or an allowance is the owner's only when the statement it cites is on record and was stated by the owner. Without a project to look in, none is, and the result line counts it apart |

   What stays with the author and is left to the export auditor of the `design-study`
   skill, because polygons alone cannot settle it:

   - leaving a room out of the export, or drawing it as an outdoor surface;
   - the kind of an outdoor surface: paving labelled `lawn` or `planted` counts as
     garden, and a balcony labelled `planted` takes no lawn;
   - mapping a room to another target of the same kind of place;
   - labelling a room `circulation` where the targets set no limit and no previous
     study exists (the `not_checked` row shows the area);
   - a clear polygon drawn wrong inside the wall-take bounds;
   - a level drawn at another height than its key says (the targets name level keys,
     not heights);
   - which file is passed as the previous export, and whether a study names the study
     it revises. The digests in the report are what a reviewer checks this with.

   Also outside the judge: an agent can record a statement as the owner's words
   (`statement add`). A step that only the owner can take to confirm a target is not
   built (ISS-71).

4. **One typed list of targets.** `DesignTargets` holds the parcel, the site limits,
   the space targets, the wall-take bounds, the planning assumptions and the growth
   allowances. Every entry carries a source and an `Epistemic` status. An agent writes
   entries as `inference` or `assumption`. An entry is the owner's (`preference`) only
   when it cites a recorded owner statement; the judge shows which a limit is in every
   row that uses it. The targets stand beside the brief and the space program, not in
   their place: they exist because studies are made before the program gate, and the
   formal program is rebuilt from the confirmed targets later (ISS-70).

5. **Arithmetic before drawing.** The feasibility sheet adds up the targets and reports
   the ones that cannot all hold. A conflict follows from the targets and from the
   planning figures the sheet lists, which are an agent's assumptions until the owner
   confirms them; no conflict does not prove that a layout exists. Given the exports
   of the studies on record (`--precedent`), the sheet also says whether any of them
   meets the site limits together; when none does, the limits are `UNPROVEN` and are
   not to be promised to the owner.

6. **No growth in a fix round.** Given the previous export, floor area, built-and-paved
   area, the number of rooms, circulation area, digging and retaining-wall length may
   not rise and the lawn may not shrink, unless the targets carry an allowance that
   names this study and cites an owner statement on record. A study that names the
   study it revises FAILs unless it is judged against that study's export, or, in a
   fix round, against an earlier export of itself. The result line says whether
   growth was checked.

7. **Exploratory, and said so.** A study export is a derived view of an exploratory
   study. It is not design truth, is not stored in `ProjectStore`, and passes no
   gate. The judge's report never says a study is validated, only which limits it
   meets. The canonical `HouseModel` stays the only design truth for stored plans.

8. **Project facts stay in project data.** The owner's limits live in
   `projects/<name>/design/targets.yaml`. `house_ai.study` holds no room name, size
   or rule of any one house. Its fixed figures are general: 0.01 m² of drawing noise,
   the 0.5 % parcel-area tolerance, the 1 m² above which a shaft is a room, the 0.5 m
   under which a slit or column is no outline, and 0.01 m between levels of one floor.

## Consequences

- An old study can be judged without running its engine in the product: a small
  script beside the replay data reads the study with its own code and writes the
  export. The judge runs the same way on C08 and on a study made tomorrow.
- A judge report with no FAIL is not a statement that the export is true. The export
  is checked against the drawings by a fresh agent (the `design-study` skill), and
  decision 3 lists what only that check can find.
- The rectangle test is exact for rooms whose sides run along the frame's axes. A room
  drawn off the axes in which no rectangle is found is `not_checked`, not failed.
- The studies' engineering checks (ground, support, guards, routes) are not covered,
  and neither is a buildable envelope. They stay in the study folders until the stage
  that moves them into `house_ai.study` (ISS-69). Until then a judge report with no
  FAIL says nothing about them.
- Converting a study export to a `HouseModel`, so that the product's evaluators run
  on hand-made studies, is possible later and not part of this decision.

## Alternatives rejected

- **Move each study's `checks.py` into `src/` unchanged.** The checks name this
  house's rooms and rules, which contract §1 keeps out of application code, and they
  include the checks that could not fail.
- **Require a byte-identical `checks.json` from shared code.** That would preserve
  the author's weak checks as the reference.
- **Import the study's Python from the judge.** Five engine versions exist, and code
  the author controls would again sit inside the judge.
