# V3.0.2 Logging Design Consistency Review

**Document ID:** V3-ARCH-LOG-REVIEW-001  
**Date:** 23 December 2026  
**Status:** Completed cross-document design review; clarifications recorded as proposals, not implementation approval.

## 1. Scope

Reviewed the significant-event catalogue, time/ordering integration, user event-log experience, verification/benchmark plan, cross-cutting architecture proposal, original logging requirement, integrated conceptual architecture review, and the two governance registers. The review checks internal consistency and alignment with the user's requirement. It does not approve a final architecture or software implementation.

## 2. Findings and resolutions

| ID | Finding | Resolution / status |
|---|---|---|
| LCR-01 | Record class and provenance were described in different places but could be read as one classification. Derived observations and diagnostics are not necessarily simulation occurrences. | Clarified as separate dimensions: `record_class` and `provenance_kind`. Recorded in the catalogue, time integration, architecture proposal and test plan. |
| LCR-02 | The time proposal distinguishes observation/recording time, but the candidate envelope did not name a recording timestamp. | Added optional `recorded_at`, distinct from simulation time, source time and execution sequence. |
| LCR-03 | The user-facing proposal placed recording presets and post-run filters in adjacent sections without explicitly stating their different effects. | Clarified that recording selection determines what is captured at run time; display filters only narrow already captured records and cannot recover unrecorded types. |
| LCR-04 | Catalogue coverage based only on known producers could miss a significant process that had never been instrumented. | Added process/state-transition inventory traceability and explicit mapping/review obligation. |
| LCR-05 | Event multiplicity and duplicate/retry semantics were not explicit. | Added a catalogue obligation to define one-to-one, one-to-many or grouped record semantics and identity/idempotency expectations where applicable. |
| LCR-06 | The phrase "default recording policy" in the architecture catalogue-field list could imply an approved default despite the user-facing proposal leaving the default open. | Clarified that neither global nor per-type defaults are approved; run configuration must state the selected mode. |

## 3. Cross-document consistency conclusions

The following are aligned:

- The user's core requirement remains authoritative; LOG-01 through LOG-08 and companion contracts remain proposals.
- H0's `CoordinationEventInput` is scenario-supplied evidence, not an endogenous event emitted by H0. No endogenous social-process event type is approved by the current catalogue proposal.
- Simulation/process time, scheduler/execution order, observation/recording time and source/evidence time remain distinct.
- Temporal sequence does not establish causality; concurrent, overlapping and unknown-order cases must not be flattened into unsupported causal order.
- Logging must not change model state, substantive event ordering, scheduler decisions or model RNG outcomes.
- Disabled-path performance is to be measured; no numeric overhead threshold is approved.
- Output failure, buffering, shutdown and incomplete-log reporting remain explicit design questions.
- No scheduler, storage format, UI technology, buffering strategy, dynamic reconfiguration policy or implementation is selected.

## 4. Remaining open questions

1. What is the first approved runtime event catalogue, derived only from actual approved model mechanisms?
2. Should supplied scenario evidence and derived observations appear in a common event-log interface with clear record-class labels, or in separate views/channels?
3. What recording default should apply to new runs?
4. What storage/export and buffering/failure policy best balances performance, durability and user inspection?
5. Can recording selection ever change during a run, and if so, how are selection intervals represented?
6. What numerical disabled-path overhead is acceptable after baseline measurement?

These questions do not prevent further documentation review but must be resolved before a complete implementation specification.

## 5. Next work

The next substantive design step is to build a **candidate initial event inventory** from mechanisms that actually exist in the current model source, separating runtime occurrences from scenario inputs and derived observations. Any future mechanism without established occurrence semantics remains prospective and must not be represented as implemented.

## 6. Governance

This review and its clarifications are documentation-only. They do not approve event types, mechanisms, architecture, scheduler, UI, storage, code changes, PR merges or release actions.

 
## 7. Follow-on source inventory completed — 23 December 2026

The source-derived inventory is now recorded in `docs/architecture/V3_0_2_INITIAL_EVENT_AND_EVIDENCE_INVENTORY_001.md` (V3-ARCH-EVENT-INVENTORY-001).

The inventory identifies explicit group/party registry transitions and relationship-episode transitions, but classifies them as explicit-operation state transitions rather than endogenous social behaviour. It separately identifies H0 scenario inputs, interaction/affiliation/observation evidence, derived summaries and software diagnostics. No endogenous social-process event generator was identified in the reviewed V3 domain modules. The inventory's scope and limitations are explicit; it is not claimed to be a complete proof about every module or future mechanism.
