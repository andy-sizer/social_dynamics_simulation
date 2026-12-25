# V3.0.2 Scheduler Prototype 2 — MASON-Style Event Scheduler

**Document ID:** V3-ARCH-SCHED-P2-001  
**Status:** Initial implementation; experimental prototype  
**Branch:** v3.0.2-mason-event-scheduler-prototype  
**Date:** 23 December 2026

## Purpose

Prototype 2 explores a discrete-event scheduler based on a priority queue. Unlike the fixed-step baseline, model time advances directly to the next scheduled event. The implementation is independently inspectable and does not depend on MASON.

## Initial semantics

- Model time is a finite integer or floating-point value, initially zero.
- One-off events are scheduled at absolute model times.
- Recurring events use a positive interval and fixed-rate scheduling from the prior scheduled time.
- The run horizon is inclusive: all events due at or before the requested horizon execute.
- Equal-time events execute by integer priority (lower value first), then insertion sequence.
- Events may be cancelled or rescheduled. Invalidated heap entries are ignored lazily.
- A callback may cancel or reschedule its own handle.
- Callback failure puts the scheduler into a fail-stop state; partial callback side effects are not rolled back.

## Implementation and tests

Implementation: implementations/python/src/event_scheduler.py.
Tests: implementations/python/tests/test_event_scheduler.py.

The initial tests exercise time/priority/insertion ordering, inclusive run horizons, same-time child events, cancellation, rescheduling, recurring events, self-cancellation and self-rescheduling, invalid inputs, backward-time rejection, inactive handles, callback failure and re-entrant execution.

## Deliberate design choices and limitations

- Priority ordering is explicit and deterministic; it is not randomised.
- Recurring events are fixed-rate, not fixed-delay.
- Same-time events scheduled by a callback are eligible during the same run. A callback that continually schedules another event at the current time can prevent the run from reaching its horizon; no arbitrary event cap is imposed.
- Cancellation uses lazy heap invalidation. The heap may temporarily contain stale entries; no compaction policy has yet been added.
- Time is numeric rather than tied to the fixed-step integer tick representation. This is a prototype distinction, not a decision about the eventual SDS time model.
- There is no stochastic tie-breaking, persistence/checkpointing, concurrency or continuous-process solver.
- No performance result is reported yet.

## Status

Initial implementation and contract tests committed. Automated CI and independent review are pending. No conclusion about relative scheduler quality is drawn.


## Verification and test refinement — 23 December 2026

Initial CI exposed import-formatting issues and then a test expectation mismatch around negative event times. Those issues were corrected. The test suite was also strengthened to verify that event handles cannot be used across scheduler instances, large integer times are accepted safely, and rescheduling a recurring event preserves its recurrence unless it is cancelled. The subsequent CI run passed; see the verification section below.


## CI verification — 23 December 2026

GitHub Actions run **51302073728** completed successfully. Ruff lint passed, all **22 contract tests passed**, and source/test compilation passed. This establishes the initial implementation's automated engineering checks only; it is not a performance result, external review or scientific validation.
