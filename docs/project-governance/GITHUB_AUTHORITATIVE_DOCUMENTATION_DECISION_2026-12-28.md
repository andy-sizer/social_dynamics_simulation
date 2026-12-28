# GitHub-Authoritative Documentation Decision — 28 December 2026

**Project:** Social Dynamics Simulation  
**Document ID:** V3-GOV-DOC-STORE-001  
**Status:** CONFIRMED  
**Decision date:** 28 December 2026

## Decision

The GitHub repository is the authoritative persistent record for active V3 project documentation, decision registers, requirements, scientific reviews, technical specifications, plans, source code, tests and experiment definitions.

ChatGPT Library copies are optional reference/archive material and are not a required publication destination. Active project documentation must not depend on successful Library uploads or Library master-register synchronisation.

## Change control

- Make controlled documentation changes on a dedicated development branch.
- Verify the target branch and current source documents before editing.
- Update the canonical Git documents and applicable master registers.
- Validate the resulting content and inspect the complete diff.
- Open a review-ready pull request only after applicable checks and document review.
- Do not merge without explicit project-owner approval.
- Do not create releases or tags unless separately authorised.

## Historical Library material

Existing Library files may be retained as historical or reference copies. Their presence does not make them authoritative, and routine updates are not required. Where a Library copy conflicts with the current Git record, the Git record governs active V3 work.

## End-of-discussion status

At the end of substantive project discussions, report the repository documentation changes made or still required, branch/PR status, merge status and outstanding work. Do not claim an update, verification or merge unless confirmed by repository evidence.
