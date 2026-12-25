# V3.0.2 Common Scheduler Harness — S03 Executable Adapter

**Document ID:** V3-ARCH-SCHED-HARNESS-S03-001  
**Status:** First executable cross-scheduler scenario  
**Branch:** v3.0.2-scheduler-common-scenarios-harness  
**Date:** 23 December 2026

## Scenario

S03, Same-time ordering, is the first scenario executed through all five independent scheduler implementations. Three tasks are due at model time zero. The expected observable trace is task-a, task-b, task-c, all at time zero.

## Native mappings

- Prototype 1: stage values encode the intended order; registration order is deliberately reversed.
- Prototype 2: numeric event priorities encode the intended order; insertion order is deliberately reversed.
- Prototype 3: generator processes have insertion-order tie-breaking and no explicit priority; processes are created in the intended order.
- Prototype 4: numeric event priorities encode the intended order; insertion order is deliberately reversed.
- Prototype 5: zero-duration event priorities encode the intended order; insertion order is deliberately reversed.

The process-based adapter does not claim to test explicit priority support. The shared scenario tests deterministic same-time execution under each scheduler's native ordering mechanism. The mapping note is retained in each result so the output is not mistaken for identical internal semantics.

## Implementation

- implementations/python/src/scheduler_adapters.py provides the five native adapters and expected trace.
- implementations/python/tests/test_scheduler_adapters.py executes S03 through all five prototypes and compares the observable trace.

## Status and limitations

S03 is one executable shared scenario, not a complete benchmark harness. Other scenario adapters remain outstanding. No performance measurements or final evaluation criteria are introduced.


## CI verification — 23 December 2026

GitHub Actions run **51305037049** completed successfully. Ruff lint passed, all **19 combined harness and adapter tests passed**, and source/test compilation passed. The workflow checks out the five prototype branches independently so the adapters exercise the actual implementations without copying or masking their source code. The S03 adapter test passed for all five scheduler implementations.
