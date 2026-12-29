# V3 Geospatial Technology and Compatibility Policy 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-TECH-GEO-001  
**Version:** 1.0  
**Decision date:** 28 December 2026  
**Status:** OWNER-APPROVED DESIGN AND COMPATIBILITY POLICY; implementation, package audit and empirical verification pending  
**Applies to:** V3 geospatial foundation and scenario-data import  
**Decision authority:** V3-DEC-REG-001

## 1. Purpose and decision boundary

This document consolidates the owner's decisions from the interactive geospatial technology and compatibility review on 28 December 2026. It defines the approved policy and minimum compatibility targets for subsequent design and implementation.

Approval of this policy does **not** mean that the complete dependency stack has passed its licence audit, that all supported Python combinations have passed integration tests, that performance targets have been met, or that Stage A implementation is authorised. Those are outstanding verification and authorisation steps.

The scientific principle remains that geography creates opportunities and constraints but does not dictate social outcomes. Procedural environments and imported geographical data should ultimately produce the same editable hybrid spatial representation, with provenance retained.

## 2. Licensing policy

### 2.1 General rule

Prefer dependencies under permissive licences such as MIT, BSD and Apache. Review licences across the complete dependency tree, including transitive dependencies and native libraries bundled in binary wheels; a permissive top-level Python package licence is not sufficient evidence that its installation artefacts meet project policy.

LGPL dependencies are not accepted automatically. Before any new LGPL dependency is included, present:
1. its technical benefit to SDS;
2. practical permissively licensed alternatives;
3. the licensing and distribution implications; and
4. a recommendation.

The owner must explicitly approve each exception. GPL-family dependencies are to be excluded wherever practicable and require separate consideration rather than inheriting an LGPL exception. Proprietary dependencies are not approved by this policy.

### 2.2 Approved specific exception: Shapely / GEOS

The owner explicitly approved Shapely with its GEOS dependency as a specific LGPL exception on 28 December 2026. The rationale is the mature and efficient geometry functionality needed for point/polygon operations, distance, intersection, buffering, union, clipping and related spatial predicates.

The exception is limited to Shapely/GEOS in the reviewed source-first installation model. It is not blanket approval for other LGPL dependencies. The exception and applicable notices must be recorded in the dependency licence inventory. Reassess obligations if SDS begins redistributing packaged binaries or changes its distribution model.

### 2.3 Mandatory binary dependency licence audit

Before finalising the production dependency set, audit the actual Linux wheels selected for the environment. Identify bundled native and third-party components, their versions and licences, and any relevant notices or conditions. At minimum include Rasterio, Pyogrio, NumPy and their transitive/bundled components. Any additional LGPL component follows the exception process; GPL-family or proprietary components require separate resolution.

The audit is outstanding. No claim is made here that the selected wheel contents have already been cleared.

## 3. Platform and installation policy

- Linux is the only officially supported operating-system family initially.
- Ubuntu LTS is the reference development and CI environment; the project is not restricted to Ubuntu alone.
- Specify and test a CPython version range rather than binding support permanently to one Linux distribution.
- Windows and macOS are outside the initial official support commitment. Portability may be retained where it adds little complexity, but no compatibility guarantee is made.
- Standard Python virtual environments with pip are the primary installation route.
- Conda/Mamba may be documented as optional alternatives, not project requirements.
- Prefer published Python wheels for native geospatial dependencies. Do not require users to install GDAL, GEOS or PROJ system-wide for the normal path. Document system-managed native libraries as a specialist fallback.
- Test the actual installed combination; do not assume that packages using different native-library builds necessarily interoperate.

## 4. Python and dependency version policy

Official interpreter support:
- Python 3.12–3.14.
- Python 3.13 is the primary CI/reference version.
- Python 3.15 is experimental and is not part of the official support guarantee until separately approved.

CI coverage:
- Python 3.12: full geospatial integration and regression tests.
- Python 3.13: complete applicable test suite, primary validation and performance benchmarks.
- Python 3.14: full geospatial integration and regression tests.
- Python 3.15: experimental compatibility checks; failures are non-blocking for supported releases.

Use two levels of dependency specification:
1. compatible version ranges in project installation declarations;
2. a fully resolved and pinned environment for CI and release validation.

Run scheduled compatibility checks against newer compatible package releases. Updates must pass the applicable integration tests before adoption. Exact pins and the final compatible set remain to be established from tested results.

## 5. Dependency roles

The following are the reviewed package candidates:
- NumPy — core candidate;
- Rasterio — core candidate;
- Shapely — core candidate, with the specific GEOS LGPL exception approved;
- pyproj — core candidate;
- Pyogrio — core candidate;
- GeoPandas — optional, not required for core simulation execution.

The production status of the core candidates remains subject to the binary licence audit, platform/version matrix and interoperability tests. GeoPandas may be used where its higher-level vector operations materially simplify a task, but the core runtime must not require it absent a demonstrated architectural need.

## 6. Minimum geographical import compatibility

The initial compatibility target comprises:
1. raster GeoTIFF;
2. vector GeoPackage;
3. Shapefile and GeoJSON vector import where practical;
4. coordinate-reference-system identification and transformation.

Imports must validate inputs and provide useful error reports. Imported data must be convertible to the same canonical hybrid spatial representation used by procedurally generated environments, with provenance retained. The simulation must not depend on a single external dataset provider.

## 7. Geographical data licensing and provenance

Synthetic geographical data is the default for routine automated tests. Real geographical datasets may be used for realistic integration tests where their licence permits the intended use.

Maintain a separate data-source licence and provenance register recording, for each real dataset: name, source and download location, licence and redistribution conditions, attribution, date obtained, version where available, and modifications made for SDS. Public accessibility must not be treated as permission to redistribute.

## 8. Coordinate reference systems and spatial accuracy

- Every imported spatial layer must have an identified CRS.
- A missing CRS must cause rejection or an explicit user-supplied CRS step; SDS must never silently guess.
- Apply consistent longitude/latitude axis handling and test for axis reversal.
- Distinguish angular degrees from projected linear units.
- Preserve elevation units and vertical-reference metadata where available; do not silently assume common vertical datums.
- Record source CRS, destination CRS and transformation details.
- Use an appropriate projected coordinate system for local distance and area calculations rather than applying planar measurements directly to longitude/latitude coordinates.

## 9. Vector geometry validation and repair

Validate geometries during import and report errors with affected feature identifiers/locations. Never silently modify imported geometry. Where reliable repair is possible, make repair an explicit operation; preserve the original geometry and record the method and outcome. Allow the user to reject the import or continue with explicitly identified non-critical issues.

Validation should cover, as relevant, self-intersections, disconnected or invalid linework, malformed polygon boundaries, duplicates, overlaps and topology inconsistencies.

## 10. Raster quality, alignment and resampling

Preserve original raster values and metadata. Record resolution, extent, CRS, NoData values and grid alignment. Combining layers with differing resolution, extent or alignment requires explicit rules. Make resampling configurable and appropriate to the data type, and record every transformation and resampling method. Never silently replace NoData with zero or another assumed value.

## 11. Spatial representation and numerical precision

- Preserve source coordinates and CRS information without avoidable precision loss.
- Use double-precision floating-point coordinates for continuous spatial positioning.
- Individuals, households and camps retain independent locations, consistent with the V3 location model.
- Do not force agents onto raster-cell centres.
- Use raster cells for spatial environmental fields, vector geometry for irregular features, and networks where connectivity or routing requires them.
- Record conversions from continuous coordinates to raster-cell indices.
- Test numerical tolerances explicitly; do not assume exact equality for floating-point geometry operations.

This policy is consistent with a hybrid spatial representation. It does not by itself freeze the complete canonical world schema or authorise a particular Stage A implementation.

## 12. Performance and scalability framework

Benchmark small, medium and large representative datasets. Record:
1. import and validation time;
2. memory consumption;
3. raster and vector query performance;
4. coordinate transformation performance;
5. spatial operations, including distance, intersection and containment;
6. scaling behaviour as dataset size increases.

Establish representative workloads and record measurements before setting numerical performance thresholds. Python 3.13 is the primary benchmark environment. Dataset definitions, provenance and licences must accompany benchmark results.

## 13. Verification and implementation gates

Before final dependency approval:
- complete the binary dependency licence audit;
- validate the official Python matrix and selected Linux wheel combinations;
- exercise GeoTIFF and GeoPackage read/write and CRS preservation;
- test Shapefile and GeoJSON where supported;
- test coordinate transformations and axis order;
- test raster/vector interoperability and representative spatial operations;
- test invalid/missing CRS, malformed geometries, raster alignment and NoData handling;
- establish representative performance datasets and collect baseline measurements;
- document installation and specialist fallback procedures.

The compatibility spike on Ubuntu 26.04 / CPython 3.13.18 demonstrated selected in-memory raster/vector operations and spatial calculations with the then-installed package versions. It is a compatibility observation, not proof of the full matrix, wheel licence clearance, cross-platform support or production readiness.

## 14. Outstanding work

The following remain open:
- complete binary wheel and transitive-component licence inventory;
- select and verify exact compatible dependency ranges and CI lock;
- validate Python 3.12, 3.13 and 3.14 combinations;
- test Python 3.15 experimentally;
- define representative small, medium and large benchmark datasets;
- create the real test-data licence/provenance register when real datasets are selected;
- complete import, malformed-data, CRS, raster and geometry test suites;
- record benchmark results and decide whether any numerical thresholds are justified;
- document the pip installation and system-library fallback.

No implementation or release approval is implied by this policy.


## 15. Initial Linux architecture and NumPy wheel exception — 28 December 2026

The owner explicitly confirmed **Linux x86_64 as the initial officially supported architecture**. The first binary dependency licence audit and reference installation validation must therefore target the actual Linux x86_64 wheels in the Ubuntu LTS / CPython 3.13 reference environment. Linux ARM64 and other architectures are outside the initial support commitment and require separate assessment before being advertised as supported.

The owner also approved a specific, narrowly scoped exception for the standard NumPy Linux wheel containing `libgfortran` under **GPL-3.0-with-GCC-exception**. This approval is limited to that identified runtime component and wheel context; it is not blanket approval for GPL-family dependencies. The selected wheel's actual contents and licence notices must still be verified and retained in the audit record. Any additional LGPL, GPL-family or proprietary component requires its own review under the project licensing policy; in particular, the `libgfortran` approval does not approve a distinct LGPL component if one is present.

These owner decisions establish the initial architecture and one specific licence exception. They do not complete or pass the binary dependency audit, certify any package combination, or authorise implementation or release.
