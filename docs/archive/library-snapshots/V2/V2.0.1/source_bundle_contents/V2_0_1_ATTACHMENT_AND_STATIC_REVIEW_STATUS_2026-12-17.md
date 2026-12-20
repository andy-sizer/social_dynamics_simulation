# Archived Library snapshot: V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_ATTACHMENT_AND_STATIC_REVIEW_STATUS_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.1 attachment and static-review status — 17 December 2026

**Status:** Source text inspected through Files; executable verification remains blocked because the four newly re-uploaded source files did not appear at their explicitly supplied mounted paths.

## Attachment/path checks

The current upload notice specified these exact paths:
- `/mnt/data/social_dynamics_v2_0_1.py`
- `/mnt/data/test_v2_0_1_resource_accounting.py`
- `/mnt/data/sensitivity_runner_v2_0_1.py`
- `/mnt/data/README_V2_0_1.md`

A direct filesystem check found none of those four paths. The same result was confirmed through the Python and container runtimes. The protocol amendment is available at `/mnt/data/SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md`, SHA-256:
`f7f68d5f61b336c2ab338c6d50ced9ff152d13f795d65fe2dee346521102f0b9`

The Files service can return the complete extracted text of the four indexed source files. That text was used for static inspection only. It was not written back out as reconstructed executable source, to avoid compromising byte-level provenance.

## Static code-review findings

1. **Mobility parameter is currently ineffective.** In `run_one`, camp assignment is conditionally performed at the start of a year based on `cfg.mobility`, but `assign_camps(...)` is also called unconditionally at the end of every year. Consequently, camps are reshuffled annually regardless of the mobility setting. The runner varies mobility, but the current model does not implement the intended variation.

2. **Concentration may confound spatial heterogeneity with total resource supply.** `camp_shocks` is normalised by its unweighted mean, while each camp's resource pool is multiplied by its population. Unless camp populations are equal, the population-weighted total can vary with the shock allocation. If concentration is intended only to redistribute a fixed aggregate resource pool spatially, normalisation should be population-weighted.

3. **The sensitivity runner does not report the commons ledger.** The model maintains `Population.commons_store`, but `run_one` does not emit it as an annual metric and the runner's `METRICS` list omits it. This conflicts with the protocol's instruction to report the ledger separately if total extinction occurs.

4. **The sensitivity design is one-factor-at-a-time.** The runner has 12 factor families with five levels each, but it does not estimate interactions. It is a first-pass screening design, not the required factorial/fractional-factorial programme for interaction analysis.

5. **The seven regression tests are structurally consistent with the inspected accounting routine.** Static review indicates that their expected allocations align with the implementation. This is not a substitute for execution and no pass result is claimed here.

## Verification not performed

- No Python compilation or test execution.
- No runner CLI check or smoke simulation.
- No integration test or full sensitivity experiment.
- No corrected ZIP created.
- No source file modified or reconstructed.

## Required next step

The four exact source files must become available as actual mounted file bytes before authorised execution can proceed. The user has already attempted re-upload; if the platform again fails to mount them, a single ZIP attachment containing all four files may be a more reliable transfer method. The protocol amendment is already available.

## Preservation

No historical ZIP, V1 file, or original reviewed V2 source has been modified or deleted. The corrected V2.0.1 package remains separate and incomplete.