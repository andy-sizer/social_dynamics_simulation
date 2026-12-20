# Archived Library snapshot: ZIP_ARCHIVE_AUDIT_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/ZIP_ARCHIVE_AUDIT_2026-12-17.md`  
**Status:** Historical snapshot; later ZIP asset audit supersedes its current storage status. Former project title normalised.

---

# V2.0.1 ZIP archive audit

**Audit date:** 17 December 2026  
**Audited file:** `Social_Dynamics_Simulation_V2_Validation_Package.zip`  
**Source Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/`  
**Audit status:** Completed for archive identity and contents; execution validation not performed.

## Finding

The attached ZIP is **not a complete V2.0.1 corrected source bundle**. Its contents identify it as the earlier V2 scientific validation and one-factor-at-a-time sensitivity package.

The archive contains 32 entries, including:

- `SCIENTIFIC_VALIDATION_PROTOCOL.md` and `.docx` (protocol v1.0, dated 16 December 2026);
- `sensitivity_runner.py` and `README_SENSITIVITY_RUNNER.md`;
- `social_dynamics_v2_reference.py` and `hunter_gatherer_v2_reviewed.py`;
- baseline validation CSVs and manifest;
- smoke-run CSVs, manifest and plots.

The two model source files in the ZIP are byte-for-byte identical. Their SHA-256 is:

`101be0c8aa2c617e3eae9581b849c7fa6b62d37e87f0c9cd9c3ef0271efdd131`

The baseline manifest identifies the model as `hunter_gatherer_v2_reviewed.py`, with 30 runs × 100 years and base seed 20261120. The smoke manifest identifies a V2 one-factor-at-a-time study with 3 runs × 5 years and explicitly says it does not estimate interactions or Sobol indices. The runner README likewise says the first-pass runner does not implement interaction designs.

## Resource-accounting discrepancy

The model source in the ZIP redistributes extinct-household stores to surviving households in the same camp, or elsewhere if necessary. If no households remain, however, the routine skips the amount. It does not define or update a persistent `commons_store` ledger. Thus it does not contain the V2.0.1 total-extinction accounting correction.

## Expected V2.0.1 files found separately in the Library

A Library listing of `/social dynamics/V2/V2.0.1/source_bundle_contents/` shows separate entries for:

- `social_dynamics_v2_0_1.py`
- `test_v2_0_1_resource_accounting.py`
- `sensitivity_runner_v2_0_1.py`
- `README_V2_0_1.md`
- `SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md`
- baseline manifest and summary

These separately stored files are not included in the attached ZIP under those names. Their presence in the Library does not mean they were included in, or validated through, this ZIP.

## Work not performed

- No tests or simulations were run from the attached ZIP.
- No claim is made that the V2.0.1 full sensitivity programme has been completed.
- No V1 or original V2 reference files were modified.

## Next action

Replace or supplement this archive with a newly assembled V2.0.1 package containing the corrected model, seven-test resource-accounting suite, V2.0.1 runner, amendment/README, required manifests and outputs. Then inspect the new archive and run the authorised verification workflow against the V2.0.1 source, keeping the original V2 reference unchanged.