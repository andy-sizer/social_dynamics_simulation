# ERA5 Haiyan Multi-Hour Environmental Forcing Experiment

**Document ID:** V3-ERA5-HAIYAN-002  
**Version:** 0.1  
**Date:** 1 January 2027  
**Status:** Original NetCDF input is committed unchanged; direct NetCDF ingestion and runner support are implemented. A clean-checkout real-data workflow has completed successfully, including the 97-hour package run. Fresh Python CI, Ruff and real-data workflow checks are running against the current PR head; approval remains gated on their completion.

## 1. Purpose

This increment moves beyond the single-hour Dataset 1 adapter probe. It replays a contiguous sequence of hourly ERA5 observations through the V3 fixed-step runtime, maps the observations onto an explicitly projected experiment grid, and publishes a coherent environmental state and meteorological layers after every hour.

The purpose is bounded integration validation. It is not an attempt to build a high-fidelity tropical-cyclone or atmospheric model.

## 2. Input and selected experiment window

The authoritative experiment input is the original ERA5 Dataset 1 NetCDF committed in the repository. The runner reads this file directly; the previously prepared NPZ archive and manifest are optional compatibility inputs only.

- Source product: ECMWF ERA5, operational instantaneous single-level fields.
- Source NetCDF identity: `data_stream-oper_stepType-instant_haiyan_region.nc`.
- Original NetCDF SHA-256: `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65`.
- Available period: 5 November 2013 00:00 UTC to 12 November 2013 23:00 UTC, hourly.
- Variables: u10, v10, msl, sp, t2m, d2m and sst.

The bounded run uses 97 consecutive observations from **6 November 2013 00:00 UTC through 10 November 2013 00:00 UTC inclusive**. This spans the main in-domain portion of the previously documented pressure-minimum continuity diagnostic.

## 3. Experiment geography and remapping

The reproducible script uses:

- Geographic experiment bounds: 122°E–134°E, 6°N–18°N.
- Projected CRS: EPSG:32652 (UTM zone 52N).
- Model cell size: 25,000 metres.
- Projected rectangular grid: 54 rows × 54 columns.
- Nearest-neighbour source-cell selection from the ERA5 0.25° grid.

The projected rectangle includes a small number of corner cells outside the nominal geographic bounds. Cells are mapped only where their centres fall within the ERA5 source coverage; source no-data is retained. Nearest-neighbour remapping is not area-conservative.

## 4. Runtime behaviour

`run_era5_multihour_experiment` registers an ERA5 forcing process with the existing V3 fixed-step scheduler. Each process activation represents one half-open hourly interval [t, t+1), and consumes exactly one timestamped ERA5 observation.

At each hour the process:

1. selects the next ERA5 observation by its validated dataset index;
2. maps the seven source fields to the experiment GridSpec;
3. converts temperature fields from Kelvin to degrees Celsius;
4. derives 10 m wind speed from u10 and v10 while retaining both components;
5. updates the canonical EnvironmentalState temperature layer; and
6. retains wind, pressure, dewpoint and sea-surface temperature as separate typed observation layers.

The forcing process validates consecutive ticks and has a deterministic replay-based state restoration path. It does not create a second clock.

## 5. Important physical boundary: no precipitation

Dataset 1 is an instantaneous meteorological product. It contains **no precipitation variable**. Consequently this experiment does not infer rainfall from wind, pressure, humidity or temperature. It does not claim to simulate rainfall, soil-water change, runoff, river flow or flooding.

The initial soil-moisture and surface-water layers are zero on mapped cells and remain unchanged during this replay. This is deliberate: the exercise validates time-indexed meteorological forcing and environmental-state updates without introducing unsupported hydrological forcing. The accumulated-precipitation Dataset 3 remains a separate future input and is not silently substituted here.

## 6. Independent real-data mapping check

A numerical mapping probe was run against the prepared Dataset 1 data using the stated UTM grid geometry and nearest-neighbour mapping. Over the 97-hour window it mapped 2,916 grid cells to source cells. These diagnostics are independent checks of the remapping geometry and should not be confused with the package-run output.

The resulting mapped-grid diagnostics were:

| Diagnostic | Result |
|---|---:|
| Mean of hourly domain-mean 2 m temperature | 27.23 °C |
| Range of hourly domain-mean 2 m temperature | 26.59–28.04 °C |
| Mean of hourly domain-mean 10 m wind speed | 9.06 m/s |
| Range of hourly domain-mean 10 m wind speed | 7.10–11.77 m/s |
| Highest mapped 10 m wind speed | 28.93 m/s at 7 Nov 2013 22:00 UTC |
| Lowest mapped mean sea-level pressure | 980.13 hPa at 7 Nov 2013 07:00 UTC |

These are diagnostics on the specified remapped experiment grid. They are not official cyclone intensity estimates or a validation of atmospheric dynamics. The mapped-grid minimum pressure differs from the full source-domain minimum because this experiment uses a geographically bounded subregion.

The package-level runner has also been executed from a clean GitHub checkout using the committed NetCDF. The real-data workflow passed at code commit `a10e61c71cbcfa0f4b2c37a3e01d25655a9e0bec `. Full Python CI passed at the same code commit: **1,636 tests passed**, package build/install, editable installation, source compilation and the V2.0.6 smoke test all passed; configured line and branch coverage were **100.00%**. Pinned Ruff 0.14.10 lint and changed-file formatting also passed. The subsequent branch-head update was documentation-only.

## 7. Reproduction

From the Python implementation directory, install the ERA5 and test extras, then run:

```bash
python -m pip install -e "implementations/python[era5]"
python implementations/python/scripts/run_haiyan_era5_multihour_experiment.py \
  --netcdf experiments/haiyan_era5/input/data_stream-oper_stepType-instant_haiyan_region.nc \
  --output /tmp/haiyan_era5_multihour_hourly.csv
```

The default window is 97 hours starting at dataset index 24. The script writes one hourly summary row containing mean temperature, mean and maximum wind speed, minimum mean sea-level pressure, and mean surface pressure.

The original NetCDF is preserved in Git at `experiments/haiyan_era5/input/data_stream-oper_stepType-instant_haiyan_region.nc` (23,903,121 bytes; expected SHA-256 `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65`). The experiment now reads this source directly through `read_era5_netcdf`; a prepared NPZ and manifest remain optional compatibility inputs, not required repository dependencies. The direct reader preserves the source file checksum in the loaded dataset and retains masked SST cells as missing values.

## 8. Reproducibility data-preservation and validation record

The original NetCDF is committed unchanged in ordinary Git history at:

`experiments/haiyan_era5/input/data_stream-oper_stepType-instant_haiyan_region.nc`

The dedicated GitHub Actions workflow completed successfully at code commit `a10e61c71cbcfa0f4b2c37a3e01d25655a9e0bec`:

- Workflow run: **53081268353**, job `replay`.
- Package run ID: `6a895594-5a98-425f-abd2-8a2c3bc11557`.
- Workflow artifact: `haiyan-era5-97-hour-replay`, artifact ID **18378456929**.

From a clean GitHub-hosted checkout, the workflow:

1. verified the exact 23,903,121-byte file size;
2. verified SHA-256 `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65`;
3. passed the direct NetCDF reader tests (11 passed), including time decoding, dimension order, missing SST values and invalid expver dimensions;
4. executed the package-level 97-hour experiment directly from the committed NetCDF;
5. validated the output contains 97 hourly rows with the expected first and last timestamps and source checksum; and
6. uploaded the hourly CSV as the workflow artifact.

The package run used the 54 × 54 projected grid at 25 km cell size, covering 6 November 2013 00:00 UTC through 10 November 2013 00:00 UTC inclusive. Dataset 1 contains no precipitation, so water stores were carried forward unchanged and no rainfall or flood response was inferred.

The full Python CI workflow passed at the same code commit:

- Workflow run: **53081268354**, test job **164371328961**.
- **1,636 tests passed**, with 23 warnings.
- Package build and distribution checks passed.
- Editable installation, source compilation and the V2.0.6 smoke test passed.
- Configured line and branch coverage both remained at **100.00%**.

Pinned Ruff 0.14.10 checks also passed:

- Workflow run: **53081268362**, Ruff job **164371328957**.
- Lint and changed-file formatting checks passed.

This confirms repository-contained real-data reproduction. Neither the prepared NPZ nor a Library copy is required. The NPZ remains a derived compatibility input only. No code changed after the validated code commit; subsequent branch-head commits updated documentation only.

## 9. Acceptance criteria

The experiment is accepted when:

- the fixed-step runtime advances through all 97 hourly observations without skipped or duplicated ticks;
- each frame timestamp matches its selected source observation;
- all seven fields map to the same experiment grid with their documented units and semantics;
- wind speed is derived from u10/v10 and does not replace the vector components;
- the temperature raster in EnvironmentalState matches the hourly t2m layer;
- water stores remain unchanged because no precipitation forcing is supplied;
- the run is deterministic for the same data, grid and plan; and
- full repository tests and pinned Ruff lint/format checks pass.

## 10. Scope closure

After this bounded integration exercise, further refinement of the Haiyan track, storm structure, atmospheric dynamics or additional storm datasets is parked unless a concrete simulator requirement justifies reopening it. The next work should move to the shared environmental data architecture and other event classes, beginning with the external-data inspection/preparation workflow and flood processes.
