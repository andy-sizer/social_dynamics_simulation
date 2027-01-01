# Experimental least-cost breaching comparison

**Document ID:** V3-GEO-HYDRO-BREACH-001  
**Version:** 0.2  
**Status:** Experimental diagnostic; not a production routing default  
**Target:** V3.0.8

## Purpose

Issue #111 requires a reproducible alternative to depression filling. This increment adds a transparent least-uphill-cost breaching method so the same terrain can be evaluated with raw D8, Priority-Flood and a path-carving alternative.

## Method

Interior equal-height local-minimum plateaus are identified using 8-neighbour connectivity. One deterministic representative cell is selected per plateau. For each root, Dijkstra search finds a valid-cell path to any valid raster boundary, with edge cost equal to positive elevation gain. No-data cells are impassable.

The selected path is lowered from the root towards the boundary so each successive path cell is lower by at least the configured drop (scaled for diagonal distance). An optional maximum cut-depth limit rejects paths whose required cut is too deep. The output includes the conditioned elevation, D8 links, original sink roots, exact paths, cut-depth raster, number of cut cells, maximum cut depth and total cut volume.

## Interpretation and limitations

This is a reproducible comparative algorithm, not a geomorphically calibrated stream-power model. The cumulative-ascent path cost is a simple heuristic. It does not model lithology, erodibility, sediment transport, discharge, incision duration, valley geometry or a natural channel cross-section. The boundary is treated as an outlet; disconnected no-data-separated components remain sinks. Multiple paths may overlap, and roots are processed in deterministic order. The method does not infer floodplains, river corridors, hydraulic inundation or validated catchments.

The minimum drop and optional cut-depth cap are explicit experiment parameters. No default is recommended from this implementation. Priority-Flood remains unchanged and no production default is changed.

## Validation plan

Synthetic tests cover an enclosed pit, a rejected path under a zero cut limit, no-data separation, deterministic output and parameter validation. The next step is to add this method to the existing regional terrain experiment, reporting its graph and cut diagnostics alongside raw D8 and Priority-Flood under identical terrain and reference-data limitations. Regional HydroRIVERS proximity must continue to be described as a limited spatial comparison, not hydrological accuracy.

## Current verification

Source and five synthetic regression tests are committed on the V3.0.8 drainage-alternative investigation branch. On exact source commit `eb2449726af05c106d6ccbe7ee61578f32b77816`, repository Python CI passed with 1,654 tests, 100% configured line coverage and 100% configured branch coverage; package build/install, source compilation and V2.0.6 smoke checks also passed (run [53115871345](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871345)). Pinned Ruff 0.14.10 lint and formatting passed on the same commit (run [53115871346](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871346)). The final documentation-only update is subsequent to that validated Python source; no Python code changed after the validated source commit.
