"""Portable codec and checkpoint continuity tests for V3 producer state."""

from social_dynamics_simulation.application.model_history import (
    V3ModelHistoryProducers,
    V3ModelProviderState,
)
from social_dynamics_simulation.application.model_state_codec import (
    V3ModelProviderStateCodec,
)
from social_dynamics_simulation.core.history.records import (
    RunHistory,
    RunHistoryRecorder,
)
from social_dynamics_simulation.core.persistence.checkpointing import (
    CheckpointEnvelope,
    StateCodecRegistry,
)
from social_dynamics_simulation.core.randomness import RunRandomStreams
from social_dynamics_simulation.scheduling.runtime import RunContext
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


def make_state():
    producers = V3ModelHistoryProducers(
        groups=GroupRegistry(),
        relationships=RelationshipEpisodeLedger(),
        interactions=SocialInteractionEvidence(),
        observations=ObservationEvidenceLedger(),
        affiliations=AffiliationExperiment(),
    )
    producers.groups.add_individual("prebound")
    return V3ModelProviderState(
        {"population": [{"id": "a"}, {"id": "b"}], "tick": 3}, producers
    )


def bind(state, history):
    context = RunContext(
        state,
        RunRandomStreams(1234),
        RunHistoryRecorder(history),
        run_id=history.run_id,
    )
    state.history_producers.bind_to(context)
    return context


def emit_initial_records(producers):
    producers.groups.add_individual("a", tick=0)
    producers.groups.add_individual("b", tick=0)
    producers.groups.create_group("g", 0)
    producers.groups.create_party("p", 0, "shared task")
    producers.relationships.start_episode("a", "b", "kinship", 0, "source:start")

    producers.groups.join_group("a", "g", 1)
    producers.groups.join_group("prebound", "g", 1)
    producers.groups.join_party("b", "p", 1)
    producers.interactions.record_window("a", "b", 1, complete=True)
    producers.interactions.record_interaction("a", "b", 1, "care")
    producers.affiliations.record_opportunity("a", "b", 1)
    producers.affiliations.record_association("a", "b", 1, True)

    producers.groups.leave_group("a", "g", 2)
    producers.groups.leave_group("prebound", "g", 2)
    producers.groups.leave_party("b", "p", 2)
    producers.relationships.end_episode(1, 2, "source:end")
    producers.observations.record(
        "a",
        "b",
        "trust",
        "present",
        "observer-1",
        "interview",
        "protocol-1",
        0,
        2,
        "field-note:1",
        event_earliest_tick=1,
        event_latest_tick=1,
        effort=1.5,
        effort_unit="hours",
    )

    producers.groups.dissolve_group("g", 3)
    producers.groups.close_party("p", 3)


def emit_after_restore(producers):
    producers.groups.add_individual("c", tick=4)
    producers.groups.create_group("g2", 4)
    membership = producers.groups.join_group("c", "g2", 4)
    producers.groups.create_party("p2", 4)
    party_membership = producers.groups.join_party("c", "p2", 4)
    assert membership.membership_id == 3
    assert party_membership.party_membership_id == 2
    producers.relationships.start_episode("a", "c", "cooperation", 4, "source:2")
    producers.interactions.record_window("a", "c", 4, complete=False)
    producers.interactions.record_interaction("a", "c", 4, "cooperation")
    producers.affiliations.record_opportunity("a", "c", 4)
    producers.affiliations.record_association("a", "c", 4, False)
    producers.observations.record(
        "a",
        "c",
        "trust",
        "unknown",
        "observer-2",
        "survey",
        "protocol-2",
        4,
        5,
        "field-note:2",
    )


def test_v3_provider_codec_round_trips_all_five_complete_ledgers():
    state = make_state()
    history = RunHistory("codec-roundtrip")
    history.start_segment("fixed_step", 0)
    bind(state, history)
    emit_initial_records(state.history_producers)

    codec = V3ModelProviderStateCodec()
    encoded = codec.encode(state)
    restored = codec.decode(encoded)

    assert codec.encode(restored) == encoded
    assert restored.application_state == state.application_state
    assert restored.history_producers.groups.individuals == ("a", "b", "prebound")
    assert (
        restored.history_producers.groups.events
        == state.history_producers.groups.events
    )
    assert (
        restored.history_producers.relationships.episodes
        == state.history_producers.relationships.episodes
    )
    assert (
        restored.history_producers.interactions.windows
        == state.history_producers.interactions.windows
    )
    assert (
        restored.history_producers.interactions.events
        == state.history_producers.interactions.events
    )
    assert (
        restored.history_producers.observations.reports
        == state.history_producers.observations.reports
    )
    assert (
        restored.history_producers.affiliations.opportunities
        == state.history_producers.affiliations.opportunities
    )
    assert (
        restored.history_producers.affiliations.observations
        == state.history_producers.affiliations.observations
    )


def test_state_codec_registry_and_checkpoint_restore_rebind_and_continue_one_run():
    state = make_state()
    history = RunHistory("checkpoint-producer-continuity")
    history.start_segment("fixed_step", 0)
    bind(state, history)
    emit_initial_records(state.history_producers)

    registry = StateCodecRegistry([V3ModelProviderStateCodec()])
    components = registry.encode_components(
        {V3ModelProviderStateCodec.component_id: state}
    )
    checkpoint = CheckpointEnvelope(
        run_id=history.run_id,
        scheduler_id="fixed_step",
        tick=3,
        config_fingerprint="0" * 64,
        model_state={"components": components},
        scheduler_state={},
        rng_snapshot=RunRandomStreams(1234).to_snapshot_json(),
        run_manifest='{"run_id":"checkpoint-producer-continuity"}',
        run_history_json=history.to_json(),
    )

    restored_checkpoint = CheckpointEnvelope.from_json(checkpoint.to_json())
    restored_components = registry.decode_components(
        restored_checkpoint.model_state["components"]
    )
    restored_state = restored_components[V3ModelProviderStateCodec.component_id]
    restored_history = RunHistory.from_json(restored_checkpoint.run_history_json)
    assert restored_history.run_id == history.run_id
    assert restored_history.to_json() == history.to_json()

    restored_context = bind(restored_state, restored_history)
    assert all(
        producer._history_recorder is restored_context.history_recorder
        for producer in (
            restored_state.history_producers.groups,
            restored_state.history_producers.relationships,
            restored_state.history_producers.interactions,
            restored_state.history_producers.observations,
            restored_state.history_producers.affiliations,
        )
    )
    prefix_count = len(restored_history.records)
    emit_after_restore(restored_state.history_producers)

    assert restored_history.run_id == history.run_id
    assert len(restored_history.records) > prefix_count
    assert restored_history.records[:prefix_count] == history.records
    assert any(record.tick == 4 for record in restored_history.records[prefix_count:])
    assert restored_state.history_producers.groups.individuals == (
        "a",
        "b",
        "c",
        "prebound",
    )
    assert len(restored_state.history_producers.relationships.episodes) == 2
    assert len(restored_state.history_producers.interactions.events) == 2
    assert len(restored_state.history_producers.observations.reports) == 2
    assert len(restored_state.history_producers.affiliations.observations) == 2


def test_v3_provider_codec_rejects_incomplete_producer_inventory():
    codec = V3ModelProviderStateCodec()
    try:
        codec.decode({"application_state": {}, "producers": {"groups": {}}})
    except ValueError as exc:
        assert "inventory" in str(exc)
    else:
        raise AssertionError("incomplete producer inventory was accepted")
