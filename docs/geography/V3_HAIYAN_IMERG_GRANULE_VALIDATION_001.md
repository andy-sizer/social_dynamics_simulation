# Haiyan 2013: IMERG V07 observation and track-context validation

**Document ID:** V3-SCI-IMERG-001  
**Version:** 0.3  
**Status:** Actual IMERG granule ingested; nearest and area-weighted projected-grid remapping prototypes implemented; matched model comparison remains open  
**Date:** 30 December 2026

## 1. Purpose

Record the first real GPM IMERG V07 half-hour granule inspected for the V3.0.7 storm workstream, align it with the contemporaneous Haiyan best-track observation, and state exactly what this evidence does and does not validate.

This is an observation-ingestion and spatial-context check. It is not a calibration of the synthetic radial rainfall model, a validation of cyclone wind fields, or a hydrological flood forecast.

## 2. Source granule and provenance

The supplied NASA file is:

`3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5`

- Provider/product: NASA GPM IMERG, 3B-HHR, V07B.
- Product DOI: https://doi.org/10.5067/GPM/IMERG/3B-HH/07
- Algorithm: 3IMERGH_7.0.
- Product generation time: 2024-01-11 10:22:46 UTC.
- Granule interval: 2013-11-07 00:00:00 to 00:29:59.999 UTC.
- Time bounds in the HDF5 grid: 1067817600 to 1067819400 seconds since 1980-01-06 00:00:00 UTC, exactly 30 minutes.
- Global grid: 3,600 longitude centres × 1,800 latitude centres at 0.1-degree spacing.
- File size: 8,015,696 bytes.
- SHA-256: `5f12d2ad0c8e920d1600479a8d674e03719031244e27cc76a967b94a2e272043`.

The checksum identifies the exact supplied bytes. The original global granule is not copied into the repository.

## 3. HDF5 structure and decoding

The granule contains the expected `Grid` group and these relevant fields:

| Field | Meaning | Units |
|---|---|---|
| `Grid/precipitation` | Complete merged, gauge-adjusted microwave-infrared precipitation estimate | mm/hr |
| `Grid/randomError` | RMS error estimate for the complete merged precipitation estimate | mm/hr |
| `Grid/precipitationQualityIndex` | Qualitative merging-skill indicator | dimensionless |
| `Grid/lat` | Latitude cell centres | degrees north |
| `Grid/lon` | Longitude cell centres | degrees east |
| `Grid/time_bnds` | Half-hour interval bounds | seconds since 1980-01-06 UTC |

The three gridded fields are stored in `time,lon,lat` order. A selected geographic window is therefore read and transposed to latitude-row / longitude-column order before use. Fill values are treated as no-data, not as zero. The actual granule's dimension names, coordinate arrays, fill values and time bounds were inspected directly.

The V3.0.7 adapter implements these field paths, axis handling, UTC interval decoding, missing-value preservation, and half-hour rate-to-depth conversion. Its automated HDF5 reader tests use a synthetic V07-shaped granule. The real-file check recorded here independently exercised the same HDF5 field layout and geographic extraction pattern; the full global source file is not a CI fixture.

## 4. Haiyan track context

The contemporaneous best-track point at 2013-11-07 00:00 UTC is:

- IBTrACS SID: `2013306N07162`.
- JTWC/USA series: 8.70°N, 132.70°E; 155 kt; 907 mb.
- Tokyo/WMO series: 8.70°N, 132.80°E; 115 kt; 905 mb.

The USA and WMO wind values use different averaging conventions (one-minute and ten-minute respectively) and are not directly interchangeable. The selected fixture preserves the agencies separately.

The full v04r01 Haiyan record is browsable in the NCICS IBTrACS mirror, which identifies its content as unofficial IBTrACS data and links to NOAA's authoritative archive:
- Track record: https://ncics.org/ibtracs/index.php?name=v04r01-2013306N07162
- NOAA/NCEI product documentation and access: https://www.ncei.noaa.gov/products/international-best-track-archive
- Dataset DOI: https://doi.org/10.25921/82ty-9e16

The mirror reports the storm track from 2 November 06Z through 11 November 12Z and a JTWC/USA maximum of 170 kt on 7 November 12Z. The full raw NOAA CSV has not been archived in the repository or passed through the CSV adapter; the existing two-timepoint CSV fixture remains a parser regression excerpt, not a full-track ingestion claim.

## 5. Observed rainfall in the storm-centred window

A 2° × 2° geographic window was extracted: 131.7°E–133.7°E and 7.7°N–9.7°N. It contains 20 × 20 = 400 source cells at 0.1° spacing. The actual cell-centre extent is 131.75°E–133.65°E and 7.75°N–9.65°N.

| Statistic | Precipitation rate | Equivalent 30-minute depth |
|---|---:|---:|
| Minimum | 1.07 mm/hr | 0.535 mm |
| Mean | 5.8334 mm/hr | 2.9167 mm |
| Median | 4.83 mm/hr | 2.415 mm |
| Maximum | 52.11 mm/hr | 26.055 mm |

All 400 cells in this selected window have valid precipitation values.

The maximum is at 8.55°N, 133.05°E, approximately 41.9 km from the JTWC 00Z centre. The nearest IMERG cell centre to the JTWC position is 8.65°N, 132.65°E; its precipitation rate is 8.78 mm/hr, equivalent to 4.39 mm over the half-hour.

For the same 400 cells, the `randomError` field ranges from 5.77 to 101.5 mm/hr, with a mean of 19.1618 mm/hr. The precipitation quality index ranges from 0.624 to 0.85, with a mean of 0.6541. At the maximum-precipitation cell, the random-error estimate is 101.5 mm/hr and the quality index is 0.649. These ancillary values are retained as essential context: the maximum-rate cell must not be treated as a precise deterministic measurement.

## 6. Interpretation and limits

The actual granule confirms that the selected half-hour contains a coherent high-rainfall region close to Haiyan's observed centre, with a spatial maximum offset by about 42 km. It demonstrates that the supplied NASA file is suitable for exercising the IMERG V07 ingestion path and that its coordinates can be selected without decoding the filename manually.

It does **not** establish that the current radial rainfall model reproduces Haiyan. The simulator's current storm forcing is expressed in model-grid cells and millimetres per model tick; the IMERG observation is a geographic 0.1-degree field and mm/hr. A defensible comparison still requires an explicit geographic-to-model-grid mapping, a documented tick-duration conversion, and a matched model run. No reprojection, area-weighted remapping, or model calibration is claimed here.

Nearest-cell mapping is implemented as an explicit option, not silently assumed to be scientifically adequate. Area-weighted remapping should be assessed when the target terrain grid and its geographic transform are fixed. The high random-error estimate at the observed maximum also argues against tuning the radial model to a single pixel.

This one granule is one half-hour snapshot. It cannot validate storm evolution, rainfall accumulation across the full event, or downstream runoff/flood response. Those remain separate gates.

## 7. Resulting workstream status

- **Storm-to-rainfall/runoff/river/floodplain coupling:** synthetic multi-terrain regression is implemented and verified by CI; this remains a model-invariant result, not empirical flood validation.
- **Cyclone track contract and IBTrACS parser:** implemented and verified by CI; a two-timepoint real-record excerpt tests agency separation and SI conversions.
- **Haiyan track context:** the full v04r01 mirror record has been reviewed for temporal/spatial context; a complete direct NOAA CSV ingestion and checksum-backed archive remain outstanding.
- **IMERG V07 reader:** implementation and synthetic HDF5 tests pass CI; the supplied real granule has now been inspected and its storm-centred observation statistics recorded here.
- **Empirical rainfall/model comparison:** not yet complete. The next scientific step is a matched model run with explicit geographic mapping and interval conversion, followed by comparison of observed and simulated rainfall as separate fields.

## 8. Reproducibility note

The source granule remains a user-supplied local input and is not committed. Reproduction requires the exact file identified by the SHA-256 above and the optional Python `imerg` dependency (`h5py`). Use the V3.0.7 reader with `run="Final"`, latitude bounds `(7.7, 9.7)`, and longitude bounds `(131.7, 133.7)`. Record the source checksum and any subsequent remapping operation in `GeographicSourceMetadata`.

## References

- NASA GPM IMERG V07 Final half-hour product, DOI https://doi.org/10.5067/GPM/IMERG/3B-HH/07
- NOAA/NCEI IBTrACS v04r01, DOI https://doi.org/10.25921/82ty-9e16
- NCICS IBTrACS v04r01 Haiyan record, https://ncics.org/ibtracs/index.php?name=v04r01-2013306N07162


## 9. NASA product interpretation notes — 30 December 2026

The file prefix `3B-HHR` identifies the half-hourly Final Run (rather than Early or Late); the product field `Grid/precipitation` is the gauge-calibrated multi-satellite estimate recommended for general use. NASA's V07 ATBD documents the half-hourly quality index as a dimensionless, correlation-based broad skill indicator: values from 0.5 to 0.75 are classed as fair, while values above 0.75 are good and values below 0.5 are questionable. The extracted-window mean QI of 0.6541 and maximum-cell QI of 0.649 therefore fall in NASA's fair category, not a high-confidence category.

The `randomError` field is the random-error estimate for the gauge-calibrated precipitation field, in mm/hr. NASA's V07 ATBD notes that the current fine-scale error estimates use a downscaled monthly scheme and explicitly identifies half-hourly error estimation as an area needing improvement. The values are therefore retained as an uncertainty diagnostic, not interpreted as a formal confidence interval or hard error bound. The maximum-cell random-error value (101.5 mm/hr) exceeding its precipitation rate (52.11 mm/hr) is a reason to avoid over-weighting that single cell.

IMERG half-hourly rates are snapshot/representative estimates for the stated half-hour, not a continuously sampled time series. Converting rate to a half-hour depth by multiplying by 0.5 hours follows NASA's stated use guidance; it is an estimated interval accumulation, not a measured time-integral.

References:
- NASA GPM IMERG V07 Algorithm Theoretical Basis Document, sections 3.11–3.13 and 9.2–9.3: https://gpm.nasa.gov/sites/default/files/2023-07/IMERG_V07_ATBD_final_230712.pdf
- NASA IMERG V07 Applications Users FAQ: https://gpm.nasa.gov/sites/default/files/2025-02/FAQ%20for%20IMERG%20V07%20Applications%20Users_202502.pdf
- NASA Earthdata discussion of half-hour snapshot/rate interpretation: https://forum.earthdata.nasa.gov/viewtopic.php?t=6779


### 10. Quality-index distribution in the extracted window

Of the 400 valid cells, 389 (97.25%) have QIh values in NASA's fair range (0.5–0.75), 11 (2.75%) are in the good range (>0.75), and none are below 0.5. The maximum-rainfall cell is in the fair range. This distribution supports using the field as an observation with per-cell quality context, not treating every cell as equally reliable.


## 11. Projected-grid remapping comparison (30 December 2026)

### 11.1 Implemented methods

The IMERG observation adapter now supports two explicit mappings to a projected model grid:

1. **Nearest source cell:** each target-cell centre is transformed to geographic coordinates and mapped to the nearest valid source-cell centre. This is a nearest-cell selection, not interpolation.
2. **Area-weighted overlap:** source-cell footprints are constructed from the latitude/longitude cell boundaries, edge-densified, transformed into the target CRS, and intersected with target cells using a Shapely spatial index. Each target value is the overlap-area-weighted mean over valid source data.

The area-weighted result includes a separate coverage fraction (valid source overlap area divided by target-cell area). Partial coverage is therefore visible and is not silently interpreted as zero rainfall. Source-cell edges are densified using four segments per edge before projection.

### 11.2 Haiyan granule comparison

The actual granule was remapped to a 23×23 engineering grid at 10 km resolution in UTM zone 53N (EPSG:32653). The target grid is a projected comparison grid, not a terrain-derived grid.

| Measure | Nearest source cell | Area weighted |
|---|---:|---:|
| Valid target cells | 484 | 529 |
| Mean interval depth | 2.908 mm | 2.807 mm |
| Median interval depth | 2.423 mm | 2.321 mm |
| Maximum interval depth | 26.055 mm | 18.224 mm |

Area-weighted coverage averaged 0.921: 110 cells had full coverage, 419 partial coverage and none had zero coverage. Across the 484 cells valid under both methods, absolute-difference MAE was 0.349 mm, RMSE 0.919 mm and maximum absolute difference 9.339 mm.

The maximum area-weighted target-cell depth was located at approximately 8.5562°N, 133.0093°E. The selected JTWC track position at the beginning of the IMERG interval was 8.70°N, 132.70°E. The maximum cell was approximately 38 km southeast of that centre, bearing about 115°. The IBTrACS merged translation fields for that record report 17 kt toward 290° (west-northwest), placing the rainfall maximum nearly behind the direction of travel. This is a spatial observation, not a causal attribution; the comparison does not contain environmental wind-shear analysis.

### 11.3 Interpretation and limitations

- Area weighting reduces the local peak relative to nearest-cell selection and provides valid coverage for target cells whose centres fall outside the source footprint.
- The difference between methods is material enough that the remapping method must remain explicit in provenance and reports.
- Neither result is asserted to conserve rainfall volume. The area-weighted value is a mean over valid overlap area, and its coverage fraction is reported separately.
- No DEM, bathymetry, storm-model output or hydrological response is included in this comparison. It is a source-to-grid remapping diagnostic, not a coupled Haiyan model validation.
- No universal default remapping method is selected by this single-granule comparison.

### 11.4 Reproducibility and test evidence

The task branch contains validate_haiyan_imerg_remapping.py, compare_haiyan_model_to_imerg.py, the IMERGAreaWeightedRemapping result type, the IBTrACS translation-vector conversion helper, and synthetic-HDF5 end-to-end CLI smoke tests. It passed Python CI run [52754215377](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52754215377): 1,608 tests passed with 100% line and branch coverage. Python Code Quality run [52754215324](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52754215324) passed.

The first matched symmetric-model calibration is recorded in section 12. It is explicitly in-sample and does not constitute independent validation.


## 12. Matched symmetric storm-model baseline (30 December 2026)

### 12.1 Method

A coverage-weighted least-squares fit was made between the area-weighted IMERG interval-depth field and the existing deterministic radial rainfall field. The radius was searched from 1 to 20 model cells in 0.25-cell increments; for each radius, the peak rainfall was solved analytically. The track centre was aligned to the IMERG interval start. The 10 km UTM 53N comparison grid and the actual Haiyan track subset were used.

The fit uses the same IMERG granule to estimate its parameters. It is therefore an **in-sample calibration**, not an independent validation. The repository CLI compare_haiyan_model_to_imerg.py now captures this workflow and has a synthetic-HDF5 end-to-end test. The numerical results below were reproduced locally against the supplied actual granule and track subset using the same area-weighted geometry and radial-field equations; a separate actual-file execution of the repository CLI remains a reproducibility check.

### 12.2 Fitted result

| Measure | Result |
|---|---:|
| Fitted radius | 16.75 cells (167.5 km) |
| Fitted peak rainfall | 5.8945 mm per 30-minute tick |
| Coverage-weighted MAE | 1.1526 mm |
| Coverage-weighted RMSE | 1.6599 mm |
| Model-minus-observed bias | +0.0045 mm |
| Weighted correlation | 0.5589 |

The observed maximum was 18.2239 mm at approximately 8.5562°N, 133.0093°E. The fitted symmetric model's maximum was approximately 5.6990 mm near 8.7354°N, 132.7357°E.

### 12.3 Directional residuals

Residuals below are observed minus model; positive values indicate model underestimation.

| Quadrant relative to track centre | Mean residual |
|---|---:|
| Northeast | -0.716 mm |
| Northwest | -0.917 mm |
| Southeast | +1.544 mm |
| Southwest | +0.086 mm |

The symmetric model overestimates the northeast and northwest quadrants while substantially underestimating the southeast quadrant. This is consistent with the observed rainfall maximum lying southeast of the track centre, but does not identify the physical cause.

### 12.4 Track translation

The selected JTWC record at 00:00 UTC reports IBTrACS track translation of 17 kt toward 290°. This is 8.7456 m/s. Over a 30-minute tick, the corresponding displacement is approximately 15.742 km: 5.384 km north and 14.793 km west. On the 10 km grid this is +0.5384 rows and -1.4793 columns per tick.

The parser now preserves the common IBTrACS STORM_SPEED and STORM_DIR fields separately from agency-specific intensity fields. The model helper converts the SI speed and clockwise-from-north bearing into grid row/column velocity. The current instantaneous radial rainfall field remains centred on the track fix; the velocity is available for state advancement and does not itself generate rainfall asymmetry.

### 12.5 Interpretation and limits

- The large fitted radius and low fitted peak show the compromise made by a symmetric radial field when fitted to a strongly asymmetric observation.
- The southeast residual is the clearest directional mismatch.
- No environmental vertical wind-shear vector was included.
- No terrain, bathymetry, storm surge, waves or hydrological response was included.
- These fitted parameters must not be reused as independently validated Haiyan parameters.
- The next scientific implementation step is an asymmetric rainfall representation with an explicitly chosen physical driver. A universal motion-only quadrant bias is not justified by this single interval.
