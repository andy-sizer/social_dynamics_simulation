"""Synthetic behavioural diagnostics for the V3 group/party prototype."""

import pytest

from social_dynamics_simulation.social.groups.diagnostics import (
    group_size_series,
    membership_durations,
    party_affiliation_profile,
    party_members_at,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry


def fission_fusion_probe():
    registry = GroupRegistry()
    for person in ("i1", "i2", "i3", "i4", "i5", "i6"):
        registry.add_individual(person)
    registry.create_group("community-A", 0)
    registry.create_group("community-B", 0)
    for person in ("i1", "i2", "i3", "i4"):
        registry.join_group(person, "community-A", 0)
    registry.join_group("i5", "community-B", 0)

    schedules = (
        ("party-1", 1, ("i1", "i2")),
        ("party-2", 2, ("i3", "i4")),
        ("party-3", 3, ("i1", "i3")),
        ("party-4", 4, ("i1", "i5", "i6")),
    )
    for party_id, start, people in schedules:
        registry.create_party(party_id, start)
        for person in people:
            registry.join_party(person, party_id, start)
        for person in people:
            registry.leave_party(person, party_id, start + 1)
        registry.close_party(party_id, start + 1)
    return registry


def test_persistent_community_can_coexist_with_changing_parties():
    registry = fission_fusion_probe()
    sizes = group_size_series(registry, "community-A", range(0, 6))
    assert sizes == tuple((tick, 4) for tick in range(0, 6))
    assert party_members_at(registry, "party-1", 1) == ("i1", "i2")
    assert party_members_at(registry, "party-2", 2) == ("i3", "i4")
    assert party_members_at(registry, "party-3", 3) == ("i1", "i3")
    assert party_members_at(registry, "party-1", 2) == ()


def test_party_diagnostic_separates_cross_group_pairs_and_outsiders():
    registry = fission_fusion_probe()
    same_group = party_affiliation_profile(registry, "party-1", 1)
    assert same_group["shared_group_pairs"] == 1
    assert same_group["separate_group_pairs"] == 0
    assert same_group["outsider_pairs"] == 0
    profile = party_affiliation_profile(registry, "party-4", 4)
    assert profile["participants"] == ("i1", "i5", "i6")
    assert profile["outsiders"] == ("i6",)
    assert profile["shared_group_pairs"] == 0
    assert profile["separate_group_pairs"] == 1
    assert profile["outsider_pairs"] == 2


def test_membership_durations_use_observation_horizon():
    registry = fission_fusion_probe()
    assert membership_durations(registry, "community-A", 5) == (
        (1, "i1", 0, 5, 5),
        (2, "i2", 0, 5, 5),
        (3, "i3", 0, 5, 5),
        (4, "i4", 0, 5, 5),
    )
    registry.leave_group("i4", "community-A", 6)
    assert membership_durations(registry, "community-A", 10)[-1] == (4, "i4", 0, 6, 6)
    assert membership_durations(registry, "community-A", 3)[-1] == (4, "i4", 0, 3, 3)


def test_diagnostics_reject_unknown_entities_and_invalid_ticks():
    registry = fission_fusion_probe()
    with pytest.raises(ValueError, match="unknown group"):
        group_size_series(registry, "missing", [0])
    with pytest.raises(ValueError, match="unknown party"):
        party_members_at(registry, "missing", 0)
    with pytest.raises(ValueError, match="unknown group"):
        membership_durations(registry, "missing", 0)
    with pytest.raises(ValueError, match="unknown party"):
        party_affiliation_profile(registry, "missing", 0)
    for bad_tick in (-1, True):
        with pytest.raises(ValueError):
            group_size_series(registry, "community-A", [bad_tick])
        with pytest.raises(ValueError):
            party_members_at(registry, "party-1", bad_tick)
        with pytest.raises(ValueError):
            membership_durations(registry, "community-A", bad_tick)


def test_diagnostic_handles_empty_party_and_solitary_individual():
    registry = GroupRegistry()
    registry.add_individual("solitary")
    registry.create_party("empty-party", 0)
    profile = party_affiliation_profile(registry, "empty-party", 0)
    assert profile["participants"] == ()
    assert profile["outsiders"] == ()
    assert profile["shared_group_pairs"] == 0
    assert party_members_at(registry, "empty-party", 0) == ()


def test_diagnostic_rejects_observation_before_membership_start():
    registry = GroupRegistry()
    registry.add_individual("i1")
    registry.create_group("g1", 0)
    registry.join_group("i1", "g1", 2)
    with pytest.raises(ValueError, match="precedes"):
        membership_durations(registry, "g1", 1)
