"""Provider-neutral provenance records for imported geographic layers.

These records describe source data and processing history. They do not certify
licence compatibility, data quality, geodetic correctness, or fitness for use.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class GeographicTransformation:
    """One explicit operation applied between source and canonical layer."""

    operation: str
    software: str
    software_version: str
    parameters: tuple[tuple[str, str], ...] = ()

    def __post_init__(self) -> None:
        for name, value in (
            ("operation", self.operation),
            ("software", self.software),
            ("software_version", self.software_version),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
        if not isinstance(self.parameters, tuple):
            raise ValueError("parameters must be a tuple")
        keys: set[str] = set()
        for item in self.parameters:
            if (
                not isinstance(item, tuple)
                or len(item) != 2
                or any(
                    not isinstance(value, str) or not value.strip() for value in item
                )
            ):
                raise ValueError(
                    "transformation parameters must be non-empty string pairs"
                )
            key, _ = item
            if key in keys:
                raise ValueError("transformation parameter keys must be unique")
            keys.add(key)


@dataclass(frozen=True, slots=True)
class GeographicSourceMetadata:
    """Required source identity, rights and spatial metadata for one layer."""

    source_id: str
    provider: str
    dataset: str
    product_version: str
    source_reference: str
    licence_id: str
    attribution: str
    source_checksum_sha256: str
    source_crs: str
    source_extent: tuple[float, float, float, float]
    source_resolution: tuple[float, float]
    source_nodata_encoding: str
    source_semantic: str
    representation_kind: str
    acquired_at: str
    vertical_reference_status: str
    vertical_datum: str | None = None
    transformations: tuple[GeographicTransformation, ...] = ()

    def __post_init__(self) -> None:
        for name, value in (
            ("source_id", self.source_id),
            ("provider", self.provider),
            ("dataset", self.dataset),
            ("product_version", self.product_version),
            ("source_reference", self.source_reference),
            ("licence_id", self.licence_id),
            ("attribution", self.attribution),
            ("source_crs", self.source_crs),
            ("source_nodata_encoding", self.source_nodata_encoding),
            ("source_semantic", self.source_semantic),
            ("representation_kind", self.representation_kind),
            ("vertical_reference_status", self.vertical_reference_status),
        ):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")

        if (
            not isinstance(self.source_checksum_sha256, str)
            or re.fullmatch(r"[0-9a-fA-F]{64}", self.source_checksum_sha256) is None
        ):
            raise ValueError(
                "source_checksum_sha256 must contain 64 hexadecimal characters"
            )

        if (
            not isinstance(self.source_extent, tuple)
            or len(self.source_extent) != 4
            or any(
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                for value in self.source_extent
            )
        ):
            raise ValueError("source_extent must contain four finite coordinates")
        min_x, min_y, max_x, max_y = self.source_extent
        if min_x >= max_x or min_y >= max_y:
            raise ValueError("source_extent bounds must have positive width and height")

        if (
            not isinstance(self.source_resolution, tuple)
            or len(self.source_resolution) != 2
            or any(
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or value <= 0
                for value in self.source_resolution
            )
        ):
            raise ValueError(
                "source_resolution must contain two finite positive values"
            )

        try:
            acquired = datetime.fromisoformat(self.acquired_at)
        except (TypeError, ValueError) as error:
            raise ValueError("acquired_at must be an ISO 8601 datetime") from error
        if acquired.tzinfo is None or acquired.utcoffset() is None:
            raise ValueError("acquired_at must include a timezone offset")

        if self.vertical_reference_status not in {
            "known",
            "unknown",
            "not_applicable",
        }:
            raise ValueError(
                "vertical_reference_status must be known, unknown or not_applicable"
            )
        if self.vertical_reference_status == "known":
            if (
                not isinstance(self.vertical_datum, str)
                or not self.vertical_datum.strip()
            ):
                raise ValueError("known vertical reference requires a vertical_datum")
        elif self.vertical_datum is not None:
            raise ValueError(
                "vertical_datum must be None unless vertical reference is known"
            )

        if not isinstance(self.transformations, tuple) or any(
            not isinstance(item, GeographicTransformation)
            for item in self.transformations
        ):
            raise ValueError(
                "transformations must be a tuple of GeographicTransformation values"
            )
