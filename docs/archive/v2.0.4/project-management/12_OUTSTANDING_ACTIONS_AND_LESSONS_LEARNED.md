# V2.0.4 Outstanding Actions and Lessons Learned
**Status:** Release-time retrospective.

## Outstanding actions
1. Independently reproduce the published experiments from a clean environment if an external audit or new scientific use requires it.
2. Consider additional independent seed blocks if uncertainty intervals or decision thresholds require stronger precision.
3. Treat further interaction studies as new, explicitly scoped experiments; do not imply that all 66 pairs were tested.
4. Develop external empirical validation and parameter justification separately from internal simulation verification.
5. Keep disaster-event mechanisms separate from the V2.0.4 sensitivity programme; consider them only in a future authorised version.
6. Maintain the frozen V2.0.4 package unchanged. New model development belongs in V2.0.5.

## Lessons learned
- Common random numbers require paired analysis at the seed-block level.
- Orthogonal screening designs can support main-effect screening while remaining unable to identify all interactions.
- Targeted factorial follow-ups need pre-specified pairs, backgrounds, replication and multiplicity rules.
- Completion counts and passing software tests do not by themselves establish empirical validity.
- Release documentation must distinguish historical evidence from reconstructed administrative records.

## Closure
These actions are recommendations or residual qualifications, not claims that the V2.0.4 release failed its recorded acceptance programme.


## Repository and release-administration disposition — 19 December 2026

The source-transfer and GitHub CI tasks are complete: PR #1 is merged, all ten source/release files were transferred and verified, and Python CI run #21 passed. These tasks are closed. The formal `v2.0.4` tag/GitHub Release and the `work/v2.0.5` branch remain to be created and verified. Before V2.0.5 work begins, correct the CI push filter so it includes `work/**`; the current workflow does not match the agreed `work/v2.0.5` branch name.

The scientific residual actions listed above remain open research qualifications, not defects that reopen the frozen V2.0.4 model.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.
