# V3 Haiyan ERA5 total-precipitation forcing

**Document ID:** V3-SCI-HAIYAN-TP-001  
**Version:** 0.2  
**Status:** V3.0.11 source-grid diagnostics and CSV export implemented and verified. Final pull-request Python CI (1,842 tests; 100% configured line/branch coverage), Ruff quality/formatting and the 97-hour ERA5 real-data replay including source-checksum verification all passed.  
**Target:** V3.0.8+

## Purpose

This record documents the interpretation and ingestion of the user-supplied ERA5 total-precipitation file for the Haiyan experiment. It separates observed meteorological forcing from the simulator's rainfall-generation model and makes the temporal interval explicit.

## Source data

The committed input is `experiments/haiyan_era5/input/TotPre_Haiyan_compact.nc` (2,230,639 bytes; SHA-256 `4ad0219a95eb1a872f129696b3c035ac38ff1cf27a60e858b26a80a9da37bbe5`). It contains 120 hourly valid-time records from 2013-11-06 00:00 through 2013-11-10 23:00 UTC on a 101 × 121 grid.

The file contains the ERA5 `tp` variable (parameter 228), with 120 hourly `valid_time` records, a 101 × 121 latitude/longitude grid, and values in metres. The preserved GRIB metadata identifies `stepType=accum`, `stepUnits=1` (hours) and `dataType=fc`. The source retrieval record identifies the HRES atmospheric `oper` stream. The compact NetCDF does not retain the original forecast-reference `time` and `step` coordinates, so the stream is passed explicitly to the reader rather than guessed from the compact file.

## Temporal interpretation

ECMWF documents that HRES atmospheric forecasts in stream `oper` are post-processed at one-hour steps. For accumulated parameters, each step contains the amount accumulated since the preceding step; the value is valid at the end of that interval. Total precipitation is a forecast parameter, not an analysis parameter. See the [ECMWF ERA5 time/step and accumulated-parameter documentation](https://confluence.ecmwf.int/spaces/CKB/pages/85402030/ERA5%2Bterminology%2Banalysis%2Band%2Bforecast%2Btime%2Band%2Bsteps%2Binstantaneous%2Band%2Baccumulated%2Band%2Bmean%2Brates%2Bmin%2Bmax%2Bparameters).

Accordingly, a value with valid time **T** represents the preceding one-hour period **(T − 1 hour, T]**. It is not a cumulative total from the forecast initialization. The 97 model intervals beginning at 00:00 UTC on 6 November 2013 and ending at the exclusive boundary 01:00 UTC on 10 November therefore use source records whose valid times run from 01:00 UTC on 6 November through 01:00 UTC on 10 November.

This one-hour offset is intentional. It aligns an interval-end accumulation with the model's half-open tick interval `[tick_start, tick_start + 1 hour)`.

## Implementation

The new `ERA5PrecipitationDataset` reader:

- requires an explicit source stream and verifies the forecast/accumulation metadata;
- requires consecutive hourly valid times and a CF time coordinate;
- checks the precipitation unit and parameter identity;
- preserves missing values rather than replacing them with zero;
- converts metres to millimetres;
- maps each requested model interval to the exact source valid time at its end;
- attaches source checksum, product, stream, temporal convention and remapping provenance to the generated rainfall layers;
- computes source-grid hourly diagnostics: valid area, area-weighted mean depth, area-integrated precipitation volume, peak cell amount/location, wet-area fraction, precipitation-weighted spherical centroid and consecutive-hour centroid displacement. Cell areas use spherical geometry with boundaries inferred from regular latitude/longitude cell centres.

The environmental process accepts an explicit `rainfall_schedule_mm`. When present, this schedule replaces the synthetic storm rainfall field; the two sources are not added together. The arbitrary-`World` runtime accepts the schedule through `create_world_run`. Checkpoints preserve the scheduled raster values and their geographic provenance.

## Validation design

The tests cover GRIB temporal-metadata rejection, hourly cadence, interval-end selection, metre-to-millimetre conversion, raster mapping, no-data handling, explicit-world consumption and checkpoint continuation. V3.0.11 adds synthetic tests for area-weighted rainfall volume/mean, wet-area fraction, peak-cell location, precipitation centroid movement, dry intervals, all-missing intervals and invalid wet thresholds. The real-data runner can export one diagnostic row per requested model hour to a CSV artifact.

The real-data workflow additionally runs the committed 97-hour precipitation schedule through the environmental process on a flat synthetic grid with zero storage capacities. This is deliberately a software integration and mass-balance smoke test: all rainfall is assigned to local runoff so that ingestion and interval alignment can be checked deterministically.

## Source-grid diagnostic interpretation

The source-grid volume is the sum of hourly precipitation depth multiplied by the inferred spherical area of each valid geographic cell. The area-weighted mean is volume divided by valid area. The precipitation centroid is weighted by depth × cell area and is computed on the sphere, avoiding a simple arithmetic longitude average. Consecutive-centroid displacement is a descriptive movement diagnostic, not a storm-track estimate: precipitation fields can be asymmetric, multi-centred or disconnected.

These diagnostics are computed on the original 0.25° source grid before model-grid remapping. They do not make the nearest-neighbour remapping mass-conservative, and the integrated source-grid volume is not a calibrated catchment input.

## Interpretation limits

The smoke test does **not** validate infiltration, soil storage, D8 routing, river discharge, floodplain exchange, flood depth or inundation. The flat terrain and zero capacities are test fixtures, not Haiyan environmental parameters. Nearest-neighbour remapping is not a mass-conservative spatial remapping method; cell-depth sums must not be treated as basin water volumes.

The preserved source is 2,230,639 bytes with SHA-256 `4ad0219a95eb1a872f129696b3c035ac38ff1cf27a60e858b26a80a9da37bbe5`; the 120 hourly valid-time records span 2013-11-06 00:00 through 2013-11-10 23:00 UTC. The source acquisition timestamp is not retained in the compact NetCDF; the layer's `acquired_at` provenance records when the adapter constructs the schedule, while the original acquisition time remains unrecorded. The stream is supplied from the source retrieval record.

Independent rainfall validation against satellite observations such as GPM IMERG remains outstanding. Pressure-level ERA5 shear observations are also still required before the experimental shear-asymmetry model can be described as empirically validated for Haiyan. No calibration or flood-validation claim is made here.

## References

- ECMWF, [ERA5 terminology: analysis and forecast, time and steps, instantaneous and accumulated parameters](https://confluence.ecmwf.int/spaces/CKB/pages/85402030/ERA5%2Bterminology%2Banalysis%2Band%2Bforecast%2Btime%2Band%2Bsteps%2Binstantaneous%2Band%2Baccumulated%2Band%2Bmean%2Brates%2Band%2Bmin%2Bmax%2Bparameters).
- Copernicus Climate Change Service, ERA5 hourly data on single levels, [dataset DOI](https://doi.org/10.24381/cds.adbb2d47).


## V3.0.11 real-data source-grid diagnostic result

The pull-request-triggered real-data workflow completed the 97-hour precipitation schedule and source-grid diagnostic export successfully (workflow run [53266921984](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53266921984), on the formatted implementation head before the subsequent source-file checksum assertion was added). For the selected model intervals beginning 6 November 2013 00:00 UTC and ending at the exclusive boundary 10 November 2013 01:00 UTC, the source-grid diagnostics reported:

| Diagnostic | Result |
|---|---:|
| Hourly intervals | 97 |
| Area-weighted mean rainfall depth | 0.40944 mm/hour |
| Approximate integrated precipitation volume | 363.23 billion m³ |
| Peak hourly cell rainfall | 27.076 mm |
| Peak cell location | 10.25°N, 126.00°E |
| Peak cell interval end | 7 November 2013 23:00 UTC |
| Maximum consecutive-hour precipitation-centroid displacement | 204.78 km |
| Total precipitation-centroid path length | 4,213.18 km |

The integrated volume is an approximate whole-source-domain diagnostic using inferred spherical cell areas; it is not a catchment input or a conserved volume after nearest-neighbour remapping. The centroid displacement/path length describes movement of the precipitation field and is not a storm-track speed or track reconstruction. The existing runtime smoke test continues to use flat terrain and zero storage capacities and therefore validates ingestion/mass-balance plumbing only.

The same workflow verified the original instantaneous ERA5 file and ran the precipitation schedule from the committed compact NetCDF. The precipitation file's SHA-256 is now also checked by the workflow before use.
