# V3 Storm Spatial and Temporal Validation

**Document ID:** V3-STORM-VALIDATION-001  
**Version:** 0.4  
**Date:** 2 January 2027  
**Status:** NOAA/IBTrACS track ingestion, track-motion mapping, hemisphere-aware shear, radial and motion asymmetry, multi-time ERA5 ingestion and optional in-sample IMERG comparison implemented; independent empirical shear validation remains open.

## 14. V3.0.8 storm work-package verification — 2 January 2027

The six-item implementation is now present on the V3.0.8 development branch: hemisphere-aware shear orientation; separately weighted inner-core and outer-rainband modes with a smooth radial transition; optional storm-motion asymmetry; exact multi-time ERA5 200/850 hPa ingestion; great-circle interpolation of IBTrACS track fixes and track-aligned shear rainfall schedules; and an optional coverage-weighted IMERG comparison.

The comparison was corrected so the symmetric baseline and shear-aware field use the same great-circle-interpolated cyclone position at the exact IMERG interval start. The nearest underlying agency-fix offset is retained as a data-support diagnostic. This avoids confounding the rainfall-model comparison with a different centre position. Extrapolation beyond the available track is not allowed.

The full Python CI run [53178508008](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508008) passed with 1,717 tests; Python Code Quality run [53178508021](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508021) passed. The IMERG comparison remains an in-sample diagnostic because the symmetric baseline is fitted to the same granule. The real time-matched ERA5 200/850 hPa Haiyan file is still outstanding; therefore no empirical shear-driven rainfall validation or forecast-skill claim is made.

The real Copernicus GLO-30 workflow [53178724327](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178724327) passed as a separate geography/hydrology smoke test. It does not provide pressure-level wind evidence and does not change the storm-shear validation status.
