# V3 Priority-Flood regional comparison — expanded diagnostics

**Document ID:** V3-GEO-HYDRO-REGIONAL-001  
**Version:** 0.1  
**Date:** 2027-01-02  
**Status:** Regional comparison completed; no drainage method accepted as hydrologically validated.

## Scope and data

The expanded comparison was run by GitHub Actions workflow run [#53171426303](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53171426303), commit `14e42d7b98012b01b84685575ec768623b9dcdc6`. The retained workflow artifact is `expanded-terrain-conditioning-report`.

The comparison uses a 660 × 660 grid at 500 m (330 km × 330 km), with 281,981 valid DEM cells and 153,619 no-data cells. Six available Copernicus GLO-30 DSM tiles were mosaicked and resampled; three requested tiles were unavailable. The independent HydroRIVERS v10 reference contains 94 reach features mapped to 459 unique grid cells in the comparison area.

The tested methods include raw steepest-lower D8, unbounded Priority-Flood with parent-tree flat routing, north-edge-only and south-edge-only outlet sensitivity variants, bounded Priority-Flood fill-depth limits (25, 50, 100 and 250 m), and experimental least-cost breaching. Thresholds of 1, 5, 9, 10, 25, 50 and 100 km² and proximity tolerances of 250, 500 and 750 m were evaluated.

## Selected results at 500 m proximity tolerance

| Candidate contributing-area threshold | Method | Candidate cells | Matched candidate cells | Matched reference cells | Reference coverage | Candidate coverage |
|---:|---|---:|---:|---:|---:|---:|
| 1 km² | Raw steepest-lower | 30,494 | 442 | 424 | 92.4% | 1.45% |
| 1 km² | Priority-Flood | 199,938 | 502 | 437 | 95.2% | 0.25% |
| 1 km² | Least-cost breaching | 32,945 | 481 | 432 | 94.1% | 1.46% |
| 10 km² | Raw steepest-lower | 3,745 | 64 | 114 | 24.8% | 1.71% |
| 10 km² | Priority-Flood | 126,968 | 165 | 232 | 50.5% | 0.13% |
| 10 km² | Least-cost breaching | 11,569 | 167 | 233 | 50.8% | 1.44% |
| 25 km² | Raw steepest-lower | 773 | 11 | 23 | 5.0% | 1.42% |
| 25 km² | Priority-Flood | 54,246 | 96 | 129 | 28.1% | 0.18% |
| 25 km² | Least-cost breaching | 7,956 | 97 | 127 | 27.7% | 1.22% |

The north-only and south-only Priority-Flood outlet variants are very similar at the 10 km² threshold: 127,142 and 127,032 candidate cells respectively, with 50.5% reference coverage and approximately 0.13% candidate coverage at 500 m. This experiment therefore does not show a material improvement from choosing one of those two raster edges as the sole outlet edge.

## Conditioning and breaching diagnostics

Unbounded Priority-Flood filled 17,914 cells, reached a maximum fill depth of 838.38 m, and selected 728 outlets. No closed-component roots or depth-limited roots remained in that unbounded run. Bounded variants capped maximum fill depth at their configured 25, 50, 100 and 250 m limits, but still produced similar reference-proximity coverage at the selected thresholds.

The experimental least-cost breaching search visited all 281,981 valid cells and generated 2,519 paths affecting 9,884 cells. Its maximum cut depth was 1,302.10 m and geometric cut volume was approximately 211.2 billion m³. The search uses cumulative positive elevation gain as a routing heuristic; these cuts are not a physically calibrated erosion or sediment-removal forecast. The large depths and cut volume are a warning against adopting the result as a geomorphic model.

## Interpretation limits

- HydroRIVERS is an independent reference product, not ground truth; it is derived from HydroSHEDS.
- HydroRIVERS inclusion criteria (catchment area and/or long-term discharge) are not identical to a D8 contributing-area threshold.
- The reference spacing is 15 arc-seconds, roughly 500 m at the equator; a 500 m comparison grid does not create finer reference precision.
- Three requested Copernicus tiles were unavailable, and the mosaic contains substantial no-data area. Upstream catchments may extend beyond the finite DEM domain or no-data boundaries.
- The reported fractions are symmetric nearest-cell proximity coverage only. They are not precision, recall, flow-direction agreement or hydrological accuracy.
- Priority-Flood depression filling and flat routing do not model barrier breaching or multiple-flow divergence.
- Neither the proximity comparison nor the conditioning diagnostics validate river corridors, floodplains, flood discharge or inundation.

## Outcome and next work

The corrected regional comparison requested under issue #111 is now complete. It does **not** identify a validated winner. Priority-Flood improves reference coverage relative to raw steepest-lower D8 at several thresholds, but generates a much denser candidate network and very large unbounded fill depths. The edge-outlet sensitivity variants are similar. Least-cost breaching has a more compact candidate network and comparable reference coverage in this region, but its heuristic cut depths and volume are not physically defensible.

Issue #111 should remain open while the project investigates the missing-tile/no-data geometry, tests a second independent region or higher-quality reference, and evaluates bounded conditioning criteria. Do not present these results as hydrological or flood validation.
