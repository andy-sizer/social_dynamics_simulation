# V3-DOC-007 — Master Decision, Requirements and Document Register

**Project:** Social Dynamics Simulation  
**Document ID:** V3-DOC-007  
**Title:** Master Decision, Requirements and Document-Control Register  
**Version:** 0.27 (API-06 explicit relationship episode ledger added as a draft contract and implementation)  
**Status:** Controlled working baseline; confirmed decisions are authoritative records, while unverified material is explicitly marked  
**Issue date:** 18 December 2026  
**Authority:** Project-level control document for V3  
**Authoritative format:** Markdown

## 1. Purpose and authority

This document is the central control index for Social Dynamics Simulation V3. It connects the decision register, requirements, design constraints, document inventory, change control, verification obligations, and publication workflow.

It replaces neither the scientific protocol nor technical specifications. Those documents define their own subject matter; this register records their controlling status, dependencies, and required updates.

## 2. Source-of-truth rules

1. This Markdown file in the Git repository is the master control index for V3.
2. The separate **V3 Decision and Requirements Register** in the Git repository is the authoritative ledger of individual decisions and requirements.
3. A decision is accepted only where the decision ledger records it as `CONFIRMED` and gives a traceable source.
4. Proposed, unresolved, inferred, or unverified matters must never be presented as accepted.
5. If exact wording, identifier, date, rationale, or provenance cannot be recovered, mark the field `UNVERIFIED` and do not reconstruct it by guesswork.
6. V1 and V2 are protected historical/versioned lines. V3 work must not silently alter their source, outputs, or records.
7. Markdown is authoritative for V3 documentation. DOCX/PDF are optional derivatives; RTF is not the master format.
8. Every substantive change to a V3 document must update this register and the decision ledger where relevant.

## 3. Confirmed project controls

| Control ID | Control | Status | Evidence / qualification |
|---|---|---|---|
| PROJ-NAME-001 | The sole current project name is **Social Dynamics Simulation**. | CONFIRMED | Explicit user instruction, 18 Dec 2026. |
| V3-ORG-001 | Keep V1, V2, and V3 under the single project root. | CONFIRMED | Explicit project organisation decision. |
| V3-ORG-002 | Use `doc/` as the V3 documentation root. | CONFIRMED | Explicit project organisation decision. |
| V3-ORG-003 | Use `src/` as the V3 source-code root. | CONFIRMED | Explicit project organisation decision. |
| V3-DOC-001 | Markdown is the authoritative V3 documentation format. | CONFIRMED | Explicit user approval. |
| PROJ-REPO-001 | Adopt the language-neutral GitHub repository architecture, Python first. | CONFIRMED | Explicit user approval, 18 Dec 2026. |

## 4. Confirmed design and engineering requirements

| ID | Requirement | Status | Provenance / implementation note |
|---|---|---|---|
| LOC-01 | Individual, Household and Camp location IDs remain semantically distinct. | ACCEPTED; implementation verification required | Accepted project requirement. |
| API-01 | Every public module interface requires a contract and automated tests for validation, outputs, state, errors, accounting, events and reproducibility where applicable. | ACCEPTED | Project requirement; each API is separately gated. |
| G11 | G11 is a mandatory Phase 1 release gate. | ACCEPTED; detailed wording retained only where source is verified | Accepted project requirement. |
| EXP-01 | Sensitivity work uses factorial/fractional-factorial designs and estimates interactions. | ACCEPTED | Explicit project requirement. |
| EXP-02 | Resource abundance is studied jointly with relevant interacting ecological/social factors. | ACCEPTED | Explicit project requirement. |
| PRES-01 | Preserve V1 and V2 as separate historical/versioned lines. | CONFIRMED | Explicit project constraint. |

## 5. Current V3 implementation and contract inventory

| Area | Current artifact | Status |
|---|---|---|
| Group/party entities and membership lifecycle | `social_groups.py`, API-01 | Prototype implemented; lifecycle semantics remain provisional |
| Dyadic affiliation evidence | `social_affiliation_experiments.py`, API-02 | Experimental screening only; no group inference |
| Synthetic affiliation counterexamples | `social_affiliation_scenarios.py`, API-03 | Deterministic fixtures; not empirical validation |
| Multi-individual party schedules | `social_group_scenarios.py`, API-04 | Synthetic schedule/diagnostics prototype |
| Typed interaction evidence | `social_interaction_evidence.py`, API-05 | Observation ledger; no relationship inference |
| Explicit relationship episodes | `social_relationship_episodes.py`, API-06 | Draft evidence-referenced episode ledger; no inference |

## 6. API-06 status and limitations

API-06 stores caller-supplied relationship assertions as half-open, time-bounded episodes with explicit directionality and evidence references. It keeps relationship episodes separate from interaction events and group/party membership.

The implementation is a representational engineering probe only. Relationship types are caller-supplied; the ledger does not validate evidence quality, observer reliability, uncertainty, conflicting sources, sampling effort, or scientific validity. No automatic relationship inference or causal mechanism is approved.

Outstanding scientific questions are listed in `docs/research-direction/V3_RELATIONSHIP_EPISODE_DESIGN_001.md`. The API contract and test matrix are drafts. Property-based and cross-module integration tests remain outstanding.

## 7. Change history

| Version | Date | Change |
|---|---|---|
| 0.27 | 21 Dec 2026 | Adds API-06 explicit relationship episode ledger, draft contract, design note, test matrix and focused CI workflow. |
| 0.26 | 21 Dec 2026 | Records Issue #43 missing-observation denominator correction in verification. |

## 8. End-of-discussion document-control gate

For each substantive project discussion, update affected design, API, test and governance documents in Git; publish corresponding Library copies; read back and verify Library uploads; and report each item as UPDATED AND VERIFIED, NOT UPDATED with reason, or NOT APPLICABLE. GitHub is the canonical working source; Library is the archival/control copy.
