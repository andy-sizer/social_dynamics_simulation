# V3 Geography — Python Technology Evaluation and Stage A Recommendation

**Document ID:** V3-GEO-TECH-001  
**Version:** 0.1  
**Date:** 28 December 2026  
**Status:** Proposed dependency evaluation; not an approved dependency lock or implementation authorisation  
**Parent:** V3-GEO-ARCH-001 and V3-GEO-SCHEMA-001  
**Project:** Social Dynamics Simulation

## 1. Purpose

This note evaluates a small set of mature Python geospatial components for the Stage A geography vertical slice. It recommends a minimal adapter-oriented stack, while leaving final dependency versions and lockfiles to repository inspection and reproducible installation tests.

The scientific model must own its canonical world schema and public contracts. Third-party GIS objects must remain behind adapters; the simulation must not make GeoPandas, Rasterio, Shapely or GDAL objects its canonical public data model.

## 2. Candidate components

### 2.1 Raster I/O — Rasterio

Rasterio provides Pythonic raster dataset access, NumPy array integration, masks, georeferencing and GDAL-backed format support. It is a strong candidate for reading and writing elevation rasters and common geospatial raster formats.

Recommendation: use Rasterio behind a raster I/O adapter for Stage A. Keep the canonical raster grid metadata, values, validity mask and sampling contract defined by SDS, not by Rasterio dataset objects. The internal Stage A sampler can use NumPy arrays and an explicit affine/grid transform.

Caution: Rasterio 1.5+ currently advertises Python >=3.12, NumPy >=2 and GDAL >=3.8. The repository's actual supported Python version must be checked before selection. Its native dependency chain and binary packaging must be tested in the project's CI and user environments.

### 2.2 Vector geometry — Shapely

Shapely provides planar geometry operations for points, lines and polygons using GEOS. It is appropriate for geometry validation, intersection, containment and basic spatial queries in a declared projected model coordinate system.

Recommendation: use Shapely behind a vector-geometry adapter. Convert to/from SDS-owned canonical geometry representations at the boundary. Do not assume Shapely performs CRS transformations: it does not. Do not use its planar operations directly on longitude/latitude degrees for metric distance or area calculations.

### 2.3 Coordinate reference and transformation — pyproj

pyproj exposes PROJ coordinate reference and transformation capabilities. It is a suitable explicit transformation component for imported source coordinates to canonical model coordinates.

Recommendation: use pyproj for CRS parsing, validation and coordinate transformations, with CRS metadata and transformation choices recorded in provenance. Require explicit axis-order handling and test known control points. Do not silently assign a CRS to unreferenced source coordinates.

### 2.4 Vector file I/O — Pyogrio, optionally through GeoPandas

Pyogrio provides vector file I/O through GDAL/OGR. GeoPandas combines tabular vector data with Shapely geometries and pyproj CRS handling, and can use Pyogrio for I/O.

Recommendation: prefer Pyogrio as the narrow vector import/export adapter if it meets the selected format requirements. Use GeoPandas only where its tabular convenience materially helps the import workflow; do not make GeoDataFrame the canonical feature store or add the full abstraction merely by default.

### 2.5 General format engine — GDAL

GDAL/OGR provides broad raster and vector format translation and a common data abstraction, but it is a lower-level native dependency. Rasterio and Pyogrio already use GDAL in their respective workflows.

Recommendation: do not bind the SDS scientific core directly to GDAL. Treat GDAL as a transitive/adapter-level infrastructure dependency where needed. Avoid adding a second direct GDAL binding unless a demonstrated format or operation requires it.

### 2.6 Network topology

The river network in Stage A is small and has explicit SDS semantics: stable node/edge identifiers, direction and feature references. A general graph library may be useful later, but is not necessary to prove this contract.

Recommendation: implement the small canonical directed network structures and validators directly in the SDS domain layer for Stage A. Evaluate a graph package only when routing algorithms, large network analysis or performance evidence justify it. Do not allow a graph package's node identity or edge semantics to replace the project's explicit contract.

## 3. Proposed minimal Stage A stack

| Responsibility | Candidate | Stage A recommendation |
|---|---|---|
| Raster file import/export | Rasterio | Adopt provisionally, subject to Python/CI compatibility |
| Raster arrays and masks | NumPy | Use; SDS owns grid and no-data semantics |
| Vector geometry operations | Shapely | Adopt provisionally behind adapter |
| CRS parsing/transforms | pyproj | Adopt provisionally behind adapter |
| Vector file import/export | Pyogrio | Adopt provisionally for one selected source format |
| Tabular vector convenience | GeoPandas | Optional; do not require unless needed |
| General GIS format engine | GDAL/OGR | Adapter/transitive infrastructure; avoid direct core coupling |
| River network | SDS-owned small graph contract | Implement directly for Stage A |
| Canonical serialization | To be selected after repository and schema review | Keep format independent at this stage |

This is a candidate stack, not a dependency approval. Exact versions must be pinned only after the repository's Python baseline, packaging strategy, CI runners, platform support and reproducibility policy are inspected.

## 4. Architectural cautions

1. **Planar geometry:** Shapely geometry operations are Cartesian. The model must transform geographic data into a suitable local projected coordinate system before metric operations.
2. **CRS is metadata, not magic:** carrying a CRS label does not transform coordinates. Every transformation must be explicit and recorded.
3. **Native dependency management:** GDAL/PROJ/GEOS packaging can complicate installation. Test clean environments on supported operating systems and in CI before locking dependencies.
4. **No third-party leakage:** public SDS APIs return SDS-owned values, identifiers, results and diagnostics, not raw library objects.
5. **Determinism:** test canonical results rather than assuming file byte streams or floating-point geometry outputs are byte-identical across platforms. Define tolerances and normalization rules.
6. **Licensing:** verify package and transitive native-library licences at the time of dependency approval; this note is not a legal review.
7. **Performance:** begin with correctness and bounded test data. Profile realistic raster sizes and spatial queries before selecting more complex storage/indexing systems.

## 5. Required repository checks before approval

- Confirm the current Python minimum and supported Python versions in repository metadata and CI.
- Inspect existing NumPy, serialization, geometry, dependency and testing choices to avoid duplicate libraries.
- Confirm whether Rasterio's Python/GDAL/NumPy requirements fit the current CI and deployment environment.
- Test installation from a clean environment without relying on a developer's preinstalled GIS stack.
- Verify wheels/binaries and test import/export on the project's supported platforms.
- Review package and transitive dependency licences.
- Benchmark import, raster sampling, vector validation and spatial queries on the proposed Stage A fixture.
- Pin exact compatible versions and hashes only after the above checks pass.

## 6. Recommendation and approval boundary

Proceed to a small compatibility spike comparing Rasterio + NumPy, Shapely, pyproj and Pyogrio against the current repository environment. Keep GeoPandas optional and keep the river network SDS-owned. Do not introduce a heavyweight GIS framework or database for Stage A.

The compatibility spike is the next evidence-gathering task, not yet permission to alter the mainline or create a release. After the current repository branch, release boundary and architecture contracts are reconciled, the user can approve a scoped development branch and implementation.

## 7. References

- Rasterio documentation: https://rasterio.readthedocs.io/en/latest/ and package metadata: https://pypi.org/project/rasterio/
- Shapely manual: https://shapely.readthedocs.io/en/stable/manual.html
- GeoPandas ecosystem and dependencies: https://geopandas.org/en/stable/community/ecosystem.html
- GeoPandas CRS and projections: https://docs.geopandas.org/en/stable/docs/user_guide/projections.html
- GDAL documentation: https://gdal.org/en/stable/

---

**Approval boundary:** This evaluation recommends candidates for a compatibility spike. It does not freeze the canonical schema, approve dependencies, select a CRS or serialization format, authorise code changes, or approve a V3 release.