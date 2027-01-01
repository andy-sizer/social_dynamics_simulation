# V3.0.8 general-world environmental runtime

**Document ID:** V3-GEO-RUNTIME-002  
**Version:** 0.1  
**Status:** Initial implementation; Python tests and Ruff passed  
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

The entry point does not call the demo-world builders, substitute demo storm coordinates, create the demo event plan, or attach the demo river/floodplain topology. River/floodplain coupling remains opt-in and requires a separate explicit topology configuration; this increment does not yet expose that general configuration.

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

Validation recorded for the initial implementation:\n\n- Python CI run [53101236892](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53101236892) passed its test stage at current code commit `53febf11dacca9c69d0636df9ad7fb4dca340935`: **1,642 tests passed**, 100% configured coverage. Package build/install also passed; source compilation and V2.0.6 smoke-test stages were still running when this document update was prepared.\n- Pinned Ruff 0.14.10 run [53101236886](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53101236886) passed at the current branch's formatting-only follow-up.\n- Pinned Ruff 0.14.10 passed for the current code/test files; final workflow completion is being checked before PR creation.\n\nThe initial implementation is not complete until the full Python CI, coverage and pinned Ruff checks pass. Subsequent work should add portable explicit-world checkpoint/restore, a general explicit river/floodplain topology configuration, and imported/procedural equivalence tests using identical grid/elevation inputs.
