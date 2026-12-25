# API-07 — V3 Observation Measurement Evidence Contract 001

**Status:** Experimental measurement/provenance data-layer contract; scientific scoring and inference are not approved.
**Module:** `implementations/python/src/social_observation_evidence.py`

## Purpose

Represent observer reports without collapsing missingness, disagreement, sampling effort or temporal uncertainty into a single confidence score. Reports are evidence records, not ground truth. API-07 complements API-05 but is a separate ledger: reports are not automatically converted into API-05 binary interaction codes.

## Record semantics

- A report identifies a canonical undirected dyad, a coded construct, status (`present`, `absent`, `unknown`), observer, method, protocol, half-open sampling interval, source reference, and optional event-time uncertainty.
- Event-time uncertainty is an inclusive earliest/latest tick range contained inside the sampling interval. Both bounds must be supplied together.
- Sampling effort is optional, but value and unit must be supplied together. Effort is descriptive metadata; no rate normalisation is performed.
- Independent reports are compared only when dyad, construct, protocol, method and sampling interval match.
- A conflict is reported when at least one observer reports `present` and another reports `absent` for the same comparison key. `unknown` is not treated as either.
- Replicate summaries count pairwise agreements/disagreements between distinct observers only. Repeated codes from the same observer do not create independent comparisons.

## Public operations

| Operation | Contract |
|---|---|
| `record(...)` | Validate and append one immutable report; failed operations do not mutate ledger state. Reject duplicate report by the same observer for the same comparison key. |
| `reports` | Return immutable tuple snapshot. |
| `conflicts()` | Return deterministic conflict records preserving the observers on both sides; no automatic adjudication. |
| `replicate_summaries()` | Return deterministic pairwise observer comparison counts and unknown-report counts; no reliability coefficient or ranking. |

## Scientific safeguards and limitations

1. No report is not an `absent` report.
2. `unknown` is not positive or negative evidence.
3. An `absent` report is meaningful only under its recorded method, protocol, sampling interval and effort context.
4. Observer agreement is not truth; observer disagreement is not automatically observer error.
5. No observer reliability score, Cohen/Fleiss kappa, sensitivity/specificity, adjudication or truth-label calibration is computed. Such estimates require an explicit sampling design, independence assumptions, codebook, and defensible reference/validation process.
6. Different methods, protocols or sampling windows are not silently pooled for observer comparisons.
7. Effort values with different units or protocols are not normalised or compared.
8. Event-time bounds represent uncertainty, not a probability distribution.
9. No relationship, affiliation, group membership, causal mechanism or tie strength is inferred.
10. API-07 does not calculate exposure-normalised interaction rates and does not change API-05's binary tick-level observation unit.
11. The API is deterministic and has no RNG/resource transactions; those API-01 obligations are not applicable.

## Next validation gates

- Property-based tests for validation, immutability, deterministic grouping and conflict invariants.
- Cross-module integration tests with interaction and relationship episode ledgers, without automatic conversion between them.
- Scientific review of the operational codebook and sampling protocol before comparative rate estimation.
- A future observer-calibration study only if independent replicated coding and an appropriate reference design are available.
