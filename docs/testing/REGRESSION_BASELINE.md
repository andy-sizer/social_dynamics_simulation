# Frozen V2.0.4 Regression Baseline

## Authority

The reference implementation is the immutable V2.0.4 baseline commit:

`f3af834a0f46f137d572e22b5e9e8d96129ea994`

The source is retrieved from Git history during CI; it is not copied into the current source tree. CI therefore fetches full repository history.

## Comparison

The regression test loads the frozen `implementations/python/src/social_dynamics.py` as an isolated module and compares it with the current V2.0.5 engineering branch.

The test uses a controlled configuration (population 30, six households, three camps, 12 years, target population 30) and three fixed random seeds: 101, 202 and 303.

The entire annual results DataFrame is compared exactly, including row order, columns, values and dtypes. The Config dataclass field schema is also compared.

## Interpretation

- An exact match is evidence that the engineering changes preserve the frozen V2.0.4 model's seeded outputs for these regression workloads.
- This is a targeted deterministic regression check, not proof of equivalence for every possible configuration.
- The test does not authorize scientific-model changes in V2.0.5.
- Any intentional scientific change belongs in a separate model version and must not be folded into the engineering branch.


## Merge and verification status

This regression suite was merged through PR [#5](https://github.com/andy-sizer/social_dynamics_simulation/pull/5) into `work/v2.0.5` in commit `7305a0f99f9ce8785062cbd93860afb2a30e9ba9`. Pre-merge CI passed all three exact seeded-output comparisons, the Config schema comparison, 232 tests, the 100% line/branch coverage gate and Python compilation. Post-merge CI is running on the merge commit.
