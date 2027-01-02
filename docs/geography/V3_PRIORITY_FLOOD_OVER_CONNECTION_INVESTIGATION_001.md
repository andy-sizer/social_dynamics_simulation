# V3 Priority-Flood drainage over-connection investigation 001

**Document ID:** V3-SCI-PF-INV-001  
**Version:** 0.2  
**Status:** Active investigation; controlled synthetic, regional and matched-method diagnostics recorded below  
**Date:** 30 December 2026  
**Work branch:** `v3.0.8-drainage-comparison-followup`  
**Related issue:** [#111 — Investigate Priority-Flood drainage over-connection under bounded filling](https://github.com/andy-sizer/social_dynamics_simulation/issues/111)

## 1. Purpose and limits

This note begins the investigation requested by issue #111. It records code-level observations and a controlled experiment plan. It does not claim that a cause has been demonstrated, that a replacement routing method is selected, or that Priority-Flood should become a V3 default.

The regional evidence and its limits remain those stated in issue #111: the Copernicus GLO-30 input is a digital surface model; HydroRIVERS is a derived reference product rather than ground truth; nearest-cell proximity is not hydrological accuracy; and no fill-depth default is authorised by the existing comparisons.

## 2. Source inspected

The implementation inspected is:

- `implementations/python/src/social_dynamics_simulation/geography/hydrology/priority_flood.py`
- Existing focused tests: `implementations/python/tests/test_d8_hydrological_conditioning.py`
- Existing real-terrain workflow: `.github/workflows/expanded-terrain-conditioning.yml`

The function under review is `priority_flood_condition_d8`.

## 3. Initial code-level observations

The current algorithm:

1. Seeds every valid outer-boundary cell and any explicit interior outlets.
2. Propagates Priority-Flood through 8-neighbour cells, raising a cell to the current spill height when necessary.
3. If a cell would exceed `maximum_fill_depth_m`, it is left unvisited and recorded in `depth_limited_cells`.
4. After the priority queue empties, it scans the remaining valid cells and finds an 8-connected component of cells that were not visited.
5. It chooses the lowest-elevation cell in that remaining component as one root, marks it as a depth-limited root if the component touches a blocked cell, and seeds a second flood from that root.
6. The downstream graph uses the steepest strictly lower conditioned neighbour where one exists; otherwise it uses the Priority-Flood parent link.

This fallback means that an entire remaining 8-connected component can be routed toward one selected root. That is consistent with a single closed-basin interpretation, but it may merge multiple internally distinct depressions or drainage sub-basins when the component exists because a fill-depth limit blocked propagation from the outer boundary. The distinction between a genuinely closed component (separated by no-data) and a component isolated only by the configured fill-depth cap therefore needs explicit testing.

This is a plausible mechanism for artificial contributing-area expansion, not yet a demonstrated explanation of the regional results.

## 4. Existing test coverage and gap

The focused tests cover:

- filling a single closed pit;
- deterministic routing across a flat;
- a valid component disconnected from the outer boundary by no-data;
- an explicit interior outlet;
- a single deep pit retained under a fill-depth limit;
- one unreached floor cell behind blocked cells;
- a zero-depth fill limit and invalid parameter rejection.

The blocked-floor tests use a single-cell sink. They do not currently distinguish:

- one broad flat depression from two depressions separated by a saddle;
- multiple local minima within one depth-limited 8-connected remainder;
- multiple plausible outlets from a single remainder;
- a depth-limited barrier versus a no-data-separated closed component;
- sensitivity to 4-neighbour versus 8-neighbour component connectivity;
- whether the parent-tree fallback introduces long-distance basin mergers.

The current assertions that a blocked interior cell drains to one root document existing behaviour; they do not independently establish that this behaviour is appropriate for all terrain configurations.

## 5. Controlled synthetic experiment matrix

The first diagnostic increment should preserve the current algorithm and make its graph behaviour observable. Use small hand-checkable rasters with explicit elevations and no-data masks:

| Case | Geometry | Diagnostic question |
|---|---|---|
| PF-SYN-01 | One enclosed pit, one spill saddle | Does one sink and its catchment remain correctly represented? |
| PF-SYN-02 | Two pits separated by a higher saddle | Are distinct minima merged into one sink under a depth cap? |
| PF-SYN-03 | Two pits connected by a low saddle | Does the result change at the known spill elevation? |
| PF-SYN-04 | Broad flat with one lower outlet | Does flat routing reach the outlet without artificial cycles? |
| PF-SYN-05 | Broad flat with two lower outlets | Are outlet assignments deterministic and topographically defensible? |
| PF-SYN-06 | Two valid components separated by no-data | Are genuinely disconnected components kept distinct? |
| PF-SYN-07 | One component connected to boundary only through a deep barrier | Does the depth cap create a synthetic closed component? |
| PF-SYN-08 | Same terrain with 4- and 8-neighbour connectivity diagnostics | Is diagonal connectivity responsible for basin merging? |
| PF-SYN-09 | Boundary outlets selectively masked or explicitly assigned | How sensitive are contributing areas to outlet semantics? |
| PF-SYN-10 | Small elevation perturbations and alternate resolutions | Are graph and basin assignments stable under plausible terrain variation? |

For every case, retain source and conditioned elevation, fill-depth raster, downstream links, all sinks, all outlets, parent-tree roots, depth-limited cells, contributing-area distribution, basin labels and exact link changes.

## 6. Metrics required beyond nearest-cell proximity

The investigation should report, per method and parameter setting:

- valid-cell count and no-data component count;
- number and locations of sinks, roots and outlets;
- number of cells assigned to each sink/outlet;
- contributing-area distribution (including maximum and selected quantiles);
- number and size of basins;
- directed-edge count and exact link changes against raw D8;
- graph acyclicity and termination checks;
- fraction of cells routed to boundary outlets versus interior sinks;
- sensitivity to fill limit, outlet mask, neighbourhood and terrain perturbation.

HydroRIVERS comparisons may be retained as one independent spatial-reference diagnostic, but must remain labelled as proximity coverage and interpreted in light of its source criteria and non-ground-truth status. No single metric is to be treated as a validated drainage score.

## 7. Candidate explanations to discriminate

The investigation should test rather than assume the relative contribution of:

1. depression filling and spill-height propagation;
2. parent-tree flat resolution;
3. fallback treatment of depth-limited remainder components;
4. 8-neighbour component connectivity and diagonal links;
5. outer-boundary outlet assumptions and missing upstream terrain;
6. no-data barriers and raster extent;
7. D8 tie-breaking and grid anisotropy;
8. terrain source quality, DSM surface objects and resolution;
9. comparison thresholds and reference-network inclusion rules.

Breaching and hybrid conditioning remain comparison candidates only. They must be specified and tested against the same synthetic and regional baselines before any preference is proposed.

## 8. Initial status and next action

**Initial finding:** the fallback handling of unvisited depth-limited components is a credible code-level mechanism for merging multiple minima into one internally routed basin. It is not yet established as the dominant cause of issue #111's regional network expansion.

**Next action:** add explicit synthetic diagnostics for multi-minimum depth-limited components and compare the current parent-tree fallback with a conservative alternative that preserves distinct local sinks. Do not alter the production/default algorithm until those tests clarify the intended semantics and the regional comparison can be rerun reproducibly.

No Python source has been changed in this initial investigation note. No tests have been run in this environment. No GitHub Actions workflow has been dispatched.


## 9. First multi-minimum regression case added

Two focused regression tests have been appended to `implementations/python/tests/test_d8_hydrological_conditioning.py`:

- two distinct low minima within one 8-connected depth-limited remainder must remain two separately reported sink roots;
- one connected flat minimum plateau must remain one deterministic sink rather than producing one root per cell.

The two-minimum case is specifically designed so the boundary-to-interior fill required is greater than the 2 m cap, leaving the connected interior remainder for fallback handling. The two minima are separated by a higher saddle within that remainder. The expected two-root assertion is intended to fail against the current single-lowest-root fallback and thereby demonstrate the suspected defect. This is a regression specification, not a completed algorithm correction.

Repository-pinned Ruff lint and format CI passed for the changed test file in run [52732805371](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52732805371). Full Python CI is still running in run [52732805421](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52732805421); the test result is not yet available. No production source change has been made.


## 10. Regression-fixture refinement after first full CI pass

The first synthetic two-pit fixture used a 5 m saddle with a 2 m fill-depth cap. Full Python CI passed, showing that this fixture did **not** expose the suspected merge: the first seeded flood could not fill across the saddle to the second minimum, so the second minimum remained independently unvisited and was later seeded as its own root. This is useful evidence that the initial test geometry was insufficient, not evidence that the fallback is generally safe.

The fixture has now been tightened to a 1 m saddle with the same 2 m cap. The saddle can be traversed by the second flood, while the two 0 m minima remain distinct local lows in the original terrain. This configuration is intended to test whether the first root's fill swallows the second minimum. The revised test is running in exact-head Python CI run [52733112851](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733112851); the matching Ruff lint/format run is [52733112869](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733112869). No production code has yet changed.


## 11. Multi-minimum over-connection reproduced and correction committed

The refined synthetic case reproduced the suspected defect in exact-head Python CI run [52733112851](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733112851): **1 failed, 1,586 passed**. The failing assertion showed that two distinct 0 m minima connected by a 1 m saddle under a 2 m fill-depth cap were reported as only one depth-limited root, `((2, 2),)`, rather than two. The first root's second flood had swallowed the second minimum. This demonstrates the mechanism on a controlled synthetic raster; it does not yet establish that this is the sole or dominant cause of the regional HydroRIVERS proximity expansion in issue #111.

A production correction was committed at `4f7d17b1e7d85f759f44309d46935b5f9e2292cd`. For a depth-limited unvisited component, the algorithm now identifies connected equal-height local-minimum plateaus and seeds one deterministic root per plateau before resuming Priority-Flood. Genuinely closed no-data-separated components retain the existing single-lowest-root treatment. The two-minimum regression and one-flat-plateau regression remain in place.

Verification is pending on exact source SHA `4f7d17b1e7d85f759f44309d46935b5f9e2292cd`: Python CI run [52733434586](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733434586) and Ruff/format run [52733434545](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733434545). The correction must not be treated as verified until both checks pass. Regional 660×660 sensitivity experiments and the comparisons required by issue #111 remain outstanding.


## 12. Formatting correction and current exact-head checks

The first correction commit `4f7d17b1e7d85f759f44309d46935b5f9e2292cd` passed Ruff lint but failed the repository-pinned formatting check on two line-wrapping differences. These were corrected without changing algorithm semantics in commit `fec335ef20e2e0b64d7a0d3b91c70cd8c4e7969d`. New exact-head checks are queued/running for `fec335ef20e2e0b64d7a0d3b91c70cd8c4e7969d`: Python CI [52733511079](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733511079) and Ruff/format [52733511089](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733511089). The Python CI on the preceding unformatted commit [52733434586](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733434586) is also still running. No claim of verified correction is made until exact-head checks complete.


## 13. Synthetic correction verification passed — 30 December 2026

The formatted source commit `fec335ef20e2e0b64d7a0d3b91c70cd8c4e7969d` passed both repository-pinned Ruff lint/format CI [52733511089](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733511089) and full Python CI [52733511079](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733511079). The Python job reports **1,587 passed**, including the two-minimum bounded-fill regression and the flat-plateau single-root regression, plus package build, editable install, compile and V2.0.6 smoke checks. The production correction is therefore verified against the synthetic test suite at that exact source commit.

This does not close issue #111: the regional 660×660 experiment has not yet been rerun, the comparison with raw D8/bounded/unbounded PF and alternative conditioning remains outstanding, and the HydroRIVERS proximity measure remains non-ground-truth. The next drainage step is the regional sensitivity experiment, not selection of a V3 default.


## 14. Regional 660×660 rerun enabled and queued

The existing `.github/workflows/expanded-terrain-conditioning.yml` was extended to include `v3.0.8-drainage-investigation` in its branch filter. This makes the existing reproducible real-terrain experiment run automatically when the workflow definition is updated on this branch, without requiring a manual dispatch. The workflow is now queued as run [52733831763](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733831763) on commit `ce97b48712b5a77d300e93df9117d167d31f5b18`.

The run downloads the adjacent Copernicus GLO-30 tiles and HydroRIVERS Asia archive, reconstructs the 660×660 500 m EPSG:32649 comparison grid, and compares raw D8, unbounded Priority-Flood and bounded 25/50/100/250 m variants over the existing area thresholds and proximity tolerances. Its report includes bounded-root counts and fill-depth percentiles, allowing the corrected multi-root treatment to be compared with the prior regional evidence. The workflow is queued; no regional result is yet claimed.


## 15. Expanded regional comparison completed — 30 December 2026

The expanded terrain workflow completed successfully on commit `ce97b48712b5a77d300e93df9117d167d31f5b18` (Actions run [52733831763](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52733831763)). The job downloaded six available Copernicus GLO-30 tiles from the requested 3×3 window; three nominal tiles were unavailable. The available tiles were mosaicked and resampled to the 500 m analysis grid. The workflow downloaded the official HydroRIVERS Asia archive and retained `expanded-terrain-conditioning-report` as an artifact.

The report compares raw steepest-lower D8, unbounded Priority-Flood and bounded 25/50/100/250 m Priority-Flood variants. Across the report's analysis windows, the raw D8 maximum contributing area is 130.25 km²; bounded Priority-Flood maxima are 45,920.75–57,684.25 km²; and unbounded Priority-Flood reaches 62,365.25 km². Candidate counts vary substantially by analysis window and method, from small raw-D8 sets to conditioned sets exceeding 150,000 in some report strata. These are method-dependent candidate counts, not observed channel counts or accuracy scores.

The regional result therefore confirms that limiting fill depth does not remove the large contributing-area/network expansion. The synthetic two-minimum correction is a valid targeted fix for the reproduced depth-limited root-merging defect, but it does not resolve the broader regional concern. The experiment does not isolate whether the remaining expansion is principally caused by outlet/boundary semantics, depression filling, flat routing, terrain-domain effects, DSM artefacts, or their interaction.

The report records 94 HydroRIVERS reach parts and 459 unique reference grid cells in its selected reference domain. It also records that HydroRIVERS is a derived product rather than ground truth, that the selected input is Copernicus GLO-30 DSM rather than a hydrologically conditioned bare-earth DTM, and that the reported nearest-cell coverage is not hydrological accuracy, precision/recall, flow-direction agreement or validated catchment performance. Three requested nominal Copernicus tiles were missing, so the available mosaic is not a complete 3×3 source window.

**Disposition:** keep issue #111 open. Do not promote Priority-Flood or choose a fill-depth default. Next work should explicitly separate boundary/outlet semantics from fill/flat-routing effects and terrain-domain limitations, then evaluate a specified breaching or hybrid alternative against the same reproducible diagnostics. The regional run is evidence of the continuing discrepancy, not a final diagnosis or model validation.


## 17. Carry-forward to the current V3.0.8 integration head

The verified two-minimum depth-limited sink correction, its synthetic regressions and the completed regional baseline comparison have been carried forward onto the current `v3.0.8` integration head in branch `v3.0.8-priority-flood-diagnostics`. This avoids basing new work on the older, divergent investigation branch. The prior exact-head synthetic verification remains evidence for the unchanged correction; it does not validate the newly added boundary-outlet sensitivity control.

The boundary-outlet control adds no new default. Omitted masks retain all valid perimeter cells as outlets. An explicit mask is restricted to valid perimeter cells; interior outlets remain separately represented. New synthetic tests check default compatibility, restricted-outlet routing and invalid-mask rejection.

**Current verification status:** the carried-forward branch has passed full Python CI and pinned Ruff checks after the downstream-graph correction. The regional outlet-sensitivity experiment is pending. No Priority-Flood production default or fill-depth setting is changed by this work.


## 18. Regional boundary-outlet sensitivity experiment

The expanded-terrain workflow attempts four additional unbounded Priority-Flood variants on the same Copernicus mosaic: north-edge-only, south-edge-only, west-edge-only and east-edge-only outlet masks. An edge variant is run only when its edge contains valid DEM cells; the original all-valid-boundary unbounded run and bounded-fill variants remain unchanged. The edge-only variants are intentionally extreme diagnostic cases, not proposed hydrological configurations.

For each available edge-only variant, the workflow records the number of selected outlets, fill diagnostics and root counts, and includes its channel-candidate counts, maximum contributing area and HydroRIVERS proximity comparisons at the existing thresholds and tolerances. This holds the terrain, grid, routing algorithm, and fill-depth setting constant while changing only the boundary outlet assumption. The results must be interpreted as sensitivity to the raster-domain edge condition, not as validation against HydroRIVERS or evidence that any particular edge is the true downstream boundary.

The fresh all-boundary regional baseline completed successfully in run **53082344019**, producing artifact **18378733308**. It used six available Copernicus GLO-30 tiles, a 660×660 grid at 500 m, 281,981 valid DEM cells and 459 mapped HydroRIVERS reference cells. The unbounded run filled 17,914 cells with a maximum fill depth of 838.38 m; bounded 25/50/100/250 m variants were also recorded. This baseline still uses the previously documented 1°×1° HydroRIVERS reference window, so its reference-coverage metrics are domain-limited.

The updated edge-only outlet-sensitivity workflow completed successfully on commit `21e716af9bc8305bfcd519e9794c5033710b518c` (Actions run **53082703420**, artifact **18379555225**). The available mosaic had valid cells on the north and south edges, but no valid cells on the west or east edges; consequently, only north-only and south-only outlet variants were executed. The report records 516 north-edge outlets and 212 south-edge outlets, with no depth-limited or closed-component roots in either run. Both variants filled 17,914 and 19,041 cells respectively, and both had a maximum fill depth of 838.38 m.

At the 10 km² contributing-area threshold, the all-boundary run produced 126,968 channel candidates and a maximum contributing area of 62,365.25 km². North-only produced 127,142 candidates and 62,418.25 km²; south-only produced 127,032 candidates and 70,442.5 km². At 500 m proximity tolerance, all three variants matched 232 of 459 HydroRIVERS reference cells (50.54% reference coverage). The same equality in reference coverage holds across all reported thresholds; this is not evidence of equivalent flow paths, because the comparison is nearest-cell proximity and the reference domain is restricted to the previously documented 1°×1° window.

The result indicates that changing between the all-boundary, north-only and south-only outlet assumptions changes contributing-area maxima and candidate counts, but does not materially change the reported HydroRIVERS proximity coverage in this restricted reference window. It does not establish that the boundary assumption is the dominant cause of regional network expansion. West/east sensitivity remains untested because those raster edges are entirely no-data in the available mosaic. No edge mask is selected as a production setting, and issue #111 remains open.

**Validation record:** run **53082703420** completed with conclusion `success`; its sole job completed successfully. Artifact SHA-256: `4fd5f427670b264e52848d68c598541737e0d804db99725aed144ffca97d8daf`. The regional workflow is diagnostic evidence only; the HydroRIVERS domain mismatch and DSM/reference limitations above remain unresolved.


## 16. V3.0.8 expanded regional rerun with breaching and outlet sensitivity — 2 January 2027

The expanded regional workflow passed on the active V3.0.8 development branch
(Actions run [53178868070](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178868070);
artifact: `expanded-terrain-conditioning-report`). It reconstructed the
660 × 660, 500 m EPSG:32649 comparison grid with 281,981 valid cells from six
available Copernicus GLO-30 tiles. Three requested tiles were unavailable:
N16/E109, N17/E108 and N17/E109. The source remains a DSM and the missing
tiles mean the nominal 3 × 3 source window is incomplete. The mosaic checksum
is `c4b6104035f6c232e2262f780dd2b9f7dfc07b15e97bebc50ba18a7d3d62663e`.
The HydroRIVERS Asia archive checksum is
`29780b0a75f90024f22e7e2029e5e3045f7325cda0528db65c5cc4c864b98525`;
the selected reference domain contains 94 reach parts and 459 unique grid
cells.

At the 10 km² contributing-area threshold and 500 m nearest-cell tolerance,
the rerun reports:

| Method | Candidate cells | Maximum contributing area | Candidate coverage | Reference coverage |
|---|---:|---:|---:|---:|
| Raw steepest-lower D8 | 4,284 | 130.25 km² | 1.75% | 28.98% |
| Least-cost breaching | 11,569 | 24,738.50 km² | 1.44% | 50.76% |
| Priority-Flood, full boundary | 126,968 | 62,365.25 km² | 0.13% | 50.54% |
| Priority-Flood, north-edge outlets only | 127,142 | 62,418.25 km² | 0.13% | 50.54% |
| Priority-Flood, south-edge outlets only | 127,032 | 70,442.50 km² | 0.13% | 50.54% |
| Priority-Flood, 25 m fill cap | 122,812 | 45,920.75 km² | 0.13% | 49.02% |
| Priority-Flood, 50 m fill cap | 124,336 | 50,269.50 km² | 0.13% | 50.54% |
| Priority-Flood, 100 m fill cap | 125,390 | 56,272.00 km² | 0.13% | 50.54% |
| Priority-Flood, 250 m fill cap | 126,072 | 57,684.25 km² | 0.13% | 50.54% |

Candidate coverage is the fraction of a method's candidate cells matched to a
reference cell within the tolerance; reference coverage is the fraction of
reference cells matched by a candidate. Neither is precision/recall against
ground truth or a hydrological accuracy score. The HydroRIVERS reference is
derived from HydroSHEDS and has different reach-inclusion criteria from a
contributing-area threshold.

Three conclusions are supported:

1. **The depth-limited multi-minimum correction did not remove regional
   over-connection.** The corrected method still produces roughly 123,000–
   126,000 candidate cells at the 10 km² threshold and maximum contributing
   areas of roughly 45,900–57,700 km².
2. **Outlet placement matters, but does not explain the whole discrepancy.**
   North-only and south-only boundary seeding produce materially different
   maximum contributing areas (about 62,400 versus 70,400 km²), while their
   reference coverage remains the same at the reported precision. Neither
   outlet choice approaches the raw-D8 maximum area.
3. **Least-cost breaching is a useful experimental comparator, not a
   resolution.** It reduces the candidate set substantially relative to
   Priority-Flood and raises reference coverage relative to raw D8, but it
   still has 11,569 candidates and a 24,738.5 km² maximum contributing area.
   Its cumulative-positive-elevation-gain path cost is a heuristic, not
   calibrated erosion or geomorphic channel formation.

The result therefore narrows, but does not close, issue #111. It indicates
that outlet placement is a contributing sensitivity and that the specified
breaching alternative changes the trade-off, while the dominant remaining
network expansion is still unexplained. The incomplete 3 × 3 DSM mosaic,
upstream catchments extending beyond the finite domain, no-data boundaries,
flat routing and D8 single-flow assumptions remain possible interacting
causes. The next diagnostic should isolate finite-domain truncation and
no-data-edge effects against a second complete terrain region or higher-quality
bare-earth reference, then inspect basin partitioning and directed graph
changes. Priority-Flood remains experimental; no fill-depth default or
production routing method is selected from this rerun.


## 19. Directed basin-partition diagnostics

The existing contributing-area and exact-link comparison functions quantify
network size and graph change, but they do not directly report which terminal
sink or outlet receives each valid cell. The new `partition_d8_basins`
diagnostic supplies that missing graph-level view.

For a validated acyclic D8 graph it assigns every valid cell to the terminal
cell reached by following downstream links, preserves no-data cells as
unlabelled, and reports deterministic basin sizes. Callers must explicitly
identify terminal cells that represent domain outlets; other terminal cells
are reported as sinks. The function does not infer outlet status from a
cell's position on the raster edge.

This enables controlled comparisons of basin mergers and splits across raw
D8, Priority-Flood, bounded filling, and breaching without treating any
method as ground truth. It complements, rather than replaces, exact directed
link agreement, contributing-area distributions, and independent reference
comparisons. It does not change any routing algorithm or production default.

Synthetic tests cover multiple terminal basins, explicit outlet versus sink
classification, no-data preservation, single-cell basins, invalid links,
cycles, and deterministic basin labels. The diagnostic is a topology
measurement only; it does not establish whether a terminal basin or outlet is
physically correct. The expanded regional workflow now calculates the same
basin-partition summary for raw D8, full Priority-Flood, bounded variants,
edge-only outlet variants, and least-cost breaching. It records terminal,
outlet, and interior-sink counts plus basin-size summaries, without retaining
a full per-cell label raster in the workflow report. The completed regional
measurements are recorded in Section 20.


## 20. Regional basin-partition results — 2 January 2027

The updated expanded-terrain workflow completed successfully on the final
diagnostic branch head in Actions run
[53315347433](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53315347433).
Artifact: `expanded-terrain-conditioning-report` (ID `18473600179`;
SHA-256
`0a17bf7d024654427ba0ae7a9c8a2d8b39a865908732dddfd23ab5fc20e68eb4`).

The run reconstructed the same 660 × 660, 500 m EPSG:32649 grid with 281,981
valid terrain cells and 153,619 no-data cells. Six Copernicus GLO-30 tiles
were available; N16/E109, N17/E108 and N17/E109 remained unavailable. The
selected HydroRIVERS reference domain contained 459 unique grid cells.

All nine method graphs assigned all 281,981 valid cells to a terminal basin.
The table reports terminal counts, explicit boundary outlet counts, remaining
interior sinks, and basin-size order statistics. The reported median is the
upper middle order statistic for an even-sized distribution; p90 uses the
rounded index of 0.90 × (n − 1). These conventions are stated because the
distribution is extremely skewed.

| Method | Terminal basins | Outlets | Interior sinks | Largest basin (cells) | Upper median (cells) | Rounded-index p90 (cells) |
|---|---:|---:|---:|---:|---:|---:|
| Raw steepest-lower D8 | 170,442 | 728 | 169,714 | 521 | 1 | 1 |
| Least-cost breaching | 165,877 | 728 | 165,149 | 98,954 | 1 | 1 |
| Priority-Flood, full boundary | 728 | 728 | 0 | 249,461 | 1 | 163 |
| Priority-Flood, north edge only | 516 | 516 | 0 | 249,673 | 3 | 186 |
| Priority-Flood, south edge only | 212 | 212 | 0 | 281,770 | 1 | 1 |
| Priority-Flood, 25 m fill cap | 1,955 | 728 | 1,227 | 183,683 | 28 | 135 |
| Priority-Flood, 50 m fill cap | 1,433 | 728 | 705 | 201,078 | 20 | 147 |
| Priority-Flood, 100 m fill cap | 1,059 | 728 | 331 | 225,088 | 11 | 161 |
| Priority-Flood, 250 m fill cap | 837 | 728 | 109 | 230,737 | 1 | 172 |

Three observations follow from the graph partition, without assigning any
method a truth status:

1. **Unbounded Priority-Flood routes every valid cell to a boundary outlet
   and concentrates most of the domain in one basin.** Its largest basin is
   249,461 cells (62,365.25 km²), approximately 88.5% of valid cells.
   North-only and south-only outlet assumptions produce largest basins of
   249,673 and 281,770 cells respectively (62,418.25 and 70,442.5 km²).
2. **Bounded filling retains interior sinks but does not eliminate large
   basins.** The 25 m cap has 1,227 interior sinks and a largest basin of
   183,683 cells (45,920.75 km²); the 250 m cap has 109 interior sinks and
   a largest basin of 230,737 cells (57,684.25 km²). The increase in largest
   basin size as the cap rises is consistent with the existing contributing-
   area results.
3. **Raw D8 and breaching retain many terminal cells, mostly single-cell
   sinks, but still have large outlier basins.** Raw D8's largest basin is
   521 cells (130.25 km²), while breaching's is 98,954 cells (24,738.5 km²).
   Their upper median and rounded-index p90 are both one cell, showing that
   the large maximum is an extreme tail rather than a typical basin.

The partition totals provide a useful accounting invariant: every valid cell
is assigned once, and no-data cells are excluded. They also show why a single
maximum contributing-area statistic is insufficient: methods differ both in
the number of terminal basins and in the concentration of cell membership.
The large Priority-Flood basin remains a graph-topology outcome, not proof of
a real catchment. Raw D8 and breaching's numerous local sinks may likewise
reflect DSM surface artefacts, grid resolution, or single-flow routing
limitations rather than genuine hydrological basins.

The new metrics narrow the diagnosis of issue #111 by making basin mergers
and concentration directly measurable. They do not determine whether the
regional basin boundaries are physically correct. The incomplete DSM mosaic,
finite-domain truncation, no-data boundaries, DSM-versus-DTM limitations,
and the restricted HydroRIVERS reference window remain material. A second
complete terrain region or higher-quality bare-earth reference is still
required before selecting or validating a production drainage method.


## 21. Controlled finite-domain and no-data-edge experiments — 2 January 2027

The regional terrain mosaic is incomplete and has a finite 660 × 660 analysis
extent. To separate those limitations from conditioning behaviour, two
hand-checkable directed-graph experiments have been added to the synthetic
test suite. They use the basin-partition diagnostic and explicit valid-cell
masks; they do not use HydroRIVERS or claim to reproduce terrain hydraulics.

### 21.1 Upstream domain truncation

A 4 × 3 graph with one terminal outlet contains 12 valid cells in one basin.
Removing the upstream-most row and retaining the same local downstream
structure produces a 3 × 3 graph with 9 cells in one basin. The terminal
outlet remains the same relative feature, but the represented contributing
cell count falls by 25%.

This demonstrates a basic finite-domain accounting effect: an analysis window
cannot include upstream contributions outside its boundary. It does not
explain the regional Priority-Flood over-connection, because the regional
contributing-area algorithm counts only cells represented in the supplied
grid. It does show that basin size and apparent catchment completeness cannot
be compared across extents without tracking the contributing domain.

### 21.2 No-data barrier

A fully connected 3 × 3 graph routes all nine cells to one terminal outlet.
Removing the centre column from the valid-cell mask leaves two three-cell
components, each terminating independently. The number of terminal basins
therefore changes from one to two while the represented valid-cell count
falls from nine to six.

This demonstrates that no-data topology can split drainage graphs and alter
terminal-basin counts independently of the elevation-conditioning method.
It does not imply that every no-data edge creates a false basin: whether a
barrier is artificial depends on the source-data coverage and terrain outside
the missing cells.

### 21.3 Implications and next step

The tests establish two separate, deterministic sensitivities:

- finite-domain truncation removes upstream contributing cells from the
  represented basin even where the retained downstream graph is unchanged;
- a no-data barrier can split one connected drainage graph into multiple
  terminal basins.

These are accounting/topology demonstrations, not estimates of the magnitude
of either effect in the Copernicus regional experiment. The tests do not
change Priority-Flood, outlet defaults, breaching, or any production routing
selection.

The regional source still lacks three of the requested nine Copernicus tiles,
and the current DSM does not provide a bare-earth drainage surface. The next
empirical step remains a second complete terrain region or higher-quality
bare-earth elevation source with a documented extent and no-data mask. The
same raw-D8, Priority-Flood, bounded-fill, breaching, exact-link and
basin-partition diagnostics should then be run over matched domains. Until
that evidence exists, issue #111 remains open and no production routing
method or fill-depth default is selected.


## 22. Independent second-region diagnostic — Copernicus N16/E106

A second, geographically separate Copernicus GLO-30 tile was acquired and processed successfully on 2 January 2027. The reproducible run is [Actions run 53319323256](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53319323256); its retained JSON artifact is [second-region-hydrology-report, artifact 18474746656](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53319323256/artifacts/18474746656).

### 22.1 Source and comparison domain

- Elevation source: Copernicus GLO-30 Public DSM tile N16/E106, AWS Open Data.
- Source object SHA-256: `cff844ab6724ff91be1e1440f53901eaef3b608529e6c04e9fdc12dc574ed934`.
- Source raster: 3,600 × 3,600 float32, EPSG:4326, nominal one-arc-second spacing, EGM2008 vertical datum.
- Comparison grid: 200 × 200 cells, 500 m, EPSG:32648; 40,000 valid cells and zero no-data cells.
- Reference: HydroRIVERS v10 Asia; archive SHA-256 `29780b0a75f90024f22e7e2029e5e3045f7325cda0528db65c5cc4c864b98525`; 8,146 rasterised in-domain reference cells.
- All methods use the same elevation grid, valid-cell mask, HydroRIVERS cells and 500 m symmetric nearest-cell tolerance. D8 contributing-area thresholds are 1 and 10 km².

This is a separate one-degree tile and smaller spatial domain than the earlier 660 × 660 regional experiment. It is a second-region diagnostic, not a like-for-like replication of the earlier domain.

### 22.2 Basin topology and contributing area

| Method | Terminal basins | Boundary outlets | Interior sinks | Largest basin (cells) | Maximum contributing area (km²) |
|---|---:|---:|---:|---:|---:|
| Raw D8 | 1,490 | 796 | 694 | 351 | 87.75 |
| Priority-Flood, 25 m | 986 | 796 | 190 | 4,932 | 1,233.00 |
| Priority-Flood, 250 m | 796 | 796 | 0 | 15,089 | 3,772.25 |
| Priority-Flood, unbounded | 796 | 796 | 0 | 15,089 | 3,772.25 |

The 250 m and unbounded results are identical because the largest fill depth required in this domain is only 68.326 m. The 25 m cap retains 190 interior sinks and limits the maximum basin size, but still increases the largest contributing area to 1,233 km² from 87.75 km² under raw D8.

### 22.3 Candidate and reference proximity diagnostics

At the 10 km² threshold:

| Method | Candidate cells | Maximum area (km²) | Reference coverage | Candidate coverage |
|---|---:|---:|---:|---:|
| Raw D8 | 1,571 | 87.75 | 14.12% | 49.08% |
| Priority-Flood, 25 m | 3,027 | 1,233.00 | 23.40% | 47.41% |
| Priority-Flood, 250 m | 3,583 | 3,772.25 | 26.90% | 47.20% |
| Priority-Flood, unbounded | 3,583 | 3,772.25 | 26.90% | 47.20% |

At the 1 km² threshold, candidate counts are 11,373 (raw D8), 12,329 (25 m) and 12,882 (250 m/unbounded). Reference coverage is 69.08%, 70.75% and 71.74%, respectively; candidate coverage is 46.07%, 46.19% and 46.16%.

The broad pattern therefore appears in this second tile too: Priority-Flood reduces the number of terminal sinks, concentrates contributing area into larger basins and increases the number of candidate cells at the 10 km² threshold. A 25 m cap moderates, but does not remove, this expansion. The magnitude is far smaller than in the earlier incomplete 660 × 660 mosaic, which reinforces that domain, terrain and mask characteristics materially affect the result.

### 22.4 Interpretation and limits

- This independent tile supports the conclusion that the observed Priority-Flood network expansion is not unique to the original N16/E108-centred regional mosaic.
- It does not establish that raw D8 is hydrologically correct or that Priority-Flood is inherently wrong. Raw D8's larger number of sinks may reflect genuine depressions, DSM artefacts, resolution effects or unconditioned terrain.
- The 25 m cap changes both basin topology and contributing area; the 250 m and unbounded cases coincide here because the actual maximum fill requirement is below 250 m.
- HydroRIVERS is a derived reference network, not ground truth. The proximity fractions are not precision/recall, flow-direction agreement, validated catchment boundaries or hydrological accuracy.
- The 500 m analysis grid is resampled from a 30 m DSM and does not resolve channel-scale terrain. The second domain is only 100 × 100 km, compared with the earlier 330 × 330 km grid.
- This run did not test least-cost breaching, alternative D8 tie-breaking, a bare-earth DTM, or a matched-resolution multi-region sensitivity experiment.

No production routing method or fill-depth default is selected. Issue #111 remains open for the remaining source-quality, domain and method-separation diagnostics.


## 23. Boundary-outlet placement sensitivity — reproducible second-region experiment

The second-region workflow now holds the N16/E106 elevation grid, valid-cell mask, D8 neighbourhood and 25 m fill-depth cap constant while varying only the selected outer-boundary outlet mask. It evaluates five masks: all valid boundary cells (the existing default), and each of the north, east, south and west edges separately.

For each mask the workflow records selected outlet count, terminal-basin count, interior-sink count, largest basin size, maximum contributing area, number of candidate cells at the 10 km² threshold, filled-cell count and maximum fill depth. The comparison is intended to isolate sensitivity to the artificial analysis-window outlet convention; it is not a claim that any one edge is a physically correct downstream boundary.

The workflow retains the same source checksum, 200 × 200 EPSG:32648 grid and HydroRIVERS reference as Section 22. HydroRIVERS is not used to select the outlet masks and remains a derived reference rather than ground truth.

The experiment completed successfully in [Actions run 53320253272](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53320253272). The retained report is [artifact 18474568869](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53320253272/artifacts/18474568869), SHA-256 `731a49655dc63f3bda6bc5f81644f8cf8b609964a32f5d61128addc2c2806b8e`. It used the same N16/E106 terrain source and 40,000-cell comparison grid described in Section 22.

### 23.1 Results at a 25 m fill-depth cap

| Outlet mask | Selected boundary outlets | Terminal basins | Interior sinks | Largest basin (cells) | Maximum contributing area (km²) | 10 km² candidate cells |
|---|---:|---:|---:|---:|---:|---:|
| All boundary edges | 796 | 986 | 190 | 4,932 | 1,233.00 | 3,027 |
| North edge only | 200 | 914 | 714 | 1,118 | 279.50 | 1,695 |
| East edge only | 200 | 834 | 634 | 1,523 | 380.75 | 1,934 |
| South edge only | 200 | 907 | 707 | 1,108 | 277.00 | 1,693 |
| West edge only | 200 | 563 | 363 | 4,932 | 1,233.00 | 2,661 |

The maximum fill depths remained below the configured 25 m cap in all cases (24.84–25.00 m). Filled-cell counts differed: 3,683 for all edges, 532 north, 835 east, 360 south and 2,965 west. The baseline all-edge row reproduces the 25 m Priority-Flood result in Section 22.

### 23.2 Interpretation

Outlet placement has a large effect on the graph metrics in this finite domain even though the terrain, valid-cell mask, D8 neighbourhood and fill-depth cap are unchanged. Across the four single-edge stress cases, maximum contributing area ranges from 277 to 1,233 km² and 10 km² candidate counts from 1,693 to 2,661. The all-edge baseline produces 1,233 km² and 3,027 candidates. The west-edge case retains the same largest basin and maximum area as the all-edge baseline despite having only 200 selected boundary outlets rather than 796.

This is direct evidence that the chosen outlet boundary convention can materially change contributing-area concentration and terminal-basin topology. It does not establish that the west edge is a correct physical outlet boundary, that the all-edge default is wrong, or that outlet placement alone explains the regional Priority-Flood expansion. The single-edge masks are deliberately extreme sensitivity tests, not proposed production configurations. Real catchments may cross several sides of a cropped analysis window, and the correct downstream boundary requires terrain and drainage context beyond that window.

The experiment narrows issue #111: outlet semantics must be treated as a major confounder in regional method comparisons, not as a fixed neutral assumption. The next empirical step is to extend outlet-context analysis to a larger, more complete terrain domain and compare with independently defensible catchment outlets or observed drainage. A matched bare-earth DTM and the same-domain breaching comparison remain outstanding.

No production routing method, outlet default or fill-depth default is selected.


## 24. Matched second-region least-cost breaching comparison — completed

The next controlled comparison extends the complete N16/E106 single-tile experiment rather than combining results from different terrain domains. The existing second-region workflow already evaluates raw steepest-lower D8, Priority-Flood with 25 m and 250 m fill caps, unbounded Priority-Flood, and five boundary-outlet masks. This increment adds the existing experimental least-cost breaching implementation to that same 200 × 200, 500 m EPSG:32648 grid and the same valid-cell mask.

### 24.1 Controlled comparison

The added breaching run uses the same resampled Copernicus GLO-30 DSM and is compared with the existing methods using:

- terminal-basin, explicit boundary-outlet and interior-sink counts;
- largest basin size;
- contributing-area candidate counts and maximum contributing area at the existing 1 and 10 km² thresholds;
- HydroRIVERS nearest-cell proximity at the same 500 m tolerance;
- exact downstream-link changes relative to raw D8;
- number of original sink plateaus, breached paths and modified cells;
- maximum cut depth, geometric cut volume and search-visited cell count.

The breaching path cost remains cumulative positive elevation gain on the original terrain. It is a transparent least-cost path heuristic, not calibrated erosion, sediment transport or geomorphic channel formation. Path geometry is not retained in the benchmark report to avoid unnecessary memory use; the summary diagnostics remain available.

### 24.2 Interpretation safeguards

This comparison holds the raster domain, terrain, no-data mask, grid resolution and HydroRIVERS reference constant across methods. It therefore provides a more direct method comparison than comparing the original 660 × 660 mosaic with the N16/E106 tile. It does not make the two geographic domains interchangeable.

HydroRIVERS remains a derived reference product, not ground truth. Nearest-cell proximity remains diagnostic only and must not be described as hydrological accuracy, precision/recall, observed flow-direction agreement or validated catchment performance. Copernicus GLO-30 remains a DSM rather than a bare-earth DTM. The single-tile domain may still truncate upstream catchments at its edges.

No production routing behaviour, outlet convention, Priority-Flood fill-depth default or breaching default is changed. The experiment is intended to compare graph topology and numerical trade-offs only.

### 24.3 Verification status

The reproducible workflow completed successfully on 2 January 2027 on branch `v3.0.8-drainage-comparison-followup`: [Actions run 53321174640](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53321174640), artifact [second-region-hydrology-report, ID 18475620432](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53321174640/artifacts/18475620432). Artifact SHA-256: `21663e0db9d6631f4fb79976c1e830c95a67234eb03c425eda64d44b235f0f0e`.

The source tile and reference archive checksums match the previous N16/E106 experiment. The same 40,000-cell, 200 × 200, 500 m grid was used for every method, with zero no-data cells and 8,146 mapped HydroRIVERS reference cells.

At the 10 km² contributing-area threshold:

| Method | Terminal basins | Interior sinks | Largest basin (cells) | Maximum area (km²) | Candidates | Reference proximity |
|---|---:|---:|---:|---:|---:|---:|
| Raw D8 | 1,490 | 694 | 351 | 87.75 | 1,571 | 14.12% |
| Priority-Flood, 25 m | 986 | 190 | 4,932 | 1,233.00 | 3,027 | 23.40% |
| Priority-Flood, 250 m/unbounded | 796 | 0 | 15,089 | 3,772.25 | 3,583 | 26.90% |
| Least-cost breaching | 796 | 0 | 9,398 | 2,349.50 | 3,593 | 26.59% |

At the 1 km² threshold, candidate counts were 11,373 (raw D8), 12,329 (25 m Priority-Flood), 12,882 (250 m/unbounded Priority-Flood) and 12,024 (least-cost breaching). The method-to-raw-D8 downstream-link changes were 0, 3,863, 5,099 and 3,969 respectively.

The breaching run found 694 original sink plateaus and breached 694 paths, modifying 2,197 cells. Maximum cut depth was 172.609 m and total geometric cut volume was 7,185,558,289.62 m³. The reverse search visited all 40,000 valid cells. Paths were not retained in memory. These cut metrics expose the scale of the heuristic intervention; they are not estimates of actual erosion or material removal.

The matched-domain result is a useful refinement, not a winner-selection exercise. Breaching reduces the maximum contributing area and largest basin relative to 250 m/unbounded Priority-Flood, but both remain much larger than raw D8. Relative to the 25 m cap, breaching produces a smaller largest basin and higher maximum area/candidate count. Its HydroRIVERS reference proximity is close to the 250 m Priority-Flood value and higher than the 25 m result, but proximity remains a derived-reference diagnostic, not accuracy. The different candidate and basin metrics show that the apparent trade-off depends on the chosen diagnostic.

The results therefore do not establish a preferred method. Least-cost breaching is an experimental cumulative-uphill-cost heuristic; its substantial cut depths/volume require particular caution. Raw D8's lower maximum area does not establish correctness, because its 694 interior sinks may include DSM artefacts or genuine depressions. HydroRIVERS remains a derived reference rather than ground truth, and the source remains a 30 m DSM resampled to 500 m.

The empirical comparison is complete and reproducible. No production routing behaviour, outlet convention, Priority-Flood fill-depth default or breaching default is changed.

Issue #111 remains open. Further work on complete multi-tile terrain, defensible physical outlet selection and higher-quality bare-earth elevation data remains necessary before any production routing recommendation.


## 25. Candidate terrain-source review: FABDEM V1-2

A potentially useful next terrain-source sensitivity dataset has been identified: **FABDEM V1-2 (Forest And Buildings removed Copernicus DEM)**, published by the University of Bristol. The publisher describes it as a global, approximately 1-arc-second elevation product applying corrections to Copernicus GLO-30 to reduce building and tree-height biases. It is a candidate surface-object-corrected elevation model for comparison with the original GLO-30 DSM; it must not be described as surveyed bare-earth truth.

- Publisher dataset record: [University of Bristol — FABDEM V1-2](https://research-information.bris.ac.uk/en/datasets/fabdem-v1-2/).
- Dataset DOI: [10.5523/bris.s5hqmjcdj8yo2ibzi9b4ew3sn](https://doi.org/10.5523/bris.s5hqmjcdj8yo2ibzi9b4ew3sn).
- Peer-reviewed methods paper: [Hawker et al. (2022), A 30 m global map of elevation with forests and buildings removed](https://doi.org/10.1088/1748-9326/ac4d4f).

### 25.1 Scientific suitability

FABDEM is relevant because the current Copernicus input is a DSM and vegetation/building elevations may affect local sinks, saddles and flow paths. A matched-grid comparison could test whether the drainage graph and conditioning-method trade-offs are sensitive to this correction. However:

- FABDEM is derived from Copernicus GLO-30, so it is not an independent elevation measurement and cannot independently validate the Copernicus surface.
- The product applies model-based corrections and processing; residual artefacts and terrain-specific uncertainty remain possible.
- Its nominal 30 m source spacing does not mean that the current 500 m comparison grid resolves channel-scale terrain.
- A FABDEM comparison would be a terrain-source sensitivity experiment, not a substitute for field-surveyed bare-earth DTM or observed catchment boundaries.

### 25.2 Licensing and disposition

The University of Bristol V1-2 dataset record identifies **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA 4.0)**. This is a non-commercial, share-alike data licence and must not be silently treated as equivalent to the repository's Apache-2.0 software licence.

No FABDEM data has been downloaded, committed, redistributed or incorporated into the simulator in this increment. No project-wide geospatial licence exception or approval is made here. Before using or publishing derived FABDEM data, the project must establish that the intended research and any subsequent distribution comply with the applicable dataset licence; any commercial-use requirement needs separate permission or a different data source.

**Disposition:** retain FABDEM V1-2 as a scientifically relevant candidate for a later, licence-aware terrain-source sensitivity experiment. Do not label it ground truth, do not add it as a mandatory dependency, and do not change the current GLO-30 workflow until data-use and redistribution constraints have been resolved.


## 26. Independently mapped coastal outlet sensitivity — completed

The existing Natural Earth coastal-outlet workflow is included in this consolidated investigation branch so that outlet assumptions are not limited to arbitrary raster-edge masks. It uses the independently supplied Natural Earth 1:10m ocean polygon layer to derive land-side cells adjacent to mapped ocean, then compares Priority-Flood with the default raster-boundary outlets against Priority-Flood with the additional coastal outlet cells.

This is a different geographic experiment from the N16/E106 single-tile matched-method comparison. It uses the existing 660 × 660, 500 m regional terrain workflow around N16/E108 and records source tile checksums, the Natural Earth source checksum, outlet counts, fill-depth summaries, contributing-area diagnostics and exact downstream-link/network changes.

The ocean mask is an explicit ocean-only input. It does not infer inland lakes, estuaries, tidal connectivity, river mouths, local shoreline detail or coastal hydraulic boundary conditions. Natural Earth 1:10m coastlines are cartographically generalised and are not a surveyed shoreline. The resulting coastal-adjacent cells are a more interpretable outlet hypothesis than treating every raster edge as a physical outlet, but they are not automatically validated catchment outlets.

The workflow completed successfully on 2 January 2027: [Actions run 53321315566](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53321315566), artifact [coastal-outlet-mask-report, ID 18475606287](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53321315566/artifacts/18475606287). Artifact SHA-256: `c66cb7b65c800a471f667d450cb3d447daaed3263d39d367e60ad715875c2370`.

The comparison grid contains 281,981 valid cells and 153,619 no-data cells. Six Copernicus tiles were available in the requested 3 × 3 area; the mosaic checksum is `c4b6104035f6c232e2262f780dd2b9f7dfc07b15e97bebc50ba18a7d3d62663e`. Natural Earth 1:10m ocean data checksum is `db626fcd5d50b096b156c78a2cc95011b39f32a61b4e47d147e3f7a77b8b2719`. The derived mask produced 1,608 land-side ocean-adjacent outlet cells.

### 26.1 Measured result

| Diagnostic | Raster-boundary baseline | Additional Natural Earth coastal outlets |
|---|---:|---:|
| Total outlet cells | 728 | 2,335 |
| Filled cells | 17,914 | 16,600 |
| Maximum fill depth | 838.379 m | 838.379 m |
| Maximum contributing area | 62,365.25 km² | 10,824.75 km² |
| Downstream edges | 281,253 | 279,646 |

The coastal mask changed 1,483 downstream links; 278,163 shared link sources retained the same immediate downstream cell. Exact link agreement was 99.4697% and edge-set Jaccard was 98.3826%. No previously disconnected source cells became connected; the baseline graph already assigned the valid cells.

Thresholded channel-candidate set Jaccard values were:

| Minimum contributing area | Baseline candidates | Coastal-mask candidates | Jaccard |
|---|---:|---:|---:|
| 1 km² | 199,938 | 199,506 | 99.4308% |
| 10 km² | 126,968 | 126,589 | 99.3467% |
| 50 km² | 7,169 | 6,713 | 91.2648% |
| 100 km² | 4,911 | 4,351 | 85.6856% |

### 26.2 Interpretation

The independently mapped ocean mask materially changes the maximum contributing area and outlet count, while leaving most immediate downstream links and the 1/10 km² candidate sets unchanged. The largest basin/contributing-area statistic is therefore highly sensitive to outlet convention, even when the broad candidate network at lower thresholds is nearly unchanged. Higher contributing-area thresholds show greater candidate-set sensitivity.

This is stronger evidence that arbitrary raster-boundary outlet seeding can dominate some basin metrics. It still does not prove that the Natural Earth-derived cells are the correct physical outlets: the coastline is generalised, the grid includes no-data gaps, and ocean adjacency does not establish river-mouth connectivity, tidal conditions or local hydrological catchments. The unchanged maximum fill depth also shows that this outlet change does not remove the deepest terrain depression/fill requirement.

No outlet convention is selected as a production default. The experiment is a sensitivity diagnostic, not calibrated hydrology or coastal inundation validation. Issue #111 remains open for higher-quality terrain, complete upstream context, and independent catchment/outlet evidence.
