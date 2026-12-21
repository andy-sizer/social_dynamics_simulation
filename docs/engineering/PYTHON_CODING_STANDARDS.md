# Python Coding Standards

**Project:** Social Dynamics Simulation  
**Document ID:** V3-ENG-PY-001  
**Status:** Adopted project standard; automated enforcement applies to V3 Python modules and tests  
**Applies to:** New and actively maintained V3 Python source and tests  
**Python target:** CPython 3.13  
**Last updated:** 21 December 2026

## 1. Purpose and scope

This document defines the coding conventions for the Python implementation. The aim is readable, maintainable, testable and reproducible scientific software. Coding conventions support these goals; they do not establish that a scientific mechanism or result is valid.

The standard applies to new V3 Python code and V3 code that is actively changed. It does not authorise reformatting, refactoring or behavioural changes to frozen V1/V2 material. In particular, the legacy `implementations/python/src/social_dynamics.py` module remains outside the initial Ruff scope. Any expansion of scope must be deliberate and must preserve historical behaviour.

## 2. Adopted standards

The project adopts the following guidance:

- **PEP 8 — Style Guide for Python Code:** naming, whitespace, layout, imports and general readability.
- **PEP 20 — The Zen of Python:** explicitness, simplicity, readability, practicality, and errors that should not pass silently.
- **PEP 257 — Docstring Conventions:** docstrings for modules and public interfaces, using clear summaries and useful detail.
- **PEP 484 — Type Hints:** annotations for public interfaces and important internal boundaries.
- **PEP 526 — Syntax for Variable Annotations:** annotations where they improve clarity.
- **PEP 585 and PEP 604:** modern built-in generic types and union syntax, consistent with the Python 3.13 target.

These are applied pragmatically. A PEP is guidance for maintainable Python, not a substitute for project-specific API contracts or scientific review.

## 3. Formatting and linting

Ruff is the single initial tool for automated linting, import sorting and formatting.

The repository configuration is in the root `pyproject.toml`. The development dependency is pinned in `implementations/python/requirements-dev.txt`.

The initial enforced lint rule families are:

- `E4`, `E7`, `E9`: core pycodestyle errors;
- `F`: Pyflakes correctness checks;
- `I`: import sorting.

The formatter uses four-space indentation, double quotes and an 88-character line length. Ruff's formatter is authoritative; do not run competing formatters over the same files.

Run from the repository root:

```bash
python -m pip install -r implementations/python/requirements-dev.txt
See the explicit current V3 file allow-list in `.github/workflows/python-quality.yml`. Run the same `ruff check` and `ruff format --check` commands against that list locally; do not pass the entire shared source or test directories.
```

To apply formatting locally:

```bash
Apply `ruff check --fix` and `ruff format` only to the V3 files being changed. Review every automatic fix and resulting diff.
```

Review every automatic fix and resulting diff. Do not use broad automatic fixes as a substitute for understanding a possible semantic change.

The focused GitHub Actions workflow runs these checks over all Python files in the V3 source and test directories. The root Ruff configuration explicitly excludes the frozen legacy module `implementations/python/src/social_dynamics.py`; `force-exclude` ensures that exclusion also applies when a directory or explicit path is passed. Other V3 Python modules and tests are not silently omitted because of their filenames.

## 4. Naming, layout and imports

- Use `snake_case` for modules, functions, methods and variables.
- Use `PascalCase` for classes and `UPPER_SNAKE_CASE` for constants.
- Prefer descriptive names over abbreviations; use domain terms consistently with the V3 glossary and API contracts.
- Keep imports at module scope, grouped and sorted by Ruff.
- Avoid wildcard imports.
- Keep functions cohesive and reasonably small; extract a helper when it clarifies a distinct operation, not merely to reduce line count.
- Avoid hidden side effects, mutable default arguments and broad exception handling.
- Use context managers for managed resources.

## 5. Docstrings and type annotations

- Add a module docstring to new modules.
- Add docstrings to public classes, functions and methods. Private helpers need docstrings when their purpose or constraints are not obvious.
- Use triple-double-quoted docstrings. Begin with a concise summary; add parameter, return, exception, invariant or scientific caveats where useful.
- Annotate public function and method parameters and return values.
- Annotate important data structures, state boundaries and non-obvious variables.
- Prefer built-in collection types such as `list[str]`, `dict[str, int]` and `tuple[int, ...]`.
- Use `X | None` for optional values.
- Avoid `Any` where a more precise type is practical. If `Any` is necessary at an external or dynamic boundary, keep it local and explain why.
- Do not add annotations that obscure a simple expression or pretend to provide guarantees the runtime does not enforce.

A strict static type checker (mypy or Pyright) is not yet a CI gate. The project will first establish consistent annotations and API contracts, then select and configure a checker with an explicit strictness policy. Until that decision is made, do not claim static type verification has passed.

## 6. Design and scientific-software principles

Apply PEP 20 and the project architecture as follows:

1. Make scientific rules explicit and separate them from I/O, reporting, plotting and user-interface concerns.
2. Keep public interfaces small, documented and covered by API contract tests.
3. Validate external inputs at module boundaries; distinguish invalid, absent, unknown and zero values where the domain requires it.
4. Prefer immutable records and explicit state transitions where they improve auditability.
5. Keep random-number generation explicit and injectable; avoid hidden global random state.
6. Preserve deterministic behaviour under a fixed configuration and seed, and record enough provenance to reproduce runs.
7. Make units, time conventions, interval boundaries and identifier semantics explicit.
8. Do not silently repair, coerce or discard scientifically meaningful input.
9. Keep diagnostics observational: do not let reporting code mutate model state.
10. Do not encode a scientific hypothesis as a default rule merely because it is convenient to implement.

Type annotations, lint success and test coverage do not demonstrate scientific validity. Scientific assumptions, operational definitions, calibration, sensitivity and empirical evidence require their own review.

## 7. Testing expectations

New or materially changed V3 code must be covered by the applicable layers of the project testing model:

- unit tests;
- API contract tests;
- property-based tests where invariants or broad input spaces warrant them;
- integration tests across module boundaries;
- regression tests;
- statistical and reproducibility tests for stochastic or scientific behaviour.

Tests should use descriptive names, deterministic fixtures where possible, explicit seeds, and assertions about observable behaviour. Avoid tests that merely duplicate implementation details. Do not weaken a scientific invariant simply to make a test pass.

The existing repository Python workflow retains its current test, coverage and compilation gates. The Ruff workflow is an additional code-quality gate, not a replacement.

## 8. Dependencies and local workflow

Runtime dependencies remain in `implementations/python/requirements.txt`. Development-only tools belong in `implementations/python/requirements-dev.txt`. Do not add Ruff to runtime dependencies.

For local development, install the development requirements, run Ruff checks, run the focused tests for the changed module, then run the broader Python test suite. CI remains the authoritative execution record when local execution is unavailable.

## 9. Change control

- Apply this standard to all new V3 Python code from adoption onward.
- When modifying existing V3 modules, bring the touched module into compliance where practical and include the cleanup in the same reviewed change.
- Do not bulk-reformat unrelated files.
- Any exception must be narrow, documented and justified in code or configuration.
- Changes to Ruff rules, Python target version, formatter settings or scope require a corresponding update to this document and the project decision/document registers.
- Revisit static type-checking after public API annotations and contracts have matured.

## 10. Adoption record

The user explicitly approved adoption and implementation of the proposed Python standards on 21 December 2026. Ruff configuration and focused CI enforcement are being introduced on the V3 development branch. The allow-list is intentionally limited to V3 source and tests; successful CI verification is still required before this work is considered complete. The initial scope deliberately excludes frozen V1/V2 source and does not claim that a strict type checker is active.
