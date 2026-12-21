# V3 Relationship Episode Test Matrix — 001

**Module:** `social_relationship_episodes.py`  
**API:** API-06  
**Status:** Draft

| ID | Layer | Requirement | Expected result |
|---|---|---|---|
| REL-UT-001 | Unit/API | Empty ledger and queries | Empty immutable snapshots |
| REL-UT-002 | Unit/API | Required text fields | Reject blank, wrong-type and missing text |
| REL-UT-003 | Unit/API | Tick validation | Reject negative, boolean, non-integer ticks |
| REL-UT-004 | Unit/API | Self-relationship | Reject same source and target |
| REL-UT-005 | Unit/API | Direction validation | Reject non-boolean direction |
| REL-UT-006 | Unit/API | Undirected identity | Canonicalise reversed pair |
| REL-UT-007 | Unit/API | Directed identity | Preserve source/target order |
| REL-UT-008 | Unit/API | Duplicate active identity | Reject reversed duplicate for undirected pair |
| REL-UT-009 | Unit/API | Distinct relation streams | Allow different types and reverse directed ties |
| REL-UT-010 | Unit/API | Event time monotonicity | Reject regressive start/end without mutation |
| REL-UT-011 | Unit/API | Episode ID validation | Reject boolean, non-positive and non-integer IDs |
| REL-UT-012 | Unit/API | End tick validation | Reject invalid ticks and end at/before start |
| REL-UT-013 | Unit/API | Episode close | Set end tick, preserve evidence, append end event |
| REL-UT-014 | Unit/API | Repeated close | Reject already closed episode |
| REL-UT-015 | Unit/API | Sequential episodes | Permit new episode at previous half-open end |
| REL-UT-016 | Unit/API | Active-at query | Respect half-open boundaries |
| REL-UT-017 | Unit/API | Individual history | Return either endpoint role in creation order |
| REL-UT-018 | Unit/API | Immutable records | Reject record mutation |
| REL-UT-019 | Unit/API | Atomic failure | Failed operation leaves records/events unchanged |
| REL-UT-020 | Regression | Group and interaction separation | No group or evidence-ledger mutation/import coupling |
| REL-PBT-001 | Property | Generated valid lifecycle sequences | IDs/event sequences monotonic; no overlapping identical active episodes |
| REL-INT-001 | Integration | Compare episodes with typed interactions | Episode assertions and event observations remain separate records |
| REL-SCI-001 | Scientific | Conflicting or uncertain sources | No automatic resolution or inference |

The initial implementation covers REL-UT-001–019. Property-based, cross-module integration and scientific measurement tests remain explicitly pending; 100% code coverage does not satisfy those gates.
