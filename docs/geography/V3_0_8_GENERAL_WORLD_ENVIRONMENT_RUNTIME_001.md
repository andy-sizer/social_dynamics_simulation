# V3.0.8 general-world environmental runtime

**Document ID:** V3-GEO-RUNTIME-002  
**Version:** 0.4  
**Status:** Explicit-world runtime, configurable hydrology topology and portable checkpoints implemented and validated  
**Date:** 1 January 2027  
**Work branch:** `v3.0.8-general-world-runtime`

## 1. Purpose

Remove the application-runtime restriction that every terrain/environment run must be constructed from a built-in demo world. This increment reuses the existing canonical `World`, `RasterLayer`, environmental process and storm lifecycle contracts. It does not introduce a second spatial representation or claim a calibrated meteorological or hydraulic model.

## 2. New entry point

`TerrainEnvironmentSimulation.create_world_run(world, environmental_state, storm, config, event_plan, rng_seed=...)` accepts:

- an explicit validated `World`, including imported or procedural terrain;
- grid-shaped temperature, soil-moisture and surface-water rasters;
- an explicit `StormState`, including centre, radius, rainfall intensity and movement;
- an explicit `EnvironmentalProcessConfig`;
- an explicit ordered tuple of storm lifecycle events.

The entry point does not call the demo-world builders, substitute demo storm coordinates, create the demo event plan, or attach the demo river/floodplain topology. Caller-supplied topology is now supported through the optional `river_floodplain` argument and `RiverFloodplainConfiguration`; see V3-GEO-HYDRO-TOPOLOGY-001. Omitting that argument leaves the coupling disabled.

## 3. Grid and no-data contract

The supplied environmental rasters must match the world's row/column dimensions. Their no-data masks must exactly match the elevation raster, preventing rainfall and water state from silently being created over unknown terrain. Non-square grids are supported by the existing grid/process contracts and are covered by integration tests.

## 4. Compatibility

The existing `create_demo_run` scenarios are unchanged and remain available. The new API is additive. The explicit-world runtime uses the same fixed-step scheduler, observation recording and storm lifecycle implementation.

## 5. Known limitation: checkpoint portability

Checkpointing remains supported for the existing named demo scenarios. Explicit-world runs currently reject checkpoint creation with a clear error. Portable checkpoint support needs a versioned representation for the supplied world's grid, elevation, features and provenance, together with the environmental initial conditions, process configuration, storm and event plan. A world registry or resolver keyed by stable identity and content checksum may avoid embedding large terrain arrays, but that persistence contract has not yet been selected or implemented. No silent reconstruction from demo defaults is permitted.

## 6. Validation targets

- non-square imported-style world with an internal no-data column;
- exact preservation of world dimensions and no-data mask;
- non-demo storm centre and movement;
- explicit lifecycle events;
- no accidental river/floodplain demo topology;
- rejection of an environmental state that fills terrain no-data cells;
- existing demo and checkpoint regression tests unchanged.

## 7. Validation status

The initial runtime implementation passed 1,642 Python tests with 100% configured line/branch coverage and pinned Ruff 0.14.10. Its full CI run is [53101236892](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53101236892); the pinned Ruff run is [53101236886](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53101236886).

The explicit topology increment adds caller-supplied channel/floodplain configuration and validation for arbitrary-world grids, no-data masks, cell membership, graph structure, and forcing schedules. Python CI run [53102566871](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53102566871) passed **1,648 tests** with 100% configured line/branch coverage, build/install, compilation and V2.0.6 smoke checks. Pinned Ruff 0.14.10 run [53102566831](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53102566831) passed on the final branch head.

## 8. Remaining work

Portable checkpoint/restore is implemented on this branch. The implementation embeds the complete world and construction inputs and relies on the shared runtime export for dynamic process/scheduler state. Deterministic continuation and full compatibility validation are required before the follow-up issue can be closed.


## 9. Portable checkpoint validation

Python CI [run 53111635784](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53111635784) passed **1,649 tests**, 100% configured line and branch coverage, package build/install, source compilation and V2.0.6 smoke checks. Pinned Ruff 0.14.10 [run 53111635739](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53111635739) passed. The deterministic continuation tests cover both explicit worlds without hydrology and explicit worlds with caller-supplied river/floodplain topology.
