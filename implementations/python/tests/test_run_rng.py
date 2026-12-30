"""Conformance, isolation and snapshot tests for the V3 run-owned RNG."""

import json
from dataclasses import FrozenInstanceError

import hypothesis
import pytest

from social_dynamics_simulation.core.randomness import (
    ALGORITHM_ID,
    ALGORITHM_VERSION,
    DERIVATION_SCHEMA_VERSION,
    RNGCounterExhausted,
    RNGDescriptor,
    RNGError,
    RNGSnapshot,
    RNGStreamSnapshot,
    RunRandomStreams,
    philox4x64_10,
)
from social_dynamics_simulation.core.randomness import (
    RunRandomStreams as CanonicalRunRandomStreams,
)


def test_legacy_rng_module_reexports_canonical_run_random_streams():
    assert RunRandomStreams is CanonicalRunRandomStreams


def _vectors():
    from pathlib import Path

    path = Path(__file__).parent / "fixtures" / "v3_rng_vectors_v1.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _hex_words(words):
    return [f"{word:016x}" for word in words]


def test_philox4x64_10_matches_random123_reference_zero_vector():
    vector = _vectors()["reference_vectors"][0]
    counter = tuple(int(word, 16) for word in vector["counter_words_hex"])
    key = tuple(int(word, 16) for word in vector["key_words_hex"])

    assert _hex_words(philox4x64_10(counter, key)) == vector["output_words_hex"]


def test_project_block_vectors_cover_maximum_words_and_counter_boundaries():
    for vector in _vectors()["project_block_vectors"]:
        counter = tuple(int(word, 16) for word in vector["counter_words_hex"])
        key = tuple(int(word, 16) for word in vector["key_words_hex"])

        assert _hex_words(philox4x64_10(counter, key)) == vector["output_words_hex"]


def test_project_named_stream_vectors_are_language_neutral_and_stable():
    for vector in _vectors()["project_stream_vectors"]:
        seed = int(vector["root_seed_hex"], 16)
        rng = RunRandomStreams(seed)
        stream = rng.stream(vector["name"], *vector["indices"])

        actual = _hex_words([stream.next_uint64() for _ in range(8)])
        assert actual == vector["first_eight_words_hex"]
        assert rng.descriptor.algorithm_id == ALGORITHM_ID
        assert rng.descriptor.algorithm_version == ALGORITHM_VERSION
        assert rng.descriptor.derivation_schema_version == DERIVATION_SCHEMA_VERSION


def test_same_seed_and_path_reproduce_exactly():
    first = RunRandomStreams(123456789).stream("resources", 10, 20)
    second = RunRandomStreams(123456789).stream("resources", 10, 20)

    assert [first.next_uint64() for _ in range(32)] == [
        second.next_uint64() for _ in range(32)
    ]


def test_repeated_stream_lookup_returns_same_underlying_position():
    rng = RunRandomStreams(9)
    first = rng.stream("interaction", 7)
    expected_first = first.next_uint64()

    second = rng.stream("interaction", 7)

    assert second.next_uint64() != expected_first
    assert rng.snapshot().streams[0].word_offset == 2


def test_unrelated_stream_creation_and_consumption_do_not_change_a_path():
    baseline = RunRandomStreams(77).stream("resources", 4)
    baseline_words = [baseline.next_uint64() for _ in range(16)]

    rng = RunRandomStreams(77)
    unrelated = rng.stream("demography", 99)
    for _ in range(41):
        unrelated.next_uint64()
    actual = rng.stream("resources", 4)

    assert [actual.next_uint64() for _ in range(16)] == baseline_words


def test_stream_creation_order_does_not_change_sequences():
    first = RunRandomStreams(3)
    first_a = first.stream("a")
    first_b = first.stream("b")
    second = RunRandomStreams(3)
    second_b = second.stream("b")
    second_a = second.stream("a")

    assert [first_a.next_uint64() for _ in range(12)] == [
        second_a.next_uint64() for _ in range(12)
    ]
    assert [first_b.next_uint64() for _ in range(12)] == [
        second_b.next_uint64() for _ in range(12)
    ]


@pytest.mark.parametrize("name", ["", "Resources", "1resources", "has space", "é"])
def test_invalid_stream_labels_are_rejected(name):
    with pytest.raises(RNGError):
        RunRandomStreams(1).stream(name)


@pytest.mark.parametrize("index", [True, -1, 1.0, 1 << 64])
def test_invalid_stream_indices_are_rejected(index):
    with pytest.raises(RNGError):
        RunRandomStreams(1).stream("resources", index)


@pytest.mark.parametrize("seed", [True, -1, 1.0, 1 << 128])
def test_invalid_root_seeds_are_rejected(seed):
    with pytest.raises(RNGError):
        RunRandomStreams(seed)


def test_snapshot_restore_reproduces_subsequent_words_mid_block():
    rng = RunRandomStreams(0x123456789ABCDEF)
    stream = rng.stream("resources", 5)
    prefix = [stream.next_uint64() for _ in range(6)]
    snapshot = rng.snapshot()
    expected = [stream.next_uint64() for _ in range(19)]

    restored = RunRandomStreams(snapshot.descriptor.root_seed)
    restored.restore(snapshot)
    actual = [restored.stream("resources", 5).next_uint64() for _ in range(19)]

    assert len(prefix) == 6
    assert actual == expected


def test_snapshot_json_round_trip_and_fresh_instance_restore():
    rng = RunRandomStreams(987654321)
    stream = rng.stream("disease", 2, 3)
    [stream.next_uint64() for _ in range(3)]

    encoded = rng.to_snapshot_json()
    parsed = RNGSnapshot.from_json(encoded)
    restored = RunRandomStreams.from_snapshot_json(encoded)

    assert parsed == rng.snapshot()
    assert restored.to_snapshot_json() == encoded
    expected_next = stream.next_uint64()
    assert restored.stream("disease", 2, 3).next_uint64() == expected_next


def test_snapshot_is_immutable_and_canonically_sorted():
    rng = RunRandomStreams(5)
    rng.stream("zeta", 1)
    rng.stream("alpha", 2)
    snapshot = rng.snapshot()

    assert [(item.name, item.indices) for item in snapshot.streams] == [
        ("alpha", (2,)),
        ("zeta", (1,)),
    ]
    with pytest.raises(FrozenInstanceError):
        snapshot.schema_version = "changed"


def test_restore_rejects_different_descriptor_without_mutating_live_state():
    rng = RunRandomStreams(1)
    stream = rng.stream("resources")
    before = stream.next_uint64()
    other = RunRandomStreams(2).snapshot()
    before_snapshot = rng.snapshot()

    with pytest.raises(RNGError, match="descriptor"):
        rng.restore(other)

    assert rng.snapshot() == before_snapshot
    assert rng.stream("resources").next_uint64() != before


def test_snapshot_parser_rejects_unknown_fields_and_noncanonical_seed_encoding():
    payload = json.loads(RunRandomStreams(1).to_snapshot_json())
    payload["extra"] = True
    with pytest.raises(RNGError):
        RNGSnapshot.from_json(json.dumps(payload))

    payload = json.loads(RunRandomStreams(1).to_snapshot_json())
    payload["descriptor"]["root_seed"] = 1
    with pytest.raises(RNGError):
        RNGSnapshot.from_json(json.dumps(payload))


def test_snapshot_rejects_duplicate_and_unsorted_stream_paths():
    descriptor = RNGDescriptor(
        ALGORITHM_ID, ALGORITHM_VERSION, 1, DERIVATION_SCHEMA_VERSION, "caller"
    )
    duplicate = RNGStreamSnapshot("a", (), 0, 4)
    with pytest.raises(RNGError, match="duplicate"):
        RNGSnapshot("sds-rng-snapshot-v1", descriptor, (duplicate, duplicate))

    with pytest.raises(RNGError, match="canonical"):
        RNGSnapshot(
            "sds-rng-snapshot-v1",
            descriptor,
            (RNGStreamSnapshot("z", (), 0, 4), RNGStreamSnapshot("a", (), 0, 4)),
        )


def test_snapshot_rejects_invalid_stream_positions():
    with pytest.raises(RNGError):
        RNGStreamSnapshot("resources", (), 0, 5)
    with pytest.raises(RNGError):
        RNGStreamSnapshot("resources", (), 0, 0)


def test_counter_exhaustion_fails_instead_of_wrapping():
    rng = RunRandomStreams(1)
    stream = rng.stream("resources")
    state = rng._states[("resources", ())]
    state.next_block = 1 << 64
    state.word_offset = 4

    with pytest.raises(RNGCounterExhausted):
        stream.next_uint64()


def test_explicit_entropy_mode_records_seed_before_first_draw(monkeypatch):
    monkeypatch.setattr(
        "social_dynamics_simulation.core.randomness.secrets.token_bytes",
        lambda count: b"\x01" * count,
    )
    rng = RunRandomStreams.from_entropy()

    assert rng.descriptor.root_seed == int.from_bytes(b"\x01" * 16, "big")
    assert rng.descriptor.seed_origin == "os_entropy"
    assert isinstance(rng.stream("resources").next_uint64(), int)


def test_entropy_seed_snapshot_can_be_replayed():
    original = RunRandomStreams.from_entropy()
    stream = original.stream("resources")
    [stream.next_uint64() for _ in range(5)]
    snapshot = original.to_snapshot_json()
    expected = [stream.next_uint64() for _ in range(12)]
    replay = RunRandomStreams.from_snapshot_json(snapshot)

    assert replay.descriptor == original.descriptor
    assert [replay.stream("resources").next_uint64() for _ in range(12)] == expected


def test_philox_rejects_invalid_word_widths():
    with pytest.raises(RNGError):
        philox4x64_10((0, 0, 0, 1 << 64), (0, 0))
    with pytest.raises(RNGError):
        philox4x64_10((0, 0, 0), (0, 0))


@hypothesis.given(
    seed=hypothesis.strategies.integers(min_value=0, max_value=(1 << 128) - 1),
    prefix_count=hypothesis.strategies.integers(min_value=0, max_value=40),
    tail_count=hypothesis.strategies.integers(min_value=1, max_value=40),
)
def test_property_snapshot_restore_preserves_future_sequence(
    seed, prefix_count, tail_count
):
    original = RunRandomStreams(seed)
    stream = original.stream("property_stream", 17, 29)
    for _ in range(prefix_count):
        stream.next_uint64()
    snapshot = original.snapshot()
    expected = [stream.next_uint64() for _ in range(tail_count)]

    restored = RunRandomStreams(seed)
    restored.restore(snapshot)
    actual = [
        restored.stream("property_stream", 17, 29).next_uint64()
        for _ in range(tail_count)
    ]

    assert actual == expected


@hypothesis.given(
    seed=hypothesis.strategies.integers(min_value=0, max_value=(1 << 128) - 1),
    indices=hypothesis.strategies.lists(
        hypothesis.strategies.integers(min_value=0, max_value=(1 << 64) - 1),
        max_size=5,
    ),
)
def test_property_stream_identity_is_repeatable_for_all_valid_paths(seed, indices):
    first = RunRandomStreams(seed).stream("property_path", *indices)
    second = RunRandomStreams(seed).stream("property_path", *indices)

    assert [first.next_uint64() for _ in range(8)] == [
        second.next_uint64() for _ in range(8)
    ]


@pytest.mark.parametrize("seed_text", ["00", "01", "١", "+1", "-1"])
def test_snapshot_parser_requires_canonical_ascii_decimal_root_seed(seed_text):
    payload = json.loads(RunRandomStreams(1).to_snapshot_json())
    payload["descriptor"]["root_seed"] = seed_text

    with pytest.raises(RNGError):
        RNGSnapshot.from_json(json.dumps(payload))


def test_snapshot_parser_rejects_duplicate_json_keys():
    encoded = (
        '{"schema_version":"sds-rng-snapshot-v1",'
        '"schema_version":"sds-rng-snapshot-v1",'
        '"descriptor":{},'
        '"streams":[]}'
    )

    with pytest.raises(RNGError, match="duplicate JSON object key"):
        RNGSnapshot.from_json(encoded)
