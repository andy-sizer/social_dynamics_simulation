"""Canonical application scheduler registry and compatibility facade tests."""

# ruff: noqa: I001

from scheduler_registry_factory import (
    SUPPORTED_SCHEDULER_IDS as LegacySupportedSchedulerIds,
    build_v3_model_scheduler_registry as legacy_build_v3_model_scheduler_registry,
    build_v3_scheduler_registry as legacy_build_v3_scheduler_registry,
)
from v3_model_history import (
    V3ModelHistoryProducers as LegacyV3ModelHistoryProducers,
    V3ModelProviderState as LegacyV3ModelProviderState,
    bind_v3_model_history_producers as legacy_bind_v3_model_history_producers,
    history_aware_v3_provider as legacy_history_aware_v3_provider,
    prepare_v3_model_provider_context as legacy_prepare_v3_model_provider_context,
)
from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
    bind_v3_model_history_producers,
    history_aware_v3_provider,
    prepare_v3_model_provider_context,
)
from social_dynamics_simulation.application.scheduler_registry import (
    SUPPORTED_SCHEDULER_IDS,
    build_v3_model_scheduler_registry,
    build_v3_scheduler_registry,
)


def test_legacy_scheduler_registry_facade_reexports_canonical_objects():
    assert LegacySupportedSchedulerIds is SUPPORTED_SCHEDULER_IDS
    assert legacy_build_v3_model_scheduler_registry is build_v3_model_scheduler_registry
    assert legacy_build_v3_scheduler_registry is build_v3_scheduler_registry
    assert LegacyV3ModelHistoryProducers is V3ModelHistoryProducers
    assert LegacyV3ModelProviderState is V3ModelProviderState
    assert legacy_bind_v3_model_history_producers is bind_v3_model_history_producers
    assert legacy_history_aware_v3_provider is history_aware_v3_provider
    assert legacy_prepare_v3_model_provider_context is prepare_v3_model_provider_context


def test_legacy_registry_event_adapter_facade_reexports_canonical_objects():
    import registry_event_adapters as legacy
    from social_dynamics_simulation.application import (
        registry_event_adapters as canonical,
    )

    for name in (
        "EventEntityReference",
        "RegistryEventRecord",
        "adapt_group_registry_events",
        "adapt_relationship_events",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_model_state_codec_facade_reexports_canonical_object():
    import v3_model_state_codec as legacy
    from social_dynamics_simulation.application import model_state_codec as canonical

    assert legacy.V3ModelProviderStateCodec is canonical.V3ModelProviderStateCodec
