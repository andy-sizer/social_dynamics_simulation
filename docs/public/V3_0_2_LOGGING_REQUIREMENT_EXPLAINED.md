# Logging in the Social Dynamics Simulation

**Date:** 23 December 2026  
**Status:** User requirement and proposed design direction; detailed implementation is not yet approved.

## What the user needs

A user should be able to inspect a log showing all significant events in a simulation, or choose a subset that interests them. Every significant event should be capable of being logged, even when recording is switched off for that event type. When logging is disabled, it should have minimal impact on performance.

## How this could work

The model would recognise significant events such as births, deaths, migration, resource changes, group changes, disputes or environmental shocks as those mechanisms are developed.

A central logging service would allow the user to select which event types to record. Model components would report events through a common interface rather than each maintaining its own logging code.

When an event type is disabled, the software should check that setting and skip recording before doing expensive work. In particular, it should avoid building large event records, formatting text, serialising data or writing to storage.

When enabled, events should be recorded in a structured way so that they can be read by a person and analysed later.

## Why this affects architecture

Logging needs to know what happened, when it happened, which entities were involved and how events are ordered. It therefore connects to the model's event definitions, entity identities, state changes, scheduler and time model.

The log must not change the simulation. Turning logging on or off must not alter model behaviour or consume random numbers in a way that changes results.

The design should also distinguish events in the simulated world from software warnings, errors and performance diagnostics.

## How we should test it

We should compare runs with logging disabled, selected event types enabled and all event types enabled. The runs should use identical inputs and produce equivalent simulation outcomes. Benchmarks should measure runtime and memory or allocation overhead, particularly when logging is switched off.

A numerical performance target should be chosen after representative measurements, not guessed in advance.

## Current decision status

The user requirement has been recorded for inclusion in the V3.0.2 formal requirements and architecture proposal. A complete event catalogue, exact filtering options, storage format, buffering method, user interface and numerical performance threshold remain open. This note does not approve an implementation.


## Architecture and acceptance work

A companion technical proposal now sets out eight proposed requirement areas and the evidence needed to test them. It also explains how logging connects to the model's event definitions, entity identities, time and ordering, reproducibility, performance and user-facing outputs.

The next stage is to review the proposed event catalogue rules, filtering, output and failure behaviour. Performance should be measured before choosing a numerical overhead target. The proposal does not yet select a storage format, user interface, buffering strategy or scheduler, and it does not authorise implementation.
