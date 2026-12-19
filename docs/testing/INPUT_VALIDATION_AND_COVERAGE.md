# V2.0.5 Input Validation and Test Coverage Plan

## Scope

This is one V2.0.5 engineering change: reject invalid data at program boundaries and build a systematic unit-testing foundation. It does not add scientific mechanisms or change intended model behaviour.

Validation must cover:
- Configuration objects, including field types, finite numeric values, permitted ranges and cross-field constraints.
- Public model function arguments, including random-number generator and seed inputs.
- Numeric sequences and derived-statistic inputs.
- Command-line arguments and output destinations.
- Experiment-design inputs, checkpoint metadata and persisted result data as those interfaces are brought under test.

Invalid inputs should fail early with clear `ValueError` messages, before simulation state is mutated or expensive work begins. Do not silently coerce malformed values or substitute defaults for invalid user-supplied data.

## Coverage: what “full” means

- **Line coverage:** every executable statement in the in-scope Python modules is executed by at least one test.
- **Branch coverage:** every decision outcome (true/false, and each relevant alternative) is exercised.
- **Behavioural assertions:** tests verify results, state changes, accounting invariants, error behaviour and reproducibility. A high coverage percentage alone does not establish correctness.

CI now reports line and branch coverage using pytest-cov. Initially this is measurement-only: no arbitrary threshold is imposed before the current baseline is known.

## Target before V2.0.6

Aim for 100% line and branch coverage of the supported production Python modules and validation helpers, with documented, justified exclusions only for genuinely unreachable defensive code or environment-specific integration boundaries. Test modules and generated code are not included in the production-code denominator.

The six-layer V2.0.5 testing model remains in force:
1. Unit tests
2. API contract tests
3. Property-based tests
4. Integration tests
5. Regression tests
6. Statistical/reproducibility tests

Coverage is one quality measure within this programme, not a replacement for the six layers.

## Current status

- Shared configuration validation and validation of several public model inputs have been introduced.
- Initial positive and negative unit tests have been added.
- CI reports both line and branch coverage.
- Remaining work: extend validation to all experiment/CLI/file/checkpoint boundaries; expand tests across all public functions and failure paths; measure the initial coverage baseline; close uncovered lines and branches; review exclusions; and confirm all six test layers before declaring V2.0.5 complete.
