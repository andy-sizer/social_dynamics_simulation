"""External observation adapters for environmental validation."""

from social_dynamics_simulation.environment.observations.era5 import (
    ERA5Dataset,
    ERA5Observation,
    read_era5_npz,
)
from social_dynamics_simulation.environment.observations.imerg import (
    IMERGAreaWeightedRemapping,
    IMERGPrecipitationObservation,
    read_imerg_v07_hdf5,
)

__all__ = [
    "ERA5Dataset",
    "ERA5Observation",
    "IMERGAreaWeightedRemapping",
    "IMERGPrecipitationObservation",
    "read_era5_npz",
    "read_imerg_v07_hdf5",
]
