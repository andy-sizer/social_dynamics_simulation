# Experimental least-cost breaching comparison

**Document ID:** V3-GEO-HYDRO-BREACH-001  
**Version:** 0.2  
**Status:** Experimental diagnostic; not a production routing default  
**Target:** V3.0.8

## Purpose

Issue #111 requires a reproducible alternative to depression filling. This increment adds a transparent least-uphill-cost breaching method so the same terrain can be evaluated with raw D8, Priority-Flood and a path-carving alternative.

## Method

Interior equal-height local-minimum plateaus are identified using 8-neighbour connectivity. One deterministic representative cell is selected per plateau. A single reverse, multi-source Dijkstra search is seeded from every valid raster-boundary cell. It computes the least cumulative positive elevation gain from every boundary-connected cell to its cheapest boundary outlet; successor links reconstruct a path for each sink root. This is equivalent to running the original forward least-ascent search separately for every root, but costs one graph traversal rather than one traversal per sink. No-data cells are impassable.

The selected path is lowered from the root towards the boundary so each successive path cell is lower by at least the configured drop (scaled for diagonal distance). An optional maximum cut-depth limit rejects paths whose required cut is too deep. The output includes the conditioned elevation, D8 links, original sink roots, optional exact path materialisation, cut-depth raster, number of cut cells, maximum cut depth, total cut volume and the number of accepted root paths. Large regional runs can set include_paths=False: the shared successor forest propagates cuts in reverse settlement order without constructing every full path. When a maximum cut-depth cap is supplied, complete per-root paths are still evaluated so each path can be accepted or rejected as a whole.

## Interpretation and limitations

This is a reproducible comparative algorithm, not a geomorphically calibrated stream-power model. The cumulative-ascent path cost is a simple heuristic. It does not model lithology, erodibility, sediment transport, discharge, incision duration, valley geometry or a natural channel cross-section. The boundary is treated as an outlet; disconnected no-data-separated components remain sinks. Multiple paths may overlap, and roots are processed in deterministic order. The shared search has O(V log V) time and O(V) auxiliary storage for V valid cells, rather than O(S·V log V) in the previous per-sink implementation for S sink plateaus. With no maximum cut-depth cap, cut requirements propagate over the successor forest in O(V+S); optional path materialisation adds the sum of all reported path lengths and can be disabled for large regional runs. The method does not infer floodplains, river corridors, hydraulic inundation or validated catchments.

The minimum drop and optional cut-depth cap are explicit experiment parameters. No default is recommended from this implementation. Priority-Flood remains unchanged and no production default is changed.

## Validation plan

Synthetic tests cover an enclosed pit, a rejected path under a zero cut limit, no-data separation, deterministic output, multiple sink plateaus sharing one search, and parameter validation. The expanded regional terrain workflow now runs this method on the same terrain grid as raw D8 and Priority-Flood, reporting graph, cut and elapsed-time diagnostics without materialising every sink path. HydroRIVERS proximity continues to be described as a limited spatial comparison, not hydrological accuracy.

## Current verification

The initial implementation and five synthetic tests passed on source commit `eb2449726af05c106d6ccbe7ee61578f32b77816` (1,654 tests; 100% configured line and branch coverage; package build/install, source compilation and V2.0.6 smoke checks; Python CI run [53115871345](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871345); pinned Ruff 0.14.10 run [53115871346](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871346)). The shared-search implementation and expanded regional workflow are new changes; their verification results will be recorded after the corresponding CI and regional workflow runs complete.
