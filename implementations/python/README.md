# Python Implementation

Python is the initial implementation language for Social Dynamics Simulation.

## Layout

- `src/social_dynamics_simulation/` — canonical Python package and maintained implementation.
- `src/*.py` — compatibility facades preserving historical top-level imports; new implementation code belongs in the canonical package.
- `tests/` — automated tests, including legacy API, package identity and behavioural contracts.
- `examples/` — runnable examples and demonstration scenarios.
- `benchmarks/` — performance, scaling and reference workloads.
- `requirements.txt` and `requirements-dev.txt` — current environment dependency sets.
- The repository-root `pyproject.toml` remains Ruff/tooling configuration. Implementation-local package metadata and editable-install instructions are pending a packaging decision.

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

## Development

Use the repository's documented Python environment and CI workflows. Structural changes must preserve model behaviour, deterministic results, checkpoint semantics and existing test meaning. Run applicable full verification gates against the exact integrated candidate before proposing a review PR.
