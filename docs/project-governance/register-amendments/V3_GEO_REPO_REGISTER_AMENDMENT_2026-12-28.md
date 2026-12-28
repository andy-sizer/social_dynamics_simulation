# V3-DOC-007 Register Amendment — Geography Repository Compatibility Review

**Date:** 28 December 2026  
**Status:** Read-only inspection record; proposed next action only  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-REPO-001 | V3 Geography — Repository Compatibility Review | `V3/doc/02 Preparatory Design/V3_GEO_REPOSITORY_COMPATIBILITY_REVIEW_001.md` | Version 0.1; read-only repository inspection; compatibility spike not yet run |

## Findings captured

- Repository default branch is `main`; a `v3.0.4` branch exists.
- Python CI and Ruff target Python 3.13.
- Current Python requirements include NumPy and scientific/test packages but no geospatial packages; requirements are unpinned.
- Rasterio, Shapely, pyproj and Pyogrio would be new dependencies and require a clean combined install/test spike.

## Controls

No source, branch, workflow, dependency file, release or tag was changed. The proposed compatibility spike remains subject to explicit implementation approval and reconciliation with the current V3 branch/release boundary and API contracts. This amendment does not alter V1/V2 or authorise code changes.