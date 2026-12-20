# Archived Library snapshot: V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_UPDATE_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.1 source retrieval and verification status update

**Date:** 17 December 2026  
**Status:** Partial source inspection completed; executable verification blocked by unavailable raw bytes.

## User upload attempt

The user attempted to provide all five required V2.0.1 files. In the active working container, only the protocol amendment was actually present as an attached file:

- `SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1-4.md`

A cleanly named working copy was created as:

- `SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md`

The original uploaded file was preserved. SHA-256 of both copies:

`f7f68d5f61b336c2ab338c6d50ced9ff152d13f795d65fe2dee346521102f0b9`

The amendment is Markdown documentation and correctly retains the `.md` extension; it must not be renamed to `.py`.

## Other four files

The following four files are identifiable in the Project/Library index and their extracted text can be read, but their raw bytes are not available in the active container:

1. `social_dynamics_v2_0_1.py`
2. `test_v2_0_1_resource_accounting.py`
3. `sensitivity_runner_v2_0_1.py`
4. `README_V2_0_1.md`

Direct checks of the expected mounted paths found that they were absent. An authorised raw-byte materialization request for all four exact file IDs again failed with:

`This Project file does not have an authorized raw-byte materialization path.`

No source code was reconstructed from extracted text, and no alternative route was used to bypass the restriction.

## Static inspection possible from indexed text

- The model text contains the `commons_store` ledger and the intended reserve redistribution sequence.
- The test module text contains seven deterministic tests covering same-camp redistribution, cross-camp redistribution, total extinction, population regeneration, repeated extinction, zero-reserve extinction, and floating-point allocation.
- The runner text defines 12 parameter families and an explicitly one-factor-at-a-time design. It does not estimate factor interactions. Its default full first-pass configuration is 30 runs × 100 years per condition.
- The README and protocol amendment report prior successful test and smoke-test runs. These remain recorded claims, not fresh execution evidence in this continuation.

## Work not performed

- The seven regression tests have not been executed in this continuation.
- Runner command-line checks, smoke runs, integration tests, and simulations have not been executed in this continuation.
- No corrected V2.0.1 ZIP has been created.
- No existing source files, historical ZIPs, V1 materials, or original reviewed V2 materials have been modified or deleted.

## Required next input

Please attach these four files directly to the conversation as actual file attachments (or provide one ZIP containing them):

- `social_dynamics_v2_0_1.py`
- `test_v2_0_1_resource_accounting.py`
- `sensitivity_runner_v2_0_1.py`
- `README_V2_0_1.md`

The protocol amendment is already available from the current upload. Once the four missing raw files are mounted, the authorised workflow can run the regression suite, check the runner, and assemble a new archive named:

`Social_Dynamics_Simulation_V2_0_1_Corrected_Source_Bundle_2026-12-17.zip`

The full sensitivity programme remains separate and incomplete. The current OAT runner does not implement the factorial/fractional-factorial interaction programme required for stronger scientific inference.