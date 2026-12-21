# Python Coding Standards

**Project:** Social Dynamics Simulation  
**Document ID:** V3-ENG-PY-001  
**Status:** Adopted project standard; Ruff enforcement verified for the V3 allow-list  
**Applies to:** New and actively maintained V3 Python source and tests  
**Python target:** CPython 3.13  
**Last updated:** 21 December 2026

## 1. Purpose and scope

This document defines conventions for readable, maintainable, testable and reproducible scientific software. Coding conventions support these goals; they do not establish that a scientific mechanism or result is valid.

The standard applies to new V3 Python code and V3 code that is actively changed. It does not authorise reformatting, refactoring or behavioural changes to frozen V1/V2 material. In particular, the legacy `implementations/python/src/social_dynamics.py` module remains outside the initial Ruff scope. Any expansion of scope must be deliberate and preserve historical behaviour.

## 2. Adopted standards

The project adopts the following guidance:

- **PEP 8 — Style Guide for Python Code:** naming, whitespace, layout, imports and readability.
- **PEP 20 — The Zen of Python:** explicitness, simplicity, readability, practicality and errors that should not pass silently.
- **PEP 257 — Docstring Conventions:** clear module and public-interface docstrings.
- **PEP 484 — Type Hints:** annotations for public interfaces and important internal boundaries.
- **PEP 526 — Syntax for Variable Annotations:** annotations where they improve clarity.
- **PEP 585 and PEP 604:** modern built-in generic types and union syntax, consistent with Python 3.13.

These are applied pragmatically. PEP guidance does not replace project-specific API contracts or scientific review.

## 3. Formatting and linting

Ruff is the single initial tool for automated linting, import sorting and formatting.

- Repository configuration: root `pyproject.toml`.
- Pinned development dependency: `implementations/python/requirements-dev.txt`.
- Python target: 3.13.
- Enforced lint rule families: `E4`, `E7`, `E9`, `F` and `I`.
- Formatter: four-space indentation, double quotes and 88-character line length.

The GitHub Actions workflow `.github/workflows/python-quality.yml` runs `ruff check` and `ruff format --check` against an explicit allow-list of V3 source modules and their V3 tests. New V3 modules and tests must be added to that allow-list in the same change that introduces them. The scope deliberately excludes frozen V1/V2 code; the legacy `social_dynamics.py` module is also explicitly excluded by the Ruff configuration.

Run from the repository root:

```bash
python -m pip install -r implementations/python/requirements-dev.txt
```

Run the exact Ruff commands and file list in `.github/workflows/python-quality.yml` locally. To apply fixes, use `ruff check --fix` and `ruff format` only on the V3 files being changed. Review every automatic fix and resulting diff; do not use broad automatic fixes as a substitute for understanding a possible semantic change.

Do not run competing formatters over the same files.

## 4. Naming, layout and imports

- Use `snake_case` for modules, functions, methods and variables.
- Use `PascalCase` for classes and `UPPER_SNAKE_CASE` for constants.
- Prefer descriptive names and use domain terms consistently with the V3 glossary and API contracts.
- Keep imports at module scope, grouped and sorted by Ruff.
- Avoid wildcard imports.
- Keep functions cohesive; extract helpers when they clarify a distinct operation.
- Avoid hidden side effects, mutable default arguments and broad exception handling.
- Use context managers for managed resources.

## 5. Docstrings and type annotations

- Add a module docstring to new modules.
- Add docstrings to public classes, functions and methods. Private helpers need docstrings when their purpose or constraints are not obvious.
- Use triple-double-quoted docstrings with a concise summary and useful detail.
- Annotate public function and method parameters and return values.
- Annotate important data structures, state boundaries and non-obvious variables.
- Prefer built-in collection types such as `list[str]`, `dict[str, int]` and `tuple[int, ...]`.
- Use `X | None` for optional values.
- Avoid `Any` where a more precise type is practical. Keep unavoidable dynamic-boundary use local and explain it.
- Do not add annotations that obscure simple expressions or imply guarantees the runtime does not enforce.

A strict static type checker (mypy or Pyright) is not yet a CI gate. The project will first establish consistent annotations and API contracts, then select and configure a checker with an explicit strictness policy. Do not claim static type verification has passed until that gate exists and is verified.

## 6. Design and scientific-software principles

1. Make scientific rules explicit and separate them from I/O, reporting, plotting and user-interface concerns.
2. Keep public interfaces small, documented and covered by API contract tests.
3. Validate external inputs at module boundaries; distinguish invalid, absent, unknown and zero values where the domain requires it.
4. Prefer immutable records and explicit state transitions where they improve auditability.
5. Keep random-number generation explicit and injectable; avoid hidden global random state.
6. Preserve deterministic behaviour under a fixed configuration and seed, and record enough provenance to reproduce runs.
7. Make units, time conventions, interval boundaries and identifier semantics explicit.
8. Do not silently repair, coerce or discard scientifically meaningful input.
9. Keep diagnostics observational; reporting code must not mutate model state.
10. Do not encode a scientific hypothesis as a default rule merely because it is convenient to implement.

Type annotations, lint success and test coverage do not demonstrate scientific validity. Scientific assumptions, operational definitions, calibration, sensitivity and empirical evidence require separate review.

## 7. Testing expectations

New or materially changed V3 code must use the applicable layers of the project testing model:

- unit tests;
- API contract tests;
- property-based tests where invariants or broad input spaces warrant them;
- integration tests across module boundaries;
- regression tests;
- statistical and reproducibility tests for stochastic or scientific behaviour.

Tests should use descriptive names, deterministic fixtures where possible, explicit seeds and assertions about observable behaviour. Avoid tests that merely duplicate implementation details. Do not weaken a scientific invariant simply to make a test pass.

The existing Python workflow retains its current test, coverage and compilation gates. Ruff is an additional code-quality gate, not a replacement.

## 8. Dependencies and local workflow

Runtime dependencies remain in `implementations/python/requirements.txt`. Development-only tools belong in `implementations/python/requirements-dev.txt`. Ruff is pinned as a development dependency and is not a runtime dependency.

For local development, install the development requirements, run Ruff checks, run focused tests for changed modules, then run the broader Python test suite. CI is the authoritative execution record when local execution is unavailable.

## 9. Change control

- Apply this standard to all new V3 Python code from adoption onward.
- When modifying existing V3 modules, bring touched modules into compliance where practical and include the cleanup in the same reviewed change.
- Do not bulk-reformat unrelated files.
- Keep exceptions narrow, documented and justified.
- Changes to Ruff rules, Python target version, formatter settings or scope require corresponding updates to this document and the project decision/document registers.
- Revisit static type-checking after public API annotations and contracts have matured.

## 10. Adoption and verification record

The user approved adoption and implementation of the Python standards on 21 December 2026. Ruff configuration, a pinned development dependency and focused GitHub Actions enforcement have been introduced on the V3 development branch. The workflow checks an explicit V3 allow-list and intentionally excludes frozen V1/V2 material. Strict static type checking remains deferred.

The initial CI run exposed import-order findings. These were corrected iteratively. Final verification and integration: the standards change was merged directly into `v3.0.1` by merge commit `6499e62f4fc28f24d3fbc88c629dfd2f37f27b0c`. On that exact merged commit, Python Code Quality passed (run `50754615347`), repository-wide Python CI passed (run `50754615253`), and the V3 Python Prototype CI passed (run `50754615294`). These runs include Ruff linting, changed-file formatting, the repository test suite, compilation, existing coverage gates, and the focused group-registry/schedule checks. The formatter checks changed V3 Python files only; the lint allow-list remains explicit. No strict static type checker is claimed.
