# Haiyan ERA5 multi-hour experiment

This directory contains the reproducible data input for the bounded 97-hour
ERA5 instantaneous meteorological forcing experiment.

## Input

- `input/data_stream-oper_stepType-instant_haiyan_region.nc`: original
  ECMWF ERA5 NetCDF subset, preserved unchanged.
- SHA-256:
  `9d1f7ca153e1dc782e60cbe1d30b0543ced7447ccbbf0bd48c58bc8b811e4a65`.
- Size: 23,903,121 bytes.
- Coverage: 192 hourly records, 5 November 2013 00:00 UTC through
  12 November 2013 23:00 UTC.
- Variables: u10, v10, msl, sp, t2m, d2m and sst.

The Python ERA5 adapter reads this NetCDF directly. A prepared NPZ remains
supported for compatibility, but is not required to reproduce this experiment.

## Run

From the repository root, install the optional ERA5 dependencies and run:

```bash
python -m pip install -e "implementations/python[era5]"
python implementations/python/scripts/run_haiyan_era5_multihour_experiment.py \
  --netcdf experiments/haiyan_era5/input/data_stream-oper_stepType-instant_haiyan_region.nc \
  --output /tmp/haiyan_era5_multihour_hourly.csv
```

The default run uses 97 hourly observations from 6 November 2013 00:00 UTC
through 10 November 2013 00:00 UTC inclusive.

Dataset 1 contains no precipitation. The experiment does not infer rainfall,
runoff or flooding from instantaneous meteorological fields.


## Total precipitation forcing

The separate input `input/TotPre_Haiyan_compact.nc` is the ERA5 total-precipitation (`tp`) forecast-accumulation subset. It contains 120 hourly valid-time records from 2013-11-06 00:00 through 2013-11-10 23:00 UTC on a 101 × 121 regular latitude/longitude grid. The preserved file is 2,230,639 bytes; SHA-256 `4ad0219a95eb1a872f129696b3c035ac38ff1cf27a60e858b26a80a9da37bbe5`. The source values are metres; preserved GRIB metadata identifies HRES atmospheric stream `oper`, `stepType=accum`, `stepUnits=1` (hours), `dataType=fc`, and parameter 228.

The adapter interprets each value at valid time T as the preceding one-hour accumulation, and maps it to model interval [T−1h, T). It does not difference successive records or sum cumulative forecast totals. The source stream is supplied explicitly because the compact file omits the forecast-reference time and step coordinates.

Run the 97-hour environmental forcing integration smoke test and export source-grid diagnostics:

```bash
python -m pip install -e "implementations/python[era5,test]"
python implementations/python/scripts/run_haiyan_era5_precipitation_forcing.py \
  --netcdf experiments/haiyan_era5/input/TotPre_Haiyan_compact.nc \
  --output /tmp/haiyan_era5_precipitation_forcing.json \
  --diagnostics-output /tmp/haiyan_era5_precipitation_hourly_diagnostics.csv
```

The CSV contains area-weighted source-grid hourly rainfall, approximate spherical cell-area-integrated precipitation volume, peak cell and location, wet-area fraction, precipitation-weighted centroid and centroid displacement. These are source-grid diagnostics; the model-grid nearest-neighbour mapping remains non-conservative. The flat-world/zero-storage runtime exercise validates interval ingestion and water-balance plumbing only, not catchment runoff routing, river discharge or flood inundation.

The original NetCDF input is preserved unchanged. The adapter does not modify or duplicate it.
