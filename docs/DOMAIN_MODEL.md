# Domain model

The canonical schemas live in `src/house_ai/domain/` and are exported as
JSON Schema to `schemas/`. This document explains what they mean. Field-level
detail is in the code and the generated schemas.

## Conventions

| Topic | Rule |
|---|---|
| Units | Everything in the canonical model is metres, square metres and degrees. Source drawing units are recorded separately and converted on import. |
| Frames | SOURCE (raw drawing units) → GRID (metres; easting/northing in the confirmed CRS) → LOCAL (project frame). All canonical geometry is LOCAL. |
| Identifiers | Lowercase slugs matching `^[a-z][a-z0-9]*([-_][a-z0-9]+)*$`, max 64 characters, unique across the whole model. Suggested prefixes: `sp-` space, `w-` wall, `d-` door, `win-` window, `o-` opening, `l` level, `z-` zone, `m-` material. `exterior` is reserved. |
| Time | Timezone-aware, stored in UTC. Naive timestamps are rejected. |
| Strictness | Unknown fields, NaN and infinity are rejected everywhere. |
| Unknown values | `null`, or an explicit status of `unknown`. Never a plausible default. |
| Areas | Space polygons and SVG labels use wall centreline areas. S6 derives net floor by subtracting modelled wall solids, allowing floor-level doorway recesses; missing wall edges are reported. Explicit floor slabs exclude unsupported floor and voids. Net dimension metrics are enclosing extents. |

## Epistemic status

Every claim says how it is known.

- `Epistemic` (brief facts, assumptions, site boundary, envelope):
  `verified_fact`, `inference`, `assumption`, `preference`,
  `simulation_result`, `professional_approval`, `unknown`.
- `ClaimStatus` (evaluator output): `measured`, `inferred`, `simulated`,
  `ai_judgment`, `not_checked`.
- `ConfirmationStatus` (units, CRS, vertical datum): `unknown`,
  `declared_in_source`, `user_confirmed`, `local_only_confirmed`. Only a
  human moves a value to the last two.

## Provenance

- `Actor`: `human`, `agent` (with optional provider and model) or `system`.
- `Provenance`: when, by whom, by what method and tool, from which input
  artifact versions.
- `ArtifactRef`: `(kind, id, version, sha256)`, a pointer to one immutable
  version. Plans pin the site and program versions they were drawn on;
  approvals pin the version they approve; builds pin the plan they came
  from.
- `SourceDocument`: an original input preserved byte-for-byte, with its
  SHA-256 and a data classification (`private` by default, `synthetic`,
  `public`). Its `stored_path` is always `source/<sha12>-<name>`; the schema
  refuses any path that leaves `source/` (ADR 0027).
- `CadImportProvenance` (artifact kind `cad_import`, id `cad-<source id>`):
  file name, SHA-256, detected format, drawing units and their status,
  parser and version, converter and version plus the converted file's
  SHA-256 (DWG), CRS status, EPSG (only if confirmed) and declared EPSG,
  vertical datum status, local origin, warnings, unrecognised layers and
  entity counts, the layer mapping used, every `AmbiguousEntity`
  (handle, layer, entity type, reason) that was left out, and every
  `HeightLabelCheck` (a height label drawn exactly at a surveyed point,
  its value, the point's z and whether they agree; labels are never used
  as elevations). Drawing units are the file's own declaration, or the
  site's confirmed unit when the file declares none or the same one.
  A `Site` refuses duplicate ids among spot elevations, contours, features
  and issues.

## Site and coordinates (`site`)

- `SiteCoordinates`: `source_units` and `elevation_units`
  (`UnitDeclaration`), `horizontal_crs` (`HorizontalCRS`: `epsg` only when
  confirmed, otherwise `declared_epsg`), `vertical_datum`, and `local`
  (`LocalCoordinateSystem`: GRID origin, rotation of local x from grid east,
  grid-to-true-north angle, computed with PROJ only from a confirmed CRS).
- `SurveyTransform`: the reversible SOURCE → GRID → LOCAL chain
  (horizontal and vertical unit scale, then the rigid local transform).
- `boundary`, `boundary_status` (`inference` when taken from a CAD layer,
  `verified_fact` only after a human confirms it) and
  `boundary_source_ref` (source id, entity handle and layer);
  `buildable_envelope` with a mandatory `basis` saying where it came from.
- `Terrain`: status, spot elevations and contours in the local frame, each
  with a `source_ref`, and an optional `TinSurface` (Delaunay triangles over
  surveyed vertices only; nothing is extrapolated outside their hull).
- `SiteFeature`: roads, driveways, easements, structures, utilities, trees, water,
  access points and `frontage` (boundary pieces within 0.5 m of a road,
  always an `inference`), each with point, polyline or polygon geometry.
- `site_verification_blockers(site)` lists every reason the site cannot be
  approved yet. Units, elevation units (when there are elevations), CRS
  and vertical datum must be confirmed by a human (or confirmed
  local-only); declared-in-source is not enough.

## Owner statements (`owner_statements`)

`OwnerStatementsFile` (id `owner-statements`, one new version per statement):
`OwnerStatement` items with a `subject` (e.g. `horizontal_crs`, `relief`), the
owner's `words` verbatim, `stated_by`, the `channel` it arrived through,
`recorded_by` (an agent may record), `recorded_at` and an optional
`pending_confirmation` (the step that would make it formal). A statement is
evidence only: it changes no confirmation status and clears no blocker
(ADR 0009).

## Brief (`design_brief`)

- `household`: members with role and age (`null` when not given).
- `facts`: `BriefFact` items with a topic (45 topics from the spec's
  interview list plus `levels`, `room_sizes`, `room_relationships` and
  `site_response`), a machine key, a statement, an optional value, an
  epistemic status, a MoSCoW priority and a source (owner answer, document,
  agent inference or default). An agent inference cannot be stored as a
  fact or a preference; an owner answer cannot be stored as an inference.
- `budget`, `target_gross_area_m2`, `contradictions` (each citing at least
  two facts, with a plain-language `tradeoff`, the `options` offered and,
  once resolved, the owner's `resolution` in their words),
  `interview_rounds_completed`.
- An interview-derived brief (`provenance.method: owner_interview`) has two
  kinds of fact (ADR 0008): `ans-<question>-<turn>` holds the owner's words
  verbatim (`owner_answer`); `f-<slot>` holds what was understood
  (`agent_inference` / `inference` until the owner confirms it, then
  `owner_answer` with ref `confirmed:<answer id>` or `resolution:<id>`;
  `unknown` when the owner does not know).

## Interview session (`interview_session`)

- `InterviewSession`: every `InterviewTurn` (answer, revision,
  confirmation, rejection, resolution, consent, program rejection) with the
  question as shown, the owner's words verbatim, what was `understood`
  (slot, value, method `parser`, `llm:<provider>` or `resolution`), the
  pending question, and a `SiteContext` (site version, `verified` only when
  the site gate approved that version, parcel area, relief, slope,
  frontage). Every turn needs a human actor. The brief is derived from the
  session; the session is the record of the conversation.

Companion files: `assumptions` (`AssumptionsFile`) and `open_questions`
(`OpenQuestionsFile`; a `blocking` open question blocks the program gate).

## Space program (`space_program`)

- `SpaceRequirement` (in `space_requirements`): function, quantity,
  min/target/max area (ordered), minimum width, privacy, zone, level
  preference, priority, daylight need, whether it must be step-free
  (`accessible`), and the brief facts it derives from.
- `SpaceProgram` also records `storeys` (how many storeys the owner wants, or
  unknown; the plan derives its levels, and on a hillside two storeys may be
  four split levels), `budget`, and the `site_ref` it was checked against with
  `site_approved`.
- `SpaceRelationship` (in `space_relationships`, kind
  `SpaceRelationshipKind`): `connected`, `adjacent`, `near`, `visual`,
  `separated`, `acoustic_separation`; `hard` (no weight) or `soft` (weight
  required). Endpoints are space requirements or `exterior`.
- `ProgramZone`, `target_gross_area_m2`, `circulation_factor`.
- Records written before ADR 0025 use the old names `items`, `adjacencies`,
  `levels` and `site_verified`; they still load and are never rewritten.

## Constraints and code packs

- `Constraint`: `hard` or `soft` (soft needs a weight), a typed `rule`
  (`no_overlap`, `within_envelope`, `valid_geometry`, `openings_on_walls`,
  `doors_connect_valid_spaces`, `traversable`, `min_area`, `min_dimension`,
  `adjacency`, `objective`), and a source. Objectives are always soft.
  Only code-pack constraints cite a code rule, and they must.
- `CodePack`: jurisdiction, authority, edition, effective date, source,
  rule ids, rules and verification status. Only a human can verify one.
- `ComplianceStatement`: `not_checked`, `conceptual_best_practice_only` or
  `checked_against_codepack`. `compliance_statement()` returns the strongest
  label the evidence supports; an unverified pack never yields a code check.

## The house model (`house_model`)

`HouseModel` is the canonical building. It names the local coordinate
system it is drawn in and pins `site_ref` and `program_ref`.

| Entity | Meaning |
|---|---|
| `Level` | Finished floor elevation (local z) and floor-to-floor height |
| `Space` | A drawn area with a function: level, boundary polygon (holes allowed), space requirement (`program_item_id`), zone, floor material |
| `Wall` | Straight centerline segment on a level, thickness, height, base offset, kind |
| `Opening` | Door, window or cased opening hosted by one wall: offset along the wall, width, height, sill, operation, the two sides it connects (spaces or `exterior`), and an optional `role` (`main_entrance`, `vehicle_entrance`) for an exterior door the evaluators must find. Enclosure sets the role; plan versions saved without it are read by their `d-front` / `d-garage` id prefixes, and an absent role is not serialised, so their content hash is unchanged (ADR 0031) |
| `Slab` | Floor, roof, terrace or foundation polygon with thickness and top offset |
| `Ceiling` | Height above floor for a space |
| `Stair` | Footprint, kind, the two levels and the bottom/top spaces it joins, riser/tread data when known |
| `Zone` | Named group of spaces with a privacy class |
| `Fixture` | Typed fixture with position, rotation and footprint in a space |
| `PlanRelationship` | Declared intent between two spaces (geometry decides whether it holds) |
| `CompositeSpace` | One physical open room partitioned into non-overlapping functional spaces (e.g. open-plan living/dining/kitchen) |
| `MaterialRef` | Reference to a material by id, category and optional library URI |
| `assumptions`, `issues` | Assumptions and unresolved issues attached to this model |

Circulation is not stored. It is derived from passable openings and stairs
(`integrity.circulation_graph`), so it cannot disagree with the geometry.

## Concept proposals, plan versions, revisions and evaluations

Site reports retain `mean_slope_pct` as the horizontal-area-weighted mean over
the complete survey TIN. `parcel_mean_slope_pct` uses each triangle's exact
intersection area with the parcel, over `parcel_tin_area_m2` only, without
extrapolation. `SiteContext.mean_slope_pct` (interview/program context) uses this
parcel value; it is unknown without a covered parcel. See [ADR 0012](adr/0012-site-metric-scope.md).

- `ConceptProposal` (artifact kind `concept_proposal`): human or agent proposal
  structuring level organization (`level_assignments`, `stair_cores`), zoning,
  outdoor connections (`terrace`, `balcony`, `courtyard`), topology additions
  (`adjacency_graph`), and optional `target_strategy`. Validated deterministically
  before solving and recorded in provenance.
- `PlanVersion` (artifact kind `plan`, artifact id = `option_id`): label,
  strategy, parent version, the `ChangeRequest` that produced it, provenance,
  the `HouseModel` and, for generated plans, a `GenerationRecord`. The store
  assigns version numbers.
- `GenerationRecord` (Milestone D, optional; `null` for hand-authored plans):
  generator and solver names and versions, solver status and objective,
  seed, deterministic-time budget, the strategy parameters used (row depths,
  corridor width, level heights, bar positions), one `RoomPlacement`
  (space, bar, row, start) per placed space, and the structured revision
  operations an agent applied (e.g. `area:pi-kitchen=16`). It lets a revision
  stay close to its parent and lets anyone reproduce the run.
- `ChangeRequest`: the owner's words verbatim, a kind (`modify`,
  `alternatives`, `restart_from_program`, `combine`, `other`) and the base
  plan versions. `combine` needs at least two.
- `RevisionReport`: requested change, geometry changed, spaces added,
  removed and changed, area changes, metric changes, new and resolved
  violations, assumptions.
- `EvaluationReport`: evaluator runs (ran, not run with a reason, failed),
  `MetricClaim`s (a not-checked metric has no value; a checked one must have
  one), `Violation`s with strength and status, and a compliance statement.

Generated plans use these conventions (see [ADR 0013](adr/0013-solver-backed-plan-generation.md)):
level ids `lv-entry`, `lv-down-<cm>`, `lv-up-<cm>` relative to the entry
level; space ids `sp-<item>` from space requirement ids (`-<n>` for quantities),
`sp-corridor-<bar>`, `sp-stair-<link><a|b>`, `sp-link-…`, `sp-gallery-…` and
`sp-flex-<row>` (flexible space not in the program); wall kinds `exterior`,
`interior` (also between split levels) and `retaining`. Terrain queries
(`domain.terrain`: `elevation_at`, `site_surface`) never extrapolate outside
the surveyed hull.

## Workflow records

- `WorkflowState`: the 15 states from the spec.
- `Gate`: `site`, `program`, `plan`, `model`, approving respectively a
  `site`, `space_program`, `plan` and `build_record` artifact.
- `Approval`: gate, pinned artifact, human approver (enforced by the
  schema), timestamp, statement and conditions.
- `WorkflowEvent`: one line of `events.jsonl` with sequence number, actor,
  type, states, reason, payload and the hash chain fields.
- `Blocker` (`blocker.schema.json`, ADR 0029): one reason a gate cannot be
  approved for a pinned artifact version now. `kind` (`workflow_state`,
  `artifact`, `upstream_gate`, `site_fact`, `site_issue`, `open_question`,
  `contradiction`, `program_check`, `pinned_input`, `integrity`,
  `hard_violation`, `unbuildable`), `code` (a stable code such as
  `horizontal_crs` or `stair_low_headroom`, or the id of the record the
  Blocker is: an Open question, a Contradiction, an Issue, a gate),
  `subject_ids` (what it is about) and `message` (the sentence a person reads).
  Blockers are computed, never stored: the approval-requested event keeps its
  saved `open_reasons` strings, which are the Blockers' messages (ADR 0003).
- `ProjectManifest`: identity only; the state comes from the events.
- `BuildRecord`: target (`blender`, `unreal`, `ifc`), the plan version it
  was generated from, tool, script and output file hashes.
- `AgentRoster`: role definitions; `may_approve` is fixed to `false`.

## Reviewer and visual critique records

- `RevisionOpsFile` (`revision_ops.schema.json`): Revision operations (`op_type` is a `RevisionVerb`: `area`, `level`, `separate`, `adjacent`, `near`, `connect`, `outdoor`, `stair`, `proposal`, `rethink`, `strategy`), each checked against the one verb table `REVISION_VERBS` in `domain/revision_ops.py` ([ADR 0030](adr/0030-revision-operation-module.md)), and entity-linked comments exported from the 2D reviewer UI or authored by agents, replayed via `house-ai plan revise-from-file`.
- `VisualCritiqueFile` (`visual_critique.schema.json`): Agent visual review records. Contains `VisualClaim` observations with element IDs grounded in a specific plan version, screenshot hash, claim text, epistemic status `ai_judgment`, severity, and suggested revision operations.


## Usability placements and derived checks (S6)

[ADR 0019](adr/0019-usability-geometry-and-assumptions.md) defines the geometry,
assumption sources and limits.

- `HouseModel.furniture`: explicit `Furniture` placements with stable ID, space,
  template ID, position, rotation and actual width/depth in metres. Fixed fixtures
  remain `Fixture`. Both participate in reference, footprint and overlap integrity
  checks. Proposed template fits are derived studies and never inserted in a plan.
- `HouseModel.clearance_zones`: explicit polygons referencing an element and space,
  with a purpose, basis and assumption status. They remain distinct from solids.
- `Stair.walking_line`: optional bottom-to-top 2D path; the generator emits it for
  straight and U-shaped flights. `Stair.landing_segments` lists the segments that
  are level landings (a U-shaped flight's half landing); the rise is shared among
  the other segments by length (`Stair.vertex_heights`). Without a walking line,
  run, landings and headroom stay unmeasured, and routes across the stair become
  inferred estimates (centroid-to-centroid run). With a walking line the flight
  footprint is not walkable floor on either level. Slab openings remain polygon
  holes. Headroom uses that pitch profile, not detailed tread geometry.
  A flight between bars side by side at different levels belongs to a stair volume
  on both levels: a `Stairwell` space (lower level, under the higher floor) and a
  `Stair hall` space (higher level, over the lower roof), each `function: stair`
  without a space requirement, walled with `base_offset_m`/`height_m` to span the
  volume (ADR 0023). A flight is not walkable floor in any space of its two levels
  it passes through. Walls must stay out of the clear band above a walking line.
- `SpaceProgram.usability`: optional household seats, vehicle envelopes, arrival
  path and bed variants by space requirement
  (`double_bed_space_requirement_ids`, `single_bed_space_requirement_ids`;
  old records: `double_bed_program_item_ids`, `single_bed_program_item_ids`). Vehicle dimensions, side-door access and
  source are explicit; turning radius may be unknown. The program builder only
  derives household seats when adult and child counts are both supplied; stated
  older relatives are added (absent elders mean the program plans no elder bedroom).
- `FurnitureTemplate`: individually cited `DimensionAssumption` records for body
  width/depth and four access margins. Front means local negative Y, for templates
  and for placed `Fixture`/`Furniture` rotation alike (the side a person uses). Templates
  are exported as `furniture_template.schema.json`; library version 1.0.0.
- `MetricClaim.assumption_basis`, `Violation.method` and `Violation.assumption_basis`
  expose how a usability result was obtained. Usability findings are soft. Checked
  geometry and assumption-based feasibility retain separate claim statuses.

The eight added evaluators are `NetAreaEvaluator`, `DoorClearanceEvaluator`,
`StairUsabilityEvaluator`, `FurnitureUsabilityEvaluator`, `RouteUsabilityEvaluator`,
`PrivacyUsabilityEvaluator`, `DaylightOpportunityEvaluator` and
`VehicleArrivalEvaluator`. They run in normal evaluation reports and the benchmark
runner alongside the existing six evaluators. Full solar/daylight simulation and
life-safety/accessibility certification remain not run. Unknown inputs produce
null, not-checked metrics. The old straight-line walking estimate is replaced in
reports by a visibility-graph point route through actual space polygons and portals.

Empty/absent new fields are omitted during canonical serialization to retain
pre-S6 immutable hashes. Populated fields affect hashes normally; old project
artifacts and approvals are never rewritten.

## Hillside geometry (S8, ADR 0022)

`HouseModel.earthwork_pads` holds proposed `EarthworkPad` polygons, formation
elevation in LOCAL metres and an explicit design basis. Pads are never
survey facts. Integrity checks reject overlaps, pads above finished floors
and pads outside a known parcel. Quantity evaluation also rejects pads that
intersect a defined slab underside. Empty pads are omitted when serialized
so historical project hashes remain stable.

`Terrain.breaklines` holds mapped surveyed 3D `TerrainBreakline` vertices and
source references. `TinSurface.method` additionally accepts `constrained_tin`.
Crossing-height mismatches and unenforceable constraints leave no surface;
queries never silently substitute unconstrained Delaunay when breaklines
exist. Empty breaklines preserve historical hashes.

`SectionLine` and `HillsideSettings` have exported schemas. Sections, facade
projections, earthwork integrations and engineering-risk registers are
derived views retaining canonical IDs. They do not form a competing house
model. Every numeric terrain relationship is inferred from survey TIN
interpolation; missing support remains unknown.

## Design studies (S13, ADR 0036)

A design study is an exploratory, hand-made design. It is not a `HouseModel`, is
not stored in `ProjectStore` and passes no gate. Three schemas in
`house_ai.domain.study` make it checkable by code its author does not write.
They are plain files, not artifact kinds.

Each of the three carries a `schema_version`.

`DesignTargets` (`design_targets`): the owner's limits for one project, with
`project_id` and free `notes`. `parcel` is the parcel polygon every study is
measured on, with the plan `frame` it is drawn in; `parcel_area_m2` its area.
`site_limits` are a `min` and/or `max` on a `Quantity` (equal is allowed).
`spaces` are `SpaceTarget`s: an `id`, a `name` used in report messages,
`place` (indoor or outdoor), for an outdoor target
the `surface` that may answer it, `level`, `max_count` (at least 1), `required`
(a required target nobody answers FAILs; an optional one makes no row), an area
range and a `min_rectangle_m`, both measured on the floor `area_basis` names
(clear floor, or to the grid lines) for all spaces mapped to the target, and an
optional `planning_area_m2` used only by the feasibility sheet. An outdoor
target's area and rectangle are measured on the ground its surfaces give
together: their union inside the parcel, lawn and planting only where nothing
hard lies on or over them. `wall_take`
says where a room's inner wall faces lie, `min_m` to `max_m` inside its grid
outline; against a maximum a room's clear floor counts at least its grid
polygon shrunk by `max_m`, against a minimum only the clear floor at least
`min_m` inside. `assumptions` holds the planning figures of the sheet
(`wall_share`, `circulation_share_min`, `unusable_land_m2`). Every entry has a
`Basis`: `source`, an optional `note`, and a status that is `inference` or
`assumption` when an agent wrote it and `preference` only with `confirmed_by`,
the id of a recorded owner statement. A `GrowthAllowance` names one study, one
quantity the no-growth rule covers and the `limit` it may reach, and must be
the owner's.

`StudyExport` (`study_export`): `study_id`, `title`, `source` (what wrote the
file) and `frame` (the plan frame in words); the parcel as the study draws it;
optionally the id of the study it `revises`; and `levels`, each with a `key`,
a `name`, its `floor_level_m`, `spaces` (an `id` and a `name`; kind `room`,
`circulation` or `shaft`; polygon to the grid lines; optional clear polygon;
the `target` it answers to) and `outdoor` surfaces (an `id` and a `name`; kind
`terrace`, `paved`, `stair`, `lawn`, `planted` or `green_roof`; polygon;
`level_m`, its own height, which the judge uses in place of the level's; the
`target` it answers to). Ids are unique across spaces and outdoor surfaces.
Shafts that touch are one piece; a piece above 1 m² as the report shows it is
judged as a room, smaller shafts count as circulation. Two places drawn one
over the other less than 2 m apart in height (heights to 0.01 m, as the report
shows them) are one place drawn twice, except two spaces that are both no room
on levels at different heights: a stair, lift or shaft between split levels is
drawn on each level it serves, and its floor counts on each. `reported` holds only
the quantities the judge cannot measure from polygons (`cut_m3`, `fill_m3`,
`retaining_wall_m`), each a `ReportedQuantity` with its `value` and an
optional `note`; a measured quantity there is refused. `digest()` is the SHA-256 of the export's content as
the judge reads it, not of the file's bytes.

`StudyReport` (`study_report`): `study_id`, `project_id`, the
`previous_study_id` when a previous export was given, the SHA-256 of the export
judged and of the previous export, `measurements` (each a `Measurement`:
quantity, value, unit and method), `floor_area_by_level_m2` and one
`StudyCheck` per check. A check has an `id`, a `CheckCode`, a status (`pass`,
`fail`, `not_checked`), its method as a `ClaimStatus` (`measured` from the
polygons as the export labels them or looked up in the record, `inferred` when
it rests on the author's number or on the room mapping alone, `not_checked`
with the reason), the measured value and `unit`, `limit_min` and `limit_max`,
the limit's `limit_source`, `limit_status` and `confirmed_by` (a cited
statement that is not on record is shown as an inference, with the citation in
the source), and a `message` in words. No field of an export or of the targets
states a check's status; ADR 0036 decision 3 lists how the judge bounds what an
export can claim. `result_line` is the one line a study is shown with: the
counts, how many of the entries the study is compared with are the owner's,
whether growth was checked, and whether any room was compared.

Measured quantities: gross floor area (sum of the level plates), building
cover (union of the plates), built-and-paved area and share (building plus
every terrace, paving and stair at any level, inside the parcel), lawn and
planted ground (only where nothing of that lies on or over them),
circulation area and share, room count.
