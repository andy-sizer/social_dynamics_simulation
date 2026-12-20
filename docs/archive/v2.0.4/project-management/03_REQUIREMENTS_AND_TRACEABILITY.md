# V2.0.4 Requirements and Traceability Register
**Status:** Reconstructed traceability index; implementation claims require the cited release evidence.

| ID | Requirement / control | Evidence / disposition |
|---|---|---|
| V204-STAT-01 | Treat matched CRN replicate indices as paired seed blocks | Analysis report describes within-block contrasts; paired contrast CSV in evidence archive |
| V204-STAT-02 | Estimate uncertainty across independent seed blocks | Student-t intervals with n−1 degrees of freedom; block counts reported |
| V204-STAT-03 | Distinguish screening from confirmatory interaction evidence | OA interaction outputs explicitly exploratory; targeted 3×3 follow-ups reported separately |
| V204-STAT-04 | Quantify screening-design aliasing | Model matrix: 25/25 rank for intercept + 12 main effects; 27 rank for 289-column all-pairs model |
| V204-EXP-01 | Preliminary 5-replicate check | 135 expected/completed, zero failures |
| V204-EXP-02 | Full 30-replicate screening | 810 expected/completed, zero failures |
| V204-EXP-03 | Targeted interaction tests | 2,430 expected/completed, zero failures |
| V204-QA-01 | Automated test suite | Test report records 23 tests passed |
| V204-REL-01 | Preserve V2.0.4 as frozen baseline after closure | V2.0.5 version-control decision, 18 Dec 2026 |

## Traceability limitation
This register traces only requirements recoverable from the published V2.0.4 artefacts and explicit version-control decision. It is not represented as the original prospective requirements baseline. No undocumented requirement is silently added.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
