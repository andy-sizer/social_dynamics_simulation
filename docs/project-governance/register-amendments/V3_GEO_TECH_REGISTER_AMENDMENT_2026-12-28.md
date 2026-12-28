# V3-DOC-007 Register Amendment — Geography Technology Evaluation

**Date:** 28 December 2026  
**Status:** Document-control amendment; proposed technical evaluation only  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-TECH-001 | V3 Geography — Python Technology Evaluation and Stage A Recommendation | `V3/doc/02 Preparatory Design/V3_GEOGRAPHY_PYTHON_TECHNOLOGY_EVALUATION_001.md` | Version 0.1; proposed dependency evaluation; not a dependency approval or implementation authorisation |

## Scope

The note evaluates Rasterio, NumPy, Shapely, pyproj, Pyogrio, optional GeoPandas, GDAL/OGR and an SDS-owned river-network contract for the Stage A geography vertical slice.

## Status and controls

- Candidate stack only; exact versions and dependency locks remain unresolved.
- Repository Python baseline, CI compatibility, clean-install behaviour, supported platforms and licences must be checked before approval.
- Third-party GIS objects must remain behind adapters; SDS owns its canonical world schema and public contracts.
- A compatibility spike is the proposed next evidence-gathering step, subject to repository branch/release reconciliation and user approval before implementation.
- This note does not alter V1/V2 or authorise code changes.