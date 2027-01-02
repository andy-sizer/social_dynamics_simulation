# Python Library Inventory and Rust/Julia Portability Assessment

**Document ID:** SDS-ENG-LANG-PORT-001  
**Version:** 0.1  
**Date:** 3 January 2027  
**Status:** Initial repository-grounded assessment; candidates, not implementation approvals

## 1. Executive findings

- V3 core has **no mandatory third-party runtime dependencies**. Its simulation, scheduler, social, environmental and application layers use Python's standard library and SDS-owned code.
- Declared third-party packages support legacy V2 analysis, optional geographic-data ingestion/validation, IMERG HDF5 input, testing, quality checks and packaging.
- Every declared library has a plausible Rust and Julia route. No whole library is completely absent in either ecosystem. The main gaps are one-to-one API parity and the integration of specialist packages.
- The hardest broad replacements are SciPy, Matplotlib and the complete GeoPandas convenience layer. SDS's actual use is substantially narrower than those libraries' full APIs.
- The main cross-language work is porting SDS-owned scientific rules, scheduling, deterministic execution, state/history and scenario formats, then proving equivalence with shared conformance tests.

Effort ranges below are approximate person-weeks for an experienced developer to implement the **SDS functionality actually identified**, not to reproduce all upstream library features. They exclude general language learning, full UI development and scientific redesign.

## 2. Actual Python inventory

Evidence: `implementations/python/pyproject.toml`, `requirements.txt`, `README.md`, source-import searches and the existing Python source/module dependency audit.

| Library/tool | Actual SDS purpose | Classification |
|---|---|---|
| NumPy | Numeric arrays in V2 analysis and GeoTIFF import | Optional: `legacy-v2`, `geotiff` |
| pandas | Tabular V2 model and experiment analysis | Optional: `legacy-v2` |
| Matplotlib | V1/V2 charts and plots | Optional: `legacy-v2` |
| SciPy | Scientific/statistical calculations; Student-t distribution in V2 study paths | Optional: `legacy-v2` |
| Rasterio | GeoTIFF raster input, CRS, transforms and resampling | Optional: `geotiff` |
| Shapely | Planar vector geometry in geospatial validation | Optional: `geospatial-validation` |
| pyproj | Coordinate reference systems and transformations | Optional: `geospatial-validation` |
| Pyogrio | Vector GIS I/O through GDAL/OGR | Optional: `geospatial-validation` |
| GeoPandas | Geographic-table convenience and validation | Optional: `geospatial-validation`; not V3 core |
| h5py | Optional HDF5 reader for IMERG precipitation data | Optional: `imerg` |
| pytest | Test runner | Development: `test` |
| pytest-cov | Test coverage reporting | Development: `test` |
| Hypothesis | Property-based testing | Development: `test` |
| Ruff | Linting, import ordering and formatting | Development: `quality`; pinned 0.14.10 |
| setuptools | PEP 517/621 package build backend | Build infrastructure |

The broad `requirements.txt` is a development/CI environment list, not a list of mandatory V3 runtime dependencies. The implementation-local `pyproject.toml` is the better dependency classification.

### Native/transitive geospatial engines

Rasterio and Pyogrio sit over **GDAL/OGR** (raster/vector drivers and I/O); Shapely uses **GEOS** (computational geometry); pyproj uses **PROJ** (coordinate systems and transformations). These are not separate direct Python dependencies in project metadata, but Rust and Julia can bind to the same native engines. Reusing them is generally preferable to independently reimplementing GIS formats and projection standards.

The deferred native/transitive geospatial licence audit remains separate. This report does not complete or supersede it.

## 3. Rust equivalents

| Python | Rust candidate(s) | Coverage and SDS effort |
|---|---|---|
| NumPy | `ndarray`; `nalgebra` or `faer`; `ndarray-linalg` | Strong N-D arrays and numerical operations; API differs. **Low: 1–3 weeks** |
| pandas | `Polars`, `DataFrame` crate | Strong tabular processing, not pandas API parity. **Low–medium: 2–4 weeks** |
| Matplotlib | `Plotters`; `egui_plot` for interactive plots | Static charts are available; broad interactive scientific plotting is less unified. **Medium: 3–6 weeks** |
| SciPy | `peroxide`, `nalgebra`, `statrs`, `argmin`, `rustfft`, specialist ODE/interpolation crates | No single full replacement; specialist components exist. Current Student-t/statistics subset: **1–2 weeks**; broad SciPy parity: **12–24+ weeks** |
| Rasterio | `gdal` crate + `ndarray` | GDAL bindings cover raster I/O, metadata, CRS and warping. Validate native GDAL deployment and crate API. **2–4 weeks** |
| Shapely | `geo` + `geo-types`; `geos` crate | Useful geometry algorithms and GEOS bindings; no identical Shapely API. **2–5 weeks** |
| pyproj | `proj` crate | PROJ bindings; primarily an adapter/API migration. **1–2 weeks** |
| Pyogrio | `gdal` crate (OGR vector I/O) | Same underlying GDAL/OGR capabilities; build a narrow SDS adapter. **2–4 weeks** |
| GeoPandas | `Polars` + `geo-types`/`geo` + `gdal` + spatial-index crates | No single integrated spatial DataFrame equivalent identified. **4–8 weeks** for SDS subset |
| h5py | `hdf5` crate; pure-Rust HDF5 implementations also exist | HDF5 datasets/groups/attributes and N-D I/O are available; validate exact filters and IMERG types. **2–4 weeks** |
| pytest | Rust built-in test harness; `rstest` | Built-in unit/integration testing. **1–2 weeks** to migrate tests/conventions |
| pytest-cov | `cargo-llvm-cov` or `cargo-tarpaulin` | Coverage collection/reporting exists. **Under 1 week** |
| Hypothesis | `proptest` or `quickcheck` | Property generation and shrinking; Proptest is explicitly Hypothesis-inspired. **1–3 weeks** |
| Ruff | `rustfmt` + `clippy` + compiler diagnostics | Different tools, but integrated standard Rust quality workflow. **Under 1 week** |
| setuptools | Cargo | Native build/package workflow; no recreation. **Negligible** |

**Rust gaps/cautions:** SciPy breadth is fragmented across crates; GeoPandas-style geometry-aware tabular convenience is the largest integration gap. Plotters can generate reports/charts, but a live scenario editor and rich interactive map explorer need separate UI/visualisation choices. GDAL/PROJ/GEOS/HDF5 bindings reuse established native libraries; insisting on pure Rust would increase effort and could reduce format compatibility.

## 4. Julia equivalents

| Python | Julia candidate(s) | Coverage and SDS effort |
|---|---|---|
| NumPy | Built-in `Array`, `LinearAlgebra`, `Statistics`, `SparseArrays`; `StaticArrays.jl` | Very strong; arrays are built into Julia. **1–2 weeks** |
| pandas | `DataFrames.jl`, `Tables.jl`, `CSV.jl` | Strong tabular workflow. **1–3 weeks** |
| Matplotlib | `Makie.jl` (CairoMakie/GLMakie) or `Plots.jl` | Strong scientific plotting, different API. **2–4 weeks** |
| SciPy | `Distributions.jl`, `StatsBase.jl`, `Optim.jl`, `DifferentialEquations.jl`, `Interpolations.jl`, `FFTW.jl`, `SpecialFunctions.jl` | Broad coverage distributed across packages. Current statistical subset: **1–2 weeks**; broad selected parity: **6–12+ weeks** |
| Rasterio | `ArchGDAL.jl`, `Rasters.jl`, `GeoArrays.jl` | Strong raster I/O and spatial-array abstractions. **2–4 weeks** |
| Shapely | `LibGEOS.jl`, `GeometryOps.jl`, `GeometryBasics.jl` | Geometry functions exist; LibGEOS documents incomplete coverage of GEOS API. **2–5 weeks** |
| pyproj | `Proj.jl` | PROJ wrapper. **1–2 weeks** |
| Pyogrio | `ArchGDAL.jl` / `GDAL.jl` | GDAL/OGR vector access with higher-level Julia interface. **2–4 weeks** |
| GeoPandas | `GeoDataFrames.jl` + `DataFrames.jl` + `GeoInterface.jl` + `ArchGDAL.jl` | A package explicitly inspired by GeoPandas exists; test exact API/edge cases. **2–5 weeks** |
| h5py | `HDF5.jl` | Established HDF5 interface. **1–2 weeks** |
| pytest | Julia `Test` standard library | Built-in testsets/assertions. **1–2 weeks** to migrate conventions |
| pytest-cov | `Coverage.jl` | Coverage collection and CI reporting. **Under 1 week** |
| Hypothesis | `Supposition.jl` | Hypothesis-inspired generation, shrinking, stateful testing and deterministic replay. **1–3 weeks** |
| Ruff | `JuliaFormatter.jl`; complementary `JET.jl`/`Aqua.jl` | Formatting and static quality tools, not exact Ruff parity. **1–2 weeks** |
| setuptools | Julia `Pkg` | Native package management/build conventions. **Negligible** |

**Julia gaps/cautions:** Julia's built-in array support reduces the need for a NumPy-style dependency. The ecosystem has direct GIS counterparts, including GeoDataFrames, Rasters, ArchGDAL, Proj, GeoInterface and LibGEOS. LibGEOS coverage is not complete, so test the precise operations SDS requires. Prefer Supposition over the older PropCheck package, which is in maintenance mode.

## 5. What is missing and what would need recreating?

No declared library is wholly without a Rust or Julia route. What is missing is mostly **full API parity or one unified package**, not the underlying capability.

| Gap | Rust estimate | Julia estimate |
|---|---:|---:|
| Full SciPy breadth and coherent single API | 12–24+ weeks | 6–12+ weeks for a selected broad subset |
| Broad Matplotlib API/interactive plotting parity | 8–16 weeks for a broad plotting layer | 3–6 weeks if Makie/Plots suffice |
| GeoPandas-style integrated spatial DataFrame convenience | 4–8 weeks | 2–5 weeks |
| Complete Shapely/GEOS operation parity | 2–8 weeks for defined SDS subset; much longer for full API | 2–8 weeks for defined SDS subset |
| Hypothesis-like property test migration | 1–3 weeks | 1–3 weeks |
| Build, coverage, formatting and lint CI setup | No recreation; allow 1–3 weeks for workflow setup | No recreation; allow 1–3 weeks for workflow setup |

These estimates assume SDS builds narrow adapters and implements only the functionality actually used. They are not estimates for recreating upstream libraries in full.

## 6. The bigger cross-language task: SDS itself

The most consequential work is not replacing Python packages. It is porting SDS-owned scientific behaviour. Shared, language-neutral contracts and conformance tests should cover:

1. **Canonical world/spatial model:** grid and raster layers, vector features, CRS, no-data semantics, provenance and common import normalisation.
2. **Environmental processes:** rainfall, runoff, rivers, floodplains, storms, droughts and later hazards; preserve process ordering and physical invariants.
3. **Time and scheduling:** integer ticks, half-open intervals, event ordering, scheduler switching, pending process continuation and complete pre/post-switch run history.
4. **Randomness/reproducibility:** seed handling, stream partitioning, checkpoint/restore and deterministic continuation. Identical random streams across languages must not be assumed; specify whether conformance requires identical traces or statistically equivalent outcomes.
5. **Social/demographic rules:** group membership, relationships, households, individual transitions and event evidence.
6. **Persistence/interchange:** versioned scenario, configuration, checkpoint, observation and history schemas.
7. **Scenario tools:** editing, imported/procedural geography, diagnostics, visualisation and experiment reporting.

A package-equivalence table cannot estimate these model-porting tasks accurately.

## 7. Recommended approach

1. Do not begin by rewriting libraries. Keep Python as the reference implementation while the scientific model evolves.
2. Keep V3 core independent of optional numerical/GIS packages; isolate file-format and geometry dependencies behind adapters.
3. Define shared conformance fixtures before any port: deterministic scenarios, event timelines, scheduler-switch cases, water-balance checks, spatial import fixtures, checkpoint/restart and expected observations.
4. Prototype one vertical slice in each candidate language: terrain + rainfall + runoff + river/floodplain, including import, scheduling and output.
5. Compare correctness first, then throughput, memory, startup, portability and implementation complexity on the same scenarios/hardware.
6. Choose based on measured needs. Rust is attractive for a strongly typed deployable engine and systems integration; Julia is attractive for scientific development, numerical experimentation and analysis.

## 8. Initial conclusion

Both languages are viable for the currently used SDS capabilities. **Julia has the closer scientific-computing and GeoPandas-style ecosystem match. Rust has strong building blocks but needs more composition and adapter work**, particularly for broad scientific statistics and integrated spatial tables.

Recreating complete Python libraries would be unnecessary and disproportionate. Port the small, explicit capability subset SDS uses, while preserving SDS scientific behaviour through shared contracts and conformance tests.

## 9. References

### Repository evidence
- `implementations/python/pyproject.toml`
- `implementations/python/requirements.txt`
- `implementations/python/README.md`
- `docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md`
- `docs/geography/V3_GEOGRAPHY_PYTHON_TECHNOLOGY_EVALUATION_001.md`

### Rust
- ndarray: https://docs.rs/ndarray/
- Polars: https://docs.rs/polars/
- Peroxide: https://docs.rs/peroxide/
- Plotters: https://docs.rs/plotters/
- GeoRust ecosystem: https://georust.org/
- GDAL bindings: https://github.com/georust/gdal
- PROJ bindings: https://github.com/georust/proj
- HDF5: https://docs.rs/hdf5/
- Proptest: https://docs.rs/proptest/

### Julia
- DataFrames.jl: https://dataframes.juliadata.org/
- Makie: https://docs.makie.org/
- JuliaGeo: https://juliageo.org/
- ArchGDAL: https://github.com/yeesian/ArchGDAL.jl
- Rasters: https://github.com/rafaqz/Rasters.jl
- GeoDataFrames: https://github.com/evetion/GeoDataFrames.jl
- LibGEOS: https://github.com/JuliaGeo/LibGEOS.jl
- Proj: https://github.com/JuliaGeo/Proj.jl
- HDF5.jl: https://github.com/JuliaIO/HDF5.jl
- Supposition.jl: https://github.com/Seelengrab/Supposition.jl
- Coverage.jl: https://github.com/JuliaCI/Coverage.jl
- JuliaFormatter: https://github.com/JuliaEditorSupport/JuliaFormatter.jl


## 10. Clarification of purpose and decision status

The Rust/Julia comparison began as exploratory curiosity about ecosystem coverage and missing capabilities. It is **not** a proposal to migrate SDS, a commitment to support three implementations, or a language-selection exercise. The comparison is retained as a reference inventory only.

The only currently identified practical reason to consider a Rust or Julia implementation is a demonstrated performance limitation in the Python simulator. No such limitation, nor a need to change languages, is established by this assessment.

If performance evidence later justifies an experiment, the appropriate next step is a deliberately limited, representative subset implemented in Rust and Julia alongside the Python reference. It should be stress-tested at increasing scales and benchmarked on the same hardware and scenarios. The subset should cover both computationally intensive environmental/spatial work and less numerical workloads such as agents, social interactions and event scheduling; an isolated numerical microbenchmark would not establish whole-simulator benefit.

Comparison must include simulation throughput/runtime, memory use, scaling with population, environmental resolution and event volume, plus startup/compilation costs and parallel scaling where relevant. Scientific and behavioural equivalence must be established first using shared fixtures and explicit numerical tolerances. A faster but behaviourally divergent implementation is not a successful port.

Until such measurements show a material advantage that matters to SDS, Python remains the reference and implementation language. This document makes no recommendation to migrate or to begin a port.
