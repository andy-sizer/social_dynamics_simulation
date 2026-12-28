# V3 Geography — Compatibility Spike Results Addendum

**Document ID:** V3-GEO-COMPAT-RESULTS-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Final CI verification completed successfully on the spike branch  
**Supersedes:** The “final diagnostic-output rerun pending” status in V3-GEO-COMPAT-001

## 1. Final verification

Final branch head: `31894f321822d17c2510007fa311a1de9cb0be61`

- Python CI run `52218663711`: passed.
- Python Code Quality run `52218663720`: passed.
- 1,138 tests passed in 50.40 seconds.
- 100.00% line coverage and 100.00% branch coverage for the repository's existing coverage target.
- Python source and tests compiled successfully.
- One intentional `UserWarning` reports the loaded native GIS runtime versions; it is diagnostic output, not a test failure.

## 2. Actual native runtime versions

The final CI diagnostic reported:

| Component | Package/runtime version |
|---|---:|
| Rasterio | 1.5.2 |
| GDAL loaded by Rasterio | 3.12.2 |
| Pyogrio | 0.13.0 |
| GDAL loaded by Pyogrio | 3.12.4 |
| Shapely GEOS | 3.14.1 |
| PROJ | 9.8.1 |

Rasterio and Pyogrio are using different GDAL runtime versions in their respective wheels. Their raster/vector operations passed the focused integration tests in this Linux CI environment. This observation must be considered in adapter boundaries, deployment packaging and future cross-platform testing; it is not by itself evidence of a runtime conflict.

## 3. Interpretation

The combined candidate stack is compatible with the current Ubuntu 26.04 / CPython 3.13.18 CI environment for the operations tested. The raster and vector file round-trips, projected geometry operations and explicit-axis-order CRS transformation all pass.

The result does not approve permanent dependency versions or establish portability to Windows, macOS, other Linux distributions, Android or end-user environments. Package and transitive licence review, a supported-platform decision, realistic-data tests and performance measurements remain open.

## 4. GitHub review status

A review-ready pull request was opened:

- PR #82: https://github.com/andy-sizer/social_dynamics_simulation/pull/82
- Base: `v3.0.4`
- Head: `v3.0.4-geospatial-compatibility-spike`
- Final head commit: `31894f321822d17c2510007fa311a1de9cb0be61`
- State: open and unmerged.

The PR records the successful checks and the outstanding limitations. No source changes have been merged into `v3.0.4` or `main`; no release or tag was created. V1 and V2 remain untouched.

## 5. Remaining decisions

1. Review PR #82; do not merge it automatically.
2. Complete package and transitive dependency licence review.
3. Decide the supported platform matrix and how native GDAL/GEOS/PROJ libraries will be managed.
4. Decide whether GeoPandas remains an optional extra rather than a core requirement.
5. Only then propose permanent pins/constraints and proceed to a separately scoped Stage A geography implementation.

This addendum records test evidence only. It does not freeze the geography architecture or canonical schema, approve GIS dependencies, or authorise the Stage A implementation.

## 6. Subsequent PR integration status — 28 December 2026

The PR and branch status in the original Sections 3–5 is a historical snapshot from before integration. A later GitHub status check confirms:

- PR #82 merged into `v3.0.4` at `2026-12-28T03:48:49Z`.
- PR #83 merged into `v3.0.4` at `2026-12-28T04:36:53Z`.
- PR #85 merged into `v3.0.4-geospatial-binary-licence-audit-workflow` at `2026-12-28T04:56:40Z`.
- PR #84 merged into `v3.0.4` at `2026-12-28T05:02:03Z`.

Accordingly, the earlier statement that PR #82 was open and unmerged is superseded. The merged PRs do not constitute final geospatial licence clearance, do not make candidate package versions production pins, and do not authorise the Stage A geography implementation. The manual native/transitive dependency licence review and remaining platform/runtime decisions retain their separately recorded status.
