# V3-DOC-007 Register Amendment — Final Geography Compatibility Spike Results

**Date:** 28 December 2026  
**Status:** Document-control amendment; final CI evidence recorded  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-COMPAT-RESULTS-001 | V3 Geography — Compatibility Spike Results Addendum | `V3/doc/02 Preparatory Design/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_RESULTS_ADDENDUM_001.md` | Version 0.1; final Python CI and Python Code Quality passed on final spike branch head |

## Final evidence recorded

- Final head: `31894f321822d17c2510007fa311a1de9cb0be61`.
- Python CI run `52218663711` and Python Code Quality run `52218663720` passed.
- 1,138 tests passed; 100.00% line and branch coverage for the existing coverage target; compile checks passed.
- Runtime versions: Rasterio 1.5.2 / GDAL 3.12.2; Pyogrio 0.13.0 / GDAL 3.12.4; GEOS 3.14.1; PROJ 9.8.1.
- The separate GDAL versions used by the Rasterio and Pyogrio wheels were observed; tested operations passed in the current Ubuntu/Python CI environment.

## GitHub review record

- PR #82: `https://github.com/andy-sizer/social_dynamics_simulation/pull/82`
- Base: `v3.0.4`; head: `v3.0.4-geospatial-compatibility-spike`.
- Open and unmerged. No mainline or V3.0.4 source changes, release or tag.
- No V1/V2 changes.

## Controls and remaining work

Observed package versions are not approved permanent pins. Licence review, supported-platform decision, native-library packaging review, realistic-data testing and performance tests remain open. GeoPandas remains optional in the proposed architecture. This spike does not approve permanent dependencies, freeze the canonical schema or authorise Stage A implementation.

## Required follow-through

- Add V3-GEO-COMPAT-RESULTS-001 to the next consolidated V3-DOC-007 master inventory.
- Link PR #82 and the results addendum from the authoritative V3 decision/document records.
- Keep dependency approval and Stage A implementation as separate decisions.