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
