# Python Tests

The Python test suite is the software-correctness and scientific-evidence system for the maintained V3 implementation. Tests currently remain in this directory; do not infer their execution lane or scientific status from their filename alone.

## Start here

- Test architecture — assurance levels, execution lanes, fixtures, determinism and migration policy.
- Test inventory — repository-wide inventory and test-module classification.

## Current practice

- Tests use pytest.
- The eight architecture markers are registered in pyproject.toml: fast, integration, slow, scientific, external_data, benchmark, optional_dependency and nondeterministic.
- Marker registration does not automatically classify tests or change CI selection. Apply markers incrementally when a test's execution characteristics are understood.
- Compact, redistributable fixtures belong in tests/fixtures.
- The main Python CI runs the broad V3 suite, with scheduler experiment/adapter modules handled by their dedicated workflow.
- Some tests require optional dependencies or external scientific datasets.
- Coverage is reported as an assurance diagnostic; no legacy V1/V2 coverage gate is retained.
- Ruff coverage is maintained through the explicit file allow-list in the Python quality workflow.

## Adoption rule

The architecture documents define the target. Existing tests are classified and adapted incrementally when touched. Do not move or delete tests solely to make the directory look organised.
