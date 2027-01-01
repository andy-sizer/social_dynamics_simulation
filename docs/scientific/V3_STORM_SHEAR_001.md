# ERA5 environmental shear and asymmetric cyclone rainfall

**Document ID:** V3-STORM-SHEAR-001  
**Version:** 0.2  
**Status:** Initial implementation candidate; empirical and independent validation open  
**Date:** 2 January 2027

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

The initial default environmental annulus is 200–800 km from the cyclone centre, following the commonly used outer-region definition in Chen et al. (2006). The mean is area-weighted with a cosine-latitude approximation for regular latitude/longitude cells. A grid cell is included only when all four wind components are present. The estimator returns vector components, magnitude, bearing, sample count and annulus bounds.

This is a first-order environmental estimate. It is not a storm-resolving wind analysis, does not remove cyclone circulation explicitly, and may be sensitive to annulus choice, temporal alignment, grid resolution and the cyclone's own circulation.

## Initial rainfall-asymmetry hypothesis

For Northern Hemisphere cases, the initial hypothesis places the rainfall enhancement maximum downshear-left (90 degrees counter-clockwise from the shear vector bearing). A smooth signed-cosine angular modulation is applied to the existing radial rainfall profile:

`A(theta) = 1 + strength * sign(cos(delta)) * |cos(delta)|^p`

The modulation has unit angular mean. `strength` is the configurable maximum amplitude from 0 to 1; zero exactly reproduces the symmetric baseline. The default maximum strength is 0.35 and angular power is 1.0. Effective strength scales linearly with shear magnitude up to a configurable reference of 7.5 m/s, then saturates. This reflects the observed increase in asymmetry with shear strength while avoiding a full directional bias for near-zero shear. The 7.5 m/s reference and 0.35 maximum remain engineering starting values, not empirically calibrated constants. The model preserves terrain no-data cells and leaves radial support, storm intensity and storm movement unchanged.

The downshear-left orientation is a hypothesis, not a universal law. Rainfall asymmetry can vary with hemisphere, storm structure, environmental flow, translation, land interaction and time. Observational and review literature distinguishes inner-core downshear-left maxima from outer-rainband convective maxima that can occur downshear-right. The current single-mode modulation applies one orientation across the radial footprint and is therefore an intentionally limited first increment, not a complete structural model or a validated forecast model.

## Validation plan

1. Unit tests for vector subtraction, annulus membership, missing-data handling, area weighting and bearing conventions.
2. Invariant tests that zero asymmetry reproduces the symmetric field exactly and that the modulation does not create negative rainfall.
3. Synthetic directional tests for north/east/south/west shear vectors and both hemispheres once hemisphere handling is introduced.
4. Haiyan retrospective: align ERA5 time to the actual IMERG interval, document source files and checksums, compare the shear estimate with observed rainfall asymmetry without fitting and evaluating on the same sample.
5. Independent storm cases and time intervals; assess sensitivity to annulus radii, shear strength, angular power, reanalysis temporal alignment and IMERG uncertainty.
6. Compare symmetric and asymmetric models using spatial error, bias, correlation and uncertainty-aware metrics. Keep calibration and held-out validation periods separate.

## Known limitations and next increments

- The initial rainfall orientation currently assumes the Northern Hemisphere; Southern Hemisphere orientation must be implemented and tested before general use.
- The initial single-mode field does not represent the documented distinction between inner-core downshear-left rainfall maxima and outer-rainband downshear-right convective maxima. It also omits storm-motion influence, which can become important in weak-shear environments.
- The initial annulus uses a spherical great-circle distance and cosine-latitude area weights; a later geospatial implementation may use exact cell areas and geodesic distances.
- The reader expects an exact ERA5 valid-time coordinate and pressure levels. Different CDS NetCDF layouts may require explicit coordinate-name arguments or a preprocessing adapter.
- No ERA5 file has yet been ingested and no empirical shear-driven rainfall validation is claimed.
- The single Haiyan IMERG interval previously used for symmetric calibration is not an independent validation set. It must not be used both to tune asymmetry and to claim predictive performance.

## Reproducibility and provenance

Record ERA5 product name, CDS request, retrieval date, file SHA-256, valid time, coordinate names, pressure levels, units, cyclone centre and agency series, annulus radii, included-cell count, estimated shear vector and all rainfall-asymmetry parameters. Retain the IMERG source checksum, remapping method and quality/uncertainty context for each comparison.

## References

- Hersbach et al. (2020), The ERA5 global reanalysis, *Quarterly Journal of the Royal Meteorological Society*, DOI: https://doi.org/10.1002/qj.3803
- Chen et al. (2006), Effects of Vertical Wind Shear and Storm Motion on Tropical Cyclone Rainfall Asymmetries Deduced from TRMM, *Monthly Weather Review*, DOI: https://doi.org/10.1175/MWR3245.1
- A Review of the Interactions between Tropical Cyclones and Environmental Vertical Wind Shear (2024), *Journal of the Atmospheric Sciences*, DOI: https://doi.org/10.1175/JAS-D-23-0022.1
- Copernicus Climate Change Service, ERA5 hourly data on pressure levels: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels
- NASA GPM IMERG V07 product documentation: https://gpm.nasa.gov/resources/documents/imerg-v07-technical-documentation


## ERA5 retrieval specification

The selected source is the full **ERA5 hourly data on pressure levels** catalogue entry, rather than the separate pressure-level time-series subset. The full product provides hourly fields on a regular 0.25-degree latitude/longitude grid and includes both 200 hPa and 850 hPa. The time-series subset is only six-hourly and is not the preferred source for matching hourly storm evolution.

For the Haiyan retrospective, the initial CDS request should select:

- Variables: U component of wind and V component of wind.
- Pressure levels: 200 hPa and 850 hPa.
- Product type: reanalysis.
- Time: hourly, 2013-11-02 through 2013-11-11 UTC.
- Area: an initial bounding box covering the storm track and environmental annulus (north 30°, south -5°, west 100°, east 170°).
- Format: NetCDF4 where available, unarchived, to use the current xarray/NetCDF reader. The catalogue currently labels NetCDF4 as experimental; if this proves unreliable, add and validate a GRIB/cfgrib reader rather than silently changing the source format.

The full ERA5 pressure-level dataset has DOI https://doi.org/10.24381/cds.bd0915c6 and is distributed under CC-BY-4.0. CDS API retrieval requires a CDS account, acceptance of the dataset Terms of Use on the catalogue page, and a personal API token configured locally. Credentials must never be committed to this repository or included in logs. The project does not currently have access to a CDS token, and no ERA5 file has been retrieved. The retrieval workflow therefore remains an explicit external-data dependency, not a completed validation step.

Official access guidance:
- Dataset description and resolution: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels
- CDS API setup: https://cds.climate.copernicus.eu/en/how-to-api
- Dataset DOI: https://doi.org/10.24381/cds.bd0915c6

The initial bounding box (30°N, 5°S, 100°E–170°E) is a retrieval convenience, not a fixed scientific domain. After downloading, the estimator still selects cells by great-circle distance from each cyclone centre and the configured annulus. The request should be expanded if the full track or outer annulus approaches its edge.


A corresponding CDS API request (after manually accepting the dataset terms and configuring the local CDS API token) is:

```python
import cdsapi

request = {
    "product_type": ["reanalysis"],
    "variable": ["u_component_of_wind", "v_component_of_wind"],
    "pressure_level": ["200", "850"],
    "year": ["2013"],
    "month": ["11"],
    "day": ["07"],
    "time": ["00:00"],
    "area": [30, 100, -5, 170],
    "data_format": "netcdf",
    "download_format": "unarchived",
}

client = cdsapi.Client()
client.retrieve(
    "reanalysis-era5-pressure-levels",
    request,
    "haiyan_era5_pressure_levels_20131102_20131111.nc",
)
```

The example deliberately uses the full hourly gridded product and the bounding box above. Review the generated request and the CDS catalogue's current format choices before submitting; the NetCDF4 option is currently marked experimental.


The repository also provides a guarded command-line request builder. From the repository root, install its optional dependencies and run it from the Python implementation directory:

```bash
cd implementations/python
python -m pip install -e ".[era5]"
python -m social_dynamics_simulation.environment.storms.era5_download
```

This prints the minimal 7 November 00Z request without submitting it. To submit after accepting the CDS terms and configuring `~/.cdsapirc`, add `--submit`. Use `--all-hours` and a date range within November 2013 for the hourly event subset. The command refuses to overwrite an existing output file and never stores credentials in the repository.


## Implementation and synthetic verification — 30 December 2026

The first implementation increment has been selectively salvaged from the historical experiment branch into the active V3.0.8 development branch (`v3.0.8-development`). It is not merged wholesale; the active branch contains the following isolated candidate modules and tests:

- ERA5 pressure-level NetCDF reader for one explicitly selected UTC valid time and 200/850 hPa U/V fields.
- Area-weighted 200–800 km annular environmental shear estimator, with missing-cell exclusion and vector/bearing outputs.
- Configurable Northern Hemisphere downshear-left rainfall modulation. Effective asymmetry scales linearly with shear magnitude up to the configurable 7.5 m/s reference, then saturates; zero shear exactly recovers the symmetric field.
- Guarded CDS API request builder/downloader. It prints a request by default and submits only with explicit `--submit`; credentials are read from the user's local CDS configuration and are not stored in the repository.
- Synthetic tests for annulus selection, missing values, vector direction, shear-magnitude scaling, symmetric fallback, CDS request validation and guarded download behaviour.

Historical verification on the source experiment branch:

- Python CI run [52768349481](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52768349481): **success**, 1,643 tests passed; distribution build/install, editable install, compilation and V2.0.6 smoke test passed. The frozen V2/shared-validation coverage gate remained at 100.00% line and branch coverage.
- Python Code Quality run [52768349574](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52768349574): **success**, Ruff lint and formatting passed.

These historical runs predate the selective salvage commit and are not substitutes for CI on the current development branch. The new tests have been carried across; current-branch CI is required before merge.

This remains synthetic/software verification only. No ERA5 pressure-level file has yet been retrieved or read by the new reader, and no shear vector has been calculated from actual Haiyan atmospheric observations. The CDS request builder has been tested without submitting a request. The optional `era5` dependency now includes xarray and cdsapi as well as NetCDF support. The empirical gate remains an actual ERA5 pressure-level snapshot matched to the IMERG interval and IBTrACS position. The data user must accept dataset terms and configure local CDS credentials; no credentials are held by the project.


## Implementation continuation — V3.0.8 storm work package (2 January 2027)

The following six connected implementation items are being delivered together on
the V3.0.8 development branch and will be presented in one integration PR:

1. **Hemisphere-aware shear orientation.** The inner-core downshear-side
   hypothesis is mirrored between Northern and Southern Hemispheres. The
   hemisphere is explicit in configuration; the default remains Northern
   Hemisphere for compatibility with the Haiyan experiment.
2. **Separate inner-core and outer-rainband modes.** The inner-core peak follows
   the hemisphere-relative downshear-left/right hypothesis. The outer-rainband
   peak is on the opposite side. A smooth radial transition avoids an abrupt
   discontinuity. Both amplitudes remain configurable and are not calibrated
   constants.
3. **Secondary storm-motion influence.** Translation-relative asymmetry is a
   separate optional term. It is disabled by default, scales with translation
   speed against an explicit reference speed, and requires a complete track
   motion vector when enabled. Combined modulation amplitudes are bounded to
   avoid negative rainfall.
4. **Exact multi-time ERA5 pressure-level ingestion.** The new series reader
   opens a NetCDF once and selects an ordered set of exact valid times at 200
   and 850 hPa. It does not interpolate, extrapolate, or silently fill missing
   times. Coordinate dimension order is normalised explicitly.
5. **Time-aligned track and forcing construction.** Track fixes can be
   interpolated along a spherical great-circle segment between bracketing
   agency observations. Extrapolation is rejected. A schedule builder pairs
   each ERA5 snapshot with the track at that exact time, estimates the local
   environmental shear vector, transforms the cyclone centre into the
   projected model grid, and creates one rainfall layer per snapshot. The
   resulting layers can be supplied as the runtime's explicit rainfall
   schedule.
6. **Haiyan shear-aware IMERG comparison.** The existing comparison script can
   optionally ingest an ERA5 pressure-level NetCDF, estimate shear at the
   IMERG interval start, construct the asymmetric rainfall field, and report
   coverage-weighted MAE, RMSE and bias alongside the symmetric baseline. The
   asymmetric field inherits the symmetric fit's radius and peak from the same
   IMERG granule. This is an in-sample diagnostic comparison, not independent
   validation or a forecast-skill claim.

The implementation is accompanied by synthetic tests for hemispheric
orientation, opposite radial modes, optional motion influence, exact multi-time
ERA5 selection, track interpolation, track-boundary rejection, and the
track-aligned rainfall schedule. The Haiyan comparison test exercises the
optional pressure-level input path with synthetic NetCDF and IMERG fixtures.

### Empirical validation status and limits

The software path is implemented, but real-data validation of shear-driven
rainfall remains open until a time-matched ERA5 pressure-level wind file
containing 200 and 850 hPa U/V fields is available for the Haiyan window.
The committed Haiyan Dataset 1 file is a single-level product and cannot
substitute for that pressure-level input. The committed total-precipitation
file supplies a separate rainfall forcing and is not a pressure-level wind
source. The IMERG granule used by the existing comparison is a user-supplied
local input and is not committed.

The current one-granule comparison fits the symmetric baseline to that same
granule. Its asymmetric comparison therefore cannot be presented as
out-of-sample validation. A defensible independent assessment still requires
separate calibration and held-out intervals or storms, with source checksums,
quality context, and all parameter choices retained. The downshear-left/right,
outer-rainband and storm-motion terms remain explicit hypotheses pending that
assessment.



## Exact-time comparison correction — 2 January 2027

The Haiyan comparison now interpolates the selected agency track to the exact IMERG interval start before fitting the symmetric baseline. The optional shear-aware field uses that same observation, so a difference between the two rainfall fields is not confounded by different cyclone-centre positions. The nearest underlying agency-fix offset is retained in the report; extrapolation remains prohibited. This improves the fairness of the in-sample comparison but does not change its status into independent validation.


## Verification checkpoint — 2 January 2027

The full Python CI suite passed with **1,717 tests passed and 23 warnings** on the storm implementation (`v3.0.8-development`, commit `7db566fff7afb1d409c8d218e6ed30f010b21b7f`; Actions run [53178266161](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178266161)). The subsequent exact-head CI and Ruff/format checks passed on `36d8646cbaf723a8daf8caf810552dd0fece0a82` (Actions runs [53178508008](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508008) and [53178508021](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508021)). The latter commit includes the formatting correction for the comparison metric expressions. No production calibration or independent meteorological validation is implied by these software checks.
