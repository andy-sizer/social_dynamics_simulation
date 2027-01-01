from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pytest
from pyproj import Transformer

from social_dynamics_simulation.environment.observations.era5 import read_era5_npz
from social_dynamics_simulation.experiments.era5_multihour_run import (
    ERA5MultiHourPlan,
    run_era5_multihour_experiment,
)
from social_dynamics_simulation.geography.world import GridSpec


def _dataset(tmp_path):
    path = tmp_path / "era5.npz"
    times = np.asarray([1383609600, 1383613200, 1383616800], dtype=np.int64)
    shape = (3, 2, 2)
    np.savez_compressed(
        path,
        time_unix_seconds=times,
        latitude_degrees_north=np.asarray([10.25, 10.0]),
        longitude_degrees_east=np.asarray([128.75, 129.0]),
        u10=np.full(shape, 3.0, dtype=np.float32),
        v10=np.full(shape, 4.0, dtype=np.float32),
        msl=np.asarray([98000.0, 97900.0, 97800.0], dtype=np.float32)[
            :, None, None
        ] * np.ones(shape, dtype=np.float32),
        sp=np.full(shape, 100000.0, dtype=np.float32),
        t2m=np.asarray([300.0, 301.0, 302.0], dtype=np.float32)[
            :, None, None
        ] * np.ones(shape, dtype=np.float32),
        d2m=np.full(shape, 295.0, dtype=np.float32),
        sst=np.full(shape, 302.0, dtype=np.float32),
    )
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "derived_sha256": digest,
                "source_sha256": "a" * 64,
                "provider": "ECMWF ERA5",
                "stream": "oper",
                "step_type": "instant",
            }
        ),
        encoding="utf-8",
    )
    return read_era5_npz(path, manifest_path=manifest)


def _grid():
    transformer = Transformer.from_crs(
        "EPSG:4326", "EPSG:32652", always_xy=True
    )
    x, y = transformer.transform(129.0, 10.0)
    return GridSpec(
        rows=1,
        columns=1,
        cell_size_m=1000.0,
        origin_x_m=x - 500.0,
        origin_y_m=y - 500.0,
    )


@pytest.mark.parametrize(
    "kwargs",
    [
        {"start_index": -1, "duration_hours": 1},
        {"start_index": 0, "duration_hours": 0},
        {"start_index": 0, "duration_hours": 1, "rng_seed": -1},
        {"start_index": 0, "duration_hours": 1, "rng_seed": 1 << 128},
    ],
)
def test_plan_rejects_invalid_values(kwargs):
    with pytest.raises(ValueError):
        ERA5MultiHourPlan(**kwargs)


def test_replays_consecutive_hours_through_fixed_step_runtime(tmp_path):
    dataset = _dataset(tmp_path)
    result = run_era5_multihour_experiment(
        dataset,
        _grid(),
        model_crs="EPSG:32652",
        plan=ERA5MultiHourPlan(start_index=0, duration_hours=3),
    )

    assert len(result.frames) == 3
    assert tuple(frame.tick for frame in result.frames) == (0, 1, 2)
    assert tuple(frame.timestamp_utc for frame in result.frames) == (
        datetime(2013, 11, 5, tzinfo=timezone.utc),
        datetime(2013, 11, 5, 1, tzinfo=timezone.utc),
        datetime(2013, 11, 5, 2, tzinfo=timezone.utc),
    )
    assert tuple(
        frame.environmental_state.temperature_c.values[0][0]
        for frame in result.frames
    ) == pytest.approx((26.85, 27.85, 28.85))
    assert result.final_frame.layer("wind_speed_10m").values == ((5.0,),)
    assert result.final_frame.layer("mean_sea_level_pressure").values == ((97800.0,),)


def test_water_stores_are_preserved_without_precipitation_input(tmp_path):
    dataset = _dataset(tmp_path)
    result = run_era5_multihour_experiment(
        dataset,
        _grid(),
        model_crs="EPSG:32652",
        plan=ERA5MultiHourPlan(start_index=0, duration_hours=3),
    )

    for frame in result.frames:
        assert frame.environmental_state.soil_moisture_mm.values == ((0.0,),)
        assert frame.environmental_state.surface_water_mm.values == ((0.0,),)


def test_plan_cannot_exceed_dataset_coverage(tmp_path):
    dataset = _dataset(tmp_path)
    with pytest.raises(ValueError, match="beyond the available"):
        run_era5_multihour_experiment(
            dataset,
            _grid(),
            model_crs="EPSG:32652",
            plan=ERA5MultiHourPlan(start_index=1, duration_hours=3),
        )
