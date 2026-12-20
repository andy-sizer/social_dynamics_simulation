# Incremental Group Modelling Strategy

**Original discussion date:** 20 December 2026  
**Status:** Proposed development direction; details require review before implementation.

## Version sequence

V2.0.6 is formally released and remains the scientific baseline. V2.0.7 is the documentation governance and Library-to-Git migration workstream. The next scientific development scope and version boundary will be confirmed after this infrastructure work; V2.1.0 remains a candidate, not an automatic commitment.

## Development philosophy

Do not attempt a big-bang redesign. Make each increment small enough to understand, test, compare and, if necessary, reverse.

For each increment:
1. State the scientific question and intended mechanism.
2. Specify the smallest useful model change and its assumptions.
3. Add or update unit, API-contract, property-based, integration, regression and statistical/reproducibility tests as appropriate.
4. Run controlled simulations against the preceding baseline.
5. Examine expected and unexpected behaviour, including sensitivity to parameters and initial conditions.
6. Record findings and decide whether to retain, revise or reject the mechanism.
7. Preserve prior baselines and results; do not silently rewrite earlier releases.

## Candidate initial focus: social groups

A possible sequence:
1. Introduce a minimal group entity and explicit membership, without prematurely implementing every social mechanism.
2. Observe baseline group behaviour and validate accounting and lifecycle rules.
3. Add genealogical kinship as explicit parent-child relationships, distinct from group membership.
4. Introduce configurable prevalence and composition of groups containing non-relatives.
5. Experiment with group growth, joining/leaving, fission, merging and dissolution.
6. Investigate how residential and resource-management households may emerge within or from groups.

The ordering is provisional. Each step should be reconsidered in light of observed behaviour. Do not assume kinship automatically determines membership, or that household formation is simply a consequence of successful reproduction.

## Scope safeguards

- Preserve V2.0.6 as the reference baseline.
- Do not make unapproved changes to V2.0.6 production mechanisms.
- Keep future scientific changes isolated and reversible.
- No specific group, kinship or household mechanism is approved by this strategy note.
- Maintain the Git workflow: synchronise the target branch before PR/merge, resolve conflicts, run checks, and obtain approval before merging where required.

## Immediate next actions

1. Complete the V2.0.7 documentation migration and governance.
2. Reconcile remaining Library design records and repository documents.
3. Confirm the next scientific version and scope.
4. Agree the minimal first group-model increment before implementation.
