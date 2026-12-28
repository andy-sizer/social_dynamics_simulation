# V3-DOC-007 Register Amendment — Geography and Environment Architecture

**Date:** 28 December 2026  
**Status:** Document-control amendment; proposed design only  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-ARCH-001 | V3 Geography and Environment Architecture Design | `V3/doc/02 Preparatory Design/V3_GEOGRAPHY_ENVIRONMENT_ARCHITECTURE_DESIGN_001.md` | Version 0.1; proposed architecture for review; not frozen and not an implementation authorisation |

## User-endorsed design directions captured

1. V3 geography should be developed as a foundational workstream, progressing incrementally from representation to agents, environmental interaction and dynamic environmental processes.
2. The recommended hybrid representation—raster surfaces, vector geographical features, explicit networks/connectivity and independently positioned agents—is the agreed direction to develop further.
3. The scenario editor should support both procedural generation and import of real geographical data, with both routes producing the same canonical internal world representation. This is an endorsed direction, not a frozen implementation specification.
4. Geography and time-varying environmental state should be distinguished architecturally.
5. Infrequent consequential hazards, including floods, typhoons/tropical cyclones, tsunamis and volcanic eruptions, must be accommodated in the environmental architecture; their detailed mechanisms and implementation stage remain open.

## Requirements and decision status

These are design directions and proposed architectural constraints. Do not mark them as implemented or as fully frozen technical specifications. The next step is a canonical world-schema and Stage A vertical-slice design, followed by review before coding. The current V3 branch/release boundary must be reconciled before implementation; older version notes are not authority for the current branch.

## Research qualification

The supporting literature scan is an initial focused review, not a systematic or exhaustive review. The cited studies are methodological precedents, not empirical validation of the proposed SDS architecture.

## Required follow-through

- Add V3-GEO-ARCH-001 to the V3 document inventory in the next controlled DOC-007 consolidation.
- Link the relevant confirmed user decisions in the authoritative V3 decision ledger, preserving the distinction between accepted direction and unresolved implementation choices.
- Keep V1 and V2 unchanged.