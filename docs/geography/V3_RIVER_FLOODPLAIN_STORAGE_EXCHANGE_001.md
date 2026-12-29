# V3 River–Floodplain Storage Exchange — Implementation Note 001

**Document ID:** V3-RIVER-FLOOD-001  
**Version:** 0.1  
**Date:** 29 December 2026  
**Status:** Initial implementation increment; scientific simplification explicitly bounded  
**Branch:** `v3.0.4-river-flood-evolution`

## 1. Purpose

Add the first explicit bridge from river-channel storage to floodplain inundation. The existing river modules already route surface runoff through D8 terrain drainage, attribute catchment runoff to reaches, route volumes through a directed reach network, retain reach storage and derive channel stage. They deliberately stop before calculating flood extent. This increment introduces channel bankfull partitioning and a conservative floodplain storage approximation.

## 2. Implemented mechanism

### Channel partition

For a trapezoidal channel with reach length (L), bottom width (b), side-slope ratio (z) (horizontal per vertical), and bankfull depth (y_b), bankfull storage is:

[
V_b=L(by_b+zy_b^2)
]

Reach storage is partitioned into:
- in-channel storage: (min(V,V_b));
- overbank volume: (max(0,V-V_b)).

The partition is volume-conserving. It does not infer a discharge law, bank failure, travel time or the timing of bank crossing.

### Floodplain equal-level storage

A user-defined set of floodplain cells is treated as one hydraulically connected storage area. For cell area (A), ground elevation (z_i), and common water-surface elevation (h), cell depth is:

[
d_i=max(0,h-z_i)
]

The water-surface elevation is solved from:

[
V=Asum_i d_i
]

Incoming water and drainage are explicit interval inputs. The state is retained as a depth raster between calls, so successive calls can represent flood growth and recession. The implementation checks the volume balance and preserves no-data outside the mapped floodplain cells.

## 3. Scheduler use

The mechanism is a pure interval update with explicit inputs and returned continuation state. A scheduler-owned recurring process can call it once per declared integer interval; this module does not create a clock, scheduler, wall-time timer or hidden event loop. The next integration increment must connect its overbank volume and drainage inputs to the existing environmental step process and observation history without bypassing scheduler ownership.

## 4. Scientific limits

This is a bathtub-style storage approximation, not a hydraulic inundation model. It assumes the mapped cells are mutually connected and share a horizontal water surface. It does not model:
- flood-wave travel time, velocity or momentum;
- barriers, levees, culverts, local connectivity or wetting fronts;
- channel conveyance/rating curves or discharge generation;
- sediment transport, erosion or channel migration;
- infiltration, evaporation or groundwater exchange;
- spatially variable cell area or non-square grids.

The floodplain cell set and cell size are explicit scenario inputs. The mechanism is suitable for controlled software and sensitivity experiments, not prediction or calibrated hazard assessment. Settlement exposure and social consequences remain deferred.

## 5. Tests and acceptance

Unit tests cover bankfull storage, channel/floodplain volume partition, equal-level inundation, elevation-controlled wetting, storage persistence, explicit drainage, minimum-depth extent thresholds, no-data preservation and invalid inputs. Whole-system acceptance still requires integration with the scheduler-owned environmental process and observation/UI layers.
