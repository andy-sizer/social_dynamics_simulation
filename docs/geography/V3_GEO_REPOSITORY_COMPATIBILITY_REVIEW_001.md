# V3 Geography — Repository Compatibility Review

**Document ID:** V3-GEO-REPO-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Read-only repository inspection; compatibility spike not yet run  
**Project:** Social Dynamics Simulation  
**Repository inspected:** `andy-sizer/social_dynamics_simulation`

## 1. Purpose

Record the repository facts relevant to selecting a minimal Python geospatial stack for the Stage A geography prototype. This is a read-only inspection of repository metadata and configuration. No GitHub files, branches, dependencies or workflows were changed.

## 2. Findings

| Area | Observed repository state | Consequence |
|---|---|---|
| Default branch | `main` | Mainline is distinct from the V3 development branch |
| Current V3 branch discovered | `v3.0.4` | Any later implementation must reconcile with this branch and its release scope |
| Python CI runtime | Python `3.13` in `.github/workflows/python-ci.yml` | Candidate dependencies must install and test under Python 3.13 |
| Ruff target | `py313` in root `pyproject.toml` | Consistent with CI's Python 3.13 target |
| Current Python requirements | `numpy`, `pandas`, `matplotlib`, `scipy`, `pytest`, `pytest-cov`, `hypothesis`; no geospatial packages listed | Rasterio, Shapely, pyproj and Pyogrio would be new dependencies |
| Dependency pinning | Requirements entries are unpinned | A compatibility spike should determine exact compatible versions and then propose controlled pins/lock strategy |
| Python source root | Ruff config points to `implementations/python/src` | New spatial modules should follow existing repository layout and module/API conventions |
| CI testing | Python workflow installs `implementations/python/requirements.txt`, runs pytest and coverage, and compiles source/tests | Geospatial dependency installation and tests must be integrated into this existing path or a clearly justified dedicated workflow |

The inspected requirements file was read from both `main` and `v3.0.4`; its content and blob SHA were identical at inspection time. The repository is configured for Python 3.13 in its primary Python CI workflow.

## 3. Compatibility implications

1. Rasterio 1.5+ advertises Python >=3.12, NumPy >=2 and GDAL >=3.8; on the face of published metadata this is compatible with the repository's Python 3.13 target, but the current unpinned NumPy requirement means a clean resolver/install test is still required.
2. Shapely, pyproj and Pyogrio are not currently declared dependencies. Their addition should be tested together, not as isolated package installs, because native GEOS/PROJ/GDAL components and binary wheels interact.
3. The existing requirements file does not pin versions. The project should decide whether to introduce exact pins, a constraints file or a lockfile as part of the compatibility spike, following existing repository governance rather than adding an ad hoc second dependency system.
4. The workflow currently uses `ubuntu-latest`; that does not establish successful installation on Android, Windows, macOS or other user environments. The supported deployment/platform matrix must be clarified before making portability claims.
5. No GIS dependency should enter the scientific core's public API. The new packages should remain in a spatial adapter/dependency layer.

## 4. Proposed compatibility spike

On a scoped development branch after explicit implementation approval:

1. Create a clean Python 3.13 environment matching CI.
2. Install candidate Rasterio, NumPy, Shapely, pyproj and Pyogrio versions together.
3. Run import/version diagnostics and verify the linked GDAL, GEOS and PROJ runtime versions.
4. Read and write a small test GeoTIFF and a representative vector dataset.
5. Reproject known control points and verify axis order and numerical tolerances.
6. Validate simple point/line/polygon operations in a projected local coordinate system.
7. Run the existing test suite unchanged, then add focused adapter tests.
8. Record clean-install reproducibility, platform limitations, package licences and dependency tree.
9. Only then propose exact dependency pins and an implementation plan.

## 5. Recommendation

The proposed Stage A candidate stack remains viable for investigation under Python 3.13: NumPy + Rasterio for raster handling, Shapely for planar vector geometry, pyproj for coordinate transformations, and Pyogrio for one vector import path. Keep GeoPandas optional and the river network SDS-owned.

The compatibility spike is the next technical action. This review does not authorise it to be committed to the repository, does not authorise a branch or PR, and does not select the V3.0.4 scientific scope. The current V3 branch/release boundary and API contracts must be reconciled before any code work.

## 6. Inspection references

- Repository: https://github.com/andy-sizer/social_dynamics_simulation
- Root Python tooling: https://github.com/andy-sizer/social_dynamics_simulation/blob/main/pyproject.toml
- Python CI: https://github.com/andy-sizer/social_dynamics_simulation/blob/v3.0.4/.github/workflows/python-ci.yml
- Python requirements: https://github.com/andy-sizer/social_dynamics_simulation/blob/v3.0.4/implementations/python/requirements.txt

---

**Change boundary:** Read-only repository inspection only. No source, branch, workflow, dependency file, release or tag was changed.

## 7. Subsequent status qualification — 28 December 2026

This document records the repository state before the compatibility spike was run. Its statement that the spike was the next technical action is a historical status, not a current instruction. The spike and its final CI results are recorded in `V3_GEOGRAPHY_COMPATIBILITY_SPIKE_REPORT_001.md` and `V3_GEOGRAPHY_COMPATIBILITY_SPIKE_RESULTS_ADDENDUM_001.md`. Subsequent PR integration status and the remaining approval boundaries are recorded in the results addendum. This repository review does not authorise dependency pins or Stage A implementation.
