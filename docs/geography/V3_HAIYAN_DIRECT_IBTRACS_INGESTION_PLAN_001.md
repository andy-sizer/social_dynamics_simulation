# Haiyan direct IBTrACS ingestion — V3.0.8 implementation note

**Document ID:** V3-SCI-IBTRACS-001  
**Version:** 0.3  
**Status:** Direct NOAA ingestion completed; translation fields added and excerpt-tested; matched symmetric baseline calibrated in-sample; independent validation remains open  
**Date:** 30 December 2026  
**Work branch:** `v3.0.8-storm-haiyan-validation`

## 1. Official source and selected subset

NOAA/NCEI identifies IBTrACS v04r01 as the official global tropical-cyclone best-track archive and provides CSV, NetCDF and shapefile access. Its official CSV directory is:

https://www.ncei.noaa.gov/data/international-best-track-archive-for-climate-stewardship-ibtracs/v04r01/access/csv/

The directory listing inspected on 30 December 2026 reports:

- `ibtracs.WP.list.v04r01.csv`: 114,745,451 bytes, modified 29 December 2026;
- `ibtracs.ALL.list.v04r01.csv`: 333,408,068 bytes, modified 29 December 2026;
- `ibtracs.since1980.list.v04r01.csv`: 145,507,839 bytes, modified 29 December 2026.

Haiyan's IBTrACS identifier is `2013306N07162`, in the Western Pacific basin. The Western Pacific CSV is therefore the smallest official basin subset suitable for retrieving the complete selected storm record without downloading the global ALL file. It still contains many storms and is approximately 115 MB.

NOAA's documentation states that CSV files have a column-header row followed by a units row; the units row must be skipped by the parser. Missing values are blank in CSV. The v04r01 dataset is updated three times a week, so retrieval date, exact URL, file size and SHA-256 must accompany any archived subset.

## 2. Existing SDS parser contract

The current parser is:

`implementations/python/src/social_dynamics_simulation/environment/storms/ibtracs.py`

It accepts a path or text stream, skips the units row, and partitions records by storm ID, reporting agency and `TRACK_TYPE`. USA and WMO field families are kept separate. It retains source agency, track type, timestamp, coordinate source, wind averaging period, and missing intensity values. Wind knots are converted to m/s, pressure millibars to pascals, and USA radius-of-maximum-wind nautical miles to metres.

The existing fixture is an excerpt with two timepoints. It is a parser regression fixture, not a complete NOAA source ingestion.

## 3. Required direct-source procedure

1. Download the official Western Pacific CSV from the URL above in a reproducible environment.
2. Record retrieval timestamp (UTC), HTTP response metadata, exact file size and SHA-256 before processing.
3. Verify the CSV header and units row against NOAA v04r01 column documentation.
4. Extract every row whose SID is exactly `2013306N07162`, preserving the original header and units row. Do not filter by date or agency at extraction time.
5. Record the extracted subset's row count, file size and SHA-256, and retain the full original source checksum.
6. Parse the subset independently as USA and WMO series. Preserve agency names and `TRACK_TYPE`; do not collapse `MAIN` and provisional series or blend USA and WMO winds.
7. Compare every selected parsed observation with its corresponding source row, including timestamps, positions, missing values, pressure, wind and any supported wind radii.
8. Record any parser omissions or unsupported columns explicitly. Do not infer missing source values.

A workflow may download the 115 MB official basin file and create a compact storm-only artifact so that the full archive need not be committed to the repository. The subset is suitable for a controlled fixture only after provenance and licensing/redistribution conditions are checked.

## 4. Source interpretation constraints

IBTrACS is a merged archive of agency-provided best-track records. Its merged coordinates and agency-specific coordinates are not interchangeable. Wind averaging periods differ between agencies and must remain attached to the reported values. A single merged track or a single wind series must not be treated as an agency-neutral truth.

The v04r01 technical documentation and column documentation must be consulted for `TRACK_TYPE`, agency columns, missing-value handling and units. The source may contain additional observations outside nominal synoptic intervals, so the parser must not assume a fixed six-hour cadence.

## 5. Current status

The official NOAA/NCEI source and correct Western Pacific subset have been identified. The web directory listing confirms the file's published name, size and last-modified date. The actual CSV bytes have **not** yet been retrieved in this environment: direct download attempts failed. Consequently, no source checksum, storm-only subset, full-track parse, row-by-row comparison or empirical parser validation is claimed.

Next action is to add a focused, manually dispatched GitHub Actions ingestion workflow that downloads the official WP CSV, verifies the source file, extracts the Haiyan SID, runs the existing parser for both agency series and retains the compact provenance report/subset as an artifact. Before dispatch, check current queued/running jobs and use one serial run only.


## 6. Automated ingestion workflow added

A focused script and manually dispatched workflow have now been added on the storm task branch:

- `implementations/python/scripts/validate_haiyan_ibtracs_source.py` downloads no data itself; it extracts the exact SID from the supplied official WP CSV, writes a storm-only subset preserving both source header rows, parses USA and WMO series independently, and compares each parsed observation against its source row after documented unit conversions.
- `.github/workflows/v3-haiyan-ibtracs-ingestion.yml` downloads the official WP CSV, runs the comparison script, and retains the Haiyan-only subset and JSON provenance report as a 30-day artifact.

The workflow is manual-only to avoid adding an automatic large download to ordinary CI. It has been committed but **not dispatched**. At the time of the queue check, one existing V3 Collective Action H0 CI job was still in progress. In accordance with the project's serial-job rule, the ingestion workflow must wait until the current run finishes and the queue is checked again. The script/workflow have not yet been executed, so successful source parsing and row-level comparison remain unverified.


## 7. One-off automated source-ingestion trigger enabled

After the regional terrain comparison and the queued H0 run both completed, the workflow trigger was changed to permit a push-triggered run on `v3.0.8-storm-haiyan-validation`, while retaining manual dispatch for future controlled use. The trigger change is commit `d402f4a33e28c76a92addb9934e2e7ab9bb3b37c`. The first push did not yet appear in the commit-associated workflow-run query at read time; no download or parser outcome is claimed. The next branch push will cause the single controlled ingestion run. This is deliberately limited to the storm task branch and is not added to ordinary CI.


## 8. Verified direct-source ingestion

The controlled run of `.github/workflows/v3-haiyan-ibtracs-ingestion.yml` completed successfully on 30 December 2026:

- Workflow run: [52741205503](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/52741205503).
- Work-branch head at execution: `7d42187986730e12ece181c6d4a89294589bcfd7`.
- Official WP CSV size: 114,745,451 bytes.
- Full source SHA-256: `39ab172fed56358977e8c41dcdaf15496a1941efb6c41c11064ecae9a8841571`.
- Extracted Haiyan subset size: 39,951 bytes.
- Subset SHA-256: `2a1d488ef05d69a8812a953571b19e4fd70092bc4e840bb4749f0c19c6cfe524`.
- Haiyan SID: `2013306N07162`.
- USA series: 73 observations; WMO series: 75 observations. Both series retained their agency-specific MAIN records and field families. All selected parsed observations matched their corresponding source rows under the documented unit conversions and missing-value rules.
- Artifact `18237470118` contains the compact storm subset and JSON provenance report; it was uploaded successfully with 30-day retention.

The source CSV is not committed. The artifact preserves the exact subset and validation report, while the source checksum identifies the downloaded basin file. The full-source workflow run predates the later addition of the common STORM_SPEED and STORM_DIR parser fields. Those fields were subsequently added, converted to SI speed and clockwise-from-north bearing, and checked against the real Haiyan excerpt by the synthetic-source CLI smoke test; the 115 MB full-source workflow has not been repeated after that parser extension. This is ingestion/parser consistency evidence only; it is not evidence of model accuracy.

The push-triggered one-off run is complete. Manual dispatch remains available for future controlled re-ingestion; the large source download is not part of ordinary CI.

## 9. Current disposition

The earlier statements in sections 5–7 that ingestion had not executed are retained as chronological checkpoints and are superseded by section 8. The direct NOAA ingestion task is complete and its branch has been integrated into v3.0.8. Common track translation speed and bearing are now available to the model as grid velocity. The matched symmetric Haiyan/IMERG baseline has been calibrated in-sample; independent validation remains open. The next storm task is the physically driven asymmetric-rainfall implementation, subject to selection of an environmental-shear data source and scope.
