# Contributing

Thank you for considering a contribution to Social Dynamics Simulation.

## Before starting

For substantial changes, open or comment on an issue first so the proposed scope, scientific implications, and intended target branch can be discussed before implementation. Small documentation corrections may be submitted directly as a pull request.

Do not assume that `main` is the correct target for every change. State the intended target branch in the pull request and follow the maintainer's direction for the relevant model or development line.

## Pull requests

A useful pull request should:

- explain the problem, intended change, and scope;
- identify affected model versions, implementation areas, and public interfaces;
- distinguish software behaviour from scientific interpretation;
- include or update tests for changed behaviour and relevant edge cases;
- provide reproducible test commands and results, identifying checks that were not run;
- update relevant API contracts, decision records, requirements, and documentation;
- preserve frozen V1/V2 baselines and other explicitly protected release lines;
- identify new dependencies and their licences;
- avoid unrelated formatting, generated files, credentials, private data, and unapproved large datasets.

Keep changes focused and reviewable. Do not report a test as passing unless it was actually executed against the submitted commit.

## Pre-review validation gate

Run the relevant automated checks against the proposed pull-request branch before requesting human review. The purpose is to identify and correct preventable failures before reviewers spend time examining the change.

1. Complete the proposed changes on the working branch.
2. Run the relevant automated checks on that branch and record the exact commit checked and the results.
3. If any check fails, investigate and correct the failure, then rerun the affected checks (and any checks invalidated by the correction).
4. Do not request human review or mark the pull request ready for review until the relevant checks have passed.
5. If GitHub requires a pull request to trigger the checks, open it as a **draft** and use it only as a validation vehicle. Keep it in draft while failures are being resolved; mark it ready for review only after the required checks pass.
6. If a subsequent change can affect a previously passing check, rerun that check against the new branch head before requesting or resuming review.

For documentation-only changes, perform and record appropriate validation (at minimum, inspect the complete diff, links and formatting). If no automated check applies or workflow path filters prevent CI from running, state that clearly; an absent check is not a passing check. Exceptions to a relevant check must be explicit and recorded by the maintainer before review proceeds.

This gate is separate from the branch-synchronisation and merge safeguards in `docs/project-governance/GIT_BRANCH_SYNCHRONISATION_POLICY.md`; both apply.

## Scientific and evidence standards

A passing software test establishes only the behaviour covered by that test. It does not, by itself, establish empirical validity, causal explanation, or support for a scientific hypothesis.

Record assumptions, parameter choices, random-seed handling, provenance, limitations, and deviations from approved specifications. Preserve missing and uncertain evidence rather than silently converting it into negative observations or inferred facts.

## Software contribution licensing

Software contributions submitted for inclusion are intended to be licensed under the repository's Apache License, Version 2.0, in accordance with its contribution terms. By submitting a software contribution, you confirm that you have the right to submit it under those terms.

This statement does not automatically license research documentation, datasets, generated outputs, images, or third-party materials. Their licensing and provenance must be identified separately.

## Review and merge

All contributions are subject to maintainer review. A pull request is not accepted until the pre-review validation gate has been satisfied, it has been reviewed, required checks have passed or explicit exceptions have been recorded, and it has been merged by an authorised maintainer.
