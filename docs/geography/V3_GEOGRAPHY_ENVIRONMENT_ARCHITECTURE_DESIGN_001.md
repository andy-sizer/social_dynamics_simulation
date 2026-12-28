# V3 Geography and Environment Architecture Design

**Document ID:** V3-GEO-ARCH-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Proposed architecture for review; not frozen and not an implementation authorisation  
**Project:** Social Dynamics Simulation  
**Placement:** `V3/doc/02 Preparatory Design/`

## 1. Purpose

This document turns the agreed V3 direction into a practical architecture proposal. The intended model should represent a geographically heterogeneous world, allow both procedural creation and import of real geographical data, and support agents that interact with an environment that changes over time.

The central scientific principle is that geography and environmental conditions create opportunities, constraints and risks. They must not encode predetermined social outcomes or act as a single deterministic explanation of social organisation.

This is a design-stage proposal. It does not freeze a technical stack, coordinate system, grid resolution, file-format set, environmental equations, scheduler, or release boundary. It does not authorise changes to V1, V2, or production code.

## 2. Evidence basis and design implications

The initial literature and implementation review supports a hybrid rather than single-representation approach:

- Spatial ABM methodology identifies important choices around discrete versus continuous space, spatial scale, time, data integration, verification and validation. Raster/tessellated representations are useful for spatially distributed and smoothly varying fields; vector geometries are suitable for identifiable points, lines and areas. These can coexist in one model rather than being forced into one data structure (Manson et al., 2020).
- Reviews of spatial ABMs for socio-ecological systems emphasise coupling heterogeneous spatial environments with human agents and ecological/biophysical processes, while treating spatial representation, parameterisation, verification, validation and sensitivity analysis as linked design challenges (Filatova et al., 2013).
- Established ABM/GIS practice demonstrates importing raster and vector datasets, transforming geographic coordinate systems, sampling raster values and querying vector features. It also exposes practical issues such as projection assumptions, unsupported geometries and persistence of imported datasets; import therefore needs explicit validation and provenance rather than being treated as a trivial file-loading step (NetLogo GIS Extension documentation).

This is an initial focused review, not a systematic or exhaustive literature review. The sources are methodological precedents, not empirical validation of a particular SDS architecture.

## 3. Recommended conceptual architecture

Adopt a **hybrid spatial architecture** with four complementary components:

### 3.1 Raster environmental surfaces

Use raster or equivalent regular spatial fields for properties that vary across an area and are naturally sampled at locations. Candidate layers include:

- elevation and derived slope;
- soil or substrate properties;
- temperature and precipitation fields;
- soil moisture and surface-water availability;
- vegetation/land-cover proportions or classes;
- resource potential and resource stocks, where these are explicitly modelled.

Do not assume that every field must use the same resolution. The initial implementation should use a simple, configurable resolution and record its spatial extent and cell dimensions. Multi-resolution and adaptive refinement remain research questions, not initial requirements.

### 3.2 Vector geographical features

Represent identifiable, irregular features as vector geometries with stable IDs and attributes:

- rivers and tributaries as connected line features;
- lakes, wetlands, seas and coastlines as area/boundary features;
- mountain ridges, passes and other named or meaningful landforms where useful;
- later, paths, crossings, settlements and other human-created features as distinct feature classes.

A categorical terrain label alone is insufficient. For example, a mountain region needs elevation, slope, passability and ecological properties; a river needs geometry plus flow and seasonal attributes.

### 3.3 Networks and connectivity

Where movement or flow depends on connectivity, represent it explicitly as a graph or network derived from or associated with geographical features. Initial candidates are:

- river drainage/flow connectivity;
- navigable river and coastal segments;
- crossings, fords and passes;
- later, paths and route networks.

Do not treat straight-line distance as equivalent to travel cost. Movement cost may depend on slope, water barriers, vegetation, weather, route availability and transport mode. The exact movement model should be introduced incrementally and tested independently.

### 3.4 Independently located agents

Individuals and other mobile entities should have their own spatial positions, not be constrained permanently to raster-cell centres. Their positions can be sampled against raster layers and tested against vector features. A separate identity/location relationship must be retained for individuals, households, camps and groups; these are not interchangeable locations.

The design should distinguish geographic coordinates, model-local coordinates, and any discrete cell or region index used for efficient lookup. A location reference must not silently imply a household residence, camp, or group territory.

## 4. Geography and environmental state are distinct

Maintain a deliberate separation between relatively durable physical geography and time-varying environmental state.

**Geography** includes terrain shape, elevation, coastlines, river courses, lake basins and other physical features. Some features can change, but they should not be rewritten merely because weather or seasonal conditions change.

**Environmental state** includes rainfall, temperature, snow cover, soil moisture, river level/discharge, vegetation condition, resource stocks and other changing conditions. A river's course may remain fixed while its water level and flow vary; vegetation may change without the underlying terrain changing.

The architecture should allow environmental state to evolve on process-appropriate schedules. It must not assume that every environmental process changes at the same frequency or that one global simulation step is scientifically appropriate. This aligns with the existing V3 multi-level/multi-timescale requirement: process time, scheduler time and observation time are distinct.

## 5. Scenario authoring: two routes, one world model

The scenario editor should support both procedural generation and import of real geographical data. Both routes must create the same canonical internal world representation. They must not create separate simulation engines or incompatible scenario types.

### 5.1 Procedural generation

A user should be able to specify a bounded world and a controlled set of generation parameters. Candidate controls include world extent/aspect ratio, elevation structure, coastlines, water bodies, river sources and drainage, broad climate gradients, and broad land-cover/ecological patterns. The generator must record its algorithm/version, all parameters and a random seed. A generated world must be reproducible.

The first generator should be deliberately modest: enough to create contrasting terrain, a connected river system, a water body or coastline, and spatially varying environmental conditions for early agent experiments. Avoid a highly realistic world generator before the core representation is tested.

### 5.2 Import real geographical data

Import should be staged and validated. Candidate source classes include digital elevation models, river/lake/coastline data, land-cover data and climate or precipitation datasets. The system must inspect and report coordinate reference systems, units, extent, resolution, no-data values, geometry validity and attribute schemas before accepting a layer.

Import should support transformation/reprojection into the scenario's working coordinate reference system. Missing or ambiguous coordinate metadata must produce a clear warning or rejection; the system must not silently assume compatible coordinates. Raster resampling and vector simplification must be recorded as transformations, not hidden preprocessing.

Specific formats and data providers are not selected here. They should be chosen after a practical compatibility, licensing, provenance and maintenance review.

### 5.3 Editing and mixing sources

The two routes should interoperate. A user may import real elevation and river geometry but generate climate and vegetation; generate an imaginary landscape and then edit it; or import a region and introduce experimental changes. The same editing operations should apply to both generated and imported worlds.

### 5.4 Provenance and reproducibility

Every scenario should preserve:

- origin of each layer: generated, imported, or edited;
- source name, provider, version/date and licence/attribution where applicable;
- coordinate reference system, units, extent and resolution;
- import, reprojection, resampling, clipping and transformation steps;
- generator algorithm/version, parameters and random seed;
- user edits and the order in which they were applied;
- scenario schema/version and a stable content fingerprint where feasible.

A scenario should be serialisable and reloadable without losing its data lineage. Visual appearance alone is not sufficient evidence that the underlying model state was preserved.

## 6. Initial implementation scope

The recommended first build should validate the spatial foundation before adding a large suite of social mechanisms.

### Stage A — canonical world and static geography

1. Define a world extent, coordinate reference and spatial-unit conventions.
2. Load/create at least one raster surface (initially elevation) and vector features (at least a river network and one area feature such as a lake or coastline).
3. Provide stable feature IDs, metadata, spatial queries and raster sampling.
4. Provide a minimal procedural landscape and one real-data import path through the same canonical model.
5. Save, reload and compare scenario content and provenance.

### Stage B — first agents and spatial interaction

1. Introduce independently located individuals and small groups, without assuming a final social ontology.
2. Implement basic location queries and movement constraints using terrain and water features.
3. Add simple, explicit resource opportunities only where needed for a controlled experiment.
4. Measure movement distance versus movement cost, barriers, route choice and spatial access; do not assume that geography automatically produces particular social structures.

### Stage C — dynamic environmental state

1. Add time-varying temperature and precipitation as controlled fields.
2. Add seasonal cycles as configurable patterns, not universal fixed assumptions.
3. Introduce soil moisture, water availability and vegetation/resource response as separate mechanisms with explicit temporal resolution.
4. Distinguish ordinary variation, seasonal cycles, long-term trends and exceptional hazard events.
5. Record process timing and update order so scheduler comparisons can use the same workload and semantics.

### Stage D — consequential hazards and more complete hydrology

The architecture must be able to accommodate infrequent but consequential events, including floods, typhoons/tropical cyclones, tsunamis and volcanic eruptions. These are not required to be fully simulated in the first geography increment. A hazard should be represented as a spatially and temporally bounded event with explicit intensity, footprint, duration, affected processes and uncertainty. The model should distinguish hazard occurrence from exposure, vulnerability and consequences. Do not encode a disaster as an automatic social collapse or inequality mechanism.

## 7. First experiments and validation

The first geography experiments should test representation and causal pathways, not attempt to explain social evolution in one step.

Suggested controlled experiments:

- same generated world, same seed and parameters: verify exact reproducibility;
- procedural and imported versions of a deliberately simple landscape: compare their canonical representations and sampling/query results;
- raster-resolution sensitivity: test whether key spatial summaries and movement outcomes change materially as resolution changes;
- vector/raster alignment: test projection, extent, boundary and no-data handling;
- river connectivity: test directed flow topology, tributary joins and disconnected segments;
- movement: compare straight-line distance with terrain/water-aware travel cost under deliberately simple assumptions;
- dynamic fields: verify seasonal periodicity, conservation/ledger rules where applicable, and correct event/update ordering;
- scheduler equivalence: run the same specified environmental and agent workload across supported schedulers and compare state trajectories, event records and reproducibility. Benchmarking characterises trade-offs; it does not select a single winning scheduler.

Validation should separate software correctness, numerical/spatial accuracy, empirical parameterisation and scientific adequacy. Passing import tests does not validate a climate model; a visually plausible map does not validate movement costs; and a scheduler benchmark does not validate the scientific model.

## 8. Key design decisions and open questions

| Topic | Proposed direction | Status |
|---|---|---|
| Overall spatial representation | Raster surfaces + vector features + explicit networks + independently positioned agents | Recommended; user has agreed to proceed with this recommendation |
| Scenario creation | Procedural and imported geography share one canonical world model | User-endorsed direction |
| Geography vs environmental state | Separate durable physical features from dynamic environmental variables | Recommended architecture principle |
| Spatial resolution | Configurable; begin with one practical resolution; investigate sensitivity before multi-resolution | Open pending experiments |
| Coordinate reference | Explicit CRS and units; do not silently assume compatibility | Requirement proposed; exact CRS open |
| River representation | Geometry plus connected directional network and attributes | Proposed; details open |
| Agent location | Independent position, sampled against surfaces and features | Proposed; align with LOC-01 and current V3 location contracts |
| Climate and seasonal mechanisms | Add incrementally with process-specific temporal resolution | Open scientific specification |
| Hazard events | Architecture-ready; implement after basic spatial/environmental foundations | Direction endorsed in recent hazard discussion; mechanism details open |
| File formats/providers | Choose after compatibility/licensing review | Open |
| Version/release allocation | Follow current V3 roadmap and repository branch governance; do not infer from older V2/V3 notes | Open pending current roadmap reconciliation |

## 9. Immediate next work package

The next technical design package should specify the canonical world schema and a thin vertical-slice prototype. It should define:

1. World and coordinate metadata.
2. Raster layer metadata and sampling contract.
3. Vector feature types, geometry and stable identifiers.
4. River-network topology and connectivity contract.
5. Agent spatial-position contract and location-query semantics.
6. Import validation and provenance manifest.
7. Procedural-generation interface and deterministic seed behaviour.
8. Scenario serialisation/reload invariants.
9. A small acceptance-test suite for Stage A.

Before coding, check the current V3 branch and release boundary, map the proposal to the repository's existing public module/API contract and testing requirements, and open a scoped development branch. No release number or branch name is prescribed by this design note.

## 10. References

1. Manson, S., An, L., Clarke, K. C., Heppenstall, A., Koch, J., Krzyzanowski, B., Morgan, F., O'Sullivan, D., Runck, B. C., Shook, E., & Tesfatsion, L. (2020). “Methodological Issues of Spatial Agent-Based Models.” *Journal of Artificial Societies and Social Simulation*, 23(1), 3. https://doi.org/10.18564/jasss.4174
2. Filatova, T., Verburg, P. H., Parker, D. C., & Stannard, C. A. (2013). “Spatial agent-based models for socio-ecological systems: Challenges and prospects.” *Environmental Modelling & Software*, 45, 1–7. https://doi.org/10.1016/j.envsoft.2013.03.017
3. NetLogo GIS Extension, User Manual 7.0.4. https://docs.netlogo.org/gis
4. Janssen, M. A., Alessa, L. N., Barton, M., Bergin, S., & Lee, A. (2008). “Towards a Community Framework for Agent-Based Modelling.” *Journal of Artificial Societies and Social Simulation*, 11(2), 6. https://www.jasss.org/11/2/6.html

---

**Approval boundary:** This document records a proposed architecture and an agreed direction for the next design stage. It does not constitute final specification approval, code authorisation, scheduler selection, empirical validation, or release approval.