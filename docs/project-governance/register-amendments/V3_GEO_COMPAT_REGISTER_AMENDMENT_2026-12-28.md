# V3-DOC-007 Register Amendment — Geography Compatibility Spike

**Date:** 28 December 2026  
**Status:** Document-control amendment; preliminary compatibility evidence recorded  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-COMPAT-001 | V3 Geography — Python Geospatial Compatibility Spike Report | `V3/doc/02 Preparatory Design/V3_GEOGRAPHY_COMPATIBILITY_SPIKE_REPORT_001.md` | Version 0.1; successful Linux/Python 3.13 compatibility run recorded; final diagnostic-output rerun pending |

## Findings recorded

- Candidate packages installed together under CPython 3.13.18 on the current Ubuntu GitHub Actions runner: NumPy 2.5.5, Rasterio 1.5.2, Shapely 2.2.0, pyproj 3.8.0, Pyogrio 0.13.0 and GeoPandas 1.2.1.
- The verified commit `cac7c6b3c4a38c84f395f9ce279fa18d67d42ff6` passed Python CI and Python Code Quality; 1,138 tests passed, with 100% line and branch coverage for the existing coverage target, and compile checks passed.
- Temporary raster, vector, geometry and CRS control-point tests passed together.
- The Da Nang control point uses UTM zone 49N (EPSG:32649); the earlier zone 48N assumption was corrected.
- A later diagnostic-only commit was added to emit native GDAL, GEOS and PROJ runtime versions; final verification on that commit remains pending.

## Controls and open checks

- Observed package versions are not approved permanent pins.
- GeoPandas was included to exercise the GeoDataFrame vector-I/O API; it remains optional in the proposed architecture.
- Only the current Ubuntu/Python 3.13 CI environment has been tested.
- Package/transitive licence review, supported-platform decision, native runtime-version review and realistic-data/performance checks remain outstanding.
- No dependency approval, canonical schema freeze, Stage A implementation authorisation, merge, release or tag is created by this amendment.
- No changes were made to `main`, V3.0.4, V1 or V2.

## Required follow-through

- Add V3-GEO-COMPAT-001 to the next consolidated V3-DOC-007 master inventory.
- Link this amendment and the report from the authoritative V3 decision/document records.
- Update the report with the final native runtime-version output after the latest diagnostic commit passes.
- Keep exact dependency pins and platform support open until the remaining reviews are completed.