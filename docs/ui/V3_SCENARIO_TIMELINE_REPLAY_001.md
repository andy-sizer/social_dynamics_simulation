# V3 Scenario Timeline Replay 001

**Document ID:** V3-UI-TIMELINE-001  
**Version:** 0.1  
**Date:** 29 December 2026  
**Status:** Implemented prototype; verification pending  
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

The next UI increment should connect explicit controls to the runtime facade through a local, replaceable command adapter. The interface must display the runtime's returned state and must not optimistically change the authoritative tick.

## Verification

Pending Python CI, Ruff and focused scenario-timeline tests on the task branch. No environmental equations, scheduler compatibility, scientific parameters, settlement model or social exposure layer are changed.
