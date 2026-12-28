# V3 Binary Geospatial Dependency Licence Audit — Preliminary Evidence Review

**Document ID:** V3-TECH-GEO-AUDIT-001  
**Version:** 0.1  
**Review date:** 28 December 2026  
**Scope:** Initial Linux x86_64; Ubuntu LTS reference environment; CPython 3.13  
**Status:** FOLLOW-UP ARTIFACT EVIDENCE REVIEW COMPLETE — NOT CLEARED FOR PRODUCTION  
**Related policy:** `V3_GEOGRAPHICAL_TECHNOLOGY_AND_COMPATIBILITY_POLICY_001.md`

## 1. Executive result

This review reconciles published package licences, release notes, upstream documentation and two Linux x86_64 / CPython 3.13 wheel-audit artifacts for the compatibility-spike versions. It identifies the principal bundled native components and records the owner-approved exceptions.

**The production binary dependency set is not yet licence-cleared.** The exact Linux x86_64 wheel archives, SHA-256 hashes, internal shared-library manifests, and complete per-wheel licence-notice inventories were not available for direct inspection during this review. Public package metadata and release notes are useful evidence but are not a substitute for inspecting the exact binary artifacts selected for the resolved installation.

No unapproved GPL-family or proprietary component has been affirmatively identified in the public evidence reviewed. That is not equivalent to proving none is present, particularly in the GDAL wheels and their enabled drivers.

This is a technical compliance inventory, not legal advice.

## 2. Scope and package set

The versions below are the compatibility-spike versions, not approved production pins:

| Package | Version | Role |
|---|---:|---|
| NumPy | 2.5.5 | Numerical arrays and raster calculations |
| Rasterio | 1.5.2 | Raster I/O; wheel bundles GDAL |
| Shapely | 2.2.0 | Vector geometry; wheel bundles GEOS |
| pyproj | 3.8.0 | CRS transformations; wheel bundles PROJ |
| Pyogrio | 0.13.0 | Vector I/O; wheel bundles GDAL |
| GeoPandas | 1.2.1 | Optional tabular/geospatial integration |

GeoPandas is optional by owner decision. Its optional status does not remove the need to audit it if it is included in a supported installation extra.

## 3. Owner-approved licensing decisions

1. Prefer MIT, BSD and Apache dependencies; audit transitive and bundled native components.
2. A specific Shapely/GEOS LGPL exception is approved for the source-first Linux installation model.
3. A specific NumPy Linux-wheel exception is approved for `libgfortran` under GPL-3.0-with-GCC-exception. This is not blanket GPL-family approval.
4. Linux x86_64 is the initial officially supported architecture.
5. Any other LGPL, GPL-family or proprietary component requires separate assessment and, where required by policy, explicit owner approval.

## 4. Package and native-component findings

### 4.1 NumPy 2.5.5

- NumPy source/package: BSD-3-Clause.
- PyPI binary wheels bundle OpenBLAS (`BSD-3-Clause AND BSD-3-Clause-Attribution`) and GNU Fortran runtime material (`GPL-3.0-with-GCC-exception`), with exact contents varying by platform.
- **Owner decision:** the specific Linux-wheel `libgfortran` component is approved under GEO-LIC-004.
- NumPy's 2.5.5 OpenBLAS update records removal of the separate `libquadmath` shared-object dependency and static linking of the used `libgfortran` routines. This is strong release-specific evidence that the earlier libquadmath concern was addressed; it does not replace inspection of the exact Linux wheel.
- Required final evidence: exact CPython 3.13 manylinux x86_64 wheel filename and SHA-256; archive listing; shared-library dependency report; installed licence texts/notices; confirmation of whether `libquadmath` is absent.

Sources:
- https://github.com/numpy/numpy/blob/v2.5.5/doc/source/license.rst
- https://github.com/numpy/numpy/pull/33100
- https://numpy.org/doc/stable/building/redistributable_binaries.html

### 4.2 Shapely 2.2.0 / GEOS

- Shapely: BSD-3-Clause.
- Shapely 2.2.0 PyPI wheels include GEOS 3.14.
- GEOS: LGPL-2.1.
- **Owner decision:** specific LGPL exception approved for this dependency in the source-first Linux model.
- Required final evidence: exact x86_64 wheel filename/hash, GEOS shared-library identity/version, LGPL text and notices in the wheel, and verification that the installed runtime loads the wheel-provided GEOS rather than an unexpected system copy.

Sources:
- https://shapely.readthedocs.io/en/stable/
- https://github.com/shapely/shapely/releases/tag/2.2.0

### 4.3 pyproj 3.8.0 / PROJ

- pyproj Python package: permissive project licence; confirm the exact wheel's bundled notice file during artifact inspection.
- pyproj 3.8.0 release notes state that wheels contain PROJ 9.8.1.
- PROJ: MIT.
- Published pyproj installation documentation says PyPI wheels do not include transformation grids. Grid datasets therefore need a separate provenance/licence review if later distributed with SDS.
- No GPL/LGPL component is identified in the public PROJ licence statement.
- Required final evidence: exact x86_64 wheel filename/hash, PROJ shared-library identity, all wheel licence notices, and inventory of any non-PROJ native libraries bundled in that wheel.

Sources:
- https://pyproj4.github.io/pyproj/3.8.0/history.html
- https://proj.org/en/stable/about.html
- https://pyproj4.github.io/pyproj/3.8.0/installation.html

### 4.4 Rasterio 1.5.2 / GDAL 3.12.2

- Rasterio Python package: BSD-3-Clause.
- Its 1.5.2 release notes state that wheels include GDAL 3.12.2, netCDF 4.10.1, cURL 8.20.0 and PROJ 9.8.1, and update HDF5 and Expat/libexpat.
- Public upstream licence evidence for these named components:
  - GDAL: MIT for core GDAL; GDAL explicitly warns that dependencies can carry LGPL, GPL or proprietary terms.
  - netCDF-C: BSD-3-Clause.
  - PROJ: MIT.
  - HDF5: BSD-style.
  - cURL/libcurl: curl licence, MIT/X-inspired and permissive.
  - Expat: MIT.
- The list above is a release-note component list, not a complete wheel bill of materials. GDAL's build configuration, optional drivers, and lower-level libraries (for example compression, image, XML, database and codec libraries) must be enumerated from the actual x86_64 wheel. Each must be matched to its own licence.
- Rasterio's own installation documentation warns that its PyPI wheels are convenience distributions and are not tested for compatibility with every other binary wheel, Conda package or QGIS installation.
- Required final evidence: exact wheel filename/hash; archive and ELF shared-object inventory; GDAL build configuration and enabled driver list; all bundled third-party licence notices; SPDX identification for every included native component; scan for LGPL/GPL/proprietary components.

Sources:
- https://github.com/rasterio/rasterio/releases/tag/1.5.2
- https://gdal.org/en/stable/license.html
- https://www.unidata.ucar.edu/software/netcdf/licensing
- https://proj.org/en/stable/about.html
- https://www.hdfgroup.org/solutions/hdf5/
- https://curl.se/docs/copyright.html
- https://www.rasterio.readthedocs.io/en/stable/installation.html

### 4.5 Pyogrio 0.13.0 / GDAL 3.12.4

- Pyogrio Python package: MIT.
- Pyogrio 0.13.0 release notes state that its wheels upgrade bundled GDAL to 3.12.4.
- The PyPI wheels include GDAL and common vector drivers, but not every GDAL driver.
- GDAL core is MIT; GDAL's own licence guidance warns that dependencies may have LGPL, GPL or proprietary terms.
- Pyogrio and Rasterio therefore contain different bundled GDAL versions in the compatibility spike (3.12.4 and 3.12.2 respectively). Treat these as separate binary dependency trees. Do not assume a single shared GDAL or compatible native-library namespace.
- Required final evidence: exact x86_64 wheel filename/hash; archive and ELF shared-object inventory; GDAL 3.12.4 build configuration and enabled driver list; all third-party licence notices; SPDX identification of every bundled native component; scan for LGPL/GPL/proprietary components.

Sources:
- https://github.com/geopandas/pyogrio/blob/0.13.0/CHANGES.md
- https://pyogrio.readthedocs.io/en/latest/install.html
- https://gdal.org/en/stable/license.html

### 4.6 GeoPandas 1.2.1 (optional)

- GeoPandas: BSD-3-Clause; pure Python package.
- Required dependency graph includes NumPy, pandas, Shapely, Pyogrio, pyproj and packaging. Optional extras can add further packages (including Fiona, database adapters, plotting, SciPy and PyArrow).
- The core optional GeoPandas set must be audited as a separate resolved environment if supported. Do not install the `all` extra by default: it introduces a materially larger dependency graph requiring its own review.
- The pandas and packaging wheel licences, exact versions and transitive runtime dependencies were not fully inventoried in this evidence review.
- Required final evidence: exact lock/resolution, package licence inventory, and separate review of any selected extras.

Sources:
- https://geopandas.org/en/v1.2.1/getting_started/install.html
- https://geopandas.org/en/stable/community/ecosystem.html
- https://pypi.org/project/geopandas/

## 5. Cross-package and distribution risks

1. **Duplicate native stacks:** Rasterio and Pyogrio each bundle their own GDAL and related libraries; versions differ. Runtime symbol collisions, library load order and data/driver differences need technical testing separately from licence compliance.
2. **GDAL driver licensing:** GDAL's core MIT licence does not settle the licence of every driver or dependency enabled in a particular build. The exact wheel build configuration is essential.
3. **System libraries:** manylinux wheels may rely on platform-provided libraries. Record external ELF dependencies separately from vendored files and verify their runtime licences/versions in the supported Ubuntu baseline.
4. **Geospatial data resources:** PROJ transformation grids are not included in pyproj wheels. Any separately distributed grid files, geospatial datasets or sample data need their own source/licence/provenance records.
5. **Optional dependencies:** GeoPandas extras, Fiona, PyArrow, SciPy, plotting packages, database adapters and other optional integrations are out of scope until selected. They must not enter the supported install extra without an additional audit.
6. **Source-first does not erase notices:** users install dependencies themselves, but the project should still publish a dependency/licence inventory and instructions for preserving third-party notices. If SDS later redistributes wheels, installers, containers or bundled applications, reassess obligations and approved exceptions.

## 6. Evidence-based disposition

| Component | Published licence evidence | Owner exception | Current disposition |
|---|---|---|---|
| NumPy | BSD-3-Clause | libgfortran GPL-3.0-with-GCC-exception approved | CONDITIONALLY ACCEPTABLE; exact wheel/notice check pending |
| OpenBLAS in NumPy wheel | BSD-3-Clause AND BSD-3-Clause-Attribution | Not required | CONDITIONALLY ACCEPTABLE; exact wheel check pending |
| libquadmath | 2.5.5 OpenBLAS update says dependency removed | None | EXPECTED ABSENT; exact wheel confirmation pending |
| Shapely | BSD-3-Clause | — | ACCEPTABLE at package level |
| GEOS | LGPL-2.1 | Specific exception approved | CONDITIONALLY ACCEPTABLE; exact wheel/notice check pending |
| pyproj | Project licence to be confirmed from wheel notices | None | PACKAGE/WHEEL INVENTORY INCOMPLETE |
| PROJ | MIT | None | ACCEPTABLE at upstream component level; exact wheel inventory pending |
| Rasterio | BSD-3-Clause | None | PACKAGE ACCEPTABLE; bundled GDAL tree NOT CLEARED |
| GDAL core (Rasterio 3.12.2) | MIT | None | CORE ACCEPTABLE; enabled drivers/dependencies NOT CLEARED |
| Pyogrio | MIT | None | PACKAGE ACCEPTABLE; bundled GDAL tree NOT CLEARED |
| GDAL core (Pyogrio 3.12.4) | MIT | None | CORE ACCEPTABLE; enabled drivers/dependencies NOT CLEARED |
| netCDF-C | BSD-3-Clause | None | ACCEPTABLE as named upstream component |
| HDF5 | BSD-style | None | ACCEPTABLE as named upstream component |
| cURL/libcurl | curl permissive licence | None | ACCEPTABLE as named upstream component |
| Expat | MIT | None | ACCEPTABLE as named upstream component |
| GeoPandas | BSD-3-Clause | None | OPTIONAL PACKAGE ACCEPTABLE; complete resolved dependency graph NOT CLEARED |
| pandas / packaging / remaining transitive dependencies | Not fully inventoried in this review | None | NOT CLEARED |

**Overall result: NOT CLEARED FOR PRODUCTION DEPENDENCY FINALISATION.** No new exception is requested in this report. If artifact inspection finds another LGPL component, present its technical benefit, alternatives and licensing implications for a specific owner decision. Any GPL-family component beyond the approved NumPy `libgfortran` case, or any proprietary component, remains excluded pending separate resolution.

## 7. Required artifact-level completion procedure

Run this on a clean Ubuntu LTS x86_64 / CPython 3.13 environment using the exact resolved dependency lock intended for SDS:

1. Resolve and record every direct and transitive package version.
2. Download the exact wheels only; record filenames, PyPI URLs, SHA-256 hashes and provenance attestations.
3. Unpack each wheel and collect every `*.dist-info/licenses`, `LICENSE*`, `COPYING*`, `NOTICE*` and bundled third-party notice.
4. Run `auditwheel show` on each Linux wheel. Enumerate ELF shared objects, SONAMEs, RPATH/RUNPATH, and external system-library dependencies using `readelf`/equivalent tooling.
5. Scan each wheel's native libraries with a software bill-of-materials tool (CycloneDX or SPDX output), then reconcile automated results against upstream build manifests and embedded notices. Automated licence detection is evidence for review, not a substitute for manual reconciliation.
6. Enumerate GDAL drivers and build options separately for Rasterio's GDAL 3.12.2 and Pyogrio's GDAL 3.12.4. Match every enabled driver and linked library to a licence.
7. Verify NumPy's Linux wheel contains the approved libgfortran runtime, the expected OpenBLAS licence notices, and no separate libquadmath shared object.
8. Verify Shapely's wheel-provided GEOS version and LGPL notices.
9. Produce a consolidated SPDX/CycloneDX SBOM, a human-readable licence table, and a third-party notices bundle. Retain hashes and raw scan outputs as audit evidence.
10. Repeat the resolved-environment audit whenever package pins, wheel tags, platform, optional extras, or distribution model changes.

Suggested command skeleton (pin the exact filenames from the resolved lock; do not use unbounded latest versions):

```bash
python -m pip download --only-binary=:all: --dest wheelhouse -r requirements-lock.txt
sha256sum wheelhouse/* > wheelhouse/SHA256SUMS
mkdir -p unpacked
for f in wheelhouse/*.whl; do
  d="unpacked/$(basename "$f" .whl)"
  mkdir -p "$d"
  python -m zipfile -e "$f" "$d"
  auditwheel show "$f" || true
done
```

The command skeleton is a starting point, not a completed scan. The final record must include outputs and manual review findings; do not mark this audit complete solely because the commands exit successfully.

## 8. Exit criteria

The audit can be marked COMPLETE only when all of the following are attached or referenced in the repository:

- exact resolved lock and target wheel filenames/hashes;
- full wheel-level native dependency inventory for every selected package;
- licence texts/notices for every bundled component;
- GDAL driver/build manifests for both bundled GDAL versions;
- system-library dependency list for the Ubuntu reference environment;
- SBOM plus reconciled human-reviewed licence table;
- explicit resolution of every LGPL/GPL/proprietary component;
- retained command output and reviewer sign-off.

Until then, do not finalise the production dependency set, publish a binary distribution, or describe the wheel stack as licence-cleared.


## 9. First artifact-level inspection — 28 December 2026

### 9.1 Evidence provenance

The first automated binary audit completed successfully in GitHub Actions:

- Workflow run: [52227806869](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52227806869)
- Triggered from PR #85 head commit: `f8754482e12391db02d51baf466d9fbea652210e`
- Run conclusion: success; this indicates workflow completion, not licence clearance.
- Artifact: `geospatial-binary-licence-audit-linux-x86_64-py313` (artifact ID `18023515525`).
- Artifact size downloaded for inspection: approximately 112.5 MB.
- The artifact contains 15 wheels, SHA-256 hashes, wheel-content inventory, extracted licence/notice files, ELF dependency output, auditwheel output, a Python dependency tree, runtime versions and a CycloneDX SBOM.

The artifact is retained by GitHub Actions according to the workflow's 90-day retention setting. It is evidence for the exact run and must not be treated as a permanent repository record until a durable evidence-retention method is selected.

### 9.2 Resolved environment observed

The inspected wheel set contains these versions:

| Distribution | Version | Wheel/platform observation |
|---|---:|---|
| NumPy | 2.5.5 | CPython 3.13; manylinux x86_64 |
| Rasterio | 1.5.2 | CPython 3.13; manylinux 2.28 x86_64 |
| Shapely | 2.2.0 | CPython 3.13; manylinux x86_64 |
| pyproj | 3.8.0 | CPython 3.13; manylinux 2.28 x86_64 |
| Pyogrio | 0.13.0 | CPython abi3; manylinux 2.28 x86_64 |
| GeoPandas | 1.2.1 | Pure Python wheel; installed in the same environment |

The resolved environment also includes affine 3.0.1, attrs 26.1.0, certifi 2026.11.20, click 8.5.1, packaging 26.4, pandas 3.1.2, pyparsing 3.3.4, python-dateutil 4.0.0 and tzdata 2026.6. The audit-runner tool environment is separate and must not be confused with the installed application environment.

Runtime versions reported by the artifact:

- Rasterio loads GDAL 3.12.2.
- Pyogrio loads GDAL 3.12.4 and reports GEOS 3.14.1.
- Shapely loads GEOS 3.14.1.
- pyproj loads PROJ 9.8.1.

### 9.3 Direct observations and audit defects

1. **Versioned ELF shared-library names were omitted from the wheel-content inventory.** The inventory recognises names ending in `.so` or `.so.0`, but misses valid names such as `libgdal-...so.38.3.12.2` and `libproj-...so.25.9.8.1`. The ELF report does contain these objects. The inventory detector must match `.so` followed by either the end of the filename or a version suffix.
2. **Rasterio bundles a GEOS runtime alongside its own GDAL build.** The artifact identifies `libgeos` 3.14.1 and `libgeos_c` 1.20.5 in Rasterio's wheel. The existing owner exception is worded specifically for Shapely/GEOS. This report does not assume that the exception also authorises the distinct GEOS copy distributed inside Rasterio's GDAL wheel. That scope requires an explicit disposition before clearance.
3. **The two GDAL builds are distinct.** Rasterio's wheel contains GDAL 3.12.2; Pyogrio's wheel contains GDAL 3.12.4. Their successful co-installation and the earlier compatibility tests do not establish that they share one native runtime or that every driver/build feature is equivalent.
4. **The Pyogrio GDAL ELF object has a short dynamic dependency list.** This does not prove that the GDAL build has no additional third-party components: components may be statically linked. The build and driver manifest is needed to reconcile this.
5. **The current workflow does not capture driver lists or build configuration.** Runtime version strings alone do not identify enabled GDAL drivers or their build-time dependencies.
6. **The current SBOM is a Python-distribution SBOM.** It has no native-library component records and does not attach licence expressions to the distribution components. It must not be described as a complete binary/native SBOM.
7. **The initial wheel-content inventory finds 20 NumPy native files, 16 Rasterio native files, 5 Pyogrio extension modules, 10 pyproj native files and 3 Shapely native files.** This is not the full count of vendored shared libraries because the current filename detector misses versioned `.so.*` files.
8. **GeoPandas was installed in the same audit environment as the core packages.** This conflicts with the policy requirement to keep it optional unless the audit clearly separates the optional resolution. The next workflow revision must produce distinct core and optional environment records.
9. **The wheel archive hashes are recorded, but the workflow does not yet retain the matching PyPI file URLs, upload timestamps or provenance/attestation evidence.** Add release metadata and make any unavailable provenance evidence explicit rather than implying it was verified.

### 9.4 Provisional component dispositions from artifact inspection

| Component / evidence | Observation | Disposition |
|---|---|---|
| NumPy 2.5.5 | OpenBLAS shared object present; no separate `libquadmath` shared object appears in the wheel inventory. | The approved `libgfortran` exception still requires exact notice/runtime reconciliation. Absence of a separate shared object is not proof that no related code is statically incorporated. |
| Shapely 2.2.0 / GEOS 3.14.1 | Wheel contains `LICENSE_GEOS`; GEOS 3.14.1 runtime reported. | Within the specifically approved Shapely/GEOS exception, subject to final notice and distribution-model check. |
| Rasterio 1.5.2 / GDAL 3.12.2 | Separate bundled GEOS 3.14.1 and GEOS C library observed alongside GDAL. | NOT CLEARED; owner exception scope must be resolved. |
| Pyogrio 0.13.0 / GDAL 3.12.4 | GDAL shared object observed; runtime reports GEOS 3.14.1; wheel includes GDAL and PROJ data copyright/notice files. | NOT CLEARED; full build/driver and statically incorporated component inventory outstanding. |
| pyproj 3.8.0 / PROJ 9.8.1 | Bundled PROJ, SQLite, TIFF, curl and nghttp2 libraries observed. | NOT CLEARED until each bundled component and notice is reconciled. |
| pandas 3.1.2 | Native extensions and bundled fast_float licence notices observed. | Package and included subproject notices require explicit reconciliation. |
| Remaining transitive distributions | Some metadata has no `License-Expression` field; notices exist for several packages. | Resolve from exact wheel metadata and notices; do not infer a licence from missing metadata. |
| Ubuntu system libraries | ELF output resolves a number of dependencies to the runner's system paths. | Record the exact Ubuntu image/system package versions and their licences separately. |

No new licence exception is requested or granted by this artifact review.

### 9.5 Workflow completion work

The audit workflow is to be amended to:

- identify every ELF shared object whose basename contains `.so` followed by an optional version suffix;
- record PyPI release file URLs, upload timestamps and available provenance metadata alongside each wheel hash;
- separate the core geospatial environment from the optional GeoPandas environment and generate independent dependency records;
- capture Rasterio and Pyogrio GDAL runtime versions and driver lists independently;
- label the CycloneDX output accurately as a Python distribution SBOM, not a complete native SBOM;
- preserve the complete ELF and wheel-content outputs, while flagging statically incorporated components as requiring upstream build-manifest reconciliation.

A driver list is not itself a complete GDAL build configuration. If the selected Python bindings do not expose all build options, the workflow must say so and identify the missing upstream build-manifest evidence rather than fabricate it.

### 9.6 Updated overall disposition

**OVERALL: NOT CLEARED.** The first artifact materially improves the evidence base and identifies a previously unrecorded GEOS runtime inside Rasterio's bundled GDAL stack. It also exposes audit-workflow gaps. The core dependency set, native components, optional dependency set and distribution obligations remain subject to reconciliation. Do not finalise production pins, authorise Stage A, or describe the stack as licence-cleared on the strength of this run.


### 9.7 Follow-up artifact audit — 28 December 2026

The amended workflow completed successfully on the PR #89 head commit:

- Workflow run: [52269282713](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52269282713)
- Head commit: `e24c132c7ea65d3e6e946a2da796aa0008046ca6`
- Run conclusion: success; all 12 substantive workflow steps completed successfully. This confirms evidence collection and runtime inspection completed, not licence clearance.
- Artifact: `geospatial-binary-licence-audit-linux-x86_64-py313`, ID `18038158161`, SHA-256 `992855dde7d629c1508d8d34125c4b132f518e89d4ee99a6b0f93100336ea840`.
- Artifact retention: GitHub Actions 90 days, expiring 28 March 2027. The artifact is not yet a durable, permanent repository evidence record.

#### 9.7.1 Workflow correction and validation

The first PR #89 run failed during runtime reporting because the workflow treated Pyogrio's `__gdal_version_string__` and `__gdal_geos_version__` values as callable functions. They are attributes. Both calls were corrected to read the values directly. The corrected run passed the core runtime inspection and the separate optional GeoPandas environment.

All of the following completed successfully in the follow-up run:

- exact candidate wheel download;
- PyPI release-file metadata retrieval;
- wheel metadata, licence-notice and native-binary inventory;
- `auditwheel show` across all downloaded wheels;
- core environment installation, dependency-tree and Python-distribution SBOM generation;
- core geospatial runtime-version and GDAL-driver capture;
- separate optional GeoPandas environment installation, dependency-tree and runtime capture;
- artifact upload.

#### 9.7.2 Resolved environments and runtime observations

The core environment contains 12 distributions and excludes GeoPandas. The optional environment contains 15 distributions and includes GeoPandas 1.2.1. The optional environment is separately resolved and recorded; it is not silently part of the core environment.

The core runtime report confirms:

| Component | Runtime version |
|---|---:|
| NumPy | 2.5.5 |
| Rasterio | 1.5.2 |
| GDAL via Rasterio | 3.12.2 |
| Shapely | 2.2.0 |
| GEOS via Shapely | 3.14.1 |
| pyproj | 3.8.0 |
| PROJ via pyproj | 9.8.1 |
| Pyogrio | 0.13.0 |
| GDAL via Pyogrio | 3.12.4 |
| GEOS reported via Pyogrio GDAL | 3.14.1 |

Rasterio and Pyogrio driver lists were captured independently in `core-geospatial-runtime-and-drivers.txt`. The output explicitly states that runtime versions and driver lists do not constitute a complete GDAL build-options manifest. Driver capture therefore closes the earlier workflow evidence gap only partially; upstream build-option and statically linked dependency reconciliation remains outstanding.

#### 9.7.3 Native wheel inventory and provenance

The corrected filename detector now identifies versioned shared-library names. The artifact inventory reports these native-file counts (including Python extension modules, not just vendored shared libraries):

| Wheel | Native files detected |
|---|---:|
| NumPy 2.5.5 | 20 |
| pandas 3.1.2 | 45 |
| Pyogrio 0.13.0 | 6 |
| pyproj 3.8.0 | 15 |
| Rasterio 1.5.2 | 43 |
| Shapely 2.2.0 | 5 |

The inventory explicitly identifies:

- Rasterio's GDAL 3.12.2 library, plus separately bundled GEOS 3.14.1 and GEOS C 1.20.5 libraries;
- Pyogrio's GDAL 3.12.4 library;
- pyproj's PROJ 9.8.1, SQLite, TIFF, curl and nghttp2 libraries;
- Shapely's GEOS 3.14.1 and GEOS C 1.20.5 libraries;
- NumPy's bundled OpenBLAS library.

The PyPI metadata report found an exact matching release file for all 15 downloaded wheels and records each file URL, SHA-256 digest and upload timestamp. The PyPI JSON `provenance` field was null for all 15 files. Therefore the workflow records release-file metadata but does **not** establish a provenance attestation for these wheels.

The core Python-distribution CycloneDX SBOM contains 12 components. It remains a Python-distribution SBOM and does not constitute a complete native-library SBOM or attach reconciled licence expressions to every vendored native component.

#### 9.7.4 Updated disposition

The follow-up run validates that the amended evidence workflow functions end to end on this one Linux x86_64 / CPython 3.13 environment. It does not establish support for other operating systems or architectures, and it does not close the licensing questions.

In particular:

1. Rasterio's additional bundled GEOS/GEOS C copy remains outside the explicitly approved Shapely/GEOS exception unless the owner makes a separate scope decision.
2. GDAL build options, enabled-driver dependency closure and statically incorporated third-party components remain to be reconciled for both GDAL 3.12.2 and 3.12.4.
3. Every bundled native component and its licence/notice still needs manual reconciliation; the current Python SBOM is insufficient.
4. PyPI provenance/attestation evidence was not returned for any of the 15 wheel files.
5. The 90-day artifact retention is temporary. Raw evidence must be placed in a durable repository record or another approved retention location before the audit can meet its exit criteria.
6. The audit is limited to Linux x86_64 / CPython 3.13 on the Ubuntu 24.04 GitHub Actions runner used by this run.

**Updated overall result: NOT CLEARED FOR PRODUCTION DEPENDENCY FINALISATION.** The evidence workflow is now passing and materially more complete, but no production pins, new licence exception, Stage A geography work or implementation are authorised by this result.

### 9.7.5 Provenance-query method correction — 28 December 2026

A review of the workflow's provenance collection method found that it reads the `provenance` field from the PyPI project release JSON endpoint. That field is not the authoritative per-file attestation retrieval operation documented by PyPI's PEP 740 Integrity API.

Accordingly, the earlier observation that the legacy JSON `provenance` field was null for all 15 wheels **must not be interpreted as evidence that all 15 wheel files lack attestations**. The earlier conclusion is withdrawn pending a per-file Integrity API query.

The audit workflow has been amended on branch `v3-0-4-pypi-integrity-api-audit` to:

1. retain the legacy release-JSON field as a separately labelled comparison value;
2. query `GET https://pypi.org/integrity/{project}/{version}/{filename}/provenance` for each exact wheel matched to the release;
3. record the exact Integrity API URL and distinguish a returned provenance object, a 404 (no attestation at that endpoint), an HTTP error, and a query/JSON error;
4. retain the returned provenance object and count attestation bundles and individual attestations when present.

This is an evidence-collection correction, not a verification result. A returned object must still be cryptographically verified against the downloaded wheel and the expected upstream repository/identity using the documented PyPI attestation verification procedure. The presence of a publish attestation alone does not establish that the build process or its dependencies are safe.

**Current status:** the amended workflow has not yet been run. No new claim is made about whether any of the 15 wheels has an attestation. The provenance/attestation exit criterion remains OPEN until the corrected workflow runs and any returned attestations are verified. The overall audit remains **NOT CLEARED FOR PRODUCTION DEPENDENCY FINALISATION**.

### 9.7.6 Per-wheel Integrity API results and preliminary signature checks — 28 December 2026

The corrected Integrity API workflow completed successfully in PR #91:

- Workflow run: [52272206915](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52272206915), run number 13.
- Audited commit: `10b7d5004a2114a6baf3d895431b681eca67fb90`.
- Conclusion: success.
- Artifact: `geospatial-binary-licence-audit-linux-x86_64-py313`, ID `18038948854`.
- Artifact SHA-256: `3561d313725263d8900de62b480a68d1a857a5ac677dfdccb6faadc2b8275c5b`.
- Retention expiry: 28 March 2027.

The per-file Integrity API returned publish-attestation material for 12 of the 15 exact wheel files. Three requests returned HTTP 404, recorded as no attestation available at that endpoint:

| Wheel | Integrity API result | Publisher repository | Workflow |
|---|---|---|---|
| affine 3.0.1 | No attestation (404) | — | — |
| attrs 26.1.0 | Attestation present | `python-attrs/attrs` | `pypi-package.yml` |
| certifi 2026.11.20 | Attestation present | `certifi/python-certifi` | `release.yml` |
| click 8.5.1 | Attestation present | `pallets/click` | `publish.yaml` |
| geopandas 1.2.1 | Attestation present | `geopandas/geopandas` | `release.yml` |
| NumPy 2.5.5 | Attestation present | `numpy/numpy-release` | `wheels.yml` |
| packaging 26.4 | Attestation present | `pypa/packaging` | `publish.yml` |
| pandas 3.1.2 | Attestation present | `pandas-dev/pandas` | `wheels.yml` |
| Pyogrio 0.13.0 | Attestation present | `geopandas/pyogrio` | `release.yml` |
| pyparsing 3.3.4 | No attestation (404) | — | — |
| pyproj 3.8.0 | No attestation (404) | — | — |
| python-dateutil 4.0.0 | Attestation present | `dateutil/dateutil` | `publish.yml` |
| Rasterio 1.5.2 | Attestation present | `rasterio/rasterio` | `build-wheels.yaml` |
| Shapely 2.2.0 | Attestation present | `shapely/shapely` | `release.yml` |
| tzdata 2026.6 | Attestation present | `python/tzdata` | `publish.yml` |

A preliminary local examination of the retained artifact independently confirmed, for all 12 returned attestations:

- the SHA-256 digest in the signed in-toto subject matches the corresponding exact wheel bytes in the artifact;
- the DSSE signature verifies against the public key in the supplied signing certificate;
- the certificate URI identity is consistent with the publisher repository and workflow fields in the PyPI response;
- a transparency entry is present, and its integrated time falls within the signing certificate's validity interval.

These checks are preliminary and do **not** constitute complete Sigstore verification. In particular, the local examination did not independently validate the Fulcio certificate chain against the Sigstore trust root, the certificate-transparency SCT, Rekor inclusion proof and signed checkpoint, inclusion promise, or all verifier consistency rules. The three 404 results mean no attestation was returned; they are not proof of maliciousness or of an invalid package.

A further workflow change is being prepared on branch `v3-0-4-pypi-attestation-verification`. It pins `pypi-attestations==0.0.32` and uses the documented PyPI attestation verification API with Sigstore's production verifier. It checks the exact wheel file, requires a GitHub Actions identity, and cross-checks the signing certificate identity against the publisher repository/workflow fields. It records per-wheel outcomes in `attestation-verification.json` and fails the audit if an advertised attestation cannot be verified or the Integrity API result is indeterminate.

**Status:** preliminary digest/signature/identity-consistency checks passed for all 12 returned attestations. Full trust-chain and transparency verification remains OPEN until the amended workflow completes successfully. The three wheels with 404 responses remain without publish attestations. Overall geospatial dependency/licensing disposition remains **NOT CLEARED FOR PRODUCTION DEPENDENCY FINALISATION**.

### 9.7.7 Full Sigstore verification completed — 28 December 2026

The verification workflow added in PR #92 completed successfully against the exact wheel files and the proposed PR branch:

- Pull request: [#92 — Verify PyPI wheel attestations with Sigstore](https://github.com/andy-sizer/social_dynamics_simulation/pull/92), merged.
- Audited commit: `bb35db6f2fde43b291def8550621057020632cce`.
- Workflow run: [52273858401](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52273858401), run number 14.
- Conclusion: success; the complete geospatial audit workflow, including the cryptographic verification step, finished successfully.
- Artifact: `geospatial-binary-licence-audit-linux-x86_64-py313`, ID `18039899336`.
- Artifact SHA-256: `0afc2a231707619d0f5eacc56bcd8f6ac7f853f5418bf94d9b776f06bcaa337b`.
- Artifact retention expiry: 28 March 2027.

The generated `reports/attestation-verification.json` report was inspected. It records **12 wheels as `verified` and three as `no_attestation`, with zero verification failures**. The 12 verified attestations were accepted by the `pypi-attestations` verification API using the Sigstore production verifier, against their exact downloaded wheel distributions and the expected GitHub Actions publisher identities. The three wheels without attestations are affine 3.0.1, pyparsing 3.3.4 and pyproj 3.8.0.

A missing publish attestation is a provenance-evidence limitation. It is not, by itself, evidence that a package is malicious, compromised or unsafe. Conversely, successful signature, identity, trust-chain and transparency verification establishes the verified publisher provenance and distribution digest under the verifier's policy; it does not prove that the package source, build process, dependencies or resulting software are free of defects or malicious behaviour.

This closes the **cryptographic verification task for the 12 attestations returned by the PyPI Integrity API**. It does not close the broader geospatial dependency/licensing audit. Outstanding items remain:
1. Obtain and reconcile GDAL build options, enabled-driver dependency closure and statically incorporated third-party components for both GDAL builds.
2. Manually reconcile licences and notices for every bundled native component; the Python-distribution SBOM is not a complete native-library SBOM.
3. Resolve the separately bundled GEOS/GEOS C libraries in Rasterio against the explicitly approved exception scope.
4. Establish durable retention of the raw audit evidence before the GitHub Actions artifact expires.
5. Decide whether additional operating systems and architectures require validation; this evidence covers Linux x86_64 / CPython 3.13 only.

**Updated disposition:** PyPI attestation verification is **COMPLETE for 12/12 returned attestations**; three of the 15 wheel files have no attestation returned by the Integrity API. The overall geospatial dependency/licensing audit remains **NOT CLEARED FOR PRODUCTION DEPENDENCY FINALISATION**. No production dependency pins, new licence exception, Stage A geography work or implementation are authorised by this evidence result.
