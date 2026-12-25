# V3 Interaction Evidence Test Matrix — 001

**Module:** `social_interaction_evidence.py`  
**API:** API-05  
**Status:** Draft.

| ID | Layer | Requirement | Expected result |
|---|---|---|---|
| INT-UT-001 | Unit/API | Empty ledger | Empty immutable snapshots and summaries |
| INT-UT-002 | Unit/API | Canonical dyad and completeness | Pair order canonical; complete/partial retained |
| INT-UT-003 | Unit/API | Invalid IDs and self-pairs | Reject without mutation |
| INT-UT-004 | Unit/API | Invalid tick values | Reject booleans, negatives and non-integers |
| INT-UT-005 | Unit/API | Invalid completeness | Reject non-boolean values |
| INT-UT-006 | Unit/API | Duplicate dyad/tick window | Reject |
| INT-UT-007 | Unit/API | Directed event code | Preserve actor and target |
| INT-UT-008 | Unit/API | Five codebook categories | Preserve separate categories |
| INT-UT-009 | Unit/API | Invalid event IDs/tick/type | Reject |
| INT-UT-010 | Unit/API | Event without window | Reject |
| INT-UT-011 | Unit/API | Repeated same-direction/type/tick code | Reject duplicate; establishes binary rather than event-counting semantics |
| INT-UT-012 | Unit/API | Different type/reverse direction | Allow distinct binary codes |
| INT-UT-013 | Unit/API | Deterministic counts | Count positive dyad/tick codes, not repeated behavioural occurrences |
| INT-UT-014 | Integration | Missing vs partial vs complete-empty | Preserve three distinct states |
| INT-UT-015 | Unit/API | Immutable snapshots/records | Reject record mutation |
| INT-UT-016 | Unit/API | Failed operation atomicity | State unchanged |
| INT-UT-017 | Regression | Existing group/party modules | No imports or mutations across boundaries |
| INT-UT-018 | Contract | Repeated-event interpretation | Explicitly reject treating API-05 counts as event frequency or rates |

Tests in `implementations/python/tests/test_social_interaction_evidence.py`. The dedicated workflow enforces 100% line and branch coverage for this module. Coverage is an engineering metric, not scientific validation.

API-07 (`social_observation_evidence.py`) separately records observer, method, protocol, sampling interval, optional effort and event-time uncertainty. Its tests cover provenance, unknowns, conflicts and replicate summaries. It does not calculate exposure-normalised rates or observer-reliability coefficients.
