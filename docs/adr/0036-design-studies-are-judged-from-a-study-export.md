# ADR 0036: Design studies are judged from a study export

Status: proposed (requested by the owner 2026-12-05, DEC-16).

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
   (`house_ai.domain.study`) holds the parcel, the buildable envelope, and per level
   the spaces (polygon to the grid lines, optional clear polygon inside the wall
   faces, kind, and the target it answers to) and the outdoor surfaces (polygon,
   kind, level). Numbers the judge cannot measure from polygons, such as digging,
   may be added as reported quantities and are always labelled as the author's.

2. **The judge reads only the export and the targets.** `house_ai.study` measures
   areas from the polygons and compares them with `DesignTargets`. It imports no
   study code. Every report row is computed; there is no input by which an author
   can set a row to pass. A row's method is a `ClaimStatus`: `measured` when the
   judge computed it from geometry, `inferred` when it rests on a number the author
   reported, `not_checked` with a reason when the export lacks what the check needs.

3. **One typed list of targets.** `DesignTargets` holds the site limits, the space
   targets, the planning assumptions and the growth allowances. Every entry carries
   a source and an `Epistemic` status. An agent writes entries as `inference`. An
   entry is the owner's (`preference`) only when it cites a recorded owner
   statement; the judge shows which of the two a limit is in every row that uses it.

4. **Arithmetic before drawing.** The feasibility sheet adds up the targets and
   reports the ones that cannot all hold. It proves a conflict; it does not prove
   that a layout exists.

5. **No growth in a fix round.** Given the previous export, floor area,
   built-and-paved area and the number of rooms may not rise and the lawn may not
   shrink, unless the targets carry an allowance that cites an owner statement.

6. **Exploratory, and said so.** A study export is a derived view of an exploratory
   study. It is not design truth, is not stored in `ProjectStore`, and passes no
   gate. The judge's report never says a study is validated, only which limits it
   meets. The canonical `HouseModel` stays the only design truth for stored plans.

7. **Project facts stay in project data.** The owner's limits live in
   `projects/<name>/design/targets.yaml`. `house_ai.study` holds no room name, size
   or rule of any one house.

## Consequences

- An old study can be judged without running its engine in the product: a small
  script beside the replay data reads the study with its own code and writes the
  export. The judge runs the same way on C08 and on a study made tomorrow.
- The author still writes the export, including which target each room answers to.
  The judge limits what that can hide: areas of all rooms mapped to one target are
  added, a room mapped to nothing fails, and an export that maps no rooms leaves the
  room checks `not_checked`, in view.
- The studies' engineering checks (ground, support, guards, routes) are not covered.
  They stay in the study folders until the stage that moves them into `house_ai.study`
  (ISS-69). Until then a judge report with no FAIL says nothing about them.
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
