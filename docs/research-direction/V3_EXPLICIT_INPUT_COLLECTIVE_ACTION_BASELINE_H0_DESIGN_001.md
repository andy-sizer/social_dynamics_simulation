# V3 Explicit-Input Collective-Action Baseline (H0) — Design Note 001

**Document ID:** V3-RD-IGCA-H0-001  
**Date:** 21 December 2026  
**Status:** Accepted H0 representation baseline for deterministic implementation; no endogenous causal mechanism is approved  
**Parent design:** `V3_INTEREST_GROUPS_AND_COLLECTIVE_ACTION_RESEARCH_DESIGN_001.md`  
**Integration baseline:** `v3.0.1` (PR #48 merged at `da18e2e3a636724baf7ba06e58df05e0adf026a8`)  
**Scope:** Explicit-input control representation only

## 1. Purpose

H0 is a neutral control condition for representing organised interests and collective-action attempts when the relevant organisation, objectives, participants, contributions and outcomes are supplied as scenario inputs.

H0 does not explain why an interest group forms, why an actor participates, how an objective becomes salient, or why an action succeeds. Those are questions for separately specified and tested hypotheses. H0 must not quietly introduce a behavioural rule while appearing to be an input-only baseline.

The immediate purpose is to establish the minimum conceptual and event semantics needed to describe both successful and unsuccessful collective action without overloading the existing social-group, party, household, relationship or observation records.

The conceptual H0 boundary was accepted through PR #49 as the basis for a deterministic explicit-input implementation. The exact schema/API choices and prototype remain subject to review; no endogenous mechanism is authorised.

## 2. Governing principles

1. **Inputs, not endogenous explanations.** Group formation, objectives, participation, coordination, contributions and outcomes are supplied by a scenario.
2. **Separate social entities.** Interest groups are not persistent social communities, temporary parties, households, camps or dyadic ties.
3. **Membership is not participation.** An interest-group member need not participate in every episode; an actor need not be a member to participate in an ad hoc episode.
4. **Organisation is not action.** An interest group may exist without any collective-action episode. An episode may occur without a persistent interest group.
5. **Attempts can fail early.** An episode remains recordable if it ends during recognition, mobilisation or coordination and never reaches execution.
6. **No assumed institutional form.** H0 does not require a leader, voting, hierarchy, coercion, formal rules, central authority, sanctions or a standing resource pool.
7. **Heterogeneity is retained.** Shared objectives do not imply identical interests, preferences, costs, risks, commitments or expected distributions.
8. **Evidence and missingness remain explicit.** Unknown, unrecorded and zero are not interchangeable.
9. **No duplicate resource accounting.** Resource contributions and transfers must refer to existing resource/accounting boundaries if later connected; this design does not create a parallel pool or ledger.
10. **Reproducible replay.** Given the same validated input scenario and model-time convention, H0 representation and summaries should be deterministic. No random process is needed for the baseline.

## 3. Conceptual boundary

The following are proposed conceptual records. Names are labels for discussion, not approved Python classes or database tables.

| Concept | Minimum meaning | Boundary |
|---|---|---|
| Interest group | An externally specified organised set of actors around one or more shared or overlapping stakes | Not a SocialGroup or Party; no automatic formation |
| Interest-group membership | A time-bounded relation between an actor and an interest group | Does not imply episode participation |
| Interest / claim | A stated objective, stake, claim or problem, with source/provenance | Does not assert that all members agree or that the claim is objectively correct |
| Collective-action episode | A bounded, externally specified attempt by multiple actors to coordinate toward an objective | May be associated with an interest group or be ad hoc |
| Participation | An actor's explicit involvement in an episode, with a stated role/status where supplied | Not inferred from group membership, presence or relationship |
| Commitment | A promise or declared intention to contribute or perform a task | Not evidence that it was delivered |
| Contribution | A delivered or partially delivered input to an episode | Typed; unlike units must not be summed without a justified conversion |
| Coordination event | A recorded proposal, agreement, assignment, execution or other episode event | Does not imply authority or enforcement |
| Outcome | The recorded result/status of the attempt | Kept separate from who gains or loses |
| Distribution record | Actor- or stakeholder-level benefit, cost, risk or loss where known | Missing distribution data must not be treated as equal distribution or zero effect |

An actor may have multiple interest-group memberships and may hold conflicting or changing positions. Whether organisations may themselves be members of interest groups is unresolved and excluded from the minimum baseline. The first H0 design assumes only individual actors can be recorded as members or participants; this is a provisional scope restriction for simplicity, not a claim about all social organisation.

## 4. Input scenario contents

A complete H0 scenario should supply the following collections. A scenario may omit optional collections when the omission is explicit and semantically meaningful.

### 4.1 Actors and external references

- Stable actor identifiers referring to existing individuals where applicable.
- References must resolve within the scenario or the declared simulation context.
- H0 does not create, delete or change demographic state, household membership, social-group affiliation, party membership, location or relationship state.

### 4.2 Interest groups and memberships

- Stable interest-group identifier.
- Optional name/description and provenance.
- One or more stated interests/claims, each with its own identifier and provenance.
- Explicit membership records with actor identifier and effective interval.
- Membership start/end follows the project model-time convention; half-open intervals are the candidate convention already used in V3 conceptual work, subject to the API contract.

A group with no recorded action is valid. A group with no current members may be valid as a historical record if its lifecycle is explicitly represented; whether empty groups are permitted as active records remains an API-level question.

### 4.3 Collective-action episodes

Each episode should identify:

- stable episode identifier;
- issue/problem/opportunity reference;
- objective or intended joint outcome;
- start tick and, if ended, end tick;
- optional related interest group(s);
- explicit episode status;
- provenance/source scenario.

The status vocabulary should distinguish at least: proposed, recognised, mobilisation attempted, coordination attempted, committed, execution attempted, completed, partially completed, failed, interrupted and withdrawn. These are candidate states, not yet a final state machine. An episode may transition directly between states where intermediate stages were not observed or supplied, but the record must not imply that an unrecorded stage occurred.

### 4.4 Participation

For each episode, record actors explicitly invited, participating, declining, withdrawing, opposing or otherwise affected only where the scenario actually supplies that information. Do not require an invitation record for every participant.

Participation roles should be free of implied authority. Candidate descriptions include organiser, coordinator, contributor, representative, observer and participant; these labels must not automatically grant powers or decision rights.

### 4.5 Commitments and contributions

Keep separate records for:
- promised contribution or task;
- expected amount/effort and unit, if quantified;
- delivery status;
- actual delivered amount/effort and unit, if known;
- optional explicit link from a delivered contribution to the commitment it addresses, where the scenario supplies that relation;
- timing and provenance;
- non-quantified contribution description where quantification is not meaningful.

A commitment may be unmet, partially met, withdrawn, disputed or unknown. An explicit contribution-to-commitment reference records a supplied relationship only; it does not itself establish fulfilment or provide a reconciliation rule. Non-delivery is not automatically defection: inability, changed circumstances, disagreement, exclusion and missing observation are distinct possible explanations and are not adjudicated by H0.

### 4.6 Coordination and episode events

Record only supplied events, with stable event identifiers, model tick, event type, relevant actors, episode reference and provenance. Candidate event types include issue declaration, proposal, invitation, response, agreement, disagreement, task assignment, commitment, contribution delivery, execution start, interruption, completion and failure.

Event order must be deterministic. If multiple events share a tick, the input must supply an explicit sequence/order key or the API contract must define a stable tie-breaking rule. H0 must not infer a causal order from unordered collections.

### 4.7 Outcomes and distribution

Record separately:
- episode outcome/status and evidence;
- intended objective achieved, partly achieved, not achieved or unknown;
- actor/stakeholder-level benefits, costs, risks and losses where supplied;
- affected non-participants and outsiders where known;
- measurement/provenance and uncertainty.

Do not calculate an aggregate success score or distributional index until units, denominators and missing-data semantics are specified. A missing distribution record means not recorded, not that the actor received zero benefit or bore zero cost.

## 5. Minimum invariants and validation questions

The later API contract should test at least these invariants:

1. Identifiers are non-empty and unique within their declared entity/event type.
2. Every reference resolves to an actor, group, claim or episode in the declared scope.
3. Time values follow the declared model-time convention; end times cannot precede start times.
4. Membership intervals and episode/participation intervals use one consistent interval convention.
5. Participation does not require interest-group membership.
6. Interest-group membership does not create participation automatically.
7. An episode may exist without a linked interest group.
8. An interest group may exist without an episode.
9. An episode may terminate before execution and remains in the event history.
10. A commitment and a delivered contribution are separate records.
11. Contributions retain type and unit; incompatible units are not silently aggregated.
12. An outcome and its distributional consequences are separate.
13. Missing observations and unknown values are not converted to zero or negative evidence.
14. Input event ordering is explicit and reproducible.
15. H0 replay does not mutate the existing group registry, household/resource accounting, relationship ledger or observation evidence.
16. Validation failure does not leave a partially applied scenario in mutable state; the eventual API must specify atomicity or an equivalent no-partial-mutation guarantee.

These are proposed contract requirements. They do not certify that the existing repository already satisfies them.

## 6. What H0 must not do

H0 must not:
- form or dissolve interest groups endogenously;
- infer shared interests from common exposure, location, kinship, household or community membership;
- infer willingness, participation or contributions from identity, trust, reputation, norms or expected payoff;
- choose leaders, voting procedures, rules, sanctions or enforcement;
- decide how conflicts of interest are resolved;
- create a collective resource pool or alter household balances;
- infer successful coordination from a stated objective;
- infer an outcome from contributions alone;
- infer equality from missing distribution data;
- treat non-participation as free-riding without evidence;
- change V1/V2 or the frozen scientific baselines.

## 7. Deterministic scenario fixtures for representation testing

Before any behavioural mechanism is considered, create small stipulated fixtures that test whether H0 can represent:

1. **Persistent group, no action:** an interest group exists throughout the scenario but no episode occurs.
2. **Ad hoc action:** several actors coordinate once without any persistent interest group.
3. **Cross-community participation:** participants belong to different SocialGroups; those affiliations remain unchanged.
4. **Member abstention:** an interest-group member does not participate in a particular episode.
5. **Non-member participation:** an actor outside the interest group participates in its episode.
6. **Early failure:** an attempt fails during mobilisation or coordination and has no execution event.
7. **Unmet commitment:** an actor promises a contribution but delivers none; H0 records the discrepancy without assigning motive.
8. **Partial delivery:** a promised contribution is only partly delivered.
9. **Heterogeneous stakes:** actors support the broad objective but record different claims, costs or preferred distributions.
10. **Unequal outcome distribution:** the objective is achieved while benefits/costs differ among participants and outsiders.
11. **Unknown distribution:** the episode outcome is known but actor-level effects are missing.
12. **Overlapping/conflicting affiliations:** an actor belongs to more than one interest group with competing stated claims.

These fixtures are representational conformance cases. They are not empirical scenarios, mechanism tests or evidence that any behavioural hypothesis is valid.

## 8. Candidate diagnostics

Descriptive diagnostics may include:
- counts of interest groups, memberships and episodes;
- membership duration, entry/exit and overlap;
- episodes per group and ad hoc episode frequency;
- stage reached before termination;
- participation counts and composition, distinguishing invited, participating, declining and unknown;
- commitments versus delivered contributions by type/unit;
- time from episode start to coordination, execution and termination;
- outcome status and proportion of episodes with unknown outcomes;
- distribution-data coverage and recorded heterogeneity.

Every rate must declare its denominator and observation coverage. Do not treat missing event records as zero activity unless the scenario explicitly declares complete observation for the relevant period.

## 9. Relationship to existing V3 foundations

- **SocialGroup / GroupMembership:** persistent affiliation only; not interest-group membership.
- **Party / PartyMembership:** temporary task/activity association; not an interest group or collective-action episode by default.
- **Household / HouseholdMembership:** residential/resource-management unit; not a default political or organisational unit.
- **Social relationship and interaction records:** evidence about relationships and events; do not prove shared interests or participation.
- **Observation evidence:** provenance and uncertainty for observations; not itself the action or contribution ledger.
- **Resource accounting:** remains authoritative for resource state and transfers. A future integration must use explicit references/events and avoid duplicate balances.

Any eventual cross-module API must state which module owns each fact and which records are merely references or derived views.

## 10. Approval and implementation status

The user reviewed and merged PR #49 into `v3.0.1` (merge commit `b73fc0b1bdcf5e1f75ff106ff85188f1733de50d`). This accepts the H0 conceptual boundary, API-01 implementation baseline and verification matrix as the basis for a deterministic explicit-input representation.

The first Python implementation is under review in PR #50. Several operational details were intentionally left open by the design and are recorded as implementation choices in `docs/testing/V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md`. They must be reviewed before promotion. The remaining open questions below are not silently resolved by the merge.

Endogenous mechanisms H1–H8 remain separately gated and must not be inferred from approval of H0.

## 11. Open questions

- Should an interest group be allowed to have multiple simultaneous claims with different provenance and time intervals?
- Can a claim be supported by some members and disputed by others, and how should this be represented without imposing a group decision rule?
- Should H0 permit organisational actors as members, or retain individual-only membership in the first baseline?
- What is the minimum definition of an episode: must there be an explicit joint objective, or is coordinated behaviour itself sufficient?
- Which participation statuses are essential versus optional?
- Should a failed mobilisation attempt be represented as an episode with a terminal status, or as a sequence of events without a completed episode object?
- What exact model-time interval convention and same-tick event ordering rule should apply?
- Which contribution types can be quantified reliably, and which must remain qualitative?
- How should costs/benefits to non-participants and outsiders be represented when only partial evidence exists?
- Which existing module owns any resource transfer caused by a contribution?

## 12. Decision status

This note defines the accepted explicit-input H0 baseline as a neutral representational control. It authorises a deterministic data-layer implementation that validates, preserves and describes scenario-supplied records. It does not approve:
- endogenous group formation, mobilisation, participation, coordination or success mechanisms;
- an institutional, leadership, authority, rule or enforcement arrangement;
- a resource pool or resource-accounting mechanism;
- any inference from membership to participation, commitment to delivery, or missing data to zero/equality.

The operational schema choices and incomplete verification obligations are tracked in `V3_COLLECTIVE_ACTION_H0_IMPLEMENTATION_STATUS_001.md`. Any further scientific or institutional decision must be recorded separately in V3-DEC-REG-001.
