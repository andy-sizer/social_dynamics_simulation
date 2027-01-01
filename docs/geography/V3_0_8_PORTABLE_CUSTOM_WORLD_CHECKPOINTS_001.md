# V3.0.8 portable checkpoints for explicit-world environmental runs

**Document ID:** V3-GEO-CHECKPOINT-001  
**Version:** 0.2  
**Status:** Implemented and validated  
**Date:** 1 January 2027  
**Related:** V3-GEO-RUNTIME-002; V3-GEO-HYDRO-TOPOLOGY-001; issue #120

## 1. Purpose

Make explicit-world environmental runs checkpointable and restorable without substituting demo-world construction, storm defaults, event plans, or hydrology topology. The checkpoint is a detached JSON document; it does not serialize Python objects or executable code.

## 2. Versioned codec

Explicit-world model state uses component schema terrain-environment-custom-world-v1. Existing named demo scenarios continue to use their existing terrain-environment-demo-v1 codec. Restore selects the codec from the component schema recorded in the integrity-checked checkpoint envelope; unsupported versions fail explicitly.

## 3. Construction inputs preserved

The custom-world codec stores:
- World identity, grid dimensions, cell size, local origin, optional canonical CRS, elevation values and no-data mask.
- Ordered geographic features and their cell memberships.
- Elevation, temperature, soil-moisture and surface-water raster metadata, including complete geographic source provenance and transformation history when supplied.
- Environmental process capacities, routing flags and optional spatial capacity rasters.
- Storm identity, current position and movement parameters, intensity baseline, and the complete ordered lifecycle event plan.
- Optional river/floodplain topology: reach-cell mappings, directed links, reach geometry, continuation storage, floodplain depth raster/cells, explicit outflow/drainage schedules, threshold and boundary-outlet policy.

Current soil-moisture and surface-water stores, environmental process counters and storm process state are preserved by the recurring process state export. Provenance metadata is carried through water updates and process-state restoration. River/floodplain continuation storage and water depth are preserved by its process state export. Observation history, scheduler tick/state, RNG snapshot, run manifest and checkpoint envelope integrity hash remain handled by the shared runtime checkpoint contract.

## 4. Restore and continuation

Restore reconstructs the exact World, environmental temperature, process configuration, storm lifecycle and optional river/floodplain process from the portable payload. It then imports the scheduler and recurring-process continuation state. Restored runs are paused and require an explicit resume, matching existing runtime behaviour.

The full world is embedded rather than resolved externally by an identifier. This makes a checkpoint self-contained and avoids dependence on an external world catalogue or resolver. The checkpoint envelope SHA-256 covers the complete canonical payload. Large worlds therefore produce correspondingly large checkpoint files; external content-addressed storage can be considered separately if practical size measurements justify it.

## 5. CRS representation

GridSpec.crs is an optional canonical CRS identifier. It is preserved verbatim through world checkpointing. Existing worlds without a CRS remain valid and restore with crs=None. Source-layer CRS and transformations remain recorded in GeographicSourceMetadata; a source CRS must not be confused with the canonical grid CRS.

## 6. Validation results

- Python CI [run 53111635784](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53111635784) passed: **1,649 tests**, 100% configured line and branch coverage, wheel/source-distribution build and install, editable install, source compilation, and V2.0.6 smoke test.
- Pinned Ruff 0.14.10 [run 53111635739](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53111635739) passed, including lint and changed-file formatting.
- The tested implementation commit is `be38f277b559a195c1c135a6c44b51cece62f116`; subsequent branch changes are documentation-only.

## 7. Validation coverage

- JSON envelope round trip and checksum verification.
- Non-square world and internal no-data mask preservation.
- Grid CRS, world identity, features and geographic provenance preservation.
- Environmental process configuration and storm lifecycle restoration.
- Explicit river/floodplain topology and dynamic continuation restoration.
- Deterministic post-restore continuation compared with an uninterrupted run.
- Existing demo checkpoint compatibility and regression tests.

## 8. Limitations

This codec currently covers the state exposed by TerrainEnvironmentSimulation.create_world_run. If that API is extended with additional initial forcing schedules or new model-owned state, the codec schema must be revised and round-trip tests added. The checkpoint is portable JSON, but embedding large raster arrays can be storage-intensive. No external world resolver is currently required or implemented.
