# V3 Affiliation Experiment Harness 001

**Status:** Experimental engineering probe; H1 is not scientifically accepted.
**Date:** 21 December 2026
**Related:** Candidate Social-Affiliation Mechanisms and Scientific Feedback Plan; API-01; group registry prototype.

## Purpose

The first executable comparison keeps three concepts separate:

1. Encounter opportunity: a dyad could interact under the recorded observation schedule.
2. Association observation: whether association was observed at that opportunity (including an observed non-association).
3. Persistent affiliation: a separate state represented by the explicit group registry.

The experiment ledger does not modify group membership. This prevents a dyadic score from being silently converted into a community boundary.

## Implemented comparison

- H0 explicit-membership baseline: makes no inference; registry membership remains explicit.
- H1 recurrent-association screening candidate: association observations divided by recorded opportunities, with a minimum opportunity count and configurable threshold.
- Policies implement a replaceable assess(PairEvidence) interface. The same evidence can be passed to multiple policies in a deterministic comparison.

## Deliberate limitations

The H1 ratio is not a probability of affiliation, a validated social-tie measure, or an estimate of group membership. It currently omits time decay, observation effort variation, missingness, directed interactions, interaction quality, spatial exposure differences, and uncertainty. The ledger enforces at most one opportunity and one association observation per dyad per tick, preventing duplicate records from inflating the rate. Missing association observations remain possible and are not silently converted into negative observations.

No group formation, fission, merger, persistence or dissolution is inferred. No species-specific rule is encoded. No claims about chimpanzees, gorillas, orangutans or humans are validated by this software.

## Synthetic probes

The initial tests check:
- high association rate with sufficient opportunity;
- high apparent rate with insufficient opportunity;
- explicit negative association observations;
- dyad ordering invariance;
- invalid and duplicate event schedules and policy configurations;
- baseline versus candidate policy separation.

These are software-behaviour tests, not empirical validation.

## Next scientific/engineering questions

1. Should the opportunity denominator be one observation per dyad/tick, or should exposure duration/quality be represented?
2. How should repeated observations within a single opportunity be aggregated?
3. Should evidence be time-windowed or decayed, and how should window sensitivity be reported?
4. Which observed behaviours count as association, and should cooperation, care, conflict and avoidance remain separate event types?
5. What empirical datasets can support comparison across contrasting social systems?
6. At what stage, if any, should dyadic evidence contribute to group-level affiliation inference?

Until those questions are addressed, H1 remains a deliberately weak screening probe.
