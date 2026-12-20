# Archived Library snapshot: V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md

**Original Library path:** `/social dynamics/V2/V2_0_3_RELEASE_RECOVERY_CONTROL_2026-12-18.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.3 release recovery and publication control

**Date:** 18 December 2026  
**Status:** Recovery blocked pending exact source-package bytes. This is not a V2.0.3 release.

## 1. Identified V2.0.3 artefact

The prior conversation record identifies the intended package as:

- Filename: `Social_Dynamics_V2_0_3_source_package.zip`
- SHA-256: `b20d56bbdc40ddf20e223b5c35ab1cbe681657383bf80033695d6a6838850972`
- Recorded package size: not recovered
- Recorded contents: eight files; exact filenames not recovered in the current Library
- Historical verification claim: 19 tests passed and a 54-simulation end-to-end run completed
- Publication: not uploaded to the Project Library

Recorded V2.0.3 reliability features:
- per-run checkpointing;
- failure metadata and continuation after a failed run;
- explicit incomplete-run/program status;
- `--resume`;
- output integrity checks;
- result-output rebuilding.

These are historical claims from the prior session, not independently rerun in this recovery attempt.

## 2. Inherited V2.0.2 changes that V2.0.3 must retain

The prior conversation record identifies V2.0.2 changes as:
- `overflow_stock` decays over time;
- `overflow_added_cumulative` records cumulative additions;
- `overflow_spoiled_cumulative` records cumulative decay/spoilage;
- accounting identity: cumulative added overflow = remaining overflow stock + cumulative spoiled overflow;
- multifactorial sensitivity runner using 12 factors at three levels in a 27-setting orthogonal-array design;
- three replicates per setting with common random numbers;
- 15 tests reported passed.

Intended V2.0.2 package filename:
`Social_Dynamics_V2_0_2_source_package.zip`

Intended smoke-output archive:
`V2_0_2_smoke_test_outputs.zip`

The exact V2.0.2 source package and smoke archive are not present in the current conversation attachments or the current `/social dynamics/V2/` Library listing.

## 3. Capitalism-framing removal: mandatory release audit

The user's instruction is that V2.0.3 must include all approved changes from prior versions, explicitly including removal of capitalism.

The current accessible reviewed V2 source and V2.0.1 source documentation still contain the old title phrase “Social Dynamics Simulation” in their module docstrings. That is direct evidence that those accessible older files cannot simply be repackaged and labelled V2.0.3.

The exact approved scope of the capitalism-removal change (e.g. title/terminology only versus removal of any imposed capitalist endpoint or mechanism) is not sufficiently preserved in the accessible source record to safely infer. Do not invent a replacement mechanism or silently change the model's scientific scope. The exact V2.0.2/V2.0.3 package source must be recovered and audited against the user's prior decision. At minimum, V2.0.3's current-facing code comments, README, package metadata and reports must not frame capitalism as a predetermined destination or outcome.

## 4. Why publication has not been performed in this recovery attempt

The current Library contains V2.0.1 files and older V2 validation archives, but no V2.0.2 or V2.0.3 source packages. The exact V2.0.3 ZIP is not among the files attached to this conversation and is not mounted in the active working directory.

The V2.0.1 source files can be read as indexed text, but the authorised raw-byte materialization route previously failed. Reconstructing executable source from extracted text would break source provenance and would not constitute recovery of the tested V2.0.3 build.

No existing V1, V2.0.1 or historical archive has been modified or deleted. No new V2.0.3 executable package has been fabricated.

## 5. Required recovery input and release gates

Please attach the exact file:

`Social_Dynamics_V2_0_3_source_package.zip`

If the V2.0.3 package cannot be recovered, attach the exact V2.0.2 source package:

`Social_Dynamics_V2_0_2_source_package.zip`

The V2.0.2 package is needed as the exact parent baseline; V2.0.3 must then be rebuilt by applying the recorded reliability changes, not by rewriting the model from extracted text.

Before publication:
1. Verify the recovered package SHA-256 against the recorded V2.0.3 hash where applicable.
2. Enumerate all eight files and inspect source, tests, README, manifests and logs.
3. Verify the V2.0.2 overflow decay/cumulative accounting identity remains intact.
4. Verify the 12-factor, 27-setting multifactorial runner and its analysis semantics remain intact.
5. Audit the capitalism-removal decision across code, documentation, outputs and metadata; preserve the user's approved scientific scope without imposing capitalism as an endpoint.
6. Run all 19 V2.0.3 tests and the 54-run end-to-end verification independently.
7. Record exact commands, environment, seeds, logs, source hashes and output hashes.
8. Publish the verified package under `/social dynamics/V2/V2.0.3/`, read it back, and update the V2 release register/status record.

## 6. Release status

**V2.0.3 is not yet published.** Its previous implementation and test success are recorded, but exact source recovery and independent reproduction are outstanding. This document records the recovery blocker; it must not be represented as the release itself.