# V3 Seven Environmental Hazard Event Families and Unified UI — Implementation Record 001

**Document ID:** V3-ENV-HAZ-7-001  
**Version:** 0.1  
**Date:** 2 January 2027  
**Status:** Active implementation scope; supersedes the narrower initial-family selection in V3-ENV-HAZ-FAMILIES-001  
**Integration target:** `v3.0.8`  
**Working branch:** `v3.0.8-seven-hazard-event-ui`

## 1. Approved scope

The immediate priority is breadth of environmental events and an elegant unified authoring/inspection UI. The first seven entries from the agreed unsupported/incompletely-supported event list are in scope:

1. Typhoons / tropical cyclones.
2. River flooding.
3. Tsunamis.
4. Storm surge and coastal inundation.
5. Volcanic eruptions.
6. Earthquakes.
7. Wildfires.

This list is authoritative for this increment. It replaces the earlier, narrower first implementation family list (volcanic activity, drought, typhoons and tornadoes). Drought remains supported by its existing prescribed forcing handler; tornadoes are not part of this seven-family increment.

## 2. Priority boundary

All work whose primary purpose is to deepen the scientific accuracy, calibration or validation of the existing storm model is deferred. This includes pressure-level wind/shear refinement, independent storm validation, second-storm validation and cyclone physical coupling research. Do not pull those items into this increment unless a narrowly scoped dependency is essential to make a requested event handler function.

Reuse existing storm, rainfall, runoff, river/floodplain and geography capabilities where useful. Do not redesign or deepen the storm equations as a side effect.

## 3. Delivery principles

- Extend the existing environmental event runner, runtime clock, world and observation history; do not create parallel event schedulers or state owners.
- Deliver all seven event families through one coherent event contract and registry, with family-specific payload validation and declared handler versions.
- Event identity, lifecycle, tick semantics, spatial scope, intensity/units, provenance and deterministic ordering must be explicit.
- Distinguish event occurrence/forcing from environmental process response and from downstream ecological, infrastructure or social consequences.
- Support simultaneous and sequential mixed events. Reject unsupported combinations explicitly; do not silently imply physical coupling.
- Provide a structured UI for authoring, editing, duplicating, removing, scheduling and inspecting events. JSON remains an advanced escape hatch, not the normal workflow.
- The UI must expose spatial footprints/tracks on the world grid, timeline ordering/overlap, validation feedback, provenance and event history.
- Keep checkpoint, restore, replay and run-manifest semantics deterministic and backward compatible.
- Breadth does not imply empirical validation or high-fidelity physics. Every handler must state what it actually represents and what it does not.

## 4. Family-level minimum event contracts

### 4.1 Typhoons / tropical cyclones
Reuse the existing storm lifecycle and track handlers. The current prescribed rainfall representation remains the baseline. Do not deepen the storm physics in this increment. Ensure the UI presents cyclone lifecycle, track, rainfall and any independently supported coastal components as related but distinct event/process records.

### 4.2 River flooding
Add a dedicated flood-event handler that can represent an observed or prescribed flood episode with explicit river/reach identity or affected grid footprint, timing, stage/discharge/inundation information where supplied, units, source and quality/provenance metadata. Reuse existing river/floodplain state and processes where a compatible forcing contract exists. Clearly distinguish imported observations, prescribed boundary forcing and internally generated runoff/floodplain response. Do not claim calibrated hydraulics where the runtime only records event evidence.

### 4.3 Tsunamis
Add a dedicated tsunami event family with source/trigger metadata, event lifecycle, arrival/propagation observations or prescribed arrival/height fields, spatial footprint and units. Keep wave propagation and coastal inundation separate when the available process representation does not support coupling. An effect-level prescribed footprint is acceptable as an initial breadth capability if explicitly labelled.

### 4.4 Storm surge and coastal inundation
Add a dedicated coastal event family distinct from cyclone rainfall and river discharge. Represent surge/tide/wave boundary inputs or prescribed coastal water-level/inundation footprints with units, timing, affected coastal cells and provenance. Keep coastal and fluvial validation separate. Do not infer coastal geometry from river floodplain state.

### 4.5 Volcanic eruptions
Add an eruption lifecycle and distinct product/event channels for ashfall, lava, pyroclastic density currents and volcanic gas where implemented. Each product has its own units, footprint, timing/persistence and provenance. It is acceptable to implement some products as prescribed spatial fields first, but the UI and records must identify the product and representation accurately.

### 4.6 Earthquakes
Add a dedicated earthquake event with source/epicentre, magnitude and depth when supplied, event time, spatial shaking/intensity footprint and units/scale metadata. Keep shaking exposure distinct from secondary hazards such as landslides, liquefaction, fires and tsunamis; do not imply those are automatically modelled.

### 4.7 Wildfires
Add a dedicated wildfire lifecycle with ignition, spread/intensity updates and containment/extinction transitions, spatial burn/fireline footprint, intensity units and source/provenance. Represent fire occurrence/spread separately from vegetation succession, smoke transport, building loss and ecological recovery unless those processes are explicitly implemented.

## 5. Unified UI requirements

The same event workspace must handle all seven families, rather than one bespoke screen per hazard. It should provide:

- a searchable family/type selector and family-specific structured fields;
- event identity, start/update/end controls and tick/time scheduling;
- spatial footprint/track selection and map preview using the active world's grid;
- a timeline with overlap, sequence and lifecycle visibility;
- add, edit, duplicate and remove actions;
- visible unit, coordinate-space, data-coverage and validation information;
- mixed-event composition/dependency feedback;
- source/provenance and declared model-representation/limitation display;
- live event history and clear separation between planned events, dispatched events and environmental process observations;
- advanced JSON inspection/editing as a secondary facility.

## 6. Verification and acceptance

The consolidated increment must include:

- unit and integration tests for all seven registered event families;
- invalid payload, unknown handler, invalid cell, units and temporal/lifecycle rejection tests;
- same-tick deterministic ordering and mixed-family scenarios;
- checkpoint/restore and replay/history continuity for newly introduced state;
- provenance/handler-version coverage;
- UI tests proving all seven families can be authored and inspected through structured controls;
- at least one reproducible mixed-event scenario combining multiple families;
- Ruff lint and format checks, full Python CI, package build/install, compileall and V2.0.6 compatibility smoke test.

Synthetic tests establish software behaviour, not empirical physical validity. Any observed-data adapter must preserve immutable source identity, transformations, units, coverage, missingness and quality metadata.

## 7. Explicitly deferred

- Scientific refinement or empirical validation of the storm model.
- Pressure-level wind/shear work and second-storm validation.
- Full coupled atmospheric cyclone dynamics.
- General earthquake-triggered landslide/liquefaction modelling.
- Full tsunami hydrodynamic propagation unless an existing compatible process is available.
- Detailed volcanic plume chemistry/transport and long-term terrain/ecology feedback.
- Full wildfire combustion, smoke chemistry and ecological succession models.
- Geospatial licensing audit (already deferred to end of V3).

These are not reasons to delay useful, explicitly bounded event-handler and UI breadth.

## 8. Related records

- [Environmental Event Handler and Runner Implementation Record](V3_ENVIRONMENTAL_EVENT_RUNNER_IMPLEMENTATION_001.md)
- [Environmental Hazard Families and Mixed-Event UI Plan](V3_ENVIRONMENTAL_HAZARD_FAMILIES_AND_MIXED_EVENT_UI_IMPLEMENTATION_001.md)
- [Environmental Hazards and Extreme Events Review](../scientific/V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md)
- [Foundational Environmental and Geographical Systems](../scientific/V3_FOUNDATIONAL_ENVIRONMENTAL_AND_GEOGRAPHICAL_SYSTEMS_001.md)

This record controls scope and priority for the current consolidated implementation branch.
