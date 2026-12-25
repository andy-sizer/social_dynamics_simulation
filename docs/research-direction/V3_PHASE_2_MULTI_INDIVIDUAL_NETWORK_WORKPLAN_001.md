# V3 Phase 2 — Multi-individual social-network and party prototype

**Document ID:** V3-PHASE-2-WORKPLAN-001  
**Date:** 21 December 2026  
**Status:** Proposed engineering workplan; no scientific mechanism accepted  
**Depends on:** Phase 1 group/party registry foundation (PR #41)  
**Purpose:** Replace the dyadic proxies in the first affiliation counterexamples with explicit multi-individual, time-varying social-group and party schedules.

## 1. Why this is the next step

The Phase 1 registry can record persistent social-group membership separately from temporary party participation. Its affiliation counterexamples, however, are dyadic: they cannot yet represent party rosters, party switching, individuals spending time alone, sparse network structure, or continuity of a community while temporary parties change.

The next prototype should exercise the distinction already present in the data model. It should not add a universal affiliation-inference algorithm, infer fission or merger, or claim to simulate a particular primate species.

## 2. Questions the prototype must answer

1. Can a persistent community remain intact while its members repeatedly split into and re-form temporary parties?
2. Can individuals spend some or most sampled time alone without being silently removed from their community?
3. Can a temporary party contain members of different persistent groups and/or outsiders?
4. Can two individuals remain affiliated despite rarely sharing a party?
5. Can a high rate of party co-participation occur without implying that the party is itself a persistent community?
6. Can diagnostics show the difference between stable membership, changing party composition, and sparse observed association?

These are structural and measurement questions, not claims about the frequency of any pattern in nature. The first executable increment covers explicit group/party schedules and party rosters; a general social-tie network remains a separate design and implementation task.

## 3. Scope boundary

### In scope

- Use the Phase 1 `GroupRegistry` as the source of truth for persistent group and temporary party membership.
- Build deterministic, named, multi-individual synthetic schedules from explicit events.
- Record several ticks and party rosters per schedule.
- Include people with no party at some or all sampled ticks.
- Include temporary parties with cross-group members or outsiders.
- Add descriptive diagnostics over explicit schedule records.
- Add API contract, tests, test-matrix entries, and a focused CI workflow if new public interfaces are introduced.
- Preserve reproducibility and avoid hidden random choices.

### Out of scope

- Automatic affiliation inference or threshold selection.
- Automatic party formation, fission, merger, dispersal, or group dissolution.
- Empirical calibration or claims that a synthetic archetype is a faithful chimpanzee, gorilla, orangutan, or human model.
- Demographic, ecological, reproductive, care, resource, conflict, or inequality mechanisms.
- A universal social-group definition or a species-specific taxonomy.
- Treating co-presence, kinship, party participation, household membership, or common location as sufficient evidence of persistent affiliation.

## 4. Proposed synthetic archetypes

The first fixture set should include at least the following distinct multi-individual cases.

### S1 — Persistent community, changing parties

- One persistent community with at least six individuals.
- At each sampled tick, individuals form different temporary party rosters.
- Some party members change between ticks.
- Community membership remains unchanged throughout the observation window.
- At least one individual spends a sampled tick outside every party.

**Expected structural result:** party rosters and party composition change while persistent community membership remains continuous.

### S2 — Sparse party participation with substantial time outside parties

- One persistent community with at least five individuals.
- Only a small subset repeatedly shares parties.
- Other individuals appear in parties rarely or not at all during the observation window.
- The fixture explicitly records the observation schedule; absence from a party is not automatically treated as a negative social interaction.

**Expected structural result:** sparse recorded party co-participation and time outside parties can coexist with explicit persistent membership. This fixture does not instantiate a general dyadic social-tie network and does not claim that unobserved people have no social ties.

### S3 — Cross-group party and outsider participation

- At least two persistent groups.
- One temporary party includes members from both groups.
- At least one participant has no persistent group membership during the party interval.
- Party closure leaves all persistent group memberships unchanged.

**Expected structural result:** temporary association does not define or overwrite persistent group boundaries.

### S4 — Persistent tie with rare party overlap

- Two individuals retain explicit persistent membership in the same group.
- They share a party on only one or a few sampled ticks.
- Other party participation differs across the observation window.

**Expected structural result:** low party overlap does not erase the explicit community affiliation.

### S5 — Frequent party co-participation without group membership

- Several individuals repeatedly share a temporary activity party.
- They have no persistent group membership in the fixture, or have separate group identities.
- The party is closed after the activity interval.

**Expected structural result:** repeated temporary co-participation is not automatically promoted to a persistent social group.

The scenario labels are descriptive test conditions. They are not empirical categories, validated species templates, or accepted social mechanisms.

## 5. Data and event semantics

Use the existing `Individual`, `SocialGroup`, `GroupMembership`, `Party`, and `PartyMembership` records unless implementation review shows a concrete gap.

- Persistent community affiliation is represented only by group-membership intervals.
- Temporary association is represented only by party-membership intervals.
- A person outside all parties at a tick is described as not participating in a recorded party at that tick; do not label them socially isolated without additional evidence.
- Party membership may cross group boundaries.
- A party participant may have no persistent group membership.
- Party changes do not close or recreate persistent group membership.
- A fixture must use the registry's monotonic event-tick rules. Multiple operations at one tick retain their explicit call order.
- Membership counts and party rosters are derived from intervals, not maintained as duplicate authoritative state.
- Observation windows and sampling ticks must be explicit; do not confuse unobserved time with a measured absence.

If the existing registry cannot express a required schedule without weakening an invariant, document the exact gap before changing the core API.

## 6. Candidate diagnostics

All diagnostics are descriptive summaries of explicit records, not inferred social truth.

1. **Party roster by tick:** sorted participant IDs for each party and sampled tick.
2. **Party size series:** participant count by tick, including zero only where a party is defined and active but empty.
3. **Party composition turnover:** set overlap/Jaccard similarity between consecutive observed rosters for the same named party, with an explicit undefined result when both rosters are empty.
4. **Individual party participation:** sampled ticks in any party, sampled ticks in multiple parties if permitted, and sampled ticks in no recorded party.
5. **Community membership persistence:** active membership by tick and membership episode boundaries.
6. **Community-to-party composition:** for each party/tick, count participants with no group, one group, or multiple groups; pairwise shared-group and separate-group categories.
7. **Party switching:** changes in party participation between consecutive sampled ticks, distinguishing leaving one party, joining another, participating in multiple parties, and being in none.
8. **Observation coverage:** number of sampled ticks and explicit opportunities for each person/pair, so missing observation is not silently interpreted as non-association.

Avoid a single composite “group cohesion” score in this phase.

## 7. API and testing plan

If public functions are added, create a new API contract (provisionally API-04) covering inputs, outputs, state changes, errors, event provenance, ordering, and deterministic behaviour.

Minimum test families:

- Each synthetic archetype builds successfully and deterministically.
- Persistent group membership remains unchanged across party changes.
- Party roster changes are reflected in party diagnostics.
- An individual can be outside all parties at a sampled tick while retaining group membership.
- A party can include members from separate groups.
- A party can include an outsider with no group membership.
- Closing a party does not change group membership.
- Rare party overlap does not close or alter persistent membership.
- Repeated party co-participation does not create group membership.
- Unknown IDs, invalid ticks, duplicate active memberships, and invalid lifecycle transitions fail without partial mutation.
- Diagnostics distinguish observed absence from missing observation.
- Pair and roster ordering is deterministic.
- All public interfaces receive API-01 contract coverage where applicable.
- Focused CI enforces full line and branch coverage for the new prototype modules; repository regression CI remains green.

Do not add an affiliation classifier as a shortcut to passing these tests.

## 8. Review gates

**Gate A — Conceptual:** confirm that the archetypes distinguish community identity, party participation, and observed association without treating one as a proxy for another.

**Gate B — API:** review whether current registry operations can represent all fixtures cleanly. Any API changes require a documented reason and contract update.

**Gate C — Executable:** implement the smallest deterministic fixture set and diagnostics; run unit, API-contract, property-based where useful, integration, regression, and reproducibility checks.

**Gate D — Interpretation:** inspect outputs for accidental assumptions (for example, every individual must be in a party, party boundaries equal group boundaries, or lack of observation equals non-association).

Only after these gates should the project consider richer interaction evidence such as cooperation, care, conflict, avoidance, tolerance, and neutral association as separate evidence streams.

## 9. Risks and safeguards

| Risk | Safeguard |
|---|---|
| Party is treated as a persistent community | Keep separate entities and interval histories; add explicit counterexample tests. |
| People outside parties are called solitary or isolated | Report only “not in a recorded party at sampled tick” unless broader observations support more. |
| Sparse observation is treated as absence | Track sampling coverage and missing observations separately. |
| Co-participation is treated as affiliation | Keep diagnostics descriptive; no automatic membership mutation. |
| Fission-fusion is claimed from changing party rosters alone | Call it a synthetic party-switching pattern; do not claim species-level validation. |
| New diagnostics become a cohesion score | Report separate interpretable measures; no composite score. |
| Prototype changes undermine V2.0.6 | Keep all new code under V3 paths; preserve frozen V2 source and gates. |

## 10. Deliverables and current state

Planned deliverables:

- deterministic multi-individual scenario fixtures;
- party and membership schedule diagnostics;
- API-04 contract (if public interfaces are added);
- expanded test matrix and focused CI;
- updated decision/document register;
- post-test status snapshot.

**Implementation update — 21 December 2026:** An initial executable party-schedule slice has now been added on the Phase 2 branch: five deterministic multi-individual registry fixtures, party-size/presence/roster-turnover diagnostics, an API-04 contract, test-matrix rows, and an expanded V3 prototype CI workflow. The focused GitHub Actions run is pending on the current branch head. This first slice exercises group/party separation and party-roster dynamics; it does not yet implement a general social-tie network, interaction-event evidence, automatic affiliation inference, fission/merger, or any species-calibrated mechanism. Phase 1 PR #41 remains a separate draft dependency and must not be merged without the user's review/approval.


## 11. Typed interaction evidence — next executable increment

The party-schedule prototype is not a social-network model. The next increment therefore introduces a separate observation/event ledger without changing the group registry or party schedule APIs.

### 11.1 Required distinctions

- An **observation window** records that a dyad was observed at a tick and whether coverage was complete or partial.
- An **interaction event** records a directed actor-to-target event, time and typed category.
- A **relationship** remains a temporally extended construct and is not inferred by this increment.
- **Community membership** and **party participation** remain independent state histories.

### 11.2 Initial codebook

Cooperation, care, conflict, avoidance and neutral association are separate event types. They are not collapsed into positive/negative valence or a single sociality score. Categories may overlap in real behaviour; the initial API permits multiple types per dyad/tick.

### 11.3 Missingness and completeness

No observation window means missing observation. A partial window without a coded event is unknown. A complete window without a coded event means only that no event from the current codebook was recorded in that window. It is not evidence that the dyad has no relationship.

### 11.4 Deliverables

API-05 contract, deterministic ledger implementation, focused unit/API tests, separate CI workflow, design note and test matrix. Verification must report coverage and any limitations. Observer identity, sampling effort, reliability, contextual subtypes, temporal decay and inferential relationship models are deferred to later scientific review.

**Implementation and verification status — 21 December 2026:** API-05 and its initial Python implementation/tests/workflow are committed on the Phase 2 branch. Focused CI passed on commit `866a732128ad5126979896482729454312ff98f6` (run `50726138023`): 32 tests passed; 100% line and branch coverage; source/test compilation passed. The Phase 2 schedule workflow also passed on that code/test commit (run `50726145769`): 44 tests, 100% line and branch coverage, compilation and deterministic example all passed. No scientific affiliation or relationship-strength mechanism is accepted.
