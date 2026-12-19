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

- Shared configuration validation covers all declared Config fields, field types, finite numeric values, bounds and the households/population relationship. Configs are revalidated at simulation entry points, so invalid post-construction mutation is rejected.
- Public model boundaries validate seeds, random-number generators, statistic inputs and overflow-decay parameters.
- The sensitivity and targeted-interaction runners now validate CLI counts/seeds before creating output directories and construct valid small-population configurations at creation time.
- Sensitivity checkpoints now validate record shape, column schema, annual-year completeness and finite numeric payloads as well as their study fingerprint and payload digest.
- Unit tests cover valid and invalid configuration, mutated configuration, model inputs, runner CLI rejection, reproducibility, sensitivity checkpoint recovery, and targeted-interaction configuration/checkpoint execution.
- First successful CI baseline (before the latest checkpoint-hardening and targeted-runner test additions): 65 tests passed; combined statement/branch coverage was 78%. The coverage report showed the targeted-interaction runner as the largest remaining gap. The latest additions still require a fresh CI run before their results can be reported.
- File-based input validation remains to be completed where applicable; targeted-interaction checkpoint schema validation and broader malformed-persisted-data tests also remain open.
- Remaining work: obtain a fresh CI result for the latest commit; broaden tests for every public function and failure path; close uncovered lines and branches; review justified exclusions; and confirm all six test layers before declaring V2.0.5 complete.
