# V3 Geography — Python Geospatial Compatibility Spike Report

**Document ID:** V3-GEO-COMPAT-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Successful Linux/Python 3.13 compatibility run; final diagnostic-output rerun pending  
**Project:** Social Dynamics Simulation  
**Repository:** `andy-sizer/social_dynamics_simulation`  
**Branch:** `v3.0.4-geospatial-compatibility-spike`

## 1. Purpose and boundary

This report records an isolated compatibility experiment for the candidate Stage A geography stack. It does not approve permanent dependencies, freeze versions, change the canonical world schema, authorise geography implementation, or alter V1/V2. All source changes are confined to the named development branch. No merge, release or tag has been made.

## 2. Environment and resolved candidate versions

The existing GitHub Actions Python CI environment was used:

- Ubuntu 26.04 hosted runner
- CPython 3.13.18
- NumPy 2.5.5
- Rasterio 1.5.2
- Shapely 2.2.0
- pyproj 3.8.0
- Pyogrio 0.13.0
- GeoPandas 1.2.1

These are observed resolver results for this spike, not approved version pins. GeoPandas was included because the vector round-trip test uses the GeoDataFrame convenience API; its inclusion in this experiment does not make it a required canonical SDS dependency.

## 3. Compatibility checks

The temporary tests exercise:

1. Import and availability of the candidate GIS stack and native-library version attributes.
2. Rasterio in-memory GeoTIFF write/read, preserving raster values, CRS and affine transform.
3. Pyogrio GeoPackage vector write/read with a line (river), polygon (lake) and point (site), preserving attributes, geometry types and CRS.
4. Shapely projected planar line length, polygon area and point containment.
5. PyProj EPSG:4326 to projected CRS transformation with `always_xy=True`, plus an inverse transformation tolerance check using a Da Nang-area control point.

The Da Nang control point at longitude 108.2022°, latitude 16.0544° falls in UTM zone 49N for this test; EPSG:32649 is used. An initial zone 48N test expectation was incorrect and was corrected. The test explicitly guards against accidental axis-order reversal.

## 4. Results

On commit `cac7c6b3c4a38c84f395f9ce279fa18d67d42ff6`:

- Python CI passed: workflow run `52218485140`.
- Python Code Quality passed: workflow run `52218485131`.
- 1,138 tests passed in 34.36 seconds.
- Existing coverage target remained at 100.00% line coverage and 100.00% branch coverage.
- Python source and tests compiled successfully.
- GeoTIFF and GeoPackage round-trips, geometry operations and CRS control-point checks passed together.

The temporary test suite initially exposed two defects in the diagnostic itself: it called a nonexistent `pyogrio.get_gdal_version()` function and assumed an inappropriate UTM zone for the Da Nang control point. Pyogrio's documented `__gdal_version__` attribute is now used. The subsequent round-trip assertions were aligned to EPSG:32649.

A further diagnostic-only commit `31894f321822d17c2510007fa311a1de9cb0be61` was added to emit the actual Rasterio/GDAL, Pyogrio/GDAL, GEOS and PROJ runtime versions in CI logs. Its final CI run is pending at the time of this report. The previous commit is fully green; do not describe the latest branch head as fully green until the diagnostic rerun completes.

## 5. Interpretation and limitations

The candidate stack installs together and its core raster, vector, geometry and CRS operations work on the repository's current Python 3.13 Linux CI environment. This is positive evidence for proceeding with an adapter-oriented Stage A prototype after the remaining checks.

This is not evidence of cross-platform support. Only the current Ubuntu CI platform has been tested. Windows, macOS, other Linux distributions, user desktop environments and Android have not been tested. The spike also does not yet establish:

- exact permanent pins, lockfile or constraints strategy;
- package and transitive native-library licence review;
- GDAL/GEOS/PROJ runtime-version comparison and any operational consequences;
- performance at realistic raster sizes or vector feature counts;
- import behaviour for real external datasets, CRS metadata quality, missing CRS, nodata, edge alignment or large files;
- canonical SDS spatial schema or public adapter contracts.

The runtime-version diagnostic is included in the latest commit; its output is to be copied into this report after the final run succeeds.

## 6. Recommendation

Treat the Linux/Python 3.13 compatibility result as successful preliminary evidence, not dependency approval. Keep Rasterio, Shapely, pyproj and Pyogrio behind SDS-owned adapters. Keep GeoPandas optional and use it only where tabular convenience is justified. Retain an SDS-owned river-network contract. Complete the native runtime-version capture, licence review and a deliberate platform-support decision before proposing exact dependency pins.

The next implementation increment, if separately authorised, should remain the previously scoped Stage A geography vertical slice. It must preserve LOC-01 and the distinct `Individual.location_id`, `Household.location_id` and `Camp.location_id` contracts.

## 7. Git status

- Base: `v3.0.4`
- Working branch: `v3.0.4-geospatial-compatibility-spike`
- Latest commit at report drafting: `31894f321822d17c2510007fa311a1de9cb0be61`
- No changes to `main` or `v3.0.4`
- No merge, release or tag
- No pull request opened yet; final CI verification on the diagnostic commit is the remaining gate.