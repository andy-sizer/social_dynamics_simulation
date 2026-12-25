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

## Scientific and evidence standards

A passing software test establishes only the behaviour covered by that test. It does not, by itself, establish empirical validity, causal explanation, or support for a scientific hypothesis.

Record assumptions, parameter choices, random-seed handling, provenance, limitations, and deviations from approved specifications. Preserve missing and uncertain evidence rather than silently converting it into negative observations or inferred facts.

## Software contribution licensing

Software contributions submitted for inclusion are intended to be licensed under the repository's Apache License, Version 2.0, in accordance with its contribution terms. By submitting a software contribution, you confirm that you have the right to submit it under those terms.

This statement does not automatically license research documentation, datasets, generated outputs, images, or third-party materials. Their licensing and provenance must be identified separately.

## Review and merge

All contributions are subject to maintainer review. A pull request is not accepted until it has been reviewed, required checks have passed or explicit exceptions have been recorded, and it has been merged by an authorised maintainer.
