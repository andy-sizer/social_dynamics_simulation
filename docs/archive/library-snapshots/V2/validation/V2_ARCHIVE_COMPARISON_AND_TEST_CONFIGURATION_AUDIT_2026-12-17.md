# Archived Library snapshot: V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md

**Original Library path:** `/social dynamics/V2/validation/V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2 archive comparison and test-configuration audit

**Date:** 17 December 2026  
**Scope:** Three Library copies named `Social_Dynamics_Simulation_V2_Validation_Package.zip` and the separately stored V2.0.1 test/runner files.

## Executive finding

None of the three same-named ZIPs is the corrected V2.0.1 source bundle. The two Library copies that could be materialized, plus the ZIP attached to the conversation, are byte-for-byte identical. Their SHA-256 is:

`cc5366e6a6dfe93d0eaec2ad0b817555576ccc28525e193c5965b77d072038fc`

The third Library copy has the same 927,804-byte size and 32-entry count, but its raw bytes could not be materialized through the authorised Library route. It is therefore not independently hash-verified in this audit. The prior archive-content inspection and matching metadata strongly indicate it is another copy of the same earlier V2 package, but this limitation is retained explicitly.

## Library locations

1. `/Social_Dynamics_Simulation_V2_Validation_Package.zip` — created 17 December 2026 11:39; 927,804 bytes; materialized and hashed.
2. `/social dynamics/V2/validation/validation_archive_2026_12_16/Social_Dynamics_Simulation_V2_Validation_Package.zip` — created 16 December 2026 08:09; 927,804 bytes; materialized and hashed.
3. `/social dynamics/V2/V2.0.1/source_bundle_contents/Social_Dynamics_Simulation_V2_Validation_Package.zip` — created 16 December 2026 08:11; 927,804 bytes; raw-byte materialization denied. The attached ZIP inspected earlier had 32 entries and the same 927,804-byte size.

The attached ZIP and first two materialized Library copies have identical SHA-256 values. All three names are therefore unsuitable as version identifiers. Do not add V2.0.1 files to any of these archives or treat any as the canonical corrected bundle.

## What the matching ZIP actually contains

The archive contains 32 entries. It includes:
- Protocol v1.0 for reviewed V2;
- the reviewed V2 source and a duplicate model source file;
- baseline outputs and manifest;
- an earlier `sensitivity_runner.py` and README;
- `smoke_results_2` outputs and manifest.

It does **not** contain the V2.0.1-specific corrected model, its seven-test resource-accounting test module, or the V2.0.1 sensitivity runner under their V2.0.1 filenames.

## Test and experiment configurations: distinguish the different activities

### Reviewed V2 baseline reproduction

- 30 independent runs × 100 years;
- population 200, 40 households, 10 camps, 4 seasons/year;
- base seed 20261120; per-run seed rule `base_seed + run_index * 7919`;
- reviewed V2 source hash `101be0c8aa2c617e3eae9581b849c7fa6b62d37e87f0c9cd9c3ef0271efdd131`.

This is a baseline reproducibility exercise, not the V2.0.1 regression suite and not a full sensitivity study.

### Earlier V2 smoke sensitivity study inside the ZIP

- 3 runs per condition × 5 years;
- only 3 factor families: cooperation, sanction strength and resource-abundance multiplier;
- five levels per factor, using one-factor-at-a-time (OAT) changes;
- common random numbers across conditions;
- normal-approximation 95% intervals based on only three run-level observations;
- explicitly does not estimate interactions or Sobol indices.

This is a short smoke test of the runner and output pipeline. It is not adequate evidence for substantive sensitivity conclusions. It should not be described as a full validation or sensitivity study.

### V2.0.1 deterministic resource-accounting regression tests

The separately stored `test_v2_0_1_resource_accounting.py` contains seven focused deterministic unit tests covering:
1. same-camp redistribution;
2. redistribution to another camp when a whole camp becomes extinct;
3. all-households-extinct transfer to `commons_store`;
4. no automatic allocation of the ledger to regenerated households;
5. repeated extinction without loss or double counting;
6. zero-reserve extinction;
7. floating-point conservation.

These are deterministic edge-case tests, not Monte Carlo experiments. The test source imports `social_dynamics_v2_0_1`. The V2.0.1 README reports that all seven passed, but this audit did not execute them and the matching ZIP does not contain the test module or a test-run transcript. Treat the pass statement as a recorded claim, not a fresh independently verified result.

### V2.0.1 smoke sensitivity test described in its README

The V2.0.1 README reports a separate smoke test of 2 runs × 3 years, cooperation factor only, baseline plus five factor levels (6 conditions; 36 annual run records). This is a pipeline check only.

### V2.0.1 full sensitivity study

The V2.0.1 README explicitly says the full programme has not yet been run. The runner defines 12 parameter families and its full command uses 30 runs × 100 years, but its design is still OAT. It does not estimate parameter interactions. The runner's confidence intervals use a normal approximation over run-level summaries. These methods require improvement before strong scientific conclusions are drawn, especially for bounded or skewed metrics and interaction effects.

## Assessment of the user's concern

The concern is justified. The ZIP combines a reasonably substantial baseline reproduction (30 × 100) with a very small OAT smoke study (3 × 5). These are different purposes and must not be conflated. The short smoke study is not inherently a mistake if labelled strictly as a smoke test; it is a problem if presented as validation or sensitivity evidence. Three runs per condition are too few for reliable inferential claims, and OAT cannot identify interactions.

The V2.0.1 seven deterministic tests are appropriate in purpose for the narrow accounting correction, but their actual execution output should be captured in the reproducibility package. They do not substitute for integration testing or the full scientific experiment programme.

## Recommendation and archive disposition

- Treat all same-named copies as duplicate copies of the earlier V2 validation package, not as V2.0.1.
- Do not overwrite or append V2.0.1 files to them.
- Preserve them as historical V2 baseline/OAT-smoke archives; do not delete any copy until the Library cleanup and provenance plan is explicitly approved.
- Assemble a new, clearly versioned archive, for example `Social_Dynamics_Simulation_V2_0_1_Corrected_Source_Bundle_2026-12-17.zip`, containing the corrected model, seven-test suite, V2.0.1 runner, README, protocol amendment, original V2 reference and hash, manifests, captured test output, and clearly separated baseline/smoke/full-study outputs.
- Before calling the V2.0.1 sensitivity work complete, add factorial or fractional-factorial interaction experiments, adequate independent run counts, distribution-aware uncertainty reporting, and a provenance manifest.

## Work and preservation status

- Archive contents inspected; hashes verified for the attached ZIP and two Library copies.
- Third Library copy: same size and count, but raw-byte hash unavailable due to authorised materialization restriction.
- No simulations or tests were run during this audit.
- No ZIPs were modified or deleted.
- No V1 or original V2 reference source was modified.