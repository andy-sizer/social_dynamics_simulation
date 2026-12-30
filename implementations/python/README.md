# Python Implementation

Python is the initial implementation language for Social Dynamics Simulation.

## Layout

- `src/social_dynamics_simulation/` — canonical Python package and maintained implementation.
- `src/` contains only the canonical `social_dynamics_simulation/` package; all 77 historical top-level compatibility modules have been deleted.
- `tests/` — automated tests, including legacy API, package identity and behavioural contracts.
- `examples/` — runnable examples and demonstration scenarios.
- `benchmarks/` — performance, scaling and reference workloads.
- `pyproject.toml` — installable package metadata, package discovery and optional dependency groups.
- `requirements.txt` and `requirements-dev.txt` — existing full-suite and development environment manifests; these remain useful for the current CI environment.
- The repository-root `pyproject.toml` remains Ruff/tooling configuration and is separate from this implementation-local package definition.

## Canonical package areas

- `core/` — time, configuration, validation, process contracts, observability, history, persistence and randomness.
- `scheduling/` — runtime, engines, adapters, compatibility, transfer and scheduler translators.
- `geography/` — world grids, provenance, importers, hydrology and rivers.
- `environment/` — environmental state, storms, water, river/floodplain and coupled processes.
- `social/` — groups, relationships, interactions, evidence, affiliation and collective action.
- `application/` — simulator composition, model history/state codec and registry adapters.
- `experiments/` — scenario runners, scheduler comparisons and validation experiments.
- `data/` — external reference-data adapters and provenance.
- `ui/` — non-developer simulator interface and observation/control contracts.
- `legacy/v2/` — frozen V2 model and experiment implementations.

The package architecture and migration acceptance criteria are defined in [V3 Python package architecture and migration plan](../../docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md). The detailed module/dependency audit is [here](../../docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md).

## Migration status

Canonical implementations have been relocated into the package: 77 non-initialiser modules and 33 package initialisers. All 77 historical top-level facades, including the V2 model/runner aliases, have been removed because every current consumer is project-controlled. V2.0.4's model, sensitivity runner and targeted-interaction modules remain under `legacy/v2`; all internal tests, runners, benchmarks and entry points must use those canonical paths. The test tree currently contains 95 Python test modules, including a negative guard against reintroducing any of the 77 removed top-level module names.

Most source moves use separate rename commits followed by facade commits. Three coupled water-process moves were made in a single tree commit with facades, so those three canonical paths do not have the same rename-detection history as the other moved modules. This is documented in the architecture record; history will not be rewritten.

Examples and benchmarks have been updated to use canonical package imports where appropriate. The Python CI workflow now builds and inspects both wheel and source distributions, smoke-tests the installed wheel, verifies an editable installation resolves to the canonical source package, compiles the V2.0.6 study entry point, and runs a lightweight study smoke test. The frozen V2.0.4 baseline test now resolves the source at its original historical path, and the V2.0.6 smoke command no longer relies on escaped shell continuations. The pinned Ruff 0.14.10 repair has applied the import-ordering, unused-import and formatting corrections; full-suite, coverage, packaging and editable-install results are being revalidated against the corrected integration commit.

## Installation

The V3 core package has no mandatory third-party runtime dependencies. From this directory, install it in editable mode with:

```bash
python -m pip install -e .
```

Install optional capabilities only when needed:

```bash
python -m pip install -e '.[legacy-v2]'
python -m pip install -e '.[geotiff]'
python -m pip install -e '.[geospatial-validation]'
python -m pip install -e '.[test,quality]'
```

`legacy-v2` supplies NumPy, pandas, Matplotlib and SciPy for the frozen V2 model and experiment runners. `geotiff` supplies NumPy and Rasterio for the GeoTIFF importer. `geospatial-validation` supplies the candidate Rasterio/Shapely/pyproj/Pyogrio stack and optional GeoPandas used by the compatibility checks; GeoPandas is not a core runtime requirement. These extras are not a licence clearance: the separately deferred native/transitive geospatial licence audit remains outstanding. The optional dependency declarations are initially unpinned and must be validated against the supported Python matrix before release pins are selected.

The distribution includes only the canonical `social_dynamics_simulation` package. The `py-modules` declaration has been removed, all project-owned imports have been migrated, and a test scans project-owned Python files for obsolete top-level imports.

## Development

For the existing full CI environment, use `python -m pip install -r requirements-dev.txt`. The Python CI workflow additionally builds both wheel and source distributions, installs the wheel, and checks canonical package imports. Structural changes must preserve model behaviour, deterministic results, checkpoint semantics and existing test meaning. Run applicable full verification gates against the exact integrated candidate before proposing a review PR.
