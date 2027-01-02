# V3 Environmental Event Dataset Catalogue 001

**Document ID:** V3-ENV-DATA-CATALOGUE-001  
**Version:** 0.1  
**Date:** 2 January 2027  
**Status:** Initial source inventory; access, licence and variable-level suitability must be checked during adapter implementation.  
**Branch:** `v3.0.8-development`

## 1. Purpose

Identify authoritative real-world datasets that can support event reconstruction, model forcing, calibration and independent validation for the initial environmental hazard families. These purposes must remain distinct:

- **Event description:** when and where an event occurred, its track, lifecycle and reported intensity.
- **Forcing:** gridded or point observations/reanalysis used to drive model processes.
- **State/context:** terrain, land cover, soils, hydrology and background climate.
- **Impact/validation:** independent observations of physical outcomes and impacts.

A source suitable for one purpose is not automatically suitable for another. Reanalysis is a model-assimilated estimate, not a direct observation; event reports are not continuous physical measurements; satellite retrievals have sensor, sampling and retrieval limitations.

## 2. Tropical cyclones and typhoons

### 2.1 Event tracks and intensity

- **NOAA NCEI International Best Track Archive for Climate Stewardship (IBTrACS):** global historical tropical cyclone position and intensity, generally at 3-hour intervals, assembled from agency best-track archives. Includes basin-specific and agency-specific fields. Primary source for event identity, track and reported intensity, not a complete wind/rainfall field. https://www.ncei.noaa.gov/products/international-best-track-archive
- **IBTrACS metadata / DOI:** https://doi.org/10.25921/82ty-9e16

Caveats: best-track practices and observing systems vary by basin and era; retain source-agency fields and uncertainty/disagreement rather than silently selecting a single value.

### 2.2 Atmospheric, rainfall and wave forcing

- **Copernicus/ECMWF ERA5:** hourly atmospheric and surface reanalysis from 1940 onward, approximately 31 km global grid; includes wind, mean sea-level pressure, precipitation and numerous surface/upper-air variables. https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels
- **ERA5 documentation and overview:** https://climatedataguide.ucar.edu/climate-data/era5-atmospheric-reanalysis

Use for broad-scale atmospheric context and forcing experiments. Resolution and parameterisation limit its ability to resolve local extreme winds, convective rainfall, coastal surge and fine-scale terrain effects. Keep wave and coastal observations distinct from river discharge/inundation evidence.

## 3. Drought

- **SPEIbase:** global monthly Standardized Precipitation-Evapotranspiration Index at 0.5° resolution, multiple accumulation periods (1–48 months), currently described as covering 1901–December 2025. https://github.com/sbegueria/SPEIbase
- **ERA5-Drought:** SPI and SPEI indices derived from ERA5, accumulation periods from 1 month to 4 years, full ERA5 climatology from 1940 onward, with quality/validation information. https://www.nature.com/articles/s41597-025-04896-y
- **ESA Climate Change Initiative Soil Moisture (CCI SM):** global daily surface soil-moisture products, 0.25° resolution; v09.2 coverage 1978-11 to 2024-12. Free access via CEDA; product guide and uncertainty documentation should be retained. https://climate.esa.int/en/projects/soil-moisture/
- **NASA SMAP L4:** global 3-hourly surface and root-zone soil moisture at approximately 9 km, with associated land-surface variables. https://developers.google.com/earth-engine/datasets/catalog/NASA_SMAP_SPL4SMGP_008

These sources represent different drought dimensions. Meteorological indices do not alone establish agricultural, hydrological or ecological drought. Soil moisture is not groundwater storage or river flow. SDS should retain accumulation window, reference climatology, variable depth, uncertainty and retrieval/model lineage.

## 4. Tornadoes and twisters

- **NOAA NCEI Storm Events Database:** U.S. event records from 1950 onward, including tornado reports, time/location, narrative and impact fields; bulk CSV access is available. https://www.ncei.noaa.gov/access/storm-events-database/
- **NOAA NCEI Event Footprint Catalog:** geospatial storm footprints, including tornado damage footprints, event metadata and narratives; supports map exploration and bulk download. https://www.ncei.noaa.gov/products/event-footprint-catalog
- **NOAA NCEI Severe Weather Data Inventory (SWDI):** U.S. severe-weather radar/report layers, including tornado signatures and mesocyclone signatures; formats include GIS and tabular downloads. https://www.ncei.noaa.gov/products/severe-weather-data-inventory

These are primarily U.S. sources; do not mistake the U.S. reporting record for global climatology. Reported start/end points and damage paths are not direct measurements of the full three-dimensional wind field. Damage ratings depend on surveyed damage indicators and exposure. Radar signatures are not confirmed tornado tracks.

## 5. Volcanic activity

- **Smithsonian Global Volcanism Program (GVP), Volcanoes of the World:** volcano and Holocene eruption catalogue; web feature service supports GeoJSON, CSV, GML, KML and Shapefile retrieval. https://volcano.si.edu/gvp_votw.cfm
- **GVP WFS service and technical information:** https://a.cf11.si.edu/database/webservices.cfm
- **NOAA NCEI Significant Volcanic Eruptions Database:** selected globally significant eruptions with location, volcano type, VEI and impact fields; not a complete catalogue of all eruptions. https://www.ncei.noaa.gov/metadata/geoportal/rest/metadata/item/gov.noaa.ngdc.mgg.hazards:G10147/html
- **NOAA VIIRS Volcanic Ash Detection and Height EDR:** satellite-derived ash-cloud height and mass-loading products with quality information; global coverage approximately every 12 hours. https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C01441
- **NOAA/CIMSS Volcanic Cloud Monitoring / VOLCAT context:** multi-platform satellite volcanic-cloud monitoring. https://volcano.ssec.wisc.edu/
- **NASA MODVOLC:** MODIS thermal anomaly observations useful for detecting volcanic thermal activity; revisit and cloud/observation constraints apply. https://modis-land.gsfc.nasa.gov/modvolc.html
- **NASA FIRMS archive:** downloadable MODIS/VIIRS active-fire and thermal-anomaly detections; detections require classification and are not by themselves a complete eruption or lava-flow record. https://firms2.modaps.eosdis.nasa.gov/download/

For lava emplacement and surface change, Sentinel-2 and other optical/SAR imagery can support before/after mapping, but cloud cover, revisit intervals and processing choices matter. Copernicus Data Space Browser: https://dataspace.copernicus.eu/browser/

GVP event catalogues describe occurrence and reported eruption characteristics; they do not supply complete time-varying ash concentration, lava thickness/temperature, pyroclastic density-current or gas concentration fields. Those require event-specific remote sensing, field observations, specialist archives or explicitly parameterised reconstruction.

## 6. Shared environmental and geographic context

For each event, forcing and impact data must be spatially registered against a documented world representation. Candidate context sources to evaluate include:

- Copernicus DEM / other documented elevation products for terrain;
- ESA WorldCover and other land-cover products for exposure/ecological context;
- SoilGrids for soil properties;
- HydroSHEDS or comparable drainage-network products for catchments and river networks;
- national hydrometric agencies and event-specific gauge archives for observed river stage/discharge;
- tide gauges, wave buoys and coastal survey products for coastal hazards.

These are candidate families, not yet approved import adapters. Their licensing, spatial resolution, temporal coverage, versioning and redistribution conditions must be audited before bundling or redistributing data.

## 7. SDS ingestion and provenance requirements

Every imported dataset should be represented with, at minimum:

1. Provider, product/dataset name, version and persistent identifier/DOI where available.
2. Source URL, retrieval date, original filename and cryptographic checksum.
3. Licence, attribution and redistribution constraints.
4. Variable names, standard names where available, units and physical meaning.
5. Spatial CRS, grid geometry, resolution, extent and coordinate conventions.
6. Time coordinate, calendar, time zone, interval semantics and temporal coverage.
7. Missing values, quality flags, uncertainty fields and known gaps.
8. Transformations: subsetting, reprojection, resampling, interpolation, unit conversion and derived variables.
9. Intended role: event description, forcing, state/context, calibration or independent validation.
10. Fitness statement and limitations for the selected research question and model scale.

No silent CRS changes, resampling, unit conversions, gap filling or quality filtering. Preserve source values and transformation lineage. Do not treat a modelled/reanalysis product as independent validation of a model using the same underlying data.

## 8. First practical acquisition targets

### 8.1 Immediate IBTrACS acquisition package

The first source snapshot to acquire is the NOAA/NCEI Western Pacific CSV:

- **File:** `ibtracs.WP.list.v04r01.csv`
- **Official directory:** https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/
- **Observed source size:** 114,745,451 bytes (directory listing dated 2026-12-29).
- **Subset:** all Western Pacific basin storms in IBTrACS v04r01, not just Haiyan.
- **Why this subset:** it includes Haiyan and provides a reusable regional track archive for typhoon handler development and selection of further historical cases.
- **Snapshot discipline:** record retrieval timestamp, source version, exact filename, byte size and SHA-256. Preserve the original source snapshot separately from any normalised or filtered derivative. Do not silently replace it when NOAA publishes an update; a later snapshot is a new dataset version.
- **Repository handling:** the uncompressed source exceeds GitHub's 100 MB per-file limit. Do not attempt to commit it as one ordinary Git file. First inspect and preserve the original download, then create a documented, loss-minimising research subset/normalised derivative (retaining agency-specific observations and missingness) and/or a compressed archive. Record the source-to-derivative transformation and checksums. If the retained source archive still exceeds repository limits, use an explicitly approved storage mechanism rather than silently splitting or truncating it.

The source catalogue identifies this as the first acquisition target. The full Western Pacific source file has **not** yet been acquired or committed. A small two-observation Haiyan excerpt is already committed under `implementations/python/tests/fixtures/ibtracs_v04r01_haiyan_excerpt.csv`; it is a parser test fixture only, not sufficient event-wide track input.

For the initial adapter, the minimum useful fields include storm identity, season, basin, name, observation timestamp, representative latitude/longitude, track type, and the agency-specific wind/pressure observations needed to preserve disagreement. Retain additional agency fields and wind-radii fields where present rather than collapsing the archive to one selected intensity series.



For an initial end-to-end data workflow, prioritise:
1. IBTrACS + ERA5 for a historical West Pacific typhoon (track plus atmospheric context).
2. ERA5-Drought or SPEIbase + ESA CCI Soil Moisture for a persistent drought case.
3. NOAA tornado event footprints + Storm Events records for a tornado case, explicitly labelled U.S.-specific.
4. GVP eruption chronology + VIIRS ash retrievals and/or MODVOLC/FIRMS thermal observations for a volcanic case.

The Haiyan datasets already inspected in this project can inform the first typhoon workflow. They must retain their known coverage limitations and must not be presented as event-wide independent validation.

## 9. Status

This is an initial source inventory, not a claim that data have been downloaded, licensing fully audited, or adapters implemented. Dataset selection must be tied to a stated scenario and scientific purpose. The import UI should expose metadata and quality limitations before accepting data into a simulation.
