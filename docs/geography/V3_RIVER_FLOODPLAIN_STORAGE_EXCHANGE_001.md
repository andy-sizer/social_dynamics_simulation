# V3 River–Floodplain Storage Exchange — Implementation Note 001

**Document ID:** V3-RIVER-FLOOD-001  
**Version:** 0.3  
**Date:** 29 December 2026  
**Status:** IMPLEMENTED PROTOTYPE; MERGED AND INTEGRATION CI VERIFIED  
**Integration branch:** `v3.0.4`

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

The `RiverFloodplainStepProcess` adapter in `implementations/python/src/river_floodplain_process.py` runs as a fixed-step recurring process at stage 30. It consumes explicit per-tick channel inflow, channel outflow and floodplain drainage volumes, and advances exactly once for each consecutive integer tick beginning at zero. It creates no second clock or scheduler. Process checkpoint export/import preserves the channel storage, floodplain depth raster, last tick, step count and last overbank volume.

The adapter is scheduler-integrated and tested, but its inflow schedule is still an explicit scenario input. It does not yet derive per-reach inflow directly from the existing rainfall/D8 catchment pipeline, nor does it publish floodplain state through the common observation/history/UI layer. Those are the next integration gaps.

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

Tests cover bankfull storage, channel/floodplain volume partition, equal-level inundation, elevation-controlled wetting, storage persistence, explicit drainage, minimum-depth extent thresholds, no-data preservation, invalid inputs, fixed-step dispatch, consecutive-tick enforcement and checkpoint round trips. The task-branch Python CI passed 1,351 tests (run `52415881854`), and task-branch Ruff passed (run `52415881858`). Integration Python CI passed 1,351 tests (run `52416100199`). The first integration-wide Ruff run exposed a formatting difference in this module; the correction was committed forward on branch `v3.0.4-river-floodplain-format-fix`, whose Python CI (run `52416300599`) and Ruff (run `52416300624`) passed. The final integration Ruff run `52416534389` passed on merge commit `d6bfcc03afb6e3c4d270270faf6c967c6600e903`. These are engineering checks, not empirical hydrological validation.
