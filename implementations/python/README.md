# Python Implementation

Python is the initial implementation language for Social Dynamics Simulation.

## Layout

- `src/social_dynamics_simulation/` — canonical Python package and maintained implementation.
- `src/*.py` — compatibility facades preserving historical top-level imports; new implementation code belongs in the canonical package.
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

Canonical implementations have been relocated into the package: 77 non-initialiser modules and 33 package initialisers. The 77 historical flat module names remain as compatibility facades/re-exports. V2.0.4's model, sensitivity runner and targeted-interaction modules are grouped under `legacy/v2`; top-level facades preserve their public imports and command-line entry points. The test tree currently contains 112 Python test modules.

Most source moves use separate rename commits followed by facade commits. Three coupled water-process moves were made in a single tree commit with facades, so those three canonical paths do not have the same rename-detection history as the other moved modules. This is documented in the architecture record; history will not be rewritten.

Examples and benchmarks have been updated to use canonical package imports where appropriate. Final full-suite verification on one exact SHA and implementation-local packaging/editable-install verification remain outstanding.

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

The 77 historical top-level module names are included as compatibility modules in the distribution as well as the canonical `social_dynamics_simulation` package. This is necessary because some canonical application composition modules still use those compatibility import paths. The canonical package is the preferred import surface for new code.

## Development

For the existing full CI environment, use `python -m pip install -r requirements-dev.txt`. The Python CI workflow additionally builds both wheel and source distributions, installs the wheel, and checks canonical and compatibility imports. Structural changes must preserve model behaviour, deterministic results, checkpoint semantics and existing test meaning. Run applicable full verification gates against the exact integrated candidate before proposing a review PR.
