# V3 Candidate Social-Affiliation Mechanisms and Scientific Feedback Plan

**Status:** Research hypotheses and experiment proposals only; no mechanism is approved or implemented.
**Date:** 21 December 2026
**Related:** Conceptual Entity–Relationship Model; Group and Membership Lifecycle Rules; Group Registry API Contract 001; Test Matrix 001.

## 1. Why this document exists

The current registry can represent persistent affiliations and temporary parties, but it does not explain why affiliation begins, persists or ends. That separation is intentional. The next scientific task is to compare plausible mechanisms without silently choosing one and then mistaking its output for an emergent finding.

A stable group identifier is bookkeeping. A scientifically meaningful persistent group requires some mechanism or rule that sustains affiliation across time, absence and changing party composition.

## 2. Competing candidate mechanisms

These are hypotheses to investigate, not mutually exclusive truths.

### H0 — Explicit affiliation baseline
Group memberships are supplied as initial conditions or explicit scenario events. No mechanism explains their origin or persistence.

Purpose: a neutral representation and test harness. It is not an explanation of social organisation.

### H1 — Recurrent association / familiarity
Repeated association increases the probability of continued affiliation, while prolonged absence or loss of preferential association may weaken it.

Candidate inputs: association frequency adjusted for opportunities to meet; tie persistence; recognition/familiarity.

Risk: circularity if group membership itself is used as the only evidence of association. Use observed party/encounter history as a separate input.

### H2 — Reciprocal cooperation / mutual aid
Repeated cooperative exchanges, support or coordinated activity contribute to affiliation. Cooperation may be one consequence of group membership as well as a contributor to it, so temporal ordering and feedback must be explicit.

Candidate inputs: food sharing, assistance, joint activity, reciprocal support, reliability.

Risk: assuming cooperation is always beneficial or that every cooperative tie implies group membership.

### H3 — Care and interdependence
Repeated care, alloparenting or dependency relations may sustain affiliation across individuals who are not close genetic relatives.

Candidate inputs: care events, dependent individuals, care network redundancy, caregiver continuity.

Risk: hard-coding a particular family or reproductive arrangement.

### H4 — Collective defence / shared risk
Joint defence or risk reduction may support affiliation under some ecological conditions.

Candidate inputs: threat exposure, coordinated defence, shared protection, injury/risk outcomes.

Risk: treating predation or warfare as a universal driver or assuming that cohesion is always adaptive.

### H5 — Ecological coordination and spatial opportunity
Food distribution, travel cost, spatial predictability and resource concentration may alter the costs and benefits of association and party formation.

Candidate inputs: resource patch size and dispersion, predictability, mobility, travel costs, monopolizability, storage and seasonal change.

Risk: simplistic abundance-versus-scarcity rules. Resource abundance must be studied jointly with predictability, heterogeneity/concentration, monopolizability and mobility (EXP-02).

### H6 — Kinship as one signal among several
Kinship may influence association, care, trust or cooperation, but is neither necessary nor sufficient for group membership.

Candidate inputs: explicit kinship ties, relation type, age/sex/reproductive context where justified.

Risk: defining groups as kin groups by assumption, or using kinship as a proxy for observed affiliation.

## 3. Candidate affiliation process

A later implementation might separate:
1. **Encounter opportunity:** who could interact, given location and time.
2. **Observed interaction:** what actually happened (association, cooperation, care, conflict, avoidance, etc.).
3. **Relationship evidence:** how repeated events update time-aware dyadic ties.
4. **Affiliation decision:** whether an individual joins, retains or leaves a persistent group.
5. **Party formation:** temporary association conditional on current activity and context.
6. **Group-level outcomes:** persistence, turnover, fission, merger or dissolution.

These stages must not be collapsed. In particular, group membership should not be inferred solely from shared location or one encounter.

## 4. Experimental comparisons

A staged experimental programme should compare:
- H0 explicit-membership baseline;
- each candidate mechanism enabled separately as a screening stage;
- selected combinations using factorial or fractional-factorial designs to estimate interactions (EXP-01);
- robustness to alternative observation windows, thresholds and event sampling;
- counterfactual removal of one signal (e.g. kinship) while holding other inputs constant.

The main experiment must not rely only on one-factor-at-a-time analysis. Interactions among ecological, relational, demographic and care conditions may be central.

## 5. Synthetic scenarios before empirical calibration

Use small deterministic scenarios to test representational and logical consequences:
- persistent community with frequent party fission and reunion;
- low-affiliation or solitary individuals with recurring dyadic ties;
- unrelated individuals with durable cooperation/care ties;
- close kin in separate groups;
- mixed parties containing insiders and outsiders;
- membership turnover with continued group organisation;
- apparent fission that reverses after a short interval;
- apparent group merger caused only by temporary co-presence.

Expected outputs should be stated before running a scenario. Synthetic success means the software can express the case, not that the mechanism is true.

## 6. Scientific diagnostics

Candidate outputs:
- membership entry/exit rates and episode duration distributions;
- group survival and continuity metrics that do not rely only on stable IDs;
- membership turnover and network continuity;
- association adjusted for encounter opportunity;
- party size, duration, switching and composition;
- time alone, with persistent-group members, with other groups and with outsiders;
- relationship strength and multiplexity;
- group/party/household/kin/location overlap;
- fission/merger rates and whether transitions persist;
- distribution of benefits and costs across individuals and groups.

Report uncertainty and sensitivity to time resolution, thresholds, missing events and observation windows. Distinguish model outputs from observables used to calibrate or validate them.

## 7. Falsification and failure questions

A candidate mechanism should be challenged with questions such as:
- Does it create persistent groups when only shared location is present?
- Does it force kin to affiliate or prevent unrelated individuals from affiliating?
- Does it turn every temporary party into a new group?
- Does it allow an individual to maintain a community affiliation while absent?
- Does it represent low-affiliation and solitary states without artificial group assignment?
- Does it produce group persistence only because the code preserves identifiers?
- Does a small change in a threshold reverse the qualitative result?
- Does the mechanism reproduce observed patterns across more than one comparative case without species-specific hard-coding?

A mechanism that fails these tests should be revised or rejected, not rescued by relabelling its outputs.

## 8. Early implementation strategy

Do not yet add a universal group-formation algorithm. The first code increments should be:
1. retain the tested explicit-membership registry and event log;
2. add encounter/interaction event records as a separate module;
3. compute association opportunities and observed association independently;
4. prototype one candidate affiliation rule behind a replaceable policy interface;
5. run the same synthetic schedules through alternative policies;
6. compare outputs and sensitivity before accepting any policy.

This preserves the ability to compare mechanisms and avoids coupling the core data model to a single theory.

## 9. Decisions still required

- Which affiliation signals have sufficient empirical support for the first mechanism experiment?
- Should membership be binary, graded, or binary state with a separate affiliation-strength score?
- How should association opportunity be estimated when agents have different mobility or observation coverage?
- What time window distinguishes recurring association from a durable tie?
- Should membership decisions be individual, dyadic, collective, or hybrid?
- How should group boundaries be inferred when affiliation networks overlap?
- What is the first empirical comparison set, and what observations are available to calibrate it?

No candidate mechanism is accepted by this document. A separate user decision is required before any is made part of the V3 scientific model.
