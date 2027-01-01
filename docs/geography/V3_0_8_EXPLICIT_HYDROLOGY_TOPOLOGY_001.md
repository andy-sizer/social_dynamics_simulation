# V3.0.8 explicit-world river and floodplain topology

**Document ID:** V3-GEO-HYDRO-TOPOLOGY-001  
**Version:** 0.2  
**Status:** Implemented; Python CI and pinned Ruff validation passed  
**Date:** 1 January 2027  
**Work branch:** `v3.0.8-explicit-hydrology-topology`  
**Related:** Issue #120; V3-GEO-RUNTIME-002

## 1. Purpose

Provide the explicit-world runtime with a caller-supplied river-network and floodplain configuration. Imported and procedural worlds use the same public contract. The configuration is independent of a particular `World` object until it is validated and attached to a run.

## 2. Public contract

`RiverFloodplainConfiguration` contains:
- A mapping from stable reach IDs to one or more row/column cells.
- A directed `RiverReachLink` network.
- One `RiverReachGeometry` and initial `RiverReachState` per reach.
- An explicit floodplain water-depth raster and its selected cells.
- Per-tick reach outflow and floodplain drainage schedules.
- Optional minimum inundation depth and explicit boundary-outlet policy.

Pass it to `TerrainEnvironmentSimulation.create_world_run(..., river_floodplain=configuration)`. Omitting the argument leaves river/floodplain coupling disabled, as before. The demo scenario construction path remains unchanged.

## 3. Validation

At attachment time the configuration is checked against the target world's canonical grid:
- Every reach and floodplain cell is an in-bounds integer row/column pair.
- Channel and floodplain cells cannot occupy elevation no-data cells.
- Reach cell sets cannot overlap and every declared reach has a cell mapping.
- The directed reach graph is valid and acyclic, with exactly one geometry and initial state per reach.
- The floodplain raster matches the world grid; it has values only in declared floodplain cells and no-data elsewhere.
- Reach outflow and floodplain drainage schedules are non-empty, equal in length, finite and non-negative; every reach is represented in every outflow interval.

## 4. Scientific scope and limitations

This exposes existing explicit-input accounting components; it does not add a calibrated hydrological or hydraulic model. Per-reach outflows and floodplain drainage remain caller-supplied. D8 routing, catchment attribution, channel storage/stage response and bathtub-style floodplain storage retain their existing stated assumptions. No discharge law, travel time, bank erosion, barriers, momentum, or calibrated inundation is inferred.

The topology is included in the portable explicit-world checkpoint codec. Reach/floodplain configuration and current continuation state are serialized together; restored topology is validated against the restored world's grid and no-data mask. See V3-GEO-CHECKPOINT-001.

## 5. Validation results

- Python CI run [53102566871](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53102566871) passed: **1,648 tests**, 100% configured line and branch coverage, wheel/source-distribution build and install, editable install, source compilation, and V2.0.6 smoke test. This run tested the complete implementation; the subsequent source change to the branch head was formatting-only.
- Pinned Ruff 0.14.10 run [53102566831](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53102566831) passed on final branch head `918b0b4c702c03fed5820646412f732e631b0d3e`, including lint and changed-file formatting.

## 6. Validation coverage

- Non-square imported-style world with an internal no-data column.
- Successful attachment and one-tick execution using non-demo reach/floodplain cells.
- Rejection of out-of-bounds cells, channel/floodplain cells on no-data, misaligned rasters, invalid floodplain masks, and incomplete forcing schedules.
- Existing demo runtime and checkpoint tests unchanged.
