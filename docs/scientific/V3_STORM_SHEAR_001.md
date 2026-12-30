# ERA5 environmental shear and asymmetric cyclone rainfall

**Document ID:** V3-STORM-SHEAR-001  
**Version:** 0.1  
**Status:** Initial implementation candidate; empirical and independent validation open  
**Date:** 30 December 2026

## Purpose

Introduce a physically interpretable, configurable alternative to the symmetric radial rainfall field. The initial driver is environmental vertical wind shear derived from ERA5 pressure-level winds. The implementation is deliberately separated from the symmetric baseline.

## Data source and fields

Use the Copernicus Climate Change Service ERA5 hourly data on pressure levels. The initial input is one time-matched atmospheric snapshot containing eastward and northward wind components at 200 hPa and 850 hPa:

- `u`: eastward wind component, m/s.
- `v`: northward wind component, m/s.
- Pressure levels: 200 hPa and 850 hPa.
- Time: explicitly selected UTC valid time, matched to the cyclone observation or documented interpolation policy.

The optional Python dependency group is `era5` (`xarray`, `netCDF4`). The core package remains free of mandatory dependencies. The reader performs exact time/pressure-level selection and does not silently interpolate missing times or levels.

## Shear definition

The environmental vector is:

`S_u = mean_annulus(u_200 - u_850)`  
`S_v = mean_annulus(v_200 - v_850)`

The initial default environmental annulus is 500–750 km from the cyclone centre. The mean is area-weighted with a cosine-latitude approximation for regular latitude/longitude cells. A grid cell is included only when all four wind components are present. The estimator returns vector components, magnitude, bearing, sample count and annulus bounds.

This is a first-order environmental estimate. It is not a storm-resolving wind analysis, does not remove cyclone circulation explicitly, and may be sensitive to annulus choice, temporal alignment, grid resolution and the cyclone's own circulation.

## Initial rainfall-asymmetry hypothesis

For Northern Hemisphere cases, the initial hypothesis places the rainfall enhancement maximum downshear-left (90 degrees counter-clockwise from the shear vector bearing). A smooth signed-cosine angular modulation is applied to the existing radial rainfall profile:

`A(theta) = 1 + strength * sign(cos(delta)) * |cos(delta)|^p`

The modulation has unit angular mean. `strength` is configurable from 0 to 1; zero exactly reproduces the symmetric baseline. The default initial strength is 0.35 and angular power is 1.0. These are engineering starting values, not empirically calibrated constants. The model preserves terrain no-data cells and leaves radial support, storm intensity and storm movement unchanged.

The downshear-left orientation is a hypothesis, not a universal law. Rainfall asymmetry can vary with hemisphere, storm structure, environmental flow, translation, land interaction and time. The current implementation is an experimental parameterisation, not a validated forecast model.

## Validation plan

1. Unit tests for vector subtraction, annulus membership, missing-data handling, area weighting and bearing conventions.
2. Invariant tests that zero asymmetry reproduces the symmetric field exactly and that the modulation does not create negative rainfall.
3. Synthetic directional tests for north/east/south/west shear vectors and both hemispheres once hemisphere handling is introduced.
4. Haiyan retrospective: align ERA5 time to the actual IMERG interval, document source files and checksums, compare the shear estimate with observed rainfall asymmetry without fitting and evaluating on the same sample.
5. Independent storm cases and time intervals; assess sensitivity to annulus radii, shear strength, angular power, reanalysis temporal alignment and IMERG uncertainty.
6. Compare symmetric and asymmetric models using spatial error, bias, correlation and uncertainty-aware metrics. Keep calibration and held-out validation periods separate.

## Known limitations and next increments

- The initial rainfall orientation currently assumes the Northern Hemisphere; Southern Hemisphere orientation must be implemented and tested before general use.
- The initial annulus uses a spherical great-circle distance and cosine-latitude area weights; a later geospatial implementation may use exact cell areas and geodesic distances.
- The reader expects an exact ERA5 valid-time coordinate and pressure levels. Different CDS NetCDF layouts may require explicit coordinate-name arguments or a preprocessing adapter.
- No ERA5 file has yet been ingested and no empirical shear-driven rainfall validation is claimed.
- The single Haiyan IMERG interval previously used for symmetric calibration is not an independent validation set. It must not be used both to tune asymmetry and to claim predictive performance.

## Reproducibility and provenance

Record ERA5 product name, CDS request, retrieval date, file SHA-256, valid time, coordinate names, pressure levels, units, cyclone centre and agency series, annulus radii, included-cell count, estimated shear vector and all rainfall-asymmetry parameters. Retain the IMERG source checksum, remapping method and quality/uncertainty context for each comparison.

## References

- Hersbach et al. (2020), The ERA5 global reanalysis, *Quarterly Journal of the Royal Meteorological Society*, DOI: https://doi.org/10.1002/qj.3803
- Copernicus Climate Change Service, ERA5 hourly data on pressure levels: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels
- NASA GPM IMERG V07 product documentation: https://gpm.nasa.gov/resources/documents/imerg-v07-technical-documentation
