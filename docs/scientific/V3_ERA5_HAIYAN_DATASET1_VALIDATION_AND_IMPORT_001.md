# ERA5 Haiyan Dataset 1 Validation and Import

**Document ID:** V3-ERA5-HAIYAN-001  
**Version:** 0.2  
**Date:** 1 January 2027  
**Status:** Merged into V3.0.8; real dataset decoded and mapped; multi-hour forcing follow-on documented separately

## 1. Scope

This increment adds a provider-specific adapter for the instantaneous ERA5 single-level subset acquired for Typhoon Haiyan (November 2013). It is deliberately separate from the existing IMERG precipitation adapter and the simplified radial storm rainfall model.

The adapter reads the decoded NPZ archive produced from the original NetCDF file. It does not currently decode arbitrary NetCDF files. This avoids adding a second NetCDF backend while the original GRIB-to-NetCDF conversion and its metadata have already been inspected and recorded.

The original NetCDF remains the authoritative source and is not modified. The NPZ archive and its manifest are derived support artefacts; the large binary archive is not committed to Git.

## 2. Source identity and structure

| Property | Validated value |
|---|---|
| Provider/product | ECMWF ERA5 |
| Stream / step type | oper / instant |
| Original file | data_stream-oper_stepType-instant_haiyan_region.nc |
| Original file size | 23,903,121 bytes |
| Original SHA-256 | 9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65 |
| Time coverage | 2013-11-05 00:00 through 2013-11-12 23:00 UTC |
| Time records | 192, exactly hourly |
| Latitude | 25.0°N down to 0.0°N, 101 points, 0.25° |
| Longitude | 110.0°E to 140.0°E, 121 points, 0.25° |
| Actual spatial points | 12,221 |
| Derived NPZ size | 34,498,044 bytes |
| Derived NPZ SHA-256 | 62b8ab813020ee3cf64f78dd18e06362b755921d035d43887d7463053ddd6484 |

The inherited GRIB global-grid attributes report 1440 × 721 points. These are not the subset dimensions and must not override the actual coordinate arrays and data shapes. The expver metadata in the original NetCDF is a redundant auxiliary coordinate attached to the time dimension, with the sole value 0001; it is not an additional data axis.

## 3. Variable contract

| ERA5 variable | Meaning | Source unit | Canonical raster unit |
|---|---|---|---|
| u10 | Eastward 10 m wind component | m s-1 | m/s |
| v10 | Northward 10 m wind component | m s-1 | m/s |
| msl | Mean sea-level pressure | Pa | Pa |
| sp | Surface pressure | Pa | Pa |
| t2m | 2 m air temperature | K | degC |
| d2m | 2 m dewpoint temperature | K | degC |
| sst | Sea-surface temperature | K | degC |

The reader requires exactly these seven variables, one hourly timestamp vector and two one-dimensional geographic coordinate axes. It rejects non-hourly time gaps, irregular or non-monotonic coordinate axes, unexpected array dimensions, infinite values, and missing values in atmospheric fields. SST NaNs are retained as no-data because the stable missing-cell pattern is the expected land mask. A dewpoint/temperature excess greater than 0.01 K is rejected; the small tolerance accommodates float rounding.

When a manifest is supplied, its derived archive checksum must match the NPZ bytes and it must identify ECMWF ERA5 instantaneous operational fields. The manifest's original NetCDF checksum is then retained as source provenance. Without a manifest, the adapter records the NPZ checksum instead.

## 4. Spatial mapping and canonical representation

ERA5 latitude is descending in this subset; longitude is ascending. The adapter preserves that orientation and maps every model-grid cell centre to the nearest source cell using an explicitly supplied projected CRS. The CRS must be projected and use metres on both horizontal axes. Cells outside the source footprint map to no-data.

Nearest-neighbour mapping is explicit and reproducible but is not area-conservative remapping or bilinear interpolation. It should not be used to claim conservation of wind, pressure or temperature across resolutions. A future area-aware remapper may be justified for particular variables and model scales.

Each variable becomes a typed RasterLayer with a matching GeographicSourceMetadata.source_semantic. Kelvin temperatures are converted to Celsius; pressure remains Pa; wind components remain separate. Wind speed is derived from the two components as hypot(u10, v10); the components are retained because speed alone loses directional information.

## 5. Simulator boundary

The existing V3 EnvironmentalState stores temperature, soil moisture and surface water. It does not currently have first-class slots or processes for wind, pressure, dewpoint or sea-surface temperature.

The adapter therefore provides a safe initial coupling path: an ERA5 t2m raster can initialise the canonical EnvironmentalState.temperature_c while the caller supplies existing soil-moisture and surface-water layers. The other six meteorological fields remain typed observation layers and are not silently folded into the rainfall or water-balance processes.

This is a successful input path into the existing environmental state contract, not a claim that V3 currently simulates atmospheric dynamics or responds physically to wind and pressure. In particular:

- instantaneous ERA5 fields are not rainfall accumulations;
- no rainfall is inferred from wind or pressure;
- the radial storm rainfall model remains separate;
- no gust or vertical atmospheric profile is available in this dataset; and
- ERA5 grid extrema are not equated with official cyclone peak intensity.

## 6. Real-dataset mapping exercise

The derived archive and manifest were loaded and checksum-checked. A one-cell 25 km projected test grid was centred near 129.0°E, 10.0°N in UTM zone 52N (EPSG:32652). At 2013-11-07 06:00 UTC, the nearest ERA5 source cell was latitude index 60, longitude index 76.

The sampled source values were:

| Field | Value |
|---|---:|
| u10 | 1.078 m/s |
| v10 | -14.232 m/s |
| Derived 10 m wind speed | 14.272 m/s |
| Mean sea-level pressure | 99,883.06 Pa |
| Surface pressure | 99,887.47 Pa |
| 2 m temperature | 26.913°C |
| 2 m dewpoint | 25.114°C |
| Sea-surface temperature | 28.889°C |

This exercise demonstrates decoding, time selection, projected-grid mapping and typed raster extraction from the real dataset. The one-cell test grid is a software integration probe, not a recommended production scenario grid and not a meteorological validation target.

## 7. Storm-centred evolution diagnostic

A separate storm-centred diagnostic was derived from the 192-hour archive. The first reliable in-domain centre seed was taken at 2013-11-06 00:00 UTC, where the regional MSLP minimum was 7.25°N, 139.50°E. At each subsequent hourly step, the lowest MSLP grid cell within 220 km of the preceding centre was selected. Tracking stops when the selected centre reaches the western longitude boundary. This produces 97 hourly centres from 6 November 00:00 through 10 November 00:00 UTC.

This is a reproducible pressure-minimum tracking heuristic, not an official best track. It avoids the unrelated regional pressure minimum present at the beginning of the dataset and avoids following unrelated pressure minima after Haiyan reaches the western data boundary. The 220 km search radius is a continuity constraint, not a physical storm-speed estimate.

Key storm-centred results:

| Diagnostic | Result |
|---|---|
| Lowest tracked MSLP | 971.84 hPa at 16.25°N, 110.50°E, 9 Nov 22:00 UTC |
| Highest 10 m wind within 250 km of tracked centre | 28.93 m/s at 11.25°N, 126.25°E, 7 Nov 22:00 UTC |
| Centre position at that wind maximum | 11.00°N, 125.50°E |
| Distance from centre to that wind maximum | 86.5 km |
| Maximum hourly centre displacement | 61.7 km/h |
| Largest mean MSLP contrast between centre and 150–250 km annulus | 26.80 hPa at 9 Nov 22:00 UTC |

At the 7 November 22:00 UTC local wind maximum, the wind vector decomposed relative to the centre-to-cell bearing into approximately 11.24 m/s inward radial flow and 26.66 m/s counter-clockwise tangential flow. The sign convention is positive outward radial and positive clockwise tangential. This is a grid-scale vector decomposition, not a full vortex or gradient-wind diagnosis.

A 97-row CSV records the hourly centre, pressure, local wind maximum, its location and radius, mean wind within 250 km, annular pressure contrast, and radial/tangential components at the local wind maximum. It is retained as a derived analysis artefact rather than committed as a large source-data substitute.

## 8. Tests and validation status

The new adapter tests cover NPZ/manifest checksums, coordinate and timestamp validation, missing-data policy, wind-speed derivation, projected mapping, unit conversion, provenance semantics, invalid source indices, and initialisation of the canonical environmental state.

The focused adapter tests passed 17 tests in an isolated harness against faithful stubs of the existing grid, raster, provenance and environmental-state contracts. The repository's full Python CI then passed: package build and install checks, the full test suite (1,625 passed), source compilation, and the migrated V2.0.6 study smoke test. The pinned Ruff 0.14.10 lint and formatting workflow also passed for the new adapter and tests.

The next meteorological-model increment should define first-class environmental storage and process contracts for wind and pressure, then validate them independently. No physical wind-stress, pressure-response, storm-surge or atmospheric evolution model is introduced here.

## 9. Data citation and attribution

ERA5 is produced by the European Centre for Medium-Range Weather Forecasts as part of the Copernicus Climate Change Service. Cite the ERA5 dataset using the applicable Copernicus Climate Data Store citation and retain the source request, retrieval date, original NetCDF checksum and transformation manifest with any derived data product. The original request and licence terms remain authoritative for redistribution.
