# V3 Storm Spatial and Temporal Validation

**Document ID:** V3-STORM-VALIDATION-001  
**Version:** 0.4  
**Date:** 2 January 2027  
**Status:** NOAA track ingestion, track-motion mapping, shear-aware rainfall implementation and optional in-sample IMERG comparison implemented; independent empirical shear validation remains open

## 1. Purpose

This document records a focused validation extension for the deterministic radial storm-forcing model in `implementations/python/src/social_dynamics_simulation/environment/storms/model.py`.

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


## 11. Storm work continuation after package-only migration — 30 December 2026

The earlier storm-coupled task branch contains useful additional work but diverges substantially from the current V3.0.7 integration baseline. Its IBTrACS and tropical-cyclone source modules/tests use the former flat top-level source layout and cannot be merged directly after PR #113 removed those compatibility modules. The branch is retained unchanged as historical source material.

Continuation is on `v3.0.7-storm-haiyan-validation`, created from current `v3.0.7`. The existing canonical storm model and rainfall-to-runoff/river/floodplain process modules are present in the current baseline. The coupled multi-terrain scenario/test needs selective revalidation against these current modules. The cyclone track contract and IBTrACS CSV parser need porting into `social_dynamics_simulation.environment.storms` (or another explicitly owned canonical subpackage) with package-qualified imports and updated tests.

The next empirical gate is Haiyan 2013: acquire a pinned/provenanced IBTrACS v04r01 subset, validate agency/track-type selection and timestamp/coordinate/intensity conversions against the actual source records, then compare observed track and intensity separately from the simplified grid-cell rainfall forcing. GPM IMERG V07 is the planned precipitation reference adapter; its retrieval, quality flags, units, temporal aggregation and spatial regridding require their own explicit contract. No raw historical data ingestion or empirical model validation is claimed at this status point.

The current environment does not have the repository-pinned Ruff 0.14.10 executable and cannot access package downloads. Therefore no Python commit has been made pending the agreed lint and format preflight. Previous successful checks on the historical task branch do not validate the new continuation branch.


## 12. Haiyan source-record confirmation and IMERG V07 schema correction — 30 December 2026

The selected Haiyan storm identifier is confirmed as `2013306N07162` in the IBTrACS v04r01 storm record. The IBTrACS browser identifies the storm as 2013 Super Typhoon HAIYAN, with best-track status, start 2 November 2013 06Z, end 11 November 2013 12Z, and reported maximum intensity of 170 kt (7 November 12Z) and minimum pressure of 890 mb (7 November 18Z). These are archive summary values; comparisons must still select and retain the intended agency series and track type rather than treating multi-agency values as interchangeable.

The NOAA/NCEI v04r01 CSV format has a header row followed by a units row; the latter must be skipped by the parser. CSV missing measurements are blank. Version 04r01 includes best-track and provisional records for the same storm, so `TRACK_TYPE` separation is required. Dataset citation: Gahtan et al. (2024), *International Best Track Archive for Climate Stewardship (IBTrACS) Project, Version 4.01*, NOAA NCEI, DOI [10.25921/82ty-9e16](https://doi.org/10.25921/82ty-9e16). Official archive and technical details: [NOAA IBTrACS](https://www.ncei.noaa.gov/products/international-best-track-archive) and [v04r01 technical documentation](https://www.ncei.noaa.gov/sites/g/files/anmtlf171/files/2024-07/IBTrACS_version4r01_Technical_Details.pdf). The NCICS storm page is useful for inspection and cross-checking: [Haiyan 2013 — 2013306N07162](https://www.ncics.org/ibtracs/index.php?name=v04r01-2013306N07162).

**IMERG schema correction:** the IMERG V07 half-hourly precipitation variable is `Grid/precipitation`, in mm/hr. `Grid/precipitationCal` is the V06 variable name and must not be hard-coded for V07. NASA's V07 tutorial explicitly distinguishes the V07 variable name; the V07 technical documentation describes half-hourly 0.1° × 0.1° fields. The retrospective Haiyan comparison should prefer the Final Run, which includes monthly gauge analysis and has approximately 3.5 months latency; Early and Late Runs are distinct products and should only be used where their latency characteristics are part of the experiment. Product and algorithm references: [NASA IMERG V07 technical documentation](https://gpm.nasa.gov/resources/documents/imerg-v07-technical-documentation), [NASA IMERG V07 ATBD](https://gpm.nasa.gov/resources/documents/imerg-v07-atbd), and [NASA GPM precipitation data directory](https://gpm.nasa.gov/data/directory). NASA identifies the calibrated precipitation rate in mm/hr and 30-minute temporal resolution. Product DOIs include [10.5067/GPM/IMERG/3B-HH/07](https://doi.org/10.5067/GPM/IMERG/3B-HH/07) and [10.5067/GPM/IMERG/3B-HH-L/07](https://doi.org/10.5067/GPM/IMERG/3B-HH-L/07); the exact DOI must match the selected run/product.

For comparison with the simulator, convert each half-hour precipitation rate to interval depth using the 0.5-hour accumulation interval, preserve the UTC interval bounds and source quality/uncertainty fields, and document the spatial remapping method onto the model grid. Missing or invalid observations must remain no-data rather than zero. Model-generated radial rainfall and externally observed IMERG rainfall must remain separate inputs/outputs so the comparison is not circular. No IMERG file has yet been ingested and no empirical rainfall validation is claimed.



## 13. Canonical cyclone and coupled-forcing port preflight — 30 December 2026

A selective source audit of `v3.0.7-storm-coupled-validation` confirms that its cyclone track contract, IBTrACS CSV parser and corresponding tests can be ported without merging the divergent branch. The contract preserves timezone-aware observations normalised to UTC, agency attribution, wind averaging-period metadata, SI units, source record identifiers and missing measurements as `None`. The parser skips the NOAA CSV units row, keeps USA and WMO column families separate, partitions records by storm/reporting agency/TRACK_TYPE, and retains source version and coordinate provenance. The historical tests exercise these behaviours and malformed/duplicate-record rejection.

The confirmed canonical targets are `environment/storms/track.py` and `environment/storms/ibtracs.py`, imported through `social_dynamics_simulation.environment.storms`. The old moving-storm coupling regression is also recovered: across valley, steepened and low-gradient test surfaces it asserts the rainfall peak advances eastward over four ticks, each interval produces runoff, and river/floodplain water accounting remains balanced. It is to be ported into the existing canonical multi-terrain coupling test, not retained as a duplicate module.

This is source/test recovery and design confirmation only. No Python implementation has yet been committed or executed on the continuation branch. The local environment lacks pinned Ruff 0.14.10, and package installation cannot reach the network; therefore the agreed pre-commit lint/format gate remains unsatisfied. The next code change is held until that gate can run or the project owner explicitly authorises a one-time CI-substitution exception. No empirical Haiyan or IMERG data have been ingested.


## 14. Canonical cyclone ingestion and moving-storm coupling implemented — 30 December 2026

The cyclone observation contract and IBTrACS parser have been ported to the canonical package:
- `social_dynamics_simulation.environment.storms.track` defines immutable observation and track records. It normalises aware timestamps to UTC; validates geographic coordinate ranges and physical quantities; stores wind in m/s, pressure in Pa and radius of maximum winds in metres; retains reporting agency, averaging-period metadata, source record identifier and coordinate source; and does not interpolate missing observations.
- `social_dynamics_simulation.environment.storms.ibtracs` reads the NOAA CSV header and skips the units row. It separates USA and WMO series, uses USA_LAT/USA_LON for the USA series and merged LAT/LON for the WMO series, partitions tracks by SID/agency/TRACK_TYPE, preserves missing values, and performs explicit SI conversions. Unknown WMO wind averaging conventions remain unspecified rather than inferred.
- Public package exports are provided through `social_dynamics_simulation.environment.storms`. The canonical parser and track contract test modules port the historical validation cases.

The moving-storm coupling test is restored in the canonical multi-terrain integration test. For valley, steepened and low-gradient synthetic terrain, it advances the moving storm over four consecutive intervals and checks that the rainfall maximum moves eastward, runoff remains positive each interval, and river/floodplain balances close.

GitHub verification:
- Python CI run `52698289221`: **success**, 1,559 tests passed; compile, distribution build/install and editable-install checks passed; configured line/branch coverage remained 100.00%.
- Python Code Quality run `52698358818`: **success**, including Ruff lint and formatting. The explicit Ruff lint file list was updated to include the new track/parser modules and their tests.
- The one-time exception to local Ruff pre-flight was limited to this increment; no local lint/format pass is asserted.

This closes the canonical code-port and synthetic moving-storm coupling regression gate. It does not close empirical validation. No raw Haiyan observations have yet been ingested; no comparison of agency-specific best-track series has been made; and no IMERG V07 precipitation granule has yet been adapted or compared. Keep these as separate empirical work items. The old divergent storm branch remains unchanged and is not a merge candidate.


## 15. Haiyan record excerpt and IMERG V07 adapter implementation — 30 December 2026

The parser is now exercised against a provenance-labelled two-observation Haiyan excerpt for IBTrACS SID `2013306N07162`, stored at `implementations/python/tests/fixtures/ibtracs_v04r01_haiyan_excerpt.csv`. The adjacent fixture README records its source and limits. The records are transcribed from the public Digital Typhoon IBTrACS v04r01 record view, which identifies NOAA IBTrACS as its source; this is not a complete direct download of the NOAA CSV.

The tests select the USA series from `jtwc_wp` and the WMO series from `tokyo`, both with `TRACK_TYPE=main`. The two selected timestamps are 7 November 2013 00Z and 12Z. At those times, the JTWC USA series reports 155 kt and 170 kt, with USA coordinates 8.70N/132.70E and 10.20N/129.00E; the Tokyo WMO series reports 115 kt and 125 kt, with merged coordinates 8.70N/132.80E and 10.20N/129.10E. The JTWC one-minute and Tokyo ten-minute wind averaging periods are retained and must not be compared as if they were the same measurement convention. Pressure and coordinate values are tested separately. This is a parser/record-ingestion regression, not yet a full-track model validation.

The IMERG V07 adapter now supports decoded half-hour records and an optional HDF5 reader. It reads the V07 `Grid/precipitation` field (mm/hr), `Grid/randomError`, `Grid/precipitationQualityIndex`, source latitude/longitude coordinates and `Grid/time_bnds`; the reader crops to an explicit geographic window and normalises the array orientation to latitude rows by longitude columns. The half-hour rate is converted to depth by multiplying by 0.5 hours. Missing values remain no-data. Random error and quality fields remain available alongside the derived depth.

The adapter's model-grid boundary requires either already-remapped arrays or an explicit target-cell/source-cell index mapping for nearest-cell selection. It performs no implicit coordinate reprojection or interpolation. The source grid and mapping method must be recorded in provenance. HDF5 support is optional through the `imerg` extra (`h5py`); core package imports do not require h5py.

Synthetic HDF5 adapter tests cover the source field paths, time bounds, time × longitude × latitude source ordering, axis transposition, fill values, quality/error preservation, half-hour conversion and explicit mapping. No actual IMERG Final Run granule has yet been ingested. Empirical rainfall comparison is therefore still open.

At code candidate `18d2fc15ac22d67f5310a1af664b48412cee68e9`, GitHub Code Quality run `52699471844` passed Ruff lint and formatting. Python CI run `52699471837` was still in progress at the time of this record; it must pass before this adapter increment is treated as verified. Official product reference: NASA GPM IMERG V07 Final half-hour product, DOI https://doi.org/10.5067/GPM/IMERG/3B-HH/07.


## 16. IMERG V07 HDF5 reader verified; empirical rainfall comparison remains open — 30 December 2026

The canonical storm/observation implementation has passed GitHub verification on code candidate `18d2fc15ac22d67f5310a1af664b48412cee68e9`:
- Python CI run `52699471837`: **success**, 1,585 tests passed with one non-failing warning; distribution build/install, editable install, compile and V2.0.6 study smoke checks passed; configured line/branch coverage remained 100.00%.
- Python Code Quality run `52699471844`: **success**, Ruff lint and formatting passed.

The HDF5 test creates a small synthetic file using the V07 `Grid` hierarchy, documented field names and `time,lon,lat` dimension order. It confirms geographic-window selection, array orientation, UTC time-bound decoding, fill-value preservation, random-error and quality-field retention, half-hour accumulation conversion and explicit nearest-cell mapping. This verifies the adapter implementation, not a real IMERG granule.

The Haiyan parser test fixture includes two source-record excerpts for both JTWC USA and Tokyo WMO series. It preserves their distinct wind averaging periods (60 seconds and 600 seconds). The fixture is not a complete NOAA download; it is transcribed from the public IBTrACS v04r01 record mirror and documented accordingly.

Outstanding empirical work:
- ingest a checksum-verified direct NOAA IBTrACS v04r01 Haiyan subset/full source and compare the complete agency-specific best-track series;
- ingest an actual GPM IMERG V07 Final Run half-hour granule covering the Haiyan period, with checksum and source metadata;
- document and apply geographic remapping from the 0.1-degree IMERG grid to the SDS grid, then compare observed precipitation with model-generated rainfall as separate series;
- evaluate nearest-cell mapping against area-weighted remapping at the selected model resolution.

The optional HDF5 reader is available through the `imerg` extra and does not add a mandatory dependency to the core package. It does not silently reproject or interpolate. The next empirical validation step requires an actual granule file; no such file has yet been ingested. No PR or merge is pending.


## 17. Actual Haiyan-period IMERG granule inspected — 30 December 2026

The user-supplied NASA GPM IMERG V07B granule `3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5` has now been read and inspected. Its SHA-256 is `5f12d2ad0c8e920d1600479a8d674e03719031244e27cc76a967b94a2e272043`. The file covers 2013-11-07 00:00–00:30 UTC, contains the global 0.1-degree grid, and exposes the expected `Grid/precipitation`, `Grid/randomError`, `Grid/precipitationQualityIndex`, coordinate and time-bound datasets.

A 20 × 20 cell window centred on the contemporaneous Haiyan position (7.7–9.7°N, 131.7–133.7°E) contains valid precipitation in all 400 cells. Rate statistics are min 1.07, mean 5.8334, median 4.83 and max 52.11 mm/hr. The equivalent half-hour depths are 0.535, 2.9167, 2.415 and 26.055 mm respectively. The maximum is at 8.55°N, 133.05°E, about 41.9 km from the JTWC 00Z centre (8.70°N, 132.70°E). The nearest source cell to that centre (8.65°N, 132.65°E) reports 8.78 mm/hr, or 4.39 mm over the half-hour.

The `randomError` mean in the window is 19.1618 mm/hr and its maximum is 101.5 mm/hr; the quality-index mean is 0.6541. At the maximum-rainfall cell the random-error estimate exceeds the precipitation rate. These fields are retained as uncertainty/quality context; the maximum cell is not treated as a precise deterministic observation.

Detailed source metadata, extraction method, results and limits are recorded in `V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md`. This supersedes the earlier statement in section 16 that no actual granule had been ingested. The real-file inspection confirms the source layout and observation window; it does not yet prove that the radial model reproduces Haiyan. Geographic remapping to the SDS world, tick-duration alignment and a matched model-versus-observation comparison remain open. The full direct NOAA IBTrACS CSV has also not been archived or passed through the parser; the NCICS v04r01 record page supplies full-track context but is an unofficial mirror.

The storm implementation source/test tree is unchanged from code candidate `18d2fc15ac22d67f5310a1af664b48412cee68e9`, for which Python CI run `52699471837` and Python Code Quality run `52699471844` both passed. This documentation-only update does not claim a new Python source verification run.


## 18. IMERG quality-index interpretation — 30 December 2026

NASA's V07 ATBD defines the half-hourly precipitation quality index as a unitless, correlation-based broad indicator of expected skill. Values below 0.5 are questionable, 0.5–0.75 fair, and above 0.75 good. In the extracted 400-cell Haiyan-centred window, 389 cells are fair, 11 good and none questionable. The mean is 0.6541; the maximum-rainfall cell is 0.649 (fair).

NASA also documents limitations in the current half-hourly random-error estimation method. The `randomError` field is retained as an uncertainty diagnostic, not interpreted as a formal confidence interval. The rate-to-depth conversion assumes the half-hourly estimate represents the stated half-hour; it is not a continuous measurement or a direct time integral. See the detailed source interpretation and citations in `V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md`.


## 19. Direct NOAA/NCEI IBTrACS Haiyan ingestion — completed

The controlled direct-source workflow completed successfully on 30 December 2026. This supersedes the earlier checkpoint that described the full-source ingestion as outstanding.

- Workflow: [52741205503](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52741205503), successful.
- Official source: NOAA/NCEI IBTrACS v04r01 Western Pacific CSV.
- Full source size: 114,745,451 bytes.
- Full source SHA-256: `39ab172fed56358977e8c41dcdaf15496a1941efb6c41c11064ecae9a8841571`.
- Haiyan SID: `2013306N07162`.
- Extracted subset: 39,951 bytes; SHA-256 `2a1d488ef05d69a8812a953571b19e4fd70092bc4e840bb4749f0c19c6cfe524`.
- USA series: 73 MAIN observations; WMO series: 75 MAIN observations. Agency-specific coordinates, winds, pressure, RMW and missing values remain separate. All selected parser-to-source row comparisons passed.
- Artifact `18237470118` retains the compact Haiyan subset and JSON provenance report for 30 days. The full basin CSV is not committed.

The task branch `v3.0.8-storm-haiyan-validation` was merged into the `v3.0.8` integration branch by merge commit `e0f52966b98ccfbdfd8791ba9a76cda0200ed3f9`. The merge preserves both parent histories. Source ingestion and parser consistency do not, by themselves, establish meteorological accuracy or simulator reproduction.

## 20. IMERG projected-grid remapping and next storm-validation step

The separate IMERG task branch implements nearest-source-cell and polygon-overlap area-weighted remapping, with a separate target-cell coverage fraction. The actual Haiyan granule comparison and its limitations are recorded in `V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md`, section 11.

The 10 km UTM 53N grid is an engineering comparison grid, not a DEM. The observed area-weighted maximum is approximately 38 km southeast of the selected JTWC centre and nearly opposite the IBTrACS translation direction at the interval start. This motivates a matched symmetric-model baseline and subsequent asymmetric-rainfall work, but does not identify the physical cause of the observed displacement.

The matched symmetric baseline is now available through compare_haiyan_model_to_imerg.py. The fitted result and its in-sample limitations are recorded in V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md, section 12.

The IBTrACS parser now preserves the common STORM_SPEED and STORM_DIR fields (converted to metres per second and degrees clockwise from north). These fields are distinct from agency-specific wind and pressure estimates. translation_velocity_cells_per_tick converts them into the model grid's row/column velocity convention. The Haiyan 17 kt / 290° record maps to +0.5384 rows and -1.4793 columns per 30-minute tick on the 10 km comparison grid.

The remaining storm priority is an asymmetric rainfall representation. The observed Haiyan residual is strongly southeast-weighted, but the physical driver must not be inferred from one rainfall interval. Environmental vertical wind shear is a leading candidate; a motion-only universal quadrant bias is not accepted as a scientific default. The shear data source and implementation scope require a project decision before implementation.

The unified Python test driver remains scheduled as V3.0.8 work item four, after the remaining storm work. Broader tornado, earthquake, drought and other environmental/weather coverage follows that architecture. The current task branch passed 1,608 Python tests with 100% line and branch coverage and passed the repository Python Code Quality workflow.


## 21. Matched baseline and remaining physical driver

The first coverage-weighted symmetric-model calibration against the actual Haiyan IMERG interval is recorded in V3_HAIYAN_IMERG_GRANULE_VALIDATION_001.md, section 12. The result shows systematic quadrant residuals: underestimation southeast of the centre and overestimation to the north. It is an in-sample calibration and not an independent test of predictive skill.

The IBTrACS parser now retains STORM_SPEED and STORM_DIR as common track-motion fields, independently of the USA/WMO agency-specific intensity series. The model helper converts these values to row/column cells per tick. For the selected 00Z Haiyan record, the 10 km / 30-minute conversion is +0.5384 rows and -1.4793 columns per tick.

The next storm-model task is to add a physically defensible asymmetric rainfall representation. Literature indicates that environmental vertical wind shear can dominate rainfall asymmetry and that inner-core and outer-rainband structures can have different shear-relative maxima. The data source and initial shear-driven implementation scope remain a decision point. The current instantaneous radial field is still symmetric; the translation vector is available for state advancement but is not yet a rainfall-asymmetry driver.


## 13. Six-item storm work package — 2 January 2027

The V3.0.8 storm continuation is being developed as one coherent change set,
not as multiple feature PRs. It extends the existing canonical storm model
rather than replacing the symmetric baseline.

The six items are:

1. Hemisphere-aware inner-core shear orientation.
2. Distinct inner-core and outer-rainband asymmetry modes with a smooth radial
   transition.
3. Optional, separately weighted storm-motion asymmetry.
4. Exact multi-time ERA5 200/850 hPa wind ingestion.
5. Great-circle interpolation of track fixes and construction of
   time-aligned, track-relative shear rainfall schedules.
6. Optional shear-aware comparison with IMERG, reporting coverage-weighted
   error metrics alongside the symmetric baseline.

Synthetic tests exercise the software contracts and deterministic behaviour.
They do not establish meteorological realism. The IMERG comparison currently
uses a symmetric baseline fitted to the same granule and is explicitly
in-sample. Real shear-driven Haiyan validation remains dependent on the
time-matched ERA5 pressure-level wind file; the existing committed single-level
ERA5 and total-precipitation files do not contain the required 200/850 hPa
wind fields. The one-granule comparison must not be represented as independent
validation.


## 14. V3.0.8 storm work-package verification — 2 January 2027

The six-item implementation is now present on the V3.0.8 development branch: hemisphere-aware shear orientation; separately weighted inner-core and outer-rainband modes with a smooth radial transition; optional storm-motion asymmetry; exact multi-time ERA5 200/850 hPa ingestion; great-circle interpolation of IBTrACS track fixes and track-aligned shear rainfall schedules; and an optional coverage-weighted IMERG comparison.

The comparison was corrected so the symmetric baseline and shear-aware field use the same great-circle-interpolated cyclone position at the exact IMERG interval start. The nearest underlying agency-fix offset is retained as a data-support diagnostic. This avoids confounding the rainfall-model comparison with a different centre position. Extrapolation beyond the available track is not allowed.

The full Python CI run [53178508008](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508008) passed with 1,717 tests; Python Code Quality run [53178508021](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178508021) passed. The IMERG comparison remains an in-sample diagnostic because the symmetric baseline is fitted to the same granule. The real time-matched ERA5 200/850 hPa Haiyan file is still outstanding; therefore no empirical shear-driven rainfall validation or forecast-skill claim is made.

The real Copernicus GLO-30 workflow [53178724327](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/53178724327) passed as a separate geography/hydrology smoke test. It does not provide pressure-level wind evidence and does not change the storm-shear validation status.
