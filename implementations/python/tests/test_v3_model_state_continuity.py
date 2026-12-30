"""End-to-end V3 producer continuity through supported scheduler transfer."""

import pytest

from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
)
from social_dynamics_simulation.application.model_state_codec import (
    V3ModelProviderStateCodec,
)
from social_dynamics_simulation.application.scheduler_registry import (
    build_v3_model_scheduler_registry,
)
from social_dynamics_simulation.core.persistence.checkpointing import StateCodecRegistry
from social_dynamics_simulation.core.process_contracts import (
    RECURRING_PROCESS_PROTOCOL_VERSION,
)
from social_dynamics_simulation.scheduling.callback_registry import CallbackRegistry
from social_dynamics_simulation.scheduling.runtime import RunConfig, SchedulerRuntime
from social_dynamics_simulation.scheduling.translators import (
    build_restricted_scheduler_switching,
)
from social_dynamics_simulation.social.evidence.interaction import (
    SocialInteractionEvidence,
)
from social_dynamics_simulation.social.evidence.observation import (
    ObservationEvidenceLedger,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.interactions.affiliation import (
    AffiliationExperiment,
)
from social_dynamics_simulation.social.relationships.episodes import (
    RelationshipEpisodeLedger,
)


class LedgerProcess:
    name = "v3-ledger-continuity"
    stage = 0
    state_schema_version = "v3-ledger-process-v1"
    process_protocol_version = RECURRING_PROCESS_PROTOCOL_VERSION

    def __init__(self, context):
        self.context = context
        self.steps = 0

    def step(self, step_context):
        tick = step_context.tick
        producers = self.context.model_history_producers
        assert isinstance(producers, V3ModelHistoryProducers)
        first, second = f"person-{tick}", f"other-{tick}"

        producers.groups.add_individual(first, tick=tick)
        producers.groups.create_group(f"group-{tick}", tick)
        producers.relationships.start_episode(
            first, second, "observed-association", tick, f"relationship:{tick}"
        )
        producers.interactions.record_window(first, second, tick, complete=True)
        producers.interactions.record_interaction(first, second, tick, "cooperation")
        producers.affiliations.record_opportunity(first, second, tick)
        producers.affiliations.record_association(first, second, tick, True)
        producers.observations.record(
            first,
            second,
            "co-presence",
            "present",
            f"observer-{tick}",
            "direct-observation",
            "protocol-v1",
            tick,
            tick + 1,
            f"observation:{tick}",
        )
        self.context.simulation_state["steps"] += 1
        self.steps += 1

    def export_state(self):
        return {"steps": self.steps}

    def import_state(self, state):
        self.steps = state["steps"]


def make_runtime():
    def fixed_step_provider(context):
        return [LedgerProcess(context)]

    def mesa_provider(context, scheduler):
        scheduler.register(LedgerProcess(context))

    def no_op(*_args, **_kwargs):
        return ()

    registry = build_v3_model_scheduler_registry(
        fixed_step_process_provider=fixed_step_provider,
        mason_event_provider=no_op,
        simpy_process_provider=no_op,
        mesa_process_provider=mesa_provider,
        engine_hybrid_process_provider=no_op,
        mesa_callback_registry_factory=lambda _context: CallbackRegistry(),
    )
    profiles, matrix = build_restricted_scheduler_switching()
    return SchedulerRuntime(
        registry, transfer_profiles=profiles, compatibility_matrix=matrix
    )


def make_provider_state():
    return V3ModelProviderState(
        {"steps": 0},
        V3ModelHistoryProducers(
            groups=GroupRegistry(),
            relationships=RelationshipEpisodeLedger(),
            interactions=SocialInteractionEvidence(),
            observations=ObservationEvidenceLedger(),
            affiliations=AffiliationExperiment(),
        ),
    )


def model_components(state):
    return {V3ModelProviderStateCodec.component_id: state}


def restore_model(decoded):
    return decoded[V3ModelProviderStateCodec.component_id]


@pytest.mark.parametrize(
    ("source_scheduler", "target_scheduler"),
    [
        ("fixed_step", "mesa_hybrid_abm"),
        ("mesa_hybrid_abm", "fixed_step"),
    ],
)
def test_all_five_ledgers_continue_across_supported_scheduler_switch(
    source_scheduler, target_scheduler
):
    runtime = make_runtime()
    codec = V3ModelProviderStateCodec()
    codecs = StateCodecRegistry([codec])
    created = runtime.create_run(
        RunConfig(scheduler_id=source_scheduler, rng_seed=90210),
        initial_state=make_provider_state(),
    )
    runtime.start_run(created.run_id)
    runtime.advance_run(created.run_id, 2)

    source_record = runtime._record(created.run_id)
    original_history_prefix = tuple(source_record.history.records)
    source_rng = source_record.context.rng.to_snapshot_json()
    result = runtime.switch_scheduler(
        created.run_id,
        target_scheduler,
        state_codecs=codecs,
        model_state_exporter=model_components,
        model_state_factory=restore_model,
    )

    assert result.outcome == "switched"
    assert result.run_id == created.run_id
    runtime.advance_run(created.run_id, 4)

    record = runtime._record(created.run_id)
    state = record.context.simulation_state
    producers = state.history_producers
    assert state.application_state["steps"] == 4
    assert record.context.rng.to_snapshot_json() == source_rng
    assert record.history.run_id == created.run_id
    assert (
        tuple(record.history.records[: len(original_history_prefix)])
        == original_history_prefix
    )
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == [source_scheduler, target_scheduler]

    assert producers.groups.individuals == (
        "person-0",
        "person-1",
        "person-2",
        "person-3",
    )
    assert len(producers.groups.groups) == 4
    assert len(producers.relationships.episodes) == 4
    assert len(producers.interactions.windows) == 4
    assert len(producers.interactions.events) == 4
    assert len(producers.observations.reports) == 4
    assert len(producers.affiliations.opportunities) == 4
    assert len(producers.affiliations.observations) == 4
    assert all(
        producer._history_recorder is record.context.history_recorder
        for producer in (
            producers.groups,
            producers.relationships,
            producers.interactions,
            producers.observations,
            producers.affiliations,
        )
    )
    assert len(record.history.records) > len(original_history_prefix)


def test_all_five_ledgers_survive_runtime_checkpoint_restore_and_continue():
    codec = V3ModelProviderStateCodec()
    codecs = StateCodecRegistry([codec])
    config = RunConfig(scheduler_id="fixed_step", rng_seed=90210)
    source_runtime = make_runtime()
    created = source_runtime.create_run(config, initial_state=make_provider_state())
    source_runtime.start_run(created.run_id)
    source_runtime.advance_run(created.run_id, 2)
    source_record = source_runtime._record(created.run_id)
    prefix = tuple(source_record.history.records)
    checkpoint = source_runtime.checkpoint_run(
        created.run_id,
        state_codecs=codecs,
        model_components=model_components(source_record.context.simulation_state),
    )
    expected_rng_word = source_record.context.rng.stream(
        "checkpoint-continuity", 7
    ).next_uint64()

    restored_runtime = make_runtime()
    restored = restored_runtime.restore_checkpoint(
        checkpoint,
        config=config,
        state_codecs=codecs,
        model_state_factory=restore_model,
    )
    assert restored.run_id == created.run_id
    restored_rng_word = (
        restored_runtime._record(restored.run_id)
        .context.rng.stream("checkpoint-continuity", 7)
        .next_uint64()
    )
    assert restored_rng_word == expected_rng_word
    restored_runtime.resume_run(restored.run_id)
    restored_runtime.advance_run(restored.run_id, 4)

    record = restored_runtime._record(restored.run_id)
    state = record.context.simulation_state
    producers = state.history_producers
    assert state.application_state["steps"] == 4
    assert record.history.run_id == created.run_id
    assert tuple(record.history.records[: len(prefix)]) == prefix
    assert [
        item.payload["scheduler_id"]
        for item in record.history.records
        if item.kind == "segment_started"
    ] == ["fixed_step"]
    assert producers.groups.individuals == (
        "person-0",
        "person-1",
        "person-2",
        "person-3",
    )
    assert len(producers.groups.groups) == 4
    assert len(producers.relationships.episodes) == 4
    assert len(producers.interactions.windows) == 4
    assert len(producers.interactions.events) == 4
    assert len(producers.observations.reports) == 4
    assert len(producers.affiliations.opportunities) == 4
    assert len(producers.affiliations.observations) == 4
    assert all(
        producer._history_recorder is record.context.history_recorder
        for producer in (
            producers.groups,
            producers.relationships,
            producers.interactions,
            producers.observations,
            producers.affiliations,
        )
    )
