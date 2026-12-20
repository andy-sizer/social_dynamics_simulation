# V2.0.4 Test and Quality Assurance Plan
**Status:** Reconstructed QA plan plus reported outcome; test names and individual logs remain in the source/evidence package.

## QA objectives
- Verify statistical pairing and block-level inference.
- Verify the multifactorial design and experiment execution.
- Verify checkpoint integrity, completion accounting and output generation where covered by the runner tests.
- Verify targeted interaction contrast generation and multiplicity handling.
- Preserve run manifests, checkpoints, outputs and test reports.

## Reported outcome
The published V2.0.4 test report records **23 tests passed**. The analysis report records:
- Preliminary: 135/135, zero failures.
- Full screening: 810/810, zero failures.
- Targeted interactions: 2,430/2,430, zero failures.

## QA limitations
This document does not replace the detailed test report or executable test suite. Exact test-by-test names, durations, environment, coverage percentage and independent reviewer sign-off are not asserted here unless present in the package's test report. A future reproduction should run the tests from a clean extraction and retain console logs and environment details.


## Hosted CI verification update — 19 December 2026

In addition to the local 23-test result recorded above, GitHub Actions Python CI run #21 (ID `50480521370`) completed successfully against source commit `d3ebb969217053bf687b088a3d8922b407306274`. The workflow installed the declared requirements, ran pytest with `PYTHONPATH=src`, and compiled `src` and `tests`. This hosted execution is separate from the local test run and does not replace the experiment manifests or establish external empirical validity.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
