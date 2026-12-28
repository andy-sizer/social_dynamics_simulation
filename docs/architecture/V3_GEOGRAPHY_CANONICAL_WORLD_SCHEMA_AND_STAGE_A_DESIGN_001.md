# V3 Canonical World Schema and Stage A Vertical-Slice Design

**Document ID:** V3-GEO-SCHEMA-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Proposed technical design for review; not frozen and not an implementation authorisation  
**Parent:** V3-GEO-ARCH-001 — V3 Geography and Environment Architecture Design  
**Project:** Social Dynamics Simulation  
**Proposed placement:** `V3/doc/02 Preparatory Design/`

## 1. Purpose and boundary

This document advances the agreed hybrid geography direction into a candidate canonical data model and a small Stage A vertical slice. It is intended to make the next implementation decision concrete without prematurely selecting a GIS stack, file formats, coordinate reference system, or full scientific environmental model.

The canonical model is the common destination for both procedural generation and imported geography. Neither route may create a separate simulation-world type or a separate downstream simulation pathway.

This proposal covers:

- world identity, extent and spatial reference metadata;
- raster surfaces and vector geographical features;
- explicit network topology where connectivity matters;
- independent agent positions and compatibility with LOC-01;
- provenance, transformations and reproducibility;
- validation and serialization invariants;
- a deliberately small Stage A prototype and acceptance tests.

It does not authorise code changes, freeze the schema, select a release number, or change V1/V2. It does not specify climate equations, a complete hydrological model, realistic terrain generation, or final movement behaviour.

## 2. Design principles

1. **One canonical world.** Procedural and imported inputs are adapters that produce the same canonical objects.
2. **Separate representations by purpose.** Raster surfaces represent spatially distributed fields; vector features represent identifiable geometries; networks represent explicit connectivity; agents retain independent positions.
3. **Separate geography from environmental state.** Durable terrain and feature geometry are not overwritten by seasonal or weather updates.
4. **Explicit spatial semantics.** Coordinates, units, axis order, extent, resolution and no-data meaning must be declared, never guessed.
5. **Stable identity.** World, layer, feature, network and agent identifiers are stable within a scenario and are not derived from display names or array positions.
6. **Reproducible transformations.** Imports, reprojections, resampling, generation and edits leave a provenance record.
7. **No premature scientific claims.** A valid data structure or plausible map is not evidence that an environmental or movement mechanism is empirically valid.
8. **Incremental capability.** Stage A proves storage, queries, sampling, conversion and round-trip persistence before adding substantial agent or ecological dynamics.

## 3. Canonical world model — candidate schema

The following is a conceptual schema, not a commitment to a particular programming-language class layout or serialization syntax.

### 3.1 World

A `World` is the scenario's canonical spatial container.

Required fields:

| Field | Meaning |
|---|---|
| `world_id` | Stable unique identifier |
| `schema_version` | Version of the canonical world schema |
| `name` | Human-readable label; not an identifier |
| `spatial_reference` | Declared coordinate reference, axis order and units |
| `extent` | Finite world bounds in the declared model coordinate system |
| `layers` | References/collection of raster and vector layers |
| `networks` | Explicit connectivity structures, where present |
| `provenance` | Scenario-level origin and transformation history |
| `content_fingerprint` | Optional deterministic digest of canonical content |

The world extent is not itself a raster. It defines the spatial domain against which layers and features are validated. Layer extents may cover all or part of the world, but their coverage and any uncovered areas must be explicit.

### 3.2 Spatial reference and coordinate policy

The model must distinguish:

- **source coordinates** as supplied by an imported dataset;
- **canonical model coordinates** used for simulation geometry and distance calculations;
- **display coordinates** used by a map interface or external export;
- **raster indices** used for array access.

A canonical coordinate pair must have a documented axis order and linear unit. A raster row/column is not a geographic coordinate. Latitude/longitude degrees must not be treated as metres or used directly for Euclidean movement costs.

**Proposal for Stage A:** use a local planar, metric model coordinate system for the bounded prototype world, with an explicit transform to/from any source CRS. The exact projection/CRS selection remains open and must depend on the intended geographic extent and distortion tolerance. If future scenarios span areas where a single planar coordinate system is unsuitable, the architecture must permit a geodesic or tiled approach without changing agent identity/location semantics.

Coordinates should use sufficient precision for the scenario's spatial scale. The implementation should document numeric representation and tolerances. Boundary semantics must be explicit: define whether world bounds are closed/open on each edge and ensure a point on a boundary is treated consistently.

### 3.3 Raster layer

A `RasterLayer` represents a spatial field sampled over a regular grid.

Candidate fields:

| Field | Meaning |
|---|---|
| `layer_id` | Stable identifier |
| `semantic` | Meaning such as elevation, soil property or temperature |
| `value_type` | Numeric or categorical data type |
| `unit` | Physical unit or explicit `dimensionless` / category definition |
| `grid` | Width, height, origin, cell size and affine transform |
| `spatial_reference` | CRS and axis/linear-unit metadata |
| `values` | Cell values or reference to stored data |
| `no_data` | Explicit no-data representation and policy |
| `temporal_role` | Static geography, time-varying state, or derived field |
| `provenance_ref` | Link to source/generator/transformation history |

Raster sampling must expose a documented policy for points outside the grid, points on cell boundaries, and no-data cells. Stage A should support nearest-cell sampling for deterministic basic queries. Interpolation (e.g. bilinear) is a later selectable method, not an implicit default. Sampling must return both value and validity/status so that no-data is never confused with a legitimate zero.

Different raster layers may have different resolutions and extents. Stage A may constrain the prototype to a single grid geometry for simplicity, but the schema must not require all future layers to share it.

### 3.4 Vector feature layer

A `VectorFeatureLayer` stores identifiable geometries with stable IDs and typed attributes.

Candidate geometry types are point, line and polygon, with multi-part forms permitted where justified. Each feature has:

- `feature_id` — stable within the world;
- `feature_type` — e.g. river segment, lake, coastline, wetland, pass;
- `geometry` — in canonical model coordinates;
- `attributes` — typed values with declared units/semantics;
- `provenance_ref` — source or generation/edit history.

Geometry validity, coordinate reference, dimensionality and attribute schema must be checked on ingestion. Unsupported or invalid geometries must produce actionable diagnostics; they must not be silently dropped or altered.

A broad label such as `mountain`, `forest` or `desert` must not be used as a substitute for the underlying physical properties. Terrain and ecological classifications may be attributes or derived classifications, but elevation, slope, vegetation and water availability remain separately representable.

### 3.5 Explicit networks

A `SpatialNetwork` represents connectivity that cannot safely be inferred from geometric proximity alone.

For river drainage, the candidate representation is:

- stable `network_id`;
- nodes with stable IDs and point locations;
- directed edges with stable IDs and references to associated vector river features;
- explicit upstream/downstream direction;
- optional attributes such as stream order, navigability or seasonal status.

The Stage A river network must validate that referenced nodes and edges exist, edge direction is well-defined, and tributary joins are represented explicitly. It need not yet solve fluid dynamics, discharge, flood propagation or sediment transport. A line crossing or near another line does not automatically create a connected junction.

Other network types (routes, crossings, coastal navigation) can use the same general pattern but should not be forced into river-specific semantics.

### 3.6 Agent spatial positions and LOC-01

An agent's current position is an independent spatial fact. The canonical spatial API should accept and return a position in world coordinates, plus any optional indexed lookup reference.

It must preserve the existing LOC-01 distinction:

- `Individual.location_id` is the individual's current location reference;
- `Household.location_id` is the household's usual/registered location;
- `Camp.location_id` is the camp's current location.

These identifiers are not interchangeable and must not be collapsed into a single household/camp coordinate. A spatial position may be resolved through a location entity or spatial-position value according to the existing V3 contracts; the geography layer must not silently redefine those contracts.

The Stage A geography-only slice does not need to implement full individuals, households or camps. It must, however, expose a position/query interface that can be used by those entities later without locking positions to raster-cell centres.

## 4. Environmental state extension point

The world schema should provide a clean extension for time-varying fields without implementing their full dynamics in Stage A.

A dynamic field should eventually declare:

- semantic and unit;
- spatial support (raster, vector attribute, network attribute, or other explicit support);
- temporal validity or timestamp;
- update cadence/process schedule;
- missing-data semantics;
- provenance and process/version that produced the value.

Seasonality, weather, long-term trends and exceptional hazards must remain distinguishable. A hazard event is not simply a raster value: it should later have event identity, time interval, footprint, intensity/uncertainty and affected-process references. Exposure, vulnerability and consequences are separate model relationships.

Stage A only reserves the extension point. It does not implement weather, seasons, hydrology, resource ecology or hazards.

## 5. Common ingestion pipeline

Both authoring routes must pass through the same validation and canonicalization boundary:

1. **Acquire:** receive generated layer output or imported source data.
2. **Inspect:** identify format, CRS, units, extent, resolution, geometry types, attributes and no-data values.
3. **Validate:** report missing metadata, invalid geometry, incompatible units, unsupported types and extent problems.
4. **Transform:** apply explicitly configured reprojection, clipping, resampling, simplification or generation steps.
5. **Canonicalize:** create canonical `World`, `RasterLayer`, `VectorFeatureLayer` and `SpatialNetwork` objects.
6. **Verify:** run schema, geometry, topology and spatial-reference invariants.
7. **Record provenance:** retain source identity/licence, generator version/seed, transformation parameters and warnings.
8. **Persist:** serialize and reload the canonical world; verify semantic equivalence and provenance retention.

The user must be able to see warnings and transformations. An import that requires assumptions the system cannot validate should be rejected or explicitly marked incomplete; it must not silently invent a CRS, units or missing values.

## 6. Procedural-generation adapter

The first generator should be intentionally small and deterministic. It should produce a test landscape with:

- a bounded world extent;
- an elevation raster with at least two contrasting terrain zones;
- a river composed of multiple connected segments and at least one tributary junction;
- one polygon water feature (e.g. lake) or a coastline/water boundary;
- a reproducible generation manifest.

Its input contract should include a generator identifier/version, parameter object and explicit random seed. Same implementation version, same normalized parameters and same seed must produce the same canonical content, subject to the project's declared cross-platform determinism policy.

The generator must not encode settlement patterns, social groups, inequality or predetermined agent outcomes. It creates physical geography only. A later climate/vegetation generator may be added as a separate adapter and layer family.

## 7. Imported-data adapter

Stage A should prove one real import path, not attempt to support every GIS format. The initial choice should be made after checking library availability, licensing, maintenance, file-size constraints and compatibility with the Python-first repository.

The adapter must preserve source metadata and validate:

- source CRS and coordinate axis order;
- horizontal/vertical units where relevant;
- raster dimensions, transform, resolution and no-data values;
- vector geometry validity and attribute schema;
- extent and clipping behaviour;
- transformation/resampling parameters.

At least one imported raster and one vector feature layer should reach the same canonical model used by the procedural generator. The test should compare semantics and query behaviour, not require byte-for-byte equality between different source encodings.

## 8. Serialization and provenance invariants

A saved scenario must preserve enough information to reconstruct the same canonical world and its lineage.

Required invariants:

1. Stable IDs survive save/load unchanged.
2. Spatial reference, units, axis order, extent and grid transforms survive save/load unchanged within declared numeric tolerances.
3. Raster dimensions, cell values, no-data masks and sampling semantics survive save/load.
4. Vector geometries, feature IDs and typed attributes survive save/load.
5. Network node/edge identity, direction and connectivity survive save/load.
6. Generator version, parameters and seed survive save/load.
7. Imported source identity, licence/attribution and transformation history survive save/load.
8. Rejected/invalid input is not silently converted into valid-looking but semantically different data.
9. Canonical content fingerprint is stable for semantically identical canonical content under the documented normalization rules.
10. Schema migration, if introduced later, is explicit, versioned and testable; no silent destructive migration.

## 9. Stage A vertical slice

### 9.1 Goal

Demonstrate that a small procedural world and a small imported world can both be converted into the same canonical model, queried, sampled, serialized and reloaded with their provenance intact.

### 9.2 In-scope capabilities

- World metadata and spatial extent.
- One elevation raster layer.
- A small vector layer containing river segments and one lake or coastline feature.
- A directed river connectivity network with a tributary join.
- Basic spatial-reference and geometry validation.
- Nearest-cell elevation sampling with explicit outside/no-data results.
- Feature lookup by stable ID and simple spatial intersection/containment query.
- Deterministic minimal procedural generator.
- One imported-data adapter path.
- Canonical serialization and round-trip validation.
- A small diagnostic report for rejected or transformed inputs.

### 9.3 Explicitly out of scope

- Full scenario-editor UI or map styling.
- Multi-resolution/adaptive grids.
- Global coordinate-system strategy.
- Complete hydrological or climate simulation.
- Seasonal dynamics, vegetation succession and resource regeneration.
- Hazard propagation or consequences.
- Agent movement decision-making, settlement selection or social mechanisms.
- Selecting a scheduler or benchmarking schedulers as a release gate for this slice.
- Choosing a final GIS provider/file-format catalogue.

### 9.4 Acceptance tests

| ID | Test | Acceptance condition |
|---|---|---|
| GEO-A-01 | World metadata validation | Missing CRS, units, extent or invalid bounds are rejected with actionable diagnostics |
| GEO-A-02 | Raster geometry | Grid transform, dimensions, resolution and extent map cell centres/bounds correctly |
| GEO-A-03 | Raster sampling | Known test coordinates return expected cells; outside and no-data are distinct from zero |
| GEO-A-04 | Vector validation | Valid supported geometries are retained; invalid/unsupported geometries are reported, not silently dropped |
| GEO-A-05 | Stable feature identity | Feature IDs remain stable through canonicalization and serialization |
| GEO-A-06 | River topology | Directed edges and tributary junction are explicit and pass connectivity invariants |
| GEO-A-07 | Procedural reproducibility | Same generator version, normalized parameters and seed produce identical canonical content |
| GEO-A-08 | Import normalization | Imported raster/vector data are transformed and represented in the canonical model with provenance retained |
| GEO-A-09 | Shared downstream interface | Generator and importer outputs support the same sampling, feature-query and serialization APIs |
| GEO-A-10 | Round-trip persistence | Save/reload preserves all required invariants and canonical fingerprint |
| GEO-A-11 | Invalid-input handling | Ambiguous CRS, incompatible units and invalid geometry fail safely with diagnostic detail |
| GEO-A-12 | LOC-01 compatibility | Spatial interface does not collapse Individual, Household and Camp location identities |

### 9.5 Test layering

Tests should be added at the applicable levels already required by V3 engineering governance: unit, API contract, property-based, integration, regression, and statistical/reproducibility. Stage A should particularly use property-based tests for coordinate bounds, raster index transforms, geometry validity boundaries, stable IDs and serialization round trips. API-01 applies to every public interface.

## 10. Candidate module boundaries (not final names)

The design suggests separable responsibilities, subject to mapping against the current repository architecture and API contracts:

- spatial reference and coordinate transforms;
- world/container metadata;
- raster layer storage and sampling;
- vector feature storage and spatial queries;
- network topology and validation;
- import adapters;
- procedural-generation adapters;
- provenance/diagnostics;
- scenario serialization and schema validation.

Do not create a large generic GIS framework for this slice. Keep public interfaces small and explicit, and avoid leaking third-party GIS objects into the scientific model's public contracts unless a documented architecture decision justifies that coupling.

## 11. Open decisions before implementation

| Question | Proposed handling |
|---|---|
| Exact CRS/projection | Select for the prototype extent after distortion and library review; do not generalize prematurely |
| GIS dependencies | Compare maintained Python options against repository constraints; keep behind adapters |
| Serialization format | Choose based on schema validation, numeric fidelity, portability and diffability; preserve format-neutral canonical semantics |
| Raster storage backend | Start with the simplest reliable backend for the prototype; keep sampling contract independent of storage |
| Vector geometry library | Select after checking topology validity, CRS transformation and licensing/maintenance |
| Import source/format | Pick one representative DEM and one vector source/format for the vertical slice |
| Content fingerprint | Define canonical normalization and numeric rules before relying on digest equality |
| World boundary policy | Specify closed/open edges and tolerance policy in the API contract |
| Location object mapping | Reconcile with current location contracts and LOC-01 before implementing agent linkage |
| Version/release allocation | Verify current V3 branch/release roadmap and repository state before opening an implementation branch |

## 12. Implementation readiness checklist

Before coding begins:

- review this schema with the user and record accepted changes;
- inspect the current V3 repository tree, active branch, release boundary and public API contracts;
- identify existing coordinate/location abstractions and avoid duplication;
- check API-01 and the six-layer testing requirements;
- choose a bounded prototype extent and representative import data with suitable licence;
- choose a minimal dependency set and document trade-offs;
- define exact public contracts and validation/error semantics;
- create a scoped development branch using the established late-PR workflow;
- implement and test the vertical slice before opening a review-ready PR.

No implementation branch, release number, dependency, CRS, file format or code change is authorised by this proposal alone.

## 13. Relationship to parent architecture

This document elaborates the canonical-world and Stage A work package identified in V3-GEO-ARCH-001. If this proposal is accepted, the parent architecture should link to this schema document and the decision/requirements register should record only the user-approved directions, keeping implementation choices unresolved until evidence is available.

---

**Approval boundary:** This document is a proposed schema and prototype plan. It is not a frozen API contract, final technical specification, implementation authorisation, scientific validation, scheduler decision or release approval.