# V3.0.8+ Storm and Environmental Data Research Preparation

**Project:** Social Dynamics Simulation (SDS)  
**Document ID:** V3-SCI-DATA-001  
**Version:** 0.2  
**Status:** Research catalogue and evidence register. Provider-specific Haiyan ERA5 precipitation/meteorology and NOAA IBTrACS track adapters are implemented; independent observational validation and other hazard datasets remain outstanding.  
**Target:** V3.0.8 or later  
**Branch:** `v3.0.8-haiyan-evidence-review`  
**Date:** 2 January 2027

## 1. Purpose and boundary

This note prepares scientific data and validation work for storm, extreme-weather and related environmental capabilities. It is deliberately research-only. It does not modify simulator implementation, approve dependencies, or decide the physical fidelity required of any hazard model.

The environmental foundation and hazard scoping papers remain authoritative for the conceptual separation of geography, meteorology, climate, ecology, hydrology, resources, hazards, exposure and social response. This note concentrates on candidate external datasets, their provenance, known limitations and decisions still required.

All future work described here targets V3.0.8 or later. V3.0.7 is closed and must not be reopened for this work.

## 2. Initial research conclusions

1. No single dataset is sufficient for storm simulation or validation. Atmospheric reanalysis, precipitation estimates, cyclone best tracks, terrain, bathymetry, ocean state and hydrological data represent different quantities and evidence types.
2. Dataset native resolution is not the same as effective accuracy. Regridding a coarse product to a finer grid does not create additional physical information.
3. Each imported field must retain source, product/version, retrieval date, variable, units, coordinate reference, grid convention, time convention, processing history and uncertainty/quality metadata.
4. Historical validation should compare independent observations and reconstructions where possible. Reanalysis and modelled products must not be treated as observations merely because they are spatially complete.
5. A common spatial representation will need to accommodate different grids, temporal intervals, vertical references and masks. The method of harmonisation remains an explicit design decision.
6. The first validation target should be a well-documented event such as Typhoon Haiyan (2013), while keeping its individual physical processes separable.

## 3. Candidate data catalogue

### 3.1 Atmospheric state and forcing

**ERA5 hourly pressure levels**

- Provider: European Centre for Medium-Range Weather Forecasts (ECMWF), distributed through the Copernicus Climate Change Service (C3S) Climate Data Store.
- Exact product: *ERA5 hourly data on pressure levels from 1940 to present*.
- Catalogue: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels
- DOI: https://doi.org/10.24381/cds.bd0915c6
- Coverage: global; 1940 onwards; hourly.
- Grid: regular latitude/longitude, 0.25° for reanalysis fields.
- Vertical coverage: 37 pressure levels, 1000 to 1 hPa.
- Format: GRIB in the standard product; other access/analysis-ready routes may provide alternative formats.
- Licence: Copernicus catalogue states CC-BY.
- Useful variables include pressure-level eastward/northward wind, temperature, humidity, geopotential and vertical motion.
- Caveat: pressure-level winds are not surface winds. The dataset is a reanalysis, not a direct observation at every grid cell. Tropical cyclone inner-core intensity and structure may be smoothed by model resolution and assimilation.

**ERA5 hourly single levels**

- Provider: ECMWF / C3S.
- Exact product: *ERA5 hourly data on single levels from 1940 to present*.
- Catalogue: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels
- DOI: https://doi.org/10.24381/cds.adbb2d47
- Coverage and principal atmospheric grid: global, hourly, 1940 onwards; 0.25° for atmospheric fields. Wave fields have coarser native/regridded resolution.
- Relevant parameters documented by ECMWF include 10 m U/V wind, 100 m wind, 10 m gust, 2 m temperature/dewpoint, mean sea-level pressure, surface pressure, total precipitation, sea-surface temperature, boundary-layer height, cloud fields and significant wave height/period/direction.
- Caveat: accumulated precipitation needs correct interval interpretation. Sea-state parameters are not equivalent to a fully coupled storm-surge or nearshore wave model.

**ERA5-Land (candidate for later land-surface work)**

- Provider: ECMWF / C3S.
- Catalogue entry point: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land
- Global land-surface reanalysis at approximately 9 km, hourly, from 1950 onwards.
- Potentially useful for soil moisture, runoff and land-surface state.
- Caveat: it is land-surface replay forced by ERA5, not an independent atmospheric dataset. Do not count ERA5 and ERA5-Land as independent corroboration.

### 3.2 Precipitation

**NASA GPM IMERG V07**

- Provider: NASA Goddard Space Flight Center, with JAXA and international satellite constellation inputs.
- Exact product family: Integrated Multi-satellitE Retrievals for GPM (IMERG), Version 07.
- Official directory: https://gpm.nasa.gov/data/directory
- Technical documentation: https://gpm.nasa.gov/resources/documents/imerg-v07-technical-documentation
- GES DISC product catalogue: https://disc.gsfc.nasa.gov/datasets/GPM_3IMERGHH_07/summary
- Half-hourly product: global precipitation estimates at 0.1° (approximately 10 km); V07 record extends back to January 1998 according to NASA's current data directory.
- Final-run half-hour GIS product DOI: https://doi.org/10.25966/gn7e-5b32
- Formats include HDF5, NetCDF, GeoTIFF and other access formats depending on product/distributor.
- Caveats: satellite retrieval is an estimate, not a rain gauge. Skill can be lower over complex terrain and coastal zones; constellation and algorithm changes can affect long-term comparisons. Record the exact run (Early/Late/Final) and version. Final is preferable for retrospective research where available.

**TRMM observations for Haiyan**

- NASA reported TRMM observations of Haiyan on 8 November 2013, including precipitation radar and microwave imager measurements.
- Event page: https://gpm.nasa.gov/applications/weather/super-typhoon-haiyan-hits-philippines
- These event-specific satellite observations are useful independent evidence for the Haiyan case, but are not interchangeable with a continuous gridded precipitation analysis.

### 3.3 Tropical cyclone track and intensity

**NOAA IBTrACS v4.01 (also labelled v04r01)**

- Provider: NOAA National Centers for Environmental Information (NCEI), developed with WMO Regional Specialized Meteorological Centres and other agencies.
- Exact product: International Best Track Archive for Climate Stewardship, Version 4.01.
- Product page: https://www.ncei.noaa.gov/products/international-best-track-archive
- DOI: https://doi.org/10.25921/82ty-9e16
- Global historical coverage from the 1840s to present; generally 3-hourly records, with agency-dependent detail.
- Formats: NetCDF-4, CSV and shapefile.
- Fields include positions and intensity measures; some agencies provide additional storm structure information.
- Caveats: IBTrACS harmonises agency best-track records but does not erase differences in wind averaging periods, analysis practices or historical observation quality. Preserve agency-specific fields and conventions. Do not treat all intensity columns as directly comparable.

For Haiyan, retain both JMA/RSMC Tokyo and JTWC best-track information where available, documenting wind averaging period and agency. A single headline wind number is not a sufficient validation target.

### 3.4 Terrain and bathymetry

**Copernicus DEM GLO-30 / GLO-90**

- Provider: European Space Agency / Copernicus, based primarily on TanDEM-X observations acquired 2011–2015.
- Official product description: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- GLO-30 and GLO-90 are global products; 30 m and 90 m nominal grid spacing.
- Important classification: this is a Digital Surface Model (DSM), including buildings, infrastructure and vegetation, not a bare-earth terrain model.
- GLO-30 and GLO-90 are described by Copernicus as freely accessible under a free licence; registration is required for access. Citation and attribution obligations apply.
- DOI cited by the Copernicus Data Space: https://doi.org/10.5270/ESA-c5d3d65
- Caveat: DSM elevations are not automatically suitable as bare-earth flood-routing elevations. Vertical datum, water masking, void filling and source lineage must be checked.

**GEBCO_2025 Grid**

- Provider: General Bathymetric Chart of the Oceans (GEBCO), developed through the Nippon Foundation-GEBCO Seabed 2030 Project.
- Exact product: GEBCO_2025 Grid.
- Official product page: https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2025-grid
- Published August 2025; global land elevation and ocean bathymetry; 15 arc-second interval; 43,200 × 86,400 cells.
- A Type Identifier (TID) grid accompanies the elevation/bathymetry grid and indicates source-data types.
- Data are available globally or by user-defined area; use is subject to GEBCO Terms of Use.
- Caveat: source resolution and quality vary spatially. A 15 arc-second output grid does not mean every cell is measured at that resolution. Use the TID grid and source-quality information; coastal and nearshore bathymetry may be especially consequential for surge/tsunami modelling.

### 3.5 Hydrology

**Copernicus GloFAS historical river discharge and related data, Version 5.0**

- Provider: Copernicus Emergency Management Service (CEMS), distributed via the Copernicus Climate Data Store / EWDS.
- Exact current product: *River discharge and related historical data from the Global Flood Awareness System (GloFAS)*.
- Catalogue: https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical
- V5.0 release date stated in catalogue: 30 July 2026.
- Coverage: global except Antarctica; V5 historical series begins 1 January 1980.
- Grid: 0.05°; daily time steps.
- Variables include river discharge, runoff water equivalent, snow depth water equivalent and soil wetness index.
- Formats: GRIB2 and NetCDF-4.
- Important distinction: intermediate data use ERA5T forcing; consolidated data use ERA5 forcing and are updated monthly with an approximately three-month delay. Use consolidated data for retrospective validation when available.
- Caveat: GloFAS is a hydrological model output, not direct measurement at every grid cell. It should not be confused with a high-resolution local hydraulic inundation model.

### 3.6 Ocean state and sea level

**Copernicus Marine GLORYS12V1 global ocean physics reanalysis**

- Provider: Copernicus Marine Service.
- Exact product: Global Ocean Physics Reanalysis (GLORYS12V1), product family GLOBAL_MULTIYEAR_PHY_001_030.
- Product page: https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description
- DOI: https://doi.org/10.48670/moi-00021
- Coverage: 1993 onwards.
- Grid: 1/12° (approximately 8 km), 50 vertical levels.
- Daily and monthly fields include temperature, salinity, currents, sea level, mixed layer depth and ice parameters.
- Caveat: daily/monthly means cannot resolve the hourly evolution of a cyclone's storm surge. Useful as background ocean state, not as a stand-alone surge hindcast.

**Storm surge modelling evidence — NOAA SLOSH**

- NOAA description/FAQ: https://vlab.noaa.gov/web/mdl/faq-storm-surge
- SLOSH is a process-specific storm surge model and useful reference for coastal basin modelling concepts.
- NOAA notes limitations: SLOSH does not model wave impacts, does not explicitly model astronomical tide, and does not model normal river flow or rain.
- This is a useful warning against treating surge as synonymous with total coastal flood water level. Tide, waves, river flow, rainfall and local drainage may need separate treatment/coupling.
- It is not proposed as an SDS dependency.

### 3.7 Tsunami event evidence

**NOAA NCEI/WDS Global Historical Tsunami Database**

- Provider: NOAA National Centers for Environmental Information / World Data Service for Geophysics.
- Official page: https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data
- DOI: https://doi.org/10.7289/V5PN93H7
- Historical documented source events from approximately 2000 BCE to present, with source-event and observed-runup records.
- Caveat: this is an event and observation catalogue, not a gridded tsunami propagation/inundation field. It is biased toward events documented in historical and instrumental records; events inferred only from geological or archaeological deposits may be absent.

## 3.8 Uploaded ERA5 test snapshot — metadata inspected

The uploaded NetCDF file was inspected directly using its HDF5/NetCDF structure. Its internal metadata confirms:

- Institution/centre: European Centre for Medium-Range Weather Forecasts (ECMWF), GRIB centre `ecmf`.
- Valid time: 2013-11-07 00:00 UTC (Unix timestamp 1383782400).
- Variables: `u` (eastward wind) and `v` (northward wind), in m s-1.
- Pressure levels: 850 hPa and 200 hPa only.
- Grid: regular latitude/longitude, 0.25° increments; 721 latitude points from 90°N to 90°S and 1,440 longitude points from 0° to 359.75°E.
- Dimensions: one valid time × two pressure levels × 721 × 1,440.
- Encoding/history records GRIB-to-NetCDF conversion using cfgrib 0.9.15.1 and ecCodes 2.48.2.

This confirms that the uploaded file is an ERA5 pressure-level wind snapshot. It is not a surface-wind, precipitation, pressure-at-sea-level or complete storm-observation dataset. It contains two atmospheric wind levels at one instant and is suitable as an initial file-ingestion/coordinate test, not by itself as a storm simulation or validation dataset. The timestamp is roughly 44 hours before NASA's reported Haiyan landfall time of 8 November 2013 20:45 UTC; this makes it a pre-landfall atmospheric snapshot, not a representation of landfall conditions.

The uploaded file remains an input artifact; no source file has been altered.

## 3.9 Acquisition shortlist for initial Haiyan data package (31 December 2026)

This section supersedes older references in this research note to GEBCO_2025: the current GEBCO release is **GEBCO_2026**.

The initial request to the data retriever is deliberately limited to manageable regional/time subsets. Do not download global multi-gigabyte files unless a regional subset cannot be obtained. Use the official dataset landing/download page rather than third-party mirrors.

**Common event window:** 5–12 November 2013 inclusive (UTC).  
**Atmospheric/rainfall regional subset:** 110°E–140°E, 0°N–25°N.  
**Coastal terrain/bathymetry focus:** 123°E–127°E, 9°N–13°N (Leyte Gulf and nearby coasts; enlarge only if a documented model domain requires it).

Priority 1 — request these first:

1. **ERA5 hourly single levels**, product `reanalysis-era5-single-levels`, reanalysis product type. Request 2013-11-05 through 2013-11-12, all 24 hours, area north=25, west=110, south=0, east=140. Variables: 10m u wind, 10m v wind, 10m wind gust, mean sea-level pressure, surface pressure, 2m temperature, 2m dewpoint temperature, total precipitation, sea-surface temperature, significant height of combined wind waves and swell, mean wave direction and mean wave period. Prefer NetCDF if the form offers it; otherwise retain GRIB. Catalogue/download form: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels . DOI 10.24381/cds.adbb2d47. If selecting every wave field makes the request too large, split wave variables into a second request.

2. **ERA5 hourly pressure levels**, product `reanalysis-era5-pressure-levels`, reanalysis product type. Same dates, hours and area. Variables: U wind, V wind, temperature, specific humidity, geopotential, vertical velocity. Pressure levels: 1000, 925, 850, 700, 500, 300, 250 and 200 hPa (if the CDS form permits); otherwise use the available levels closest to these and report them. NetCDF preferred, GRIB acceptable. Catalogue/download form: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels . DOI 10.24381/cds.bd0915c6. The previously supplied file is only one timestamp and two levels (850 and 200 hPa), so it does not replace this event subset.

3. **NASA GPM IMERG Final, half-hourly, V07**. Exact GES DISC collection: `GPM_3IMERGHH_07` (Final Run; do not select Early `HHE` or Late `HHL`). Request 2013-11-05 through 2013-11-12 and the same regional bounds if subsetting is offered. Retain the precipitationCal field and quality/uncertainty fields documented for the product. NetCDF or HDF5 preferred. Dataset page: https://disc.gsfc.nasa.gov/datasets/GPM_3IMERGHH_07/summary . NASA instructions: https://gpm.nasa.gov/node/3328 . NASA Earthdata login may be required. Half-hourly, 0.1°; retrospective Final Run. Do not use the similarly named Early/Late collections.

4. **NOAA IBTrACS v04r01 / v4.01**, NetCDF, Western Pacific basin subset if the download page offers it; otherwise download the global NetCDF file. This is a relatively small file. Dataset page and download links: https://www.ncei.noaa.gov/products/international-best-track-archive . Metadata: https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc%3AC01552 . DOI 10.25921/82ty-9e16. Preserve agency-specific wind and pressure columns; do not collapse JMA and JTWC intensity series into one value.

5. **GEBCO_2026 Grid and matching TID Grid**, user-defined regional subset 123°E–127°E, 9°N–13°N. Select the primary land/ice-surface elevation grid (not the under-ice alternative) and its matching Type Identifier grid. NetCDF preferred; GeoTIFF also acceptable. Use the official subset application https://download.gebco.net and product description https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid . GEBCO_2026 DOI 10.5285/4f68d5c7-45eb-f999-e063-7086abc036fa. Do not download the global 7 GB grid or 3.5 GB TID global file. TID is important to distinguish direct measurements from interpolated/unknown-source areas.

Priority 2 — useful follow-on data, not required before initial inspection:

6. **Copernicus DEM GLO-30**, regional land tiles covering Leyte and Samar (include neighbouring islands only if the selected model domain requires them). Product page/access guidance: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM . Select GLO-30, not EEA-10 and not global GLO-90. This is a DSM, not bare-earth terrain. Access requires a Copernicus Data Space account and eligibility/terms; if download access is awkward, defer rather than spend time on mobile.

7. **Copernicus Marine GLORYS12V1 daily ocean physics reanalysis**, product `GLOBAL_MULTIYEAR_PHY_001_030`, dataset ID `cmems_mod_glo_phy_my_0.083deg_P1D-m`. Request 2013-11-05 through 2013-11-12, regional ocean subset around 110°E–140°E, 0°N–25°N, surface/upper-ocean fields: sea surface height, eastward and northward sea-water velocity, temperature and salinity (retain the surface/upper layers; exact depth selection depends on the subset form). Product page: https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description . Data access explanation: https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/services . NetCDF. This is daily ocean reanalysis, not an hourly storm-surge hindcast.

8. **GloFAS historical v5.0** is a later hydrology dataset, not an urgent Haiyan download. If requested later, select consolidated historical data (ERA5 forcing), not intermediate ERA5T; product page: https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical . Global product is daily and modelled at 0.05°. The daily temporal resolution is insufficient to resolve the peak evolution of a storm surge or flash flood.

**Important correction on tide-gauge lead:** the PSMSL Tacloban station page reports a monthly mean record with only 35% completeness and historical station data ending in 1976. It is not a source for Haiyan's 2013 storm-surge peak and should not be requested for that purpose. A separate search for event-time high-frequency tide-gauge, pressure-sensor and surveyed high-water-mark evidence is required.

### Mobile retrieval instructions

For CDS and GES DISC, the user may need to create/sign into an account and accept dataset terms. On a phone, avoid manually selecting a large number of hourly values if the form is difficult. Use the exact catalogue entry above, select only the stated dates/area/variables, and inspect the generated request summary before submitting. If a form becomes difficult on mobile, stop and report which page/step is blocking; do not substitute a different product or download a global archive.

When sharing each result, retain the original filename and provide the file unchanged. Also report the product/version, selected dates/area/variables/levels and any warning shown by the provider. Do not rename or re-encode source data before first inspection.

## 4. Haiyan (2013) as a candidate integrated validation case

The existing V3.0.8 branch work includes Haiyan-related validation. It is a strong candidate because it can test several distinct processes and data types.

Candidate evidence:
- IBTrACS v4.01 for agency best-track positions and intensity.
- ERA5 pressure-level and single-level fields for broad atmospheric evolution.
- NASA TRMM event observations for rainfall structure on 8 November 2013.
- IMERG V07 retrospective precipitation estimates, noting their algorithmic and satellite-derived nature.
- JMA/RSMC and JTWC historical best-track reports for agency-specific intensity series.
- Joint post-event engineering survey material for coastal water levels and inundation evidence.
- Tide-gauge observations and published hindcast studies where accessible and their datum/measurement limitations are explicit.

Useful sources:
- NASA TRMM event page: https://gpm.nasa.gov/applications/weather/super-typhoon-haiyan-hits-philippines
- JTWC 2013 Annual Tropical Cyclone Report: https://www.metoc.navy.mil/jtwc/products/atcr/2013atcr.pdf
- Japan Society of Civil Engineers / PICE Haiyan survey: https://coastal.jp/english/haiyan/
- Peer-reviewed air-sea/environmental analysis: https://doi.org/10.1029/2017JD028139
- Peer-reviewed storm surge study: https://doi.org/10.1175/BAMS-D-14-00245.1

Validation should be decomposed:
1. Track position and translation.
2. Intensity evolution, preserving agency and wind averaging-period differences.
3. Broad atmospheric fields and pressure gradients.
4. Rainfall distribution and accumulation.
5. Coastal water-level change and surge.
6. Inundation footprint and duration, where adequate observations exist.

Do not use a single event to tune all model components simultaneously. Keep separate observations for calibration and independent evaluation where the available evidence permits.

## 5. Dataset harmonisation requirements

Any future import pipeline should preserve, at minimum:

- Provider, product name, product version and DOI/official identifier.
- Official catalogue URL and actual download/access endpoint.
- Retrieval date, query/subset parameters and access method.
- Licence/terms version and attribution obligations.
- Variable short name, long name, units, physical meaning and vertical reference.
- CRS, coordinate reference, grid spacing, grid registration, bounds and cell-centre/cell-edge convention.
- Time coordinate, calendar, time zone, timestamp meaning and accumulation interval.
- Missing-value encoding, land/sea masks, quality flags and uncertainty fields.
- Original file checksum and unmodified source file.
- Every transformation: subset, regrid, resample, unit conversion, interpolation, aggregation and masking.
- Software/library versions used for processing.

Do not silently:
- interpolate across missing observations;
- treat accumulated precipitation as an instantaneous rate;
- mix wind speeds with different averaging periods;
- mix vertical datums;
- conflate DSM with bare-earth DTM;
- equate ocean reanalysis sea level with storm surge;
- infer local accuracy from nominal grid spacing;
- treat multiple products sharing the same forcing or assimilated observations as independent validation.

## 6. Candidate historical validation cases

1. **Haiyan (2013):** tropical cyclone track, intensity, rainfall, storm surge and coastal inundation; strong initial priority because related branch work exists and several independent sources are available.
2. **Katrina (2005):** potential additional cyclone/surge/flood case with extensive US observations and established modelling literature. Selection and data inventory still required.
3. **Harvey (2017):** potential rainfall and inland flood case; useful to separate extreme precipitation from coastal surge.
4. **A major European river flood:** potential GloFAS/hydrology benchmark with gauge and discharge records; choose only after region and observation coverage review.
5. **A documented tsunami:** select from NOAA catalogue and geological/instrumental datasets; do not select solely because it is famous.
6. **A volcanic event:** Tambora (1815) is a useful longer causal-chain benchmark, but its climate and social consequences require uncertainty-aware, staged validation. It is not a near-term storm implementation requirement.

## 7. Open questions and decisions required

The following are recorded for later owner decisions. Research can continue without resolving them.

### Q1 — Initial V3.0.8 storm scope
Should the first integrated slice focus on tropical cyclone track/forcing and rainfall, or include coastal surge and flood coupling immediately?
**Working research assumption:** keep the physical mechanisms separate and stage validation; do not make surge/flood mandatory for the first cyclone slice without an explicit decision.

### Q2 — Primary validation event
Should Haiyan remain the primary first integrated case, given existing branch work?
**Working research assumption:** continue preparing Haiyan evidence while retaining other events as independent later validation cases.

### Q3 — Common spatial representation
What target representation should receive raster, vector, network and point observations? What is the canonical spatial reference and cell/patch identity?
**Working research assumption:** no single target resolution is approved. Preserve native source grids and provenance; defer harmonisation decisions until process requirements are known.

### Q4 — Spatial resolution policy
Should the simulator support nested/multi-resolution grids or a single chosen simulation resolution with scale-aware aggregation?
**Working research assumption:** research both; do not resample every source to the finest available grid.

### Q5 — Time coupling
How should hourly, 30-minute, daily and longer-term environmental sources couple to the simulator's integer tick and half-open interval conventions?
**Working research assumption:** preserve native timestamps and intervals in imported data; define explicit, tested aggregation/interpolation adapters later. Avoid silently smoothing extremes.

### Q6 — Physical modelling fidelity
Which hazards require internal process models, which can use calibrated reduced-order models, and which may use precomputed external event footprints?
**Working research assumption:** choose per hazard and scientific question; do not assume a universal high-fidelity solver is necessary.

### Q7 — Storm surge and coastal flood boundary
Should tide, wave setup/run-up, surge, rainfall drainage and river discharge be distinct coupled components?
**Working research assumption:** yes, they are physically distinct contributions; their eventual coupling and scope remain undecided.

### Q8 — Terrain source
Is Copernicus GLO-30 DSM acceptable for initial global terrain scenarios, or is a bare-earth terrain model required for specific flood processes?
**Working research assumption:** Copernicus DSM is a candidate for broad terrain context, not automatically suitable as flood-routing ground elevation.

### Q9 — Licensing and distribution
Which source products can be redistributed with scenario bundles, and which must be fetched by users under their own account/terms?
**Working research assumption:** do not bundle or redistribute data until each product's licence and provider terms have been checked. Record attribution and access restrictions per asset.

### Q10 — Validation independence
How should we avoid circular validation when a reanalysis or hydrological model uses related forcing/observations?
**Working research assumption:** prefer independent gauges, satellite instruments, best-track agency series, surveys and published observations where available; document shared inputs.

### Q11 — Environmental uncertainty
What uncertainty representation is required for reconstructed historical climate, hazard intensity, event frequency and spatial footprints?
**Working research assumption:** retain source uncertainty/quality information and support ensembles where uncertainty materially affects conclusions.

### Q12 — Data acquisition and storage
Should research snapshots be committed, stored as external artifacts, or fetched through reproducible scripts at run time?
**Working research assumption:** do not commit large raw scientific datasets to Git. Keep small test fixtures where licensing permits; store provenance, checksums, exact queries and reproducible acquisition instructions.

## 8. Immediate research tasks that do not depend on decisions

1. Complete exact product identifiers, DOI and variable-level inventories for the selected ERA5 single-level and pressure-level requests.
2. Produce a reproducible Haiyan data manifest: date/time windows, geographic bounds, product versions, variables and source links.
3. Compare JMA/RSMC and JTWC track/intensity conventions and define a validation table that does not mix wind averaging periods.
4. Locate independent rainfall, tide-gauge, surge and inundation observations for Haiyan, documenting quality and datum.
5. Review Copernicus DEM and GEBCO vertical references, masks and source-quality metadata.
6. Compare GloFAS historical output with available gauge/discharge observations for a candidate catchment.
7. Prepare a source-to-model variable mapping without prescribing a software API.
8. Develop a resolution/time-step compatibility matrix and identify where aggregation would destroy event peaks.
9. Create a hazard-specific validation protocol and uncertainty checklist.
10. Keep the research record separate from implementation changes; no dependencies or model parameters are approved by this note.

## 9. Official sources checked

- ECMWF/Copernicus ERA5 pressure levels: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-pressure-levels
- ECMWF/Copernicus ERA5 single levels: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels
- ECMWF ERA5 single-level Product User Guide: https://confluence.ecmwf.int/pages/viewpage.action?pageId=576394630
- NASA IMERG V07 technical documentation: https://gpm.nasa.gov/resources/documents/imerg-v07-technical-documentation
- NASA GPM data directory: https://gpm.nasa.gov/data/directory
- NOAA IBTrACS: https://www.ncei.noaa.gov/products/international-best-track-archive
- Copernicus DEM product description: https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
- GEBCO_2025: https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2025-grid
- Copernicus GloFAS historical: https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical
- Copernicus Marine GLORYS12V1: https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description
- NOAA SLOSH limitations: https://vlab.noaa.gov/web/mdl/faq-storm-surge
- NOAA historical tsunami database: https://www.ncei.noaa.gov/products/natural-hazards/tsunamis-earthquakes-volcanoes/tsunamis/global-historical-data

---
**Decision status:** no new scientific or implementation decisions approved. The questions above are explicitly open. This document records research preparation only and is not an implementation specification.


## 10. Follow-up inspection of supplied Haiyan datasets (2 January 2027)

The following source files were available in the project Library and were inspected without modifying the originals. Checksums below are SHA-256 of the supplied bytes.

| File | Verified contents | Coverage / limitation | SHA-256 |
|---|---|---|---|
| `data_stream-oper_stepType-instant_haiyan_region.nc` | ERA5 hourly `u10`, `v10`, `msl`, `sp`, `t2m`, `d2m`, `sst`; units retained | 192 hourly times, 2013-11-05 00Z to 2013-11-12 23Z; 0.25° grid, 0–25°N, 110–140°E | `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65` |
| `data_stream-wave_stepType-instant_haiyan_region.nc` | ERA5 `swh`, `mwd`, `mwp` | Same 192 hourly times and regional bounds; 0.5° grid | `d161ea0f4c0cc933466cdc0e7105f0bfe501aa4167bb16e238139429d7e0d2ae` |
| `10c60e26d23f40a18552ee80cce42ae9.nc` | ERA5 total precipitation `tp`, accumulated depth in metres | 120 hourly times, 2013-11-06 00Z to 2013-11-10 23Z; global 0.25° grid; not a complete 5–12 November request | `b62ac75bc489a881f93183f3ce33d43e9e5bb1f48f67bc952143171278171fe2` |
| `73d0e32360c7c0e64f095c2ad7b9b5a7.nc` | ERA5 pressure-level `u` and `v` at 850 and 200 hPa | One instant only: 2013-11-07 00Z; global 0.25° grid. Not a time series. | `83c25892208a28d4ddfb5b85d243300203dac2c6e52df216f07ee4b588d7b258` |
| `3B-HHR.MS.MRG.3IMERG.20131107-S000000-E002959.0000.V07B.HDF5` | NASA GPM IMERG V07B half-hourly granule, including gauge-adjusted `precipitation`, `randomError`, quality index and intermediate fields | Exactly 2013-11-07 00:00–00:30Z; one granule, not an event-wide independent evaluation set | `5f12d2ad0c8e920d1600479a8d674e03719031244e27cc76a967b94a2e272043` |

### 10.1 Preliminary atmospheric and wave diagnostics

The supplied 850/200 hPa snapshot permits a single-time vertical-shear calculation. Using the ERA5 regional minimum-MSLP cell at 2013-11-07 00Z (8.75°N, 132.75°E) as a provisional centre, the 850–200 hPa vector-shear magnitude has the following radial summaries:

| Radius from provisional centre | Mean shear | Median shear | 90th percentile |
|---|---:|---:|---:|
| 0–100 km | 10.65 m/s | 11.58 m/s | 14.72 m/s |
| 100–200 km | 12.19 m/s | 11.08 m/s | 19.39 m/s |
| 200–400 km | 13.92 m/s | 12.50 m/s | 24.40 m/s |
| 400–600 km | 13.66 m/s | 11.85 m/s | 23.16 m/s |
| 600–800 km | 14.70 m/s | 13.49 m/s | 23.49 m/s |
| 800–1,000 km | 17.93 m/s | 18.93 m/s | 25.23 m/s |

This is a diagnostic of one analysed atmospheric state, not a time-varying shear validation. The provisional centre is a regional ERA5 pressure minimum, not an agency best-track centre. It must not be treated as a calibrated storm-relative shear profile.

Across the supplied ERA5 surface subset, the maximum 10 m wind is 28.93 m/s at 2013-11-07 22Z, 11.25°N, 126.25°E. The minimum mean sea-level pressure is 971.84 hPa at 2013-11-09 22Z, 16.25°N, 110.5°E. The latter lies near the western edge of the requested regional box and should not be assumed to be the storm centre without checking the full track and domain boundaries. The supplied wave subset has maximum significant wave height 9.86 m at 2013-11-07 14Z, 11°N, 129°E. These are grid-cell extrema, not point observations or independent verification.

The IMERG granule covers only one half-hour. It cannot support held-out event-wide rainfall evaluation. The ERA5 accumulated-precipitation file covers only 6–10 November and must be interpreted using its accumulation-step semantics; it is not directly time-equivalent to a 30-minute IMERG rate/accumulation without an explicit interval conversion.

### 10.2 Remaining storm workstream A — Haiyan empirical validation

**Status: partially enabled; not yet independently validated.**

Available data now supports:
- an eight-day hourly ERA5 surface/wave environmental time series;
- one 850/200 hPa shear snapshot;
- a five-day ERA5 total-precipitation time series;
- one IMERG V07B half-hourly rainfall granule.

Still required:
1. ERA5 pressure-level winds at a time cadence covering the event (hourly preferred), at minimum 850 and 200 hPa, for 5–12 November 2013 and the same regional bounds. Additional levels 925, 700, 500, 300 and 250 hPa are desirable for profile and stability diagnostics.
2. Further IMERG Final V07 half-hourly granules spanning the event window and the same spatial domain. Preserve quality and random-error fields.
3. A verified IBTrACS/JTWC/JMA track time series to replace the provisional pressure-minimum centre and to align every environmental field to a consistent storm-relative coordinate.
4. A predeclared calibration/evaluation split. Do not tune and score against the same IMERG granule.

Do not label the current one-snapshot shear or one-granule rainfall comparison as empirical storm validation.

### 10.3 Remaining storm workstream B — independent second-storm validation

**Status: not yet started as a data-backed validation.**

Retain a second western-Pacific tropical cyclone as the first candidate so the existing track/shear/rainfall pipeline can be tested without changing basin conventions. Mangkhut (2018) is a candidate, not an approved case. Before implementation, inventory IBTrACS agency tracks, ERA5 hourly pressure-level and single-level fields, IMERG Final V07 rainfall, and any independent rainfall or coastal observations. The event must have a complete, reproducible dataset manifest and must not reuse Haiyan-derived tuning parameters as if they were independent.

### 10.4 Remaining storm workstream C — rainfall, river discharge and observed flooding

**Status: process coupling and independent validation remain open.**

The current runtime supports explicit reach-outflow schedules and controlled water accounting. The supplied Haiyan files do not provide observed river discharge, gauge stage, or a georeferenced observed inundation footprint/depth series. ERA5 rainfall and a DSM alone cannot validate river hydraulics.

Required evidence before claiming event-driven flood validation:
1. A catchment-specific observed discharge or stage series with station location, datum, sampling interval, rating-curve provenance and quality flags.
2. A documented river network and catchment boundary aligned to the terrain domain.
3. Independent observed flood extent/depth or high-water marks with acquisition time and vertical datum.
4. A clear separation of rainfall-runoff, river routing, coastal surge, tide and wave contributions. GloFAS can be used as a model comparison, but not as independent observed discharge.
5. A water-balance report that distinguishes forcing uncertainty, routing losses/storage and boundary fluxes.

Do not infer calibrated discharge from rainfall totals, nor claim flood-depth/extent validation from the existing controlled runoff/floodplain accounting test.

### 10.5 Execution order

1. Complete Haiyan pressure-level time-series and IMERG event-window coverage, then run the time-aligned independent evaluation.
2. Prepare the Mangkhut candidate manifest and run it through the unchanged storm pipeline as a transferability test.
3. Build the discharge/flood observation manifest for a selected Haiyan catchment; only then decide whether the current reduced-order reach coupling is sufficient or requires additional hydraulics.

**Current decision:** no model parameters, rainfall-response coefficients, hydraulic defaults or storm-case acceptance thresholds are approved by this update. The results above are dataset inspection and preliminary diagnostics only.


## 11. Independent storm and flood-observation source review (2 January 2027)

### 11.1 Mangkhut (2018) — candidate strengthened

Mangkhut is a suitable second western-Pacific transferability case. The IBTrACS v04r01 storm record identifies storm `2018250N12170`, with best-track coverage from 2018-09-06 12Z through 2018-09-17 18Z; the record reports a peak of 155 kt and 896 hPa at 2018-09-12 06Z, and landfalls on 14 and 16 September. See the [IBTrACS storm record](https://www.ncics.org/ibtracs/index.php?name=v04r01-2018250N12170) and the [JTWC 2018 Annual Tropical Cyclone Report](https://www.metoc.navy.mil/jtwc/products/atcr/2018atcr.pdf).

NASA's GPM mission documented Mangkhut overpasses on 11 and 13 September 2018, including precipitation-radar observations, and NASA's IMERG event analysis covers 11–17 September. Sources: [NASA GPM overpass analysis](https://gpm.nasa.gov/applications/weather/gpm-observes-dangerous-super-typhoon-heading-toward-philippines) and [NASA IMERG storm-total analysis](https://gpm.nasa.gov/applications/weather/gpm-imerg-adds-heavy-rainfall-typhoon-mangkhut). A peer-reviewed study also identifies JTWC, JMA and CMA best-track sources and CCMP Version 2 surface winds as candidate comparison datasets: [Zhang et al. (2022)](https://doi.org/10.1029/2022JC018432).

Acquisition request to prepare: IBTrACS v04r01 full track; ERA5 hourly pressure-level and single-level fields for 2018-09-06 through 2018-09-18; IMERG Final V07 half-hourly precipitation for at least 2018-09-11 through 2018-09-17; and available independent gauge/radar rainfall. Spatial subset must follow the track from the western Pacific through the Philippines to southern China (initial envelope 0–30°N, 105–175°E; refine after track inspection). Keep agency wind series separate and document differing averaging periods. Mangkhut remains a candidate until data completeness and independent observations are checked.

### 11.2 Haiyan observed coastal inundation evidence

The flood-validation evidence search identified a useful coastal-water-level dataset class that was not explicit in the initial file inventory: the JSCE/PICE and related post-event field surveys. A peer-reviewed NHESS paper reports field measurements and a detailed inundation map for Tacloban and surrounding areas, with survey-point data appended to the publication. It describes observed inundation and run-up heights across Leyte and Samar and distinguishes wave-dominated and surge-dominated locations. Source: [Mas et al. (2015), Natural Hazards and Earth System Sciences](https://nhess.copernicus.org/articles/15/805/2015/nhess-15-805-2015.html). A separate 2024 study compares mapped inundation limits with the JSCE/PICE survey and highlights the omission of compound flooding in its own model: [Zerrudo and Arruejo (2024)](https://www.sciencedirect.com/science/article/pii/S2225603224000559).

These survey points can support a coastal surge/run-up/inundation comparison after coordinates, vertical datum, measurement type, survey uncertainty and time interpretation are recovered. They are not river-discharge observations and must not be used as a substitute for catchment runoff validation.

### 11.3 Potential observed streamflow source

The Philippines Department of Public Works and Highways (DPWH) states that historical streamflow data available from the department can be accessed through its [public streamflow station portal](https://apps.dpwh.gov.ph/streams_public/station_public.aspx); the associated [Leyte Province FOI response](https://www.foi.gov.ph/agencies/dpwh/historical-streamflow-river-discharge-in-leyte-province/) directs requesters to that portal. This is a promising lead, not proof that suitable 2013 hourly/daily discharge data exists for a Haiyan-affected catchment.

Next step is to inventory station coordinates, river/catchment, record period, temporal resolution, units, rating-curve/datum metadata and missingness. Only stations with a verified record overlapping the event and a defensible catchment connection should be considered for calibration or validation. If records are unavailable or too coarse, report that limitation rather than substitute modelled GloFAS discharge as observed truth.

### 11.4 Updated status of the three workstreams

- **Haiyan atmospheric/rainfall validation:** partially enabled by supplied ERA5 surface/wave/precipitation files, but blocked from time-varying shear and independent event-wide rainfall evaluation by missing pressure-level time series and additional IMERG granules.
- **Second storm:** Mangkhut now has a documented source inventory and event window; no raw event dataset has yet been acquired or run through the simulator.
- **Discharge/flood validation:** coastal high-water/inundation survey evidence is identifiable; observed river discharge remains unverified. DPWH streamflow portal is the next source to inspect. Coastal surge/run-up and riverine rainfall flooding must remain separate validation targets.


### 11.5 DPWH streamflow portal — interpretation caveat

The DPWH Manual on Streamflow explains that many national stations are non-recording stations equipped with staff gauges read regularly three times daily; discharge is derived from stage using a rating relation, and the StreaMS system exposes station metadata, daily discharge and discharge measurements. See the [DPWH Manual on Streamflow](https://www.dpwh.gov.ph/dpwh/sites/default/files/issuances/DO_023_s2017.pdf) and the [DPWH StreaMS system description](https://www.dpwh.gov.ph/dpwh/sites/default/files/issuances/do_043_s2024.pdf). This means DPWH data may be suitable for daily catchment-response checks if the relevant station and 2013 record exist, but it should not be assumed to resolve sub-daily flood peaks. Inspect actual station records, observation times, rating-table versions and quality flags before use.

## Cross-session tracking — 2 January 2027

The outstanding storm/event implementation and scientific-validation work is tracked in open GitHub issue [#131 — Track remaining storm event, forcing and validation work](https://github.com/andy-sizer/social_dynamics_simulation/issues/131). This issue is the durable reminder for the remaining Haiyan data/evaluation, independent second-storm, observed hydrology/flood and coastal-validation work, as well as event-runner extensions not yet implemented. Keep it open until each item is completed with evidence or explicitly deferred with a reason and target. This research document remains the detailed evidence/source inventory; the event-runner architecture record remains the implementation checklist.


## 7. Implemented Haiyan data path — 2 January 2027

The following provider-specific inputs are now preserved and used by reproducible software workflows. Their implementation does not imply that all candidate products in this research catalogue are approved or that physical validation is complete.

### 7.1 ERA5 instantaneous single-level fields

The original file `experiments/haiyan_era5/input/data_stream-oper_stepType-instant_haiyan_region.nc` is preserved unchanged (23,903,121 bytes; SHA-256 `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65`). It contains 192 hourly records from 5 November 2013 00:00 UTC through 12 November 2013 23:00 UTC on a 101 × 121 grid, with u10, v10, msl, sp, t2m, d2m and sst. A direct NetCDF adapter and a reproducible 97-hour package run are integrated. The source is reanalysis, not a direct observation at every grid cell.

### 7.2 ERA5 hourly total precipitation

The original `experiments/haiyan_era5/input/TotPre_Haiyan_compact.nc` is also preserved unchanged (2,230,639 bytes; SHA-256 `4ad0219a95eb1a872f129696b3c035ac38ff1cf27a60e858b26a80a9da37bbe5`). It contains 120 hourly `tp` records from 2013-11-06 00:00 through 2013-11-10 23:00 UTC on a 101 × 121 geographic grid, in metres. Its preserved GRIB metadata identifies parameter 228, HRES atmospheric stream `oper`, `stepType=accum`, `stepUnits=1` (hours) and `dataType=fc`. The compact NetCDF omits forecast-reference time/step coordinates, so the source stream is an explicit caller input rather than inferred.

For this product, each hourly accumulation at valid time T represents the preceding one-hour period (T−1 hour, T]. The V3 adapter selects the exact interval-end valid time for each half-open model interval; it does not difference adjacent records or treat the values as cumulative-from-initialisation totals. Metres are converted to millimetres. Source checksum, product, stream, temporal convention and remapping provenance are retained in generated rainfall layers.

V3.0.11 adds source-grid hourly diagnostics using spherical cell areas inferred from the regular coordinate centres: area-weighted mean depth, approximate integrated volume, peak cell and location, wet-area fraction, precipitation-weighted spherical centroid and centroid displacement. These are descriptive source-grid diagnostics. Nearest-neighbour remapping to the model grid is not mass-conservative, and precipitation-centroid movement is not a cyclone track.

### 7.3 NOAA IBTrACS track adapter

The V3.0.10 adapter reads the curated Haiyan agency-specific IBTrACS series and projects bounded/interpolated track positions to an explicitly supplied projected World grid. It preserves source/agency identity and transformation provenance and can construct a storm plan from caller-supplied initial conditions and lifecycle transitions. This is a geographic best-track adapter, not a wind-field or rainfall reconstruction.

### 7.4 Evidence still required

- Independent precipitation evidence, including event-wide GPM IMERG Final-run data and/or other suitable observations, with exact product/run/version and quality metadata.
- Pressure-level wind series and a carefully defined storm-relative shear diagnostic before any shear-asymmetry physical model is treated as empirically supported.
- Independent second-storm out-of-sample data.
- Observed discharge/stage and inundation evidence for hydrological/flood validation.
- Separate coastal surge, tide, wave and nearshore inundation evidence.

Software adapter tests and synthetic mass-balance smoke tests establish reproducibility and plumbing only. They do not replace independent physical validation.


## 12. Independent Haiyan rainfall and DPWH hydrology evidence review — 2 January 2027

This review adds two evidence leads to the Haiyan validation inventory: historical Philippine station-rainfall observations reported by the German Weather Service (DWD) from WMO data, and the Philippine Department of Public Works and Highways (DPWH) public StreaMS streamflow system. The source review does not imply that raw station records have been acquired or that a suitable 2013 river gauge has been found.

### 12.1 Independent station-rainfall observations

The DWD retrospective report *Super typhoon HAIYAN crossed the Philippines with high intensity in November 2013* reproduces WMO station precipitation totals and explicitly identifies the source as WMO. Its table of 24-hour totals includes:

| Station | 24-hour precipitation | Reported accumulation end |
|---|---:|---|
| Surigao | 253 mm | 8 Nov 2013, 06 UTC |
| Maasin | 163 mm | 8 Nov 2013, 06 UTC |
| Butuan | 66.6 mm | 8 Nov 2013, 06 UTC |
| Masbate | 50 mm | 8 Nov 2013, 06 UTC |
| Roxas | 94 mm | 9 Nov 2013, 00 UTC |
| Calapan | 201 mm | 9 Nov 2013, 06 UTC |

The same report includes 6-hour station totals for 8 November 2013 06–12 UTC and two daily station-map snapshots. These provide an independent observational comparison target for the ERA5 precipitation and IMERG products already present in the project inventory. The DWD report is a secondary publication of WMO-sourced station values, not the original station archive.

**Source:** DWD, Haeseler and Lefebvre, updated 13 December 2013, [official report PDF](https://www.dwd.de/EN/ourservices/specialevents/storms/20131213_taifun_haiyan_philippinen_en.pdf?__blob=publicationFile&v=3), precipitation table and maps (PDF pages 5–6).

**Interpretation and limitations:**
- The DWD table provides station names, daily totals and accumulation end times, but the reproduced table does not provide station coordinates, gauge IDs, instrument metadata or quality flags.
- Do not infer that the 24-hour totals are calendar-day accumulations; align each value using its stated ending time and confirm the original WMO observation convention before calculating a model comparison.
- The Maasin observation is geographically relevant to Leyte, but it cannot yet be treated as a precisely geolocated validation point without station metadata.
- The reported 6-hour values are a promising higher-temporal-resolution comparison, but station identities and exact observation intervals must be recovered from the original WMO/PAGASA records or source maps before quantitative use.
- These observations can support point-scale rainfall comparison; they do not independently validate river discharge, catchment runoff, flood depth or inundation.

**Status:** independent rainfall evidence identified; raw observations and station metadata not yet acquired. The DWD/WMO report is sufficient to add a provisional, clearly qualified reference table, not to claim a completed rainfall validation.

A further station-metadata review materially improves the Maasin lead. Villafuerte et al. (2021), *ClimDatPh: an Online Platform for Philippine Climate Data Acquisition* (Philippine Journal of Science 150(1)), lists PAGASA synoptic station **Maasin (WMO index 98648)** at **10.13900°N, 124.86040°E**, elevation 72 m, with records from 18 July 1972 onward (with a documented gap from 1 October 1976 to 31 December 1977). This is a strong candidate metadata match for the DWD/WMO “Maasin” rainfall entry, but the identity and exact observation convention should still be confirmed against PAGASA's original event record before using it as a scored point observation. The published station coordinates allow a provisional spatial comparison to be prepared without inventing a location.

The same station inventory lists **Tacloban (WMO index 98550)** at 11.22555°N, 125.02500°E, elevation 2.7 m, with the historical site record ending in November 2013; the station was relocated after Yolanda to 11.24348°N, 125.00784°E, reopening in August 2014. This discontinuity is important: pre- and post-event Tacloban records must not be concatenated as though they were one unchanged sensor location. The IRIDeS fact-finding report separately states that the Tacloban and Guiuan observation equipment was destroyed by wind and/or storm-surge inundation and recordings stopped around the peak, potentially missing peak wind and pressure. Treat any Tacloban event-time series as right-censored near the event peak unless the raw record demonstrates otherwise.

The ClimDatPh paper describes rainfall observations as generally six-hourly at main standard times, while noting that some stations (for example, international airports) observe more frequently and that sub-daily data requests depend on availability. This makes exact temporal resolution a request-level property; do not assume hourly Maasin rainfall simply because hourly ERA5 fields are available.

PAGASA's current official [Climatological Data page](https://www.pagasa.dost.gov.ph/climate/climate-data) states that raw climatological data are supplied in Excel through a formal request process. It provides a researcher request route (CADS-02A), requiring institutional/research documentation and terms of use, and gives the Climatology and Agrometeorology Division contact. This is the appropriate acquisition route for original Maasin/Tacloban rainfall records and station metadata; publicly displayed climatological normals/extremes are not substitutes for the raw November 2013 series.

Additional sources:
- Villafuerte et al. (2021), [ClimDatPh station inventory and data-request description](https://philjournalsci.dost.gov.ph/102-vol-150-no-1-february-2021/1279-climdatph-an-online-platform-for-philippine-climate-data-acquisition).
- PAGASA, [Climatological Data and raw-data request procedure](https://www.pagasa.dost.gov.ph/climate/climate-data).
- IRIDeS, [Second Report: Fact-finding missions on Typhoon Haiyan](https://irides.tohoku.ac.jp/media/files/IRIDeS_Report_Haiyan_20140527.pdf), ground-observation discussion and station equipment failure.


### 12.2 DPWH StreaMS: public station and daily-discharge system

DPWH's official *Manual on Streamflow, 2024 Edition* (Department Order No. 43, Series of 2024) documents the StreaMS public system and its underlying hydrometric practices.

The manual states that the public Station List describes non-recording gaging stations using station code, delineated area, years of record, location, region and parent major river basin. The system documentation describes retrieval of daily-discharge tables for a selected station and year where historical records have been digitised and published. It also describes station metadata, discharge measurements, rating tables and flow-duration information.

Official sources:
- [DPWH Manual on Streamflow, 2024 Edition (PDF)](https://www.dpwh.gov.ph/dpwh/sites/default/files/issuances/do_043_s2024.pdf), particularly the StreaMS Station List and public daily-discharge retrieval sections.
- [DPWH public StreaMS station portal](https://apps.dpwh.gov.ph/streams_public/station_public.aspx).
- [DPWH FOI response concerning historical streamflow in Leyte Province, 25 February 2026](https://www.foi.gov.ph/agencies/dpwh/historical-streamflow-river-discharge-in-leyte-province/), which directs the requester to the public portal and does not itself supply the requested station records.

The manual also records an important temporal-resolution constraint: the common non-recording station uses a staff gauge read by a gagekeeper three times daily, preferably at 08:00, 12:00 and 17:00; additional readings may be made hourly during rapidly changing stage when safe. The public daily-discharge series is a derived product, not automatically a sub-daily hydrograph. A daily value cannot resolve the timing or magnitude of a short-lived flood peak.

Discharge is derived from stage using a station rating relation. The manual notes that rating curves may require extrapolation beyond the range of measured discharges, especially at high flood stages; such extrapolation is subject to error. It also requires rating checks during and after major floods and recognises that channel/control changes can shift the stage-discharge relation. For a Haiyan-era record, the rating-table version and its validity across the event are therefore essential metadata, not optional administrative detail.

**Critical evidence distinction:** a public station listing or daily-discharge table does not establish that a suitable station has a continuous 2013 record, that its catchment was affected by Haiyan, or that the discharge estimate is reliable at flood stage. The portal may show only digitised/published years. Absence of a displayed record may mean no station, no record for that year, or no digitised/published data; it must not be interpreted as proof that no historical observations ever existed.

### 12.3 Required DPWH station-screening protocol

For each potentially relevant Leyte/Samar station, record:

1. Station name and unique station code.
2. Coordinates and coordinate reference, river name, parent basin and delineated drainage area.
3. Years of record and explicit availability of 2013 observations.
4. Raw gage-height observation times and daily-discharge coverage, including missing days.
5. Whether the displayed discharge is measured, rating-derived, interpolated or otherwise processed.
6. Rating-curve/table version and effective dates; measured discharge points supporting the curve.
7. Whether the rating curve was checked or revised after the November 2013 flood, and whether the peak stage lies within the measured calibration range.
8. Stage datum, gauge-zero reference, units, quality flags and any station relocation or channel-control change.
9. Upstream catchment connection to the selected terrain/world domain and whether the station is upstream or downstream of major tributaries or coastal/tidal influence.

Do not infer coordinates from a station name or assume that the portal's station location is the river reach's hydraulic reference point. Do not use daily mean discharge as a substitute for event-peak discharge where the model question concerns sub-daily flood timing or maximum stage.

### 12.4 Updated evidence status and next sequence

- **Haiyan rainfall:** independent WMO-sourced station totals have been located in the DWD report. The Maasin 163 mm/24 h value is a promising Leyte-region reference, but station coordinates, original observation metadata and exact interval convention remain to be recovered. No quantitative model score is claimed.
- **Haiyan river discharge:** DPWH's public StreaMS system and its data structure are confirmed from official documentation. The existence of a suitable Leyte/Samar 2013 gauge record remains unverified; no station-level discharge file has been acquired.
- **Haiyan coastal inundation:** the JSCE/PICE field-survey evidence remains a separate coastal water-level/run-up/inundation validation stream. It must not be conflated with river discharge.
- **Next data step:** inspect the DPWH public station list for Leyte and Samar, record candidate station metadata and available years, then determine whether any 2013 record exists. If a candidate is present, inspect the actual daily series and rating metadata before selecting a catchment. In parallel, seek original PAGASA/WMO station-rainfall metadata for Maasin and other relevant stations.

No model parameters, rainfall-response coefficients, routing defaults, discharge thresholds or acceptance criteria are approved by this evidence review. The simulator's existing prescribed event and forcing representations remain unchanged.


### 12.5 Historical and current Leyte river-gauge leads

A further historical source narrows the river-station search. A JICA national water-resources master-plan database report includes a historic streamflow-gauge station inventory. Its Figure K-20 lists **Daguitan River**, station ID 17, in the Daguitan–Macabug basin, Region VIII, at Poblacion, Burauen, Leyte. The same report explains that the database contained station metadata and daily mean discharge/gauge-height series; the source compilation drew on BRS, NPC and NWRB materials, with some historical discharge data encoded from published and photocopied records. This establishes a documented historic gauge-station lead at Daguitan, not that its record includes November 2013 or that the station remained operational then.

Source: JICA, *The Study on the National Water Resources Management Master Plan in the Republic of the Philippines*, database appendix, [Part K PDF](https://openjicareport.jica.go.jp/pdf/11462785_08.pdf), Figure K-20 and streamflow database description (PDF pages K-7 and K-44).

A separate current sensor inventory on the Department of Science and Technology Advanced Science and Technology Institute (DOST-ASTI) PhilSensors portal lists **DAGUITAN BRIDGE, BURAUEN** and **DAGUITAN BRIDGE, DULAG** as water-level monitoring locations. It also lists the **NIA DAM, DISTRICT 6, DAGUITAN RIVER, BURAUEN** as a rainfall sensor location, alongside other Leyte sensors. These entries are useful for identifying present-day monitoring infrastructure and potential future event validation sites. The portal's public station list does not, in the retrieved view, establish installation dates or expose a verified November 2013 time series; do not use these modern sensor records as Haiyan observations without checking their actual deployment and archive.

Sources: [DOST-ASTI PhilSensors data portal](https://philsensors.asti.dost.gov.ph/site/data); indexed station listing includes the named Daguitan locations.

**Updated station search priority:**
1. Check the DPWH StreaMS public station list for the historical Daguitan station and its current station code/record years.
2. Specifically inspect whether the historic Daguitan gauge has daily discharge or stage records for 2013, and whether the station survived/was relocated or had a changed rating relation.
3. Check the DPWH/NWRB archive for the original BRS/NWRB Daguitan daily series if the modern portal does not expose the historic period.
4. Use the DOST-ASTI Daguitan Bridge water-level stations only for periods confirmed by their own deployment metadata; they may support a separate contemporary flood-event validation case.
5. Keep riverine validation separate from the coastal storm-surge/run-up survey points and from rainfall-station validation.

This is a more specific and defensible search target than an unbounded request for all Leyte streamflow data, but no 2013 discharge record has yet been verified or acquired.


### 12.6 DPWH 2004 hydrological inventory — Daguitan station identified, but record ends before Haiyan

The 2004 DPWH/JICA *Study on the Flood Control Project Implementation System for Principal Rivers in the Philippines* provides a much more precise historical station record than the earlier broad JICA database listing.

Its Annex 3, station 554, identifies:
- **DPWH/BRS station number:** `08SW105245PW016`
- **Location:** (Poblacion) Cagampang, Burauen, Leyte
- **River:** Daguitan
- **Water Resources Region:** VIII
- **Reported drainage area:** 135 km²
- **Coordinates:** 10°58′00″ N, 124°53′40″ E
- **Elevation:** 24.4 m (BM#2 datum notation in source)
- **Established:** September 1957
- **Published record:** October 1957–1998
- **Encoded record:** 1957–1998
- **Unpublished raw data shown in inventory:** 1999–2002
- **Documented gaps:** 1976–1982 (six years)
- **Status in the 2004 inventory:** Operational
- **Observation remarks:** three readings per day.

The same report's Region VIII basin table lists Daguitan–Marabang basin code 08266, basin area 266 km² and one operational gauge in the 2004 inventory. The station's 135 km² drainage area is not the same as the whole basin area; do not substitute one for the other.

**Critical finding:** the 2004 DPWH inventory documents Daguitan station records only through 2002 (published/encoded) and raw data through 2002. It therefore does **not** establish the existence of a 2013 record. The station was labelled operational in 2004, but that historical status cannot be projected forward to November 2013. The 2013 event remains unverified unless a later DPWH/NWRB record, successor station, or original field archive is found.

Source: JICA/DPWH, *The Study on Flood Control Project Implementation System for Principal Rivers in the Philippines*, Supporting Report, September 2004, Annex 3, station 554 and its data-availability table; [official JICA report PDF](https://openjicareport.jica.go.jp/pdf/11775681_01.pdf), pages A-51–A-52. The companion Annex 4 lists Daguitan–Marabang basin code 08266 and one operational station in Region VIII.

**Search disposition:** the DPWH StreaMS query should now use the exact station number `08SW105245PW016`, its river/location, and any successor code/relocation history. Request records for 2003–2013 explicitly, including raw stage readings, daily discharge, rating-table versions and post-flood checks. If the record terminates in 2002, do not use this station for Haiyan discharge validation; instead select a different catchment/station with verified 2013 observations or defer river-discharge validation for this event.

This materially narrows the data gap: a real historical Daguitan gauge is confirmed, but the currently documented archive stops eleven years before Haiyan.
