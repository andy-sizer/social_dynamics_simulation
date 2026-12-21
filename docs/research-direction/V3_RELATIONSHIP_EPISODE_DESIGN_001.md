# V3 Relationship Episodes — Design Note 001

**Status:** Proposed design and experimental implementation; not an accepted scientific relationship model.  
**Date:** 21 December 2026

## 1. Why episodes are separate from events

An interaction is an event recorded at a time. A relationship is a temporally extended claim or condition that may be supported by multiple observations, other records, or a declared model state. Treating every interaction as a relationship would overstate what an event establishes; treating no interaction as evidence of no relationship would also be invalid.

The first vertical slice therefore stores explicit, externally supplied relationship assertions as episodes. It does not derive them from the interaction ledger.

## 2. Identity and direction

The prototype permits caller-defined relationship types and an explicit direction flag. Undirected pairs are canonicalised; directed relationships preserve source and target. This avoids silently assuming that all social relations are symmetric. Different relation types can coexist between the same individuals.

The prototype prevents concurrent episodes with the same identity, but permits a later episode beginning at the previous episode's half-open end. This is an engineering constraint for unambiguous episode histories, not a claim that real relationships cannot overlap or change gradually.

## 3. Provenance

Every episode start and end requires an external evidence reference. The reference is retained in the event history. The ledger does not assess evidence quality, observer reliability, uncertainty, disagreement, or whether the source supports the assertion.

## 4. Deliberate exclusions

No automatic inference from cooperation, care, conflict, avoidance, neutral association, co-presence, kinship, group membership, or party participation. No universal positive/negative valence, tie-strength score, reciprocity assumption, causal interpretation, or species-specific calibration.

No demographic or behavioural mechanism is added. The relationship ledger is a representational data layer only.

## 5. Questions retained for scientific review

1. Should relationship episodes represent only externally observed/declared relations, or also model-internal latent states?
2. Which relation types require directionality, and can direction change within an episode?
3. Should uncertainty be represented as competing assertions, probability distributions, or interval bounds?
4. How should conflicting sources and observer reliability be handled?
5. Is a single tick boundary adequate, or should start/end be uncertain intervals?
6. Can a relationship episode change type without ending and restarting?
7. Which relationships are individual-level, and which require group, household, kinship, or institutional endpoints?

These questions remain open. API-06 is not a scientific decision approving any particular answer.
