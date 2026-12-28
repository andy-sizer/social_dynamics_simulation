"""Temporary compatibility checks for the proposed V3 geospatial stack.

These tests validate binary imports, raster/vector round-trips, CRS transforms,
and the versions of native libraries actually loaded at runtime.
"""

from __future__ import annotations

import warnings

import numpy as np
import geopandas as gpd
import pyogrio
import pyproj
import rasterio
import shapely
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from shapely.geometry import LineString, Point, Polygon


def test_native_geospatial_stack_reports_runtime_versions() -> None:
    assert rasterio.__gdal_version__
    assert shapely.geos_version_string
    assert pyproj.proj_version_str
    assert pyogrio.__version__
    assert pyogrio.__gdal_version__
    warnings.warn(
        "Geospatial runtime versions: "
        f"Rasterio={rasterio.__version__}, GDAL(Rasterio)={rasterio.__gdal_version__}; "
        f"Pyogrio={pyogrio.__version__}, GDAL(Pyogrio)={pyogrio.__gdal_version_string__}; "
        f"GEOS(Shapely)={shapely.geos_version_string}; PROJ={pyproj.proj_version_str}",
        stacklevel=1,
    )


def test_rasterio_geotiff_memory_round_trip() -> None:
    values = np.arange(12, dtype=np.float32).reshape((3, 4))
    transform = from_origin(500_000, 1_600_000, 30, 30)
    with MemoryFile() as memory_file:
        with memory_file.open(
            driver="GTiff",
            height=values.shape[0],
            width=values.shape[1],
            count=1,
            dtype=values.dtype,
            crs="EPSG:32649",
            transform=transform,
        ) as dataset:
            dataset.write(values, 1)
        with memory_file.open() as dataset:
            np.testing.assert_array_equal(dataset.read(1), values)
            assert dataset.crs.to_epsg() == 32649
            assert dataset.transform == transform


def test_crs_transform_uses_explicit_xy_axis_order() -> None:
    transformer = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:32649", always_xy=True)
    x, y = transformer.transform(108.2022, 16.0544)
    assert 100_000 < x < 400_000
    assert 1_700_000 < y < 1_900_000

    reverse = pyproj.Transformer.from_crs("EPSG:32649", "EPSG:4326", always_xy=True)
    lon, lat = reverse.transform(x, y)
    assert abs(lon - 108.2022) < 1e-7
    assert abs(lat - 16.0544) < 1e-7


def test_shapely_projected_geometry_operations() -> None:
    line = LineString([(0, 0), (3, 4)])
    polygon = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
    point = Point(5, 5)
    assert line.length == 5
    assert polygon.area == 100
    assert polygon.contains(point)


def test_pyogrio_geopackage_vector_round_trip(tmp_path) -> None:
    source = gpd.GeoDataFrame(
        {
            "feature_id": ["river-1", "lake-1", "site-1"],
            "feature_type": ["river", "lake", "site"],
        },
        geometry=[
            LineString([(500_000, 1_600_000), (500_100, 1_600_100)]),
            Polygon(
                [
                    (500_200, 1_600_000),
                    (500_300, 1_600_000),
                    (500_300, 1_600_100),
                    (500_200, 1_600_100),
                ]
            ),
            Point(500_250, 1_600_050),
        ],
        crs="EPSG:32649",
    )
    path = tmp_path / "features.gpkg"
    pyogrio.write_dataframe(source, path, layer="features", driver="GPKG")
    restored = pyogrio.read_dataframe(path, layer="features")

    assert restored["feature_id"].tolist() == ["river-1", "lake-1", "site-1"]
    assert restored.crs.to_epsg() == 32649
    assert restored.geometry.geom_type.tolist() == ["LineString", "Polygon", "Point"]
    assert restored.geometry.iloc[0].length > 0
