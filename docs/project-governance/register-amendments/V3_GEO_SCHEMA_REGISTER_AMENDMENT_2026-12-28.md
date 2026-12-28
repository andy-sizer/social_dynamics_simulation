# V3-DOC-007 Register Amendment — Canonical Geography Schema and Stage A Design

**Date:** 28 December 2026  
**Status:** Document-control amendment; proposed design only  
**Applies to:** V3-DOC-007 Master Decision, Requirements and Document Register

## New controlled document

| Document ID | Title | Location | Status |
|---|---|---|---|
| V3-GEO-SCHEMA-001 | V3 Canonical World Schema and Stage A Vertical-Slice Design | `V3/doc/02 Preparatory Design/V3_GEOGRAPHY_CANONICAL_WORLD_SCHEMA_AND_STAGE_A_DESIGN_001.md` | Version 0.1; proposed technical design; not frozen and not an implementation authorisation |

## Relationship and scope

This document elaborates the next work package identified by V3-GEO-ARCH-001. It proposes a canonical world schema covering world metadata, raster layers, vector features, explicit networks, spatial-reference semantics, provenance, and future dynamic environmental fields. It also defines a bounded Stage A vertical slice and acceptance-test matrix.

## Design controls

- Procedural generation and imported geography must pass through the same canonicalization boundary and produce the same world model.
- The existing LOC-01 distinction between Individual, Household and Camp location identities must be preserved.
- No CRS, projection, GIS dependency, serialization format, release boundary or implementation branch is selected by this proposal.
- Dynamic seasons, weather, hydrology and hazards remain architectural extension points; Stage A does not implement them.
- V1 and V2 remain unchanged.

## Required follow-through

1. Add V3-GEO-SCHEMA-001 to the V3 document inventory at the next controlled DOC-007 consolidation.
2. After user review, update V3-DEC-REG-001 only for decisions explicitly accepted; keep unresolved technical choices marked unresolved.
3. Reconcile current V3 branch/release governance and API contracts before implementation.