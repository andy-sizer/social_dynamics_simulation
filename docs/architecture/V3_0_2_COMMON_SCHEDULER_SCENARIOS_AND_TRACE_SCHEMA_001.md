# V3.0.2 Common Scheduler Scenarios and Trace Schema — Initial Harness

**Document ID:** V3-ARCH-SCHED-HARNESS-001  
**Status:** Initial shared harness; S02–S06 executable adapters verified; S01 and S07–S09 adapters added, CI verification pending  
**Branch:** v3.0.2-scheduler-common-scenarios-harness  
**Date:** 23 December 2026

## Purpose

This document records the first common experimental layer for the five scheduler prototypes. It defines a scheduler-neutral scenario catalogue, explicit capability-based applicability, and a common observable trace schema. It does not yet execute scenarios against all five implementations.

## Why applicability is explicit

The prototypes intentionally expose different native capabilities. Forcing a feature into a scheduler that does not natively support it would conceal a meaningful difference or require an artificial workaround. For example, quantising irregular event times to fixed ticks would not be a fair test of arbitrary event scheduling. The catalogue therefore marks scenarios as applicable only when the prototype's recorded capabilities meet the scenario's requirements.

## Scenario catalogue

| ID | Scenario | Initial applicability |
|---|---|---|
| S01 | Regular activity | All five, with native mappings documented |
| S02 | Irregular event timing | Prototypes 2–5 |
| S03 | Same-time ordering | All five, with tie-breaking semantics documented |
| S04 | Mixed regular and irregular activity | Prototypes 2–5 |
| S05 | Cancellation and rescheduling | Prototypes 2, 4 and 5 |
| S06 | Long inactive interval | Prototypes 2–5; fixed-step excluded from sparse-event comparison |
| S07 | Multiple activity rates | Prototypes 2 and 3 |
| S08 | Process suspension and event waiting | Prototype 3 |
| S09 | Positive-time advancement and zero-time events | Prototype 5 |

Applicability is a statement about the current prototype contracts, not an evaluation result. Capability mappings may be revised if implementations change, with the rationale recorded.

## Common trace

A trace record contains model time, recorder-assigned insertion sequence, observable kind, name and a sorted scalar payload. This schema records what happened without imposing an internal scheduler event representation. The recorder does not measure runtime or memory and does not itself create events.

Exact trace comparison is available for scenarios whose semantics have been mapped consistently. For cases with different native behaviour, the report must preserve those differences rather than coercing them into false equivalence.

## Current implementation

- implementations/python/src/scheduler_experiment.py: capabilities, profiles, scenario definitions, applicability calculation, trace recorder and trace assertion helper.
- implementations/python/tests/test_scheduler_experiment.py: initial tests for catalogue uniqueness, matrix completeness, exclusions, trace ordering/immutability and validation.

## Boundaries and next work

This is a harness foundation only. S02–S06 have executable adapters and expected traces, verified by CI. S01 and S07–S09 adapters and tests have since been added; verification of this expanded suite is pending. No benchmark, final evaluation criteria, weights, thresholds or scheduler winner are included. The five scheduler implementations remain independent and inspectable.


## CI verification — 23 December 2026

GitHub Actions run **51304183179** completed successfully. Ruff lint passed, all **12 harness contract tests passed**, and source/test compilation passed. This verifies the catalogue and trace foundation only; adapters and executable shared workloads remain outstanding.


## First executable scenario — S03 same-time ordering

A first native adapter has been added in implementations/python/src/scheduler_adapters.py. It runs S03 through all five prototypes and records the same observable trace: task-a, task-b, task-c, all at time zero. The adapter preserves the native mapping: fixed-step uses stage order with reverse registration; event schedulers use priority with reverse insertion; the process DES uses process creation order because it has no explicit priority interface. Each result carries a mapping note so the common trace is not mistaken for identical internal semantics.

The S03 tests are in implementations/python/tests/test_scheduler_adapters.py. CI has been expanded to run both the catalogue tests and the executable adapters. The current CI run is pending; no passing result is claimed yet.


## Second executable scenario — S02 irregular event timing

A second adapter now runs S02 through Prototypes 2–5. Three events occur at non-uniform absolute times 0.5, 1.75 and 2.0. The event scheduler, Mesa hybrid and engine hybrid schedule native callbacks; the process DES suspends a generator for successive timeout intervals and records each resumption. All four produce the same event trace and final model time. Prototype 1 is explicitly excluded rather than approximating irregular events by polling or quantising to ticks.

The test suite has been expanded accordingly. The latest combined CI run is pending; no passing result is claimed yet.


## CI verification — S02 and S03 — 23 December 2026

GitHub Actions run **51305410377** completed successfully. Ruff lint passed, all **24 combined catalogue and adapter tests passed**, and source/test compilation passed. S03 passed across all five prototypes; S02 passed across Prototypes 2–5, with fixed-step explicitly excluded. The workflow checks out each prototype branch independently so tests exercise the actual implementations.


## Third executable scenario — S04 mixed regular and irregular activity

A third adapter combines regular activity at times 0 and 1 with irregular events at 0.5 and 1.5. It runs through Prototypes 2–5. Prototype 2 uses a recurring event plus one-off events; Prototype 3 uses independent generator processes and timeouts; Prototype 4 combines a recurring staged process with irregular events; Prototype 5 records the initial state and an integration-boundary update while discrete events split time-advance intervals. The fixed-step prototype is excluded because the irregular event times are not on its tick grid.

The common trace and adapter tests have been added. Combined CI is pending; no passing result is claimed yet.


## CI verification — S02, S03 and S04 — 23 December 2026

GitHub Actions run **51305974417** completed successfully. Ruff lint passed, all **29 combined catalogue and adapter tests passed**, and source/test compilation passed. S03 passed across all five prototypes; S02 and S04 passed across Prototypes 2–5, with fixed-step explicitly excluded for off-grid irregular event times. The workflow checks out each prototype branch independently and executes the native adapters against the actual implementations.


## Fourth and fifth executable scenarios — S05 and S06

- **S05 cancellation/rescheduling:** adapters for Prototypes 2, 4 and 5 cancel one pending event and move another earlier, then compare the resulting trace. Prototypes 1 and 3 are excluded because their current native contracts do not expose cancellation/rescheduling.
- **S06 long inactive interval:** adapters for Prototypes 2–5 schedule activity at 0.5 and 1000.0 and compare the resulting trace and final time. Fixed-step is excluded from sparse-event comparison because it activates on every tick. The engine-hybrid prototype skips empty integration boundaries when no time-advance process is registered.

The adapters and tests have been committed. Combined CI is pending; no passing result is claimed yet.


## CI verification — S02 through S06 — 23 December 2026

GitHub Actions run **51306373704** completed successfully. Ruff lint passed, all **38 combined catalogue and adapter tests passed**, and source/test compilation passed. S02 and S04 passed across Prototypes 2–5; S03 passed across all five; S05 passed across Prototypes 2, 4 and 5; S06 passed across Prototypes 2–5. Capability exclusions remain explicit. The separate engine-hybrid CI run **51306336726** also passed after the sparse-interval advancement change.


## Additional executable scenarios — S01 and S07–S09 — 23 December 2026

- **S01 regular activity:** native mappings have been added for all five prototypes. Fixed-step records activations at ticks 0, 1 and 2 and completes at boundary 3; P2 uses a recurring event; P3 uses generator timeouts; P4 uses recurring staged activation; P5 schedules three one-off callbacks on a regular grid because its API does not expose a recurring discrete-event convenience method. The common observable activation trace is identical; mapping notes retain the differing mechanics and final-boundary semantics.
- **S07 multiple activity rates:** native adapters have been added for P2 and P3 only. Two processes run at intervals 1 and 2. Their same-time tie order differs by native semantics, so the expected trace is scheduler-specific and records the ordering rather than hiding it. P1, P4 and P5 are marked unsupported for native multi-rate process activation in their current contracts.
- **S08 process suspension and event waiting:** a P3 generator suspends on a timeout, then waits on a single-fire event and receives its value.
- **S09 positive-time advancement and zero-time events:** P5 advances an accumulator over intervals split by discrete events, including an event at an integration boundary.

Tests for these adapters have been added. CI verification for this latest extension is pending; no passing result is claimed yet. The earlier S02–S06 suite remains verified by run `51306373704` (38 tests). No performance benchmark has been run.


## Expanded CI verification — S01 through S09 — 23 December 2026

GitHub Actions run **51308303608** passed on commit `05b55561e398b76085132c6e99c51b24995e99a5`: Ruff lint, **58 combined catalogue/adapter tests**, and compilation all passed. S01 was exercised on all five prototypes; S02/S04 on P2–P5; S03 on all five; S05 on P2/P4/P5; S06 on P2–P5; S07 on P2/P3; S08 on P3; and S09 on P5. Native mapping differences and unsupported capabilities remain explicit.

Two repository-wide checks also ran on the PR merge commit. Python CI run **51308303650** failed at collection because its generic `PYTHONPATH=src` does not include the separate prototype modules needed by the adapter test file. Python Code Quality run **51308303698** failed its format check on four new scheduler files; Ruff lint itself passed for the existing allow-list. These integration issues remain open and must be resolved before overall PR readiness. The dedicated common harness result does not measure performance and does not select a scheduler.


## Repository-wide CI integration follow-up — 23 December 2026

The generic Python CI initially failed to collect `test_scheduler_adapters.py` because it does not load the prototype source trees. The adapter and catalogue tests are now excluded from that generic V2 coverage job and remain fully exercised by the dedicated common-harness workflow. Python CI run **51310745268** then passed **497 tests** with **100.00% line and branch coverage** for its existing coverage target.

The four scheduler files were added to the Python Code Quality allow-list and Ruff-formatted. Run **51310745267** passed Ruff lint and `ruff format --check`; the formatted source/test files were committed as `fba8fb66a1ad6e6c4d8ea0e592660d0a14a68df4`. Common harness run **51310745441** passed the expanded suite, and H0 CI run **51310745370** passed. The temporary formatter auto-commit workflow was removed and strict read-only formatting checks restored in commit `8e115145810be816a80852247814676713e31e87`. GitHub marked subsequent bot-triggered runs as `action_required`; a fresh run on that final workflow-restoration commit remains outstanding. No benchmark or scheduler selection is implied.


## Fresh full PR CI verification — 23 December 2026

All four GitHub Actions checks passed on the current PR #57 head `cf134e1af67a28bafd9a6f1dd43682c7c69b84b2`: common scheduler harness run `51311547728` (**58 passed**); H0 contract run `51311547749` (**75 passed**); general Python CI run `51311547801` (**497 passed**, 100.00% line and branch coverage for its existing target); Python Code Quality run `51311547890` (Ruff lint and strict formatting check passed). This confirms the earlier generic test collection and scheduler formatting integration issues are fixed. This does not establish scheduler performance or select a scheduler.
