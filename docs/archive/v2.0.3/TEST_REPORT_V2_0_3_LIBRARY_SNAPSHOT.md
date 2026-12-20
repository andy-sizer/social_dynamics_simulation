# Archived Library snapshot: V2.0.3 test report

**Archive purpose:** Preserve the original Library record as historical evidence.  
**Status:** Historical snapshot; not a current release or readiness statement.  
**Supersession:** Later Git release records, tags, tests and current project decisions take precedence. Preserve the source text below without rewriting its historical claims.

---

# V2.0.3 implementation and verification report

**Date:** 2026-12-18  
**Release status:** verified source package  
**Baseline:** user-uploaded `Social_Dynamics_V2_0_2_source_package.zip`

## 1. Automated tests

Command:

```bash
python -m pytest -q
```

Result: **19 passed**.

Coverage includes:

- all seven original extinct-household resource-accounting regression tests, run against the V2.0.3 model;
- overflow stock decay, invalid decay-rate rejection, nonnegative overflow output and the cumulative accounting identity;
- orthogonal-array construction and pairwise balance for all 12 default factors;
- factor-level configuration and the all-middle baseline row;
- seeded model reproducibility;
- checkpoint write/read round-trip and payload-hash tamper detection;
- full-study completion and rebuilding of outputs from existing checkpoints;
- injected run failure, continued execution, incomplete status, failure recording and successful resume;
- rejection of resume when experiment settings differ.

## 2. Full 54-simulation end-to-end verification

Command:

```bash
python sensitivity_runner_v2_0_3.py --runs 2 --years 2 --population 20 --output v2_0_3_verification
```

Result: **complete**, with all 54 simulations successful.

| Output/check | Result |
|---|---:|
| Design rows | 27 |
| Default factors | 12 |
| Replicates per design row | 2 |
| Simulations | 54 |
| Annual output rows | 108 |
| Run-level summaries | 54 |
| Main-effect level summaries | 36 |
| Pairwise interaction cells | 594 |
| Main-effect plots | 72 |
| Missing simulations | 0 |
| Pairwise orthogonality validation | Passed |

Overflow accounting identity checked across all annual rows:

`overflow_added_cumulative = overflow_stock + overflow_spoiled_cumulative`

Maximum absolute floating-point discrepancy: **1.5987211554602254e-14**. All reported overflow stock values were nonnegative.

## 3. Resume verification

The same 54-run command was repeated with `--resume`. The runner validated the study fingerprint and all checkpoints, reused the 54 completed replicates, and rebuilt the aggregate outputs. The study remained `complete` with zero missing simulations.

## 4. Failure and recovery verification

The automated test injected a deliberate exception into one replicate. The runner:

1. recorded the failing design row, replicate, seed, exception and traceback in `failures.json`;
2. continued running the other 53 simulations;
3. marked the study `incomplete` and returned exit code 2;
4. resumed with the same study settings and completed the missing replicate;
5. marked the study `complete` with 54/54 simulations.

## 5. Integrity and compatibility checks

- Checkpoints contain a study fingerprint, design identity, replicate number, seed, row count, column schema and payload SHA-256.
- Tampered checkpoint payloads are rejected.
- A resume attempt with changed experiment settings is rejected.
- The model and runner compile successfully with `py_compile`.
- The obsolete project title and old V2.0.2 module references have been removed from the V2.0.3 source package.
- V2.0.1 and V2.0.2 source files were not modified.

Source SHA-256:

- `social_dynamics_v2_0_3.py`: `afd5e11bcd9c648785e0c75ca3fa4d9ab9657c86aa92befef1b1fb30de33e9af`
- `sensitivity_runner_v2_0_3.py`: `c616d8c70adf4d505bf7029163acd6dffc36ef36cf2bd8909ed1dc3834385c50`

## 6. Scientific scope and limitations retained

V2.0.3 is a reliability release. It does not add disaster events or change the model's social mechanisms. Explicit famine, drought and earthquake shocks remain sequenced for later controlled experiments, as described in the README.

The current 27-row orthogonal-array study remains a screening design. Pairwise surfaces are exploratory and do not uniquely identify all 66 pairwise interactions in a 12-factor study. Confidence intervals do not yet account for common-random-number pairing or design aliasing. These are explicit V2.0.4 statistical tasks, not claims resolved by this release.

`overflow_stock` is a decaying stock with continuing inflows. It declines when there are no new overflow additions; its annual endpoint is not guaranteed to decline monotonically if new overflow is added faster than it spoils.

## 7. Verification environment and output hashes

Environment used for the independent package test and end-to-end run:

- Python 3.13.5
- NumPy 2.3.5
- pandas 2.2.3
- matplotlib 3.10.8
- pytest 9.0.2

SHA-256 of the saved full-study outputs:

- `manifest.json`: `612f6111b8f0e352f3bb0cc0063d6681578d1e0eb37edebaff3a2a4b72b58f43`
- `annual_run_results.csv`: `f8fe99d18378ea743548f0b0acb631b6ec3a1c717ef8df86121943b05d7a70a9`
- `run_level_results.csv`: `c54b53525bb4bae3685563eda0d8779454fa7cdb1adc228452fdcb9b9c79244a`
- `main_effects.csv`: `9c05b05db47747d4a03a33128a80527b972e9dcccd0ea1e034f8817ecb12389e`
- `pairwise_interactions.csv`: `7f94edebd8fe9acea68024810abc3e7c17a9cf0fd7db896822dff0ec47f11b80`
- `failures.json`: `4f53cda18c2baa0c0354bb5f9a3ecbe5ed12ab4d8e11ba873c2f11161202b945`
