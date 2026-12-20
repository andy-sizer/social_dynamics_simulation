# V2.0.4 Change and Configuration Management Record
**Status:** Reconstructed release control; source-package hashes and exact configuration values should be checked against the package and manifests for any downstream reproduction.

## Version boundary
V2.0.3 is the baseline. V2.0.4 is a separate statistical and sensitivity release. V2.0.4 is now frozen and closed to model changes. V2.0.5 is the next model version. Preserve V1, V2.0.3 and V2.0.4 as separate immutable version histories.

## Configuration identity
The analysis report records:
- Full screening: 27 rows, 30 replicates, 100 years, population 200.
- Base seed 20261120; seed increment 7919.
- Targeted work: three pairs, three backgrounds, nine cells per 3×3 design, 30 seed blocks.
- Preliminary check: five replicates, 10 years, population 80.

## Change-control rule after freeze
Any proposed modification to V2.0.4 is prohibited as ordinary development. A correction would require explicit separate authorisation and a clearly identified maintenance exception; it must not silently alter the frozen release. New model changes belong in V2.0.5.

## Configuration items
The authoritative source package, experiment evidence archive, README, test report, analysis report, release status and decision records are the controlled V2.0.4 items. Exact per-file hashes should be taken from the package manifest or recomputed from the archived bytes; they are not fabricated in this document.


## Repository identity update — 19 December 2026

The V2.0.4 source baseline is now present on `main` following PR #1. Source commit on the PR head: `d3ebb969217053bf687b088a3d8922b407306274`; merge commit: `f3af834a0f46f137d572e22b5e9e8d96129ea994`. GitHub Actions Python CI run #21 (ID `50480521370`) passed. The formal `v2.0.4` tag and `work/v2.0.5` branch remain to be created and independently verified. The frozen model boundary is unchanged.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
