# Python Test and CI Warning Policy

**Document ID:** SDS-QA-WARN-001  
**Version:** 1.0  
**Date:** 2 January 2027  
**Status:** Adopted for V3 development and CI.

## Policy

The default acceptable warning count for supported Python CI test and quality checks is **zero**.

Warnings must not be treated as harmless output or allowed to accumulate. A warning can indicate deprecated APIs, invalid assumptions, changing dependency behaviour, numerical problems or environmental incompatibilities that may become failures later.

## Required practice

1. Run the Python test suite with warnings promoted to errors (currently `pytest -W error` in Python CI).
2. Fix the underlying cause of warnings in project code and tests. Do not silence warnings merely to obtain a clean log.
3. Remove informational diagnostics that are incorrectly emitted through the Python warning system; use assertions or normal diagnostic output where appropriate.
4. Keep dependencies and CI actions current enough to avoid known deprecation warnings from supported toolchains.
5. If a third-party warning cannot reasonably be fixed immediately, isolate it with the narrowest possible filter, document the upstream cause and affected version, create a tracked remediation item, and obtain explicit project-owner approval. Broad warning suppression is prohibited.
6. Review warning output whenever dependencies, Python versions, geospatial libraries or CI actions change.

## Scope

The zero-warning requirement applies to project-controlled Python tests, lint/format checks and supported CI steps. External hosted-runner or platform notices that cannot be controlled by repository code must still be recorded and addressed where an available supported action or configuration exists; they must not be confused with Python test warnings.

## Initial remediation

The 2 January 2027 PR #132 Python CI run reported 23 pytest warnings: 22 instances of the deprecated `shapely.ops.transform()` call in the IMERG area-weighted remapper, plus one informational geospatial-version `UserWarning` emitted by a compatibility test. The remediation replaces the deprecated API with `shapely.transform()`, removes the inappropriate informational warning, and enables warnings-as-errors in the CI test command.

The same workflow also reported Node.js 20 deprecation notices for older GitHub Actions references. The CI workflows are being updated to current Node 24-compatible action major versions.

This policy is intended to prevent warning debt from growing silently. It does not authorise blanket suppression of warnings.


## Follow-up socket resource remediation

The first warnings-as-errors run after adopting this policy exposed two test response-lifecycle defects in `tests/test_ui_runtime_control.py`: the HTTP 403 wrong-host response and the HTTP 400 invalid-history-cursor response were asserted but their `HTTPError` response objects were not closed. Both tests now explicitly close the error response. The full test suite must pass with warnings treated as errors before PR #132 is considered ready for approval.
