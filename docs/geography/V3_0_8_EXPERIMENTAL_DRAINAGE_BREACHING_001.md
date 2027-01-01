# Experimental least-cost breaching comparison

**Document ID:** V3-GEO-HYDRO-BREACH-001  
**Version:** 0.4  
**Status:** Experimental diagnostic; not a production routing default; optimised regional rerun pending  
**Target:** V3.0.8

## Purpose

Issue #111 requires a reproducible alternative to depression filling. This increment adds a transparent least-uphill-cost breaching method so the same terrain can be evaluated with raw D8, Priority-Flood and a path-carving alternative.

## Method

Interior equal-height local-minimum plateaus are identified using 8-neighbour connectivity. One deterministic representative cell is selected per plateau. A single reverse, multi-source Dijkstra search is seeded from every valid raster-boundary cell. It computes the least cumulative positive elevation gain from every boundary-connected cell to its cheapest boundary outlet; successor links reconstruct a path for each sink root. This is equivalent to running the original forward least-ascent search separately for every root, but costs one graph traversal rather than one traversal per sink. No-data cells are impassable.

The selected path is lowered from the root towards the boundary so each successive path cell is lower by at least the configured drop (scaled for diagonal distance). An optional maximum cut-depth limit rejects paths whose required cut is too deep. The output includes the conditioned elevation, D8 links, original sink roots, optional exact path materialisation, cut-depth raster, number of cut cells, maximum cut depth, total cut volume and the number of accepted root paths. Large regional runs can set include_paths=False: the shared successor forest propagates cuts in reverse settlement order without constructing every full path. When a maximum cut-depth cap is supplied, complete per-root paths are still evaluated so each path can be accepted or rejected as a whole.

## Interpretation and limitations

This is a reproducible comparative algorithm, not a geomorphically calibrated stream-power model. The cumulative-ascent path cost is a simple heuristic. It does not model lithology, erodibility, sediment transport, discharge, incision duration, valley geometry or a natural channel cross-section. The boundary is treated as an outlet; disconnected no-data-separated components remain sinks. Multiple paths may overlap, and roots are processed in deterministic order. The shared search has O(V log V) time and O(V) auxiliary storage for V valid cells, rather than O(S·V log V) in the previous per-sink implementation for S sink plateaus. With no maximum cut-depth cap, cut requirements propagate over the successor forest in O(V+S); optional path materialisation adds the sum of all reported path lengths and can be disabled for large regional runs. Sink-plateau discovery now sorts valid cells once and traverses that order, preserving the previous deterministic order while avoiding repeated min(unvisited) scans that could make many-small-plateau terrain quadratic. The fast forest propagation is regression-tested against the explicit per-root path-processing mode on multiple sink plateaus. The method does not infer floodplains, river corridors, hydraulic inundation or validated catchments.

The minimum drop and optional cut-depth cap are explicit experiment parameters. No default is recommended from this implementation. Priority-Flood remains unchanged and no production default is changed.

## Validation plan

Synthetic tests cover an enclosed pit, a rejected path under a zero cut limit, no-data separation, deterministic output, multiple sink plateaus sharing one search, and parameter validation. The expanded regional terrain workflow now runs this method on the same terrain grid as raw D8 and Priority-Flood, reporting graph, cut and elapsed-time diagnostics without materialising every sink path. HydroRIVERS proximity continues to be described as a limited spatial comparison, not hydrological accuracy.


## Initial regional diagnostic — first implementation

Expanded regional workflow run [53117094394](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53117094394) completed successfully on the 660 × 660, 500 m EPSG:32649 terrain grid (281,981 valid DEM cells; 153,619 no-data cells). The first implementation materialised all sink paths and reported:

- 2,519 interior sink roots and 2,519 accepted paths;
- 281,981 cells visited by the shared search;
- 659.915 seconds for the breaching call;
- 9,884 cut cells;
- maximum cut depth 1,302.103 m;
- geometric cut volume 211,166,385,395 m³;
- maximum D8 contributing area 24,738.5 km².

The elapsed time was materially worse than the earlier regional baseline (approximately 4½ minutes for the whole earlier workflow). Source review found two avoidable costs in the first version: per-root path materialisation and repeated min(unvisited) scans during plateau enumeration, which could become quadratic when many small plateaus are present. The implementation has therefore been optimised in two ways: when no maximum cut-depth cap is used, required cut elevations propagate once over the successor forest and the regional workflow disables full path materialisation; sink-plateau enumeration now sorts valid cells once rather than repeatedly scanning the remaining set. The current long-running regional run uses the earlier implementation; a new regional run will be triggered after it completes.

At a 500 m HydroRIVERS proximity tolerance, the first-run comparison was:

| Minimum contributing area | Method | Candidate cells | Maximum contributing area | Reference coverage |
|---:|---|---:|---:|---:|
| 1 km² | Raw D8 | 30,494 | 130.25 km² | 92.37% |
| 1 km² | Priority-Flood | 199,938 | 62,365.25 km² | 95.21% |
| 1 km² | Breaching | 32,945 | 24,738.5 km² | 94.12% |
| 10 km² | Raw D8 | 3,745 | 130.25 km² | 24.84% |
| 10 km² | Priority-Flood | 126,968 | 62,365.25 km² | 50.54% |
| 10 km² | Breaching | 11,569 | 24,738.5 km² | 50.76% |
| 50 km² | Raw D8 | 121 | 130.25 km² | 0.00% |
| 50 km² | Priority-Flood | 7,169 | 62,365.25 km² | 18.74% |
| 50 km² | Breaching | 5,988 | 24,738.5 km² | 20.48% |
| 100 km² | Raw D8 | 4 | 130.25 km² | 0.00% |
| 100 km² | Priority-Flood | 4,911 | 62,365.25 km² | 16.56% |
| 100 km² | Breaching | 4,480 | 24,738.5 km² | 18.52% |

The unbounded breaching result still requires an implausibly deep maximum cut (over 1.3 km) and a very large geometric excavation volume. It is therefore not a physically acceptable result and does not justify adopting breaching as a default. The reduction in maximum contributing area relative to Priority-Flood is notable, but 24,738.5 km² remains extremely large for this regional domain. The apparent HydroRIVERS proximity advantage is not proof of hydrological accuracy: the reference subset contains only 94 source features rasterised to 459 cells, and the comparison uses symmetric nearest-cell proximity rather than observed flow-direction or validated catchment metrics.

The initial report artifact is [18393217268](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53117094394). No production routing default is changed. The cut-depth cap and alternative path-cost formulations remain open research questions under issue #111.

## Current verification

The initial implementation and five synthetic tests passed on source commit `eb2449726af05c106d6ccbe7ee61578f32b77816` (1,654 tests; 100% configured line and branch coverage; package build/install, source compilation and V2.0.6 smoke checks; Python CI run [53115871345](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871345); pinned Ruff 0.14.10 run [53115871346](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53115871346)). The first shared-search source commit passed Python CI with 1,655 tests and 100% configured line and branch coverage (run [53117094496](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53117094496)); the initial Ruff failure was corrected forward on the PR branch. The successor-forest optimisation and regional workflow changes are being verified on the current PR head; final results will be recorded after those checks and the optimised regional run complete.
