# Archived Library snapshot: V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_RETRIEVAL_STATUS_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.1 source retrieval status and next action

**Date:** 17 December 2026  
**Related audit:** `V2_ARCHIVE_COMPARISON_AND_TEST_CONFIGURATION_AUDIT_2026-12-17.md`  
**Status:** Source files located; authorised raw-byte retrieval blocked; bundle assembly not yet possible.

## Files located

A recursive Library listing of `/social dynamics/V2/` confirms that the following five files are present in `/social dynamics/V2/V2.0.1/source_bundle_contents/`:

- `social_dynamics_v2_0_1.py`
- `test_v2_0_1_resource_accounting.py`
- `sensitivity_runner_v2_0_1.py`
- `README_V2_0_1.md`
- `SCIENTIFIC_VALIDATION_PROTOCOL_AMENDMENT_V2_0_1.md`

The listing also confirms the earlier baseline manifest and summary, the old validation ZIP, and the archive audit in that folder. The old ZIP remains the incorrect earlier V2 package and is not to be repurposed.

## Retrieval attempt

On 17 December 2026, an authorised `files__materialize` raw-file request was made for each of the five source files using their exact Library file IDs. All five requests failed with the same platform response:

`This Project file does not have an authorized raw-byte materialization path.`

No bytes were exported. No files were reconstructed from extracted text, and no alternative route was used to bypass this restriction.

## Consequence

The five files can be identified in the Library but cannot currently be assembled into a ZIP or executed in the working container through the authorised file route available in this session. Therefore:

- no corrected V2.0.1 ZIP has been created;
- no regression tests, integration tests or simulations have been run in this continuation;
- no source file or existing ZIP has been modified or deleted;
- V1 and the original reviewed V2 reference remain untouched.

## Required next input

Please attach the five files listed above to the conversation, or attach a ZIP containing those five exact files. Once the attached source bytes are available, the authorised workflow can inspect their contents, verify the source/test relationship, run the seven deterministic tests, check the runner and package provenance, and create a new archive named:

`Social_Dynamics_Simulation_V2_0_1_Corrected_Source_Bundle_2026-12-17.zip`

The new archive should remain separate from the three historical same-named V2 validation ZIPs. Any full sensitivity programme or redesigned factorial/fractional-factorial experiments remain separate work and must not be represented as completed merely because the source bundle is assembled.