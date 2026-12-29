"""Portable scheduler contract canonical-owner and compatibility tests.

The imports intentionally exercise both the canonical package and legacy facade.
"""

# ruff: noqa: I001

import pytest

from scheduler_switch_compatibility import (
    SwitchCompatibilityMatrix as LegacySwitchCompatibilityMatrix,
)
from scheduler_transfer import (
    SchedulerTransferProfile as LegacySchedulerTransferProfile,
)
from portable_scheduler_contracts import (
    PORTABLE_EVENT_REF_SCHEMA_VERSION as LegacySchema,
    PortableEventRef as LegacyPortableEventRef,
    RECURRING_PROCESS_PROTOCOL_VERSION as LegacyProcessProtocolVersion,
)
from social_dynamics_simulation.core.process_contracts import (
    RECURRING_PROCESS_PROTOCOL_VERSION,
)
from social_dynamics_simulation.scheduling.compatibility import (
    SwitchCompatibilityMatrix,
)
from social_dynamics_simulation.scheduling.contracts import (
    PORTABLE_EVENT_REF_SCHEMA_VERSION,
    PortableEventRef,
)
from social_dynamics_simulation.scheduling.transfer import SchedulerTransferProfile


def test_legacy_scheduler_facade_reexports_canonical_contracts():
    assert LegacyPortableEventRef is PortableEventRef
    assert LegacySchema == PORTABLE_EVENT_REF_SCHEMA_VERSION
    assert LegacyProcessProtocolVersion == RECURRING_PROCESS_PROTOCOL_VERSION
    assert LegacySchedulerTransferProfile is SchedulerTransferProfile
    assert LegacySwitchCompatibilityMatrix is SwitchCompatibilityMatrix


def test_portable_event_reference_roundtrips_its_stable_record():
    reference = PortableEventRef("run-1", 4)

    assert reference.to_record() == {
        "schema_version": PORTABLE_EVENT_REF_SCHEMA_VERSION,
        "run_id": "run-1",
        "event_id": 4,
    }
    assert PortableEventRef.from_record(reference.to_record()) == reference


@pytest.mark.parametrize(
    "kwargs",
    [
        {"run_id": ""},
        {"event_id": 0},
        {"event_id": True},
        {"event_id": 1.5},
        {"schema_version": "unsupported"},
    ],
)
def test_portable_event_reference_rejects_invalid_values(kwargs):
    values = {"run_id": "run-1", "event_id": 1}
    values.update(kwargs)
    with pytest.raises(ValueError):
        PortableEventRef(**values)


def test_portable_event_reference_rejects_extra_record_fields():
    with pytest.raises(ValueError, match="fields are invalid"):
        PortableEventRef.from_record(
            {
                "schema_version": PORTABLE_EVENT_REF_SCHEMA_VERSION,
                "run_id": "run-1",
                "event_id": 1,
                "adapter": "fixed-step",
            }
        )
