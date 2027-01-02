# Python Tests

The Python test suite is the software-correctness and scientific-evidence system for the Python implementation. Tests currently remain in this directory; do not infer their execution lane or scientific status from their filename alone.

## Start here

- [Test architecture](../../../docs/architecture/V3_PYTHON_TEST_ARCHITECTURE_001.md) — assurance levels, execution lanes, fixtures, determinism and migration policy.
- [Test inventory](../../../docs/architecture/V3_PYTHON_TEST_INVENTORY_001.md) — repository-wide inventory of the 116 test modules at the V3.0.8 baseline.

## Current practice

- Tests use pytest.
- The eight architecture markers are registered in `pyproject.toml`: `fast`, `integration`, `slow`, `scientific`, `external_data`, `benchmark`, `optional_dependency` and `nondeterministic`.
- Marker registration does not automatically classify tests or change CI selection. Existing tests are not bulk-marked; apply markers incrementally when a test's execution characteristics are understood.
- Compact, redistributable fixtures belong in `tests/fixtures`.
- The main Python CI currently runs the broad suite with two scheduler experiment/adapter modules excluded for a dedicated workflow.
- Some tests require optional dependencies or external scientific datasets.
- The current protected 100% line/branch coverage gate applies only to the explicitly listed V2/shared-validation modules; it is not a whole-suite coverage claim.
- Ruff coverage is maintained through an explicit file allow-list in the Python quality workflow.

## Adoption rule

The architecture documents define the target. Existing tests are not all classified or migrated yet. New tests should follow the architecture; existing tests should be classified and adapted incrementally when touched. Do not move or delete tests solely to make the directory look organised.
