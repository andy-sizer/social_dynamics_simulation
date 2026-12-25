# V3.0.2 Scheduler Stress Test Results

- Tier: medium
- Tested commit: 0bd78563003baa20c6f3e1c312cf3dd93bd52bdf
- UTC run time: 2026-12-25T13:34:27.382655+00:00
- Environment: Linux-7.0.0-1020-azure-x86_64-with-glibc2.39
- Scope: scheduler-engine proxies, not integrated social-model runs.

Summary: 35 passed, 0 failed across 35 scheduler runs.

| Case | Scheduler | Status | Median time (s) | Peak traced memory (MiB) | Regular callbacks | Event callbacks |
|---|---|---:|---:|---:|---:|---:|
| P100-T1K | fixed_step | passed | 0.348355 | 0.165 | 100000 | 0 |
| P100-T1K | mason_event | passed | 0.938357 | 0.252 | 100000 | 0 |
| P100-T1K | simpy_process | passed | 0.771716 | 0.156 | 100000 | 0 |
| P100-T1K | mesa_hybrid | passed | 1.248744 | 0.233 | 100000 | 0 |
| P100-T1K | engine_hybrid | passed | 0.358288 | 0.250 | 100000 | 0 |
| P1K-T1K | fixed_step | passed | 3.764566 | 0.340 | 1000000 | 0 |
| P1K-T1K | mason_event | passed | 9.777026 | 0.566 | 1000000 | 0 |
| P1K-T1K | simpy_process | passed | 7.856498 | 0.780 | 1000000 | 0 |
| P1K-T1K | mesa_hybrid | passed | 19.356356 | 0.466 | 1000000 | 0 |
| P1K-T1K | engine_hybrid | passed | 3.633107 | 0.221 | 1000000 | 0 |
| P100-T10K | fixed_step | passed | 3.509332 | 0.030 | 1000000 | 0 |
| P100-T10K | mason_event | passed | 9.628692 | 0.039 | 1000000 | 0 |
| P100-T10K | simpy_process | passed | 7.867245 | 0.069 | 1000000 | 0 |
| P100-T10K | mesa_hybrid | passed | 12.555650 | 0.047 | 1000000 | 0 |
| P100-T10K | engine_hybrid | passed | 3.496615 | 0.029 | 1000000 | 0 |
| EVENT-P100-T1K | fixed_step | passed | 0.372469 | 0.547 | 100000 | 10000 |
| EVENT-P100-T1K | mason_event | passed | 1.048209 | 2.756 | 100000 | 10000 |
| EVENT-P100-T1K | simpy_process | passed | 0.986346 | 7.767 | 100000 | 10000 |
| EVENT-P100-T1K | mesa_hybrid | passed | 1.306211 | 2.753 | 100000 | 10000 |
| EVENT-P100-T1K | engine_hybrid | passed | 0.440847 | 2.591 | 100000 | 10000 |
| INTERACTION-P100-T1K | fixed_step | passed | 2.139040 | 0.030 | 100000 | 0 |
| INTERACTION-P100-T1K | mason_event | passed | 2.744154 | 0.039 | 100000 | 0 |
| INTERACTION-P100-T1K | simpy_process | passed | 2.602242 | 0.069 | 100000 | 0 |
| INTERACTION-P100-T1K | mesa_hybrid | passed | 3.086235 | 0.047 | 100000 | 0 |
| INTERACTION-P100-T1K | engine_hybrid | passed | 2.216937 | 0.029 | 100000 | 0 |
| CHURN-P100-T1K | fixed_step | passed | 0.277014 | 0.030 | 100000 | 0 |
| CHURN-P100-T1K | mason_event | passed | 0.829135 | 0.039 | 100000 | 0 |
| CHURN-P100-T1K | simpy_process | passed | 0.680100 | 0.069 | 100000 | 0 |
| CHURN-P100-T1K | mesa_hybrid | passed | 1.085011 | 0.047 | 100000 | 0 |
| CHURN-P100-T1K | engine_hybrid | passed | 0.272883 | 0.029 | 100000 | 0 |
| COMPOUND-P100-T1K | fixed_step | passed | 0.982406 | 0.206 | 100000 | 2000 |
| COMPOUND-P100-T1K | mason_event | passed | 1.595250 | 0.448 | 100000 | 2000 |
| COMPOUND-P100-T1K | simpy_process | passed | 1.427384 | 1.327 | 100000 | 2000 |
| COMPOUND-P100-T1K | mesa_hybrid | passed | 1.902001 | 0.438 | 100000 | 2000 |
| COMPOUND-P100-T1K | engine_hybrid | passed | 1.049595 | 0.419 | 100000 | 2000 |

## Method qualifications

- Trace-light measurement: counters and rolling checksum; no per-callback timestamp retention.
- One recurring scheduler process per proxy agent.
- Interaction fanout is deterministic arithmetic work, not a social network interaction model.
- Lifecycle churn is an active/inactive callback classification proxy; scheduler processes are not dynamically registered or removed.
- EngineHybrid recurring callbacks use interval-end semantics; the other adapters use interval-start semantics.
- No aggregate scheduler ranking, winner, or default change is inferred.

## Failures

None.

## Run isolation

- Passed: True
- Independent clocks: 2 and 3
