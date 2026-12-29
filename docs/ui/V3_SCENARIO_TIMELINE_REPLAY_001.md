# V3 Scenario Timeline Replay 001

**Document ID:** V3-UI-TIMELINE-001  
**Version:** 0.5  
**Date:** 29 December 2026  
**Status:** RECORDED-REPLAY PROTOTYPE; LIVE CONTROL PROTOTYPE MERGED  
**Project:** Social Dynamics Simulation V3

## Purpose

Provide a non-developer-facing event/process timeline and time-navigation prototype for the deterministic terrain/environment scenario. The renderer consumes the immutable snapshots and typed observation history already produced by the runtime-backed scenario runner.

## Implemented boundary

- A self-contained HTML replay displays each captured exclusive tick-boundary frame.
- Previous/next, frame slider and play/pause controls navigate the captured frames.
- Layer selection and selected-cell inspection work across frames.
- Discrete event records are displayed as clickable timeline entries; selecting an event moves to the first captured frame at or after its event tick.
- Process observations are shown separately from discrete events.
- The renderer validates run identity, frame/tick consistency, a stable world descriptor and complete run history.
- Embedded JSON is escaped to prevent a data value from terminating the script element.
- A command-line example writes the HTML replay without requiring a GIS or UI framework dependency.

## Important limitation

This increment is **recorded-scenario replay**, not live run control. Playback controls move through observations already captured by the deterministic scenario runner. They do not issue start, pause, resume, advance or reset commands and do not advance a second simulation clock. The runtime remains the sole authority for execution and time.

The separate UI-2 live-control prototype now connects explicit commands to the runtime facade through a loopback-only local adapter. This replay page remains deliberately read-only: its slider and play/pause controls still navigate recorded frames only. Live commands are available in the separate local simulator page documented in `V3_LIVE_RUNTIME_CONTROL_ADAPTER_001.md`; that implementation was merged at `0f45ca9f0df277cd525f38f48f5917b36d4e8b7d` and passed all four integration workflows. The replay's cell-coordinate calculation uses both world origins; `origin_y_m` is included in the serialised world payload.

## Verification

Verified on task-branch commit `051bc3be501627e8324ef3c6794a038f673d096a`: Python CI run `52388195338` passed with 1,317 tests and 100.00% line and branch coverage reported; Python Code Quality run `52388195154` passed. The PR #99 checks also passed. The work was integrated into `v3.0.4` by two-parent merge commit `22f5d9ee808ba169b64c433de91e2d6bb8431a7c` (first parent `15f6225155ea2806ed8a44cb85d807b365899573`, second parent task-branch head `2945b6f6734499ad44658fe2066420080e8c55d6`). Integration-commit checks all passed: Python CI `52388895875` (1,317 tests; 100.00% line and branch coverage), Python Code Quality `52388895597`, V3 Python Prototype CI `52388895611`, and H0 CI `52388895615`. PR #99 is recorded as merged at that same commit. No environmental equations, scheduler compatibility, scientific parameters, settlement model or social exposure layer were changed.
