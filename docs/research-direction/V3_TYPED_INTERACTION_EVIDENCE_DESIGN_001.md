# V3 Typed Interaction Evidence — Design Note 001

**Status:** Draft design / experimental implementation, 21 December 2026  
**Purpose:** Add observable, time-varying interaction records without collapsing them into party co-presence, persistent group membership, or a single sociality score.

## Design principle

A social relationship is a temporally extended pattern; an interaction is an observed event. The model must preserve that distinction. This increment records opportunities to observe dyads and typed directed events. It does not yet infer a relationship object or relationship strength.

## Separate streams

- **Cooperation:** operationally defined joint action or assistance; avoid assuming all cooperation is reciprocal or mutually beneficial.
- **Care:** provisioning, carrying, grooming, protection, infant care or other context-specific care acts; these may require subtypes later.
- **Conflict:** aggression, threats, displacement or other conflict acts; do not collapse into a generic negative score.
- **Avoidance:** observed directed or dyadic avoidance; define observable behaviour and opportunity before treating non-contact as avoidance.
- **Neutral association:** observed non-cooperative co-presence/association where this is itself coded as an event. Mere simultaneous presence without an observation protocol must not be auto-coded.

These categories are an initial extensible codebook, not a claim that they are mutually exclusive or exhaustive. One dyad may have several event types in one tick and events may be directed.

## Observation semantics

Each dyad/tick observation window is recorded once and marked complete or partial. Missing windows are missing data. Partial windows with no event are unknown. Complete windows with no coded event are reported separately and mean only that no current-codebook event was recorded during that window. This prevents absence of a record from silently becoming negative evidence.

## What this enables

- Compare event-type frequencies separately by dyad and over time.
- Preserve direction for asymmetric care, conflict, avoidance or cooperation.
- Compare interaction histories with party participation and community membership in later integration work.
- Test whether patterns are persistent, reciprocal, context-specific or transient without assuming that any one event establishes affiliation.

## Explicit exclusions

No latent relationship-strength score, universal positive/negative valence, reciprocity assumption, automatic group inference, causal explanation, species calibration, sampling correction, observer reliability model or temporal decay is implemented. Those need scientific and measurement decisions plus evidence.
