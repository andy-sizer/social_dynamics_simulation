# Haiyan 2013: IMERG V07 observation and track-context validation

**Document ID:** V3-SCI-IMERG-001  
**Version:** 0.1  
**Status:** Actual IMERG granule inspected; observation ingestion evidence recorded; coupled model validation remains open  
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
