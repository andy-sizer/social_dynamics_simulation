"""Canonical process DES owners and legacy facade identity tests."""

# ruff: noqa: I001

import logical_process_des as legacy_logical
import process_des as legacy_process
import callback_registry as legacy_callbacks
import event_scheduler as legacy_events
from social_dynamics_simulation.scheduling.engines import (
    logical_process_des as canonical_logical,
    event_scheduler as canonical_events,
    process_des as canonical_process,
)


def test_legacy_process_des_facade_reexports_canonical_objects():
    for name in ("Environment", "Event", "Process", "Timeout"):
        assert getattr(legacy_process, name) is getattr(canonical_process, name)


def test_legacy_logical_process_des_facade_reexports_canonical_objects():
    for name in (
        "LogicalProcess",
        "LogicalProcessEnvironment",
        "LogicalProcessFactoryRegistry",
        "LogicalProcessHandle",
        "ProcessComplete",
    ):
        assert getattr(legacy_logical, name) is getattr(canonical_logical, name)


def test_legacy_callback_registry_facade_reexports_canonical_objects():
    from social_dynamics_simulation.scheduling import callback_registry as canonical

    for name in ("CallbackBinding", "CallbackRegistry", "CallbackRegistryError"):
        assert getattr(legacy_callbacks, name) is getattr(canonical, name)


def test_legacy_event_scheduler_facade_reexports_canonical_objects():
    for name in ("EventHandle", "EventScheduler", "_Event"):
        assert getattr(legacy_events, name) is getattr(canonical_events, name)


def test_legacy_fixed_step_engine_facade_reexports_canonical_objects():
    import fixed_step_abm as legacy
    from social_dynamics_simulation.scheduling.engines import (
        fixed_step_abm as canonical,
    )

    for name in ("FixedStepABM", "StepContext", "StepProcess"):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_hybrid_engine_facade_reexports_canonical_objects():
    import hybrid_abm as legacy
    from social_dynamics_simulation.scheduling.engines import hybrid_abm as canonical

    for name in (
        "EventHandle",
        "HybridABM",
        "HybridContext",
        "HybridProcess",
        "_Event",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_engine_hybrid_facade_reexports_canonical_objects():
    import engine_hybrid as legacy
    from social_dynamics_simulation.scheduling.engines import engine_hybrid as canonical

    for name in (
        "AdvanceContext",
        "EngineHybrid",
        "EventHandle",
        "TimeAdvanceProcess",
        "_Event",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)


def test_legacy_portable_engine_facades_reexport_canonical_objects():
    import portable_engine_hybrid as legacy_engine
    import portable_hybrid_abm as legacy_hybrid
    from social_dynamics_simulation.scheduling.engines import (
        portable_engine_hybrid as canonical_engine,
        portable_hybrid_abm as canonical_hybrid,
    )

    assert legacy_engine.PortableEngineHybrid is canonical_engine.PortableEngineHybrid
    assert legacy_hybrid.PortableHybridABM is canonical_hybrid.PortableHybridABM


def test_legacy_portable_mason_facade_reexports_canonical_object():
    import portable_mason_scheduler as legacy
    from social_dynamics_simulation.scheduling.engines import (
        portable_mason_scheduler as canonical,
    )

    assert legacy.PortableMasonEventScheduler is canonical.PortableMasonEventScheduler


def test_legacy_scheduler_pair_translator_facade_reexports_canonical_objects():
    import scheduler_pair_translators as legacy
    from social_dynamics_simulation.scheduling import translators as canonical

    for name in (
        "SchedulerPairTranslationError",
        "fixed_step_to_mesa_hybrid",
        "mesa_hybrid_to_fixed_step",
        "mason_event_to_mesa_event_only",
        "build_restricted_scheduler_transfer_profiles",
        "build_restricted_scheduler_switching",
    ):
        assert getattr(legacy, name) is getattr(canonical, name)
