# V3 Storm Spatial and Temporal Validation

**Document ID:** V3-STORM-VALIDATION-001  
**Version:** 0.1  
**Date:** 30 December 2026  
**Status:** Implemented test increment; synthetic invariant checks only

## 1. Purpose

This document records a focused validation extension for the deterministic radial storm-forcing model in `implementations/python/src/storm_model.py`.

The increment tests storm movement and rainfall-field geometry across multiple directions, radii, intensity multipliers and translated positions. It is intended to catch coordinate, temporal-update and spatial-profile regressions before the simplified forcing is used in broader coupled scenarios.

## 2. Validation matrix

The new module `implementations/python/tests/test_storm_spatial_temporal_validation.py` covers:

- eastward, northward, diagonal and mixed-direction storm tracks over multiple integer ticks;
- preservation of storm radius and peak rainfall configuration during movement;
- rainfall values at the centre, within the radial footprint, at its edge and outside the footprint;
- proportional scaling of every valid rainfall cell under an intensity multiplier;
- movement of the rainfall maximum with the updated storm centre over successive ticks;
- translation invariance of the local radial rainfall profile; and
- a zero-intensity field while retaining the same footprint geometry.

Existing storm tests continue to cover invalid inputs and no-data preservation.

## 3. Verification

At task code commit `5478c1928b27ebc984364ef22fda0eebe9ed763d`:

- Python CI run `52592438093`: **success** — 1,495 tests passed, compileall passed, configured line coverage 100.00%, branch coverage 100.00%.
- Python Code Quality run `52592438011`: **success** — Ruff lint and formatting passed.

The Python CI run emitted one warning; the run completed successfully. The configured coverage figures apply to the workflow's configured coverage targets, not every V3 module.

## 4. Scientific interpretation and limits

These tests establish deterministic software invariants for the current radial forcing function. They do not establish meteorological realism, calibrated storm structure, rainfall forecast skill, wind-field behaviour, or empirical validity. The storm is still a deliberately simplified spatial forcing model.

The translation test checks a local profile shift on the existing demo grid. It is not a test of terrain-dependent rainfall or orographic forcing. No rainfall equation, terrain coupling, storm lifecycle, scheduler behaviour or environmental water equation was changed.

## 5. Next validation gate

The next scientific validation increment should exercise storm timing and spatial forcing in coupled rainfall/runoff/river/floodplain scenarios over additional controlled terrain and drainage geometries. Any externally documented reference case must have clear provenance and must be kept distinct from synthetic invariant tests. The current tests do not close that broader validation gate.
