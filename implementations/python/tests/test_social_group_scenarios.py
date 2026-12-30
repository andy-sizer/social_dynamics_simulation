"""API and structural tests for multi-individual synthetic party schedules."""

import pytest

from social_dynamics_simulation.social.groups.model import GroupRegistry
from social_dynamics_simulation.social.groups.scenarios import (
    build_scenario,
    scenario_catalogue,
)
from social_dynamics_simulation.social.groups.schedule_diagnostics import (
    individual_party_presence,
    party_roster_turnover,
    party_size_series,
)


def test_catalogue_is_stable_and_contains_five_archetypes():
    assert scenario_catalogue() == (
        "changing-parties-persistent-community",
        "sparse-party-participation",
        "cross-group-party-with-outsider",
        "persistent-affiliation-rare-party-overlap",
        "repeated-party-without-group",
    )


@pytest.mark.parametrize("bad_id", ["", "  ", None, 3])
def test_builder_rejects_invalid_scenario_id(bad_id):
    with pytest.raises(ValueError, match="non-empty"):
        build_scenario(bad_id)


def test_builder_rejects_unknown_scenario():
    with pytest.raises(ValueError, match="unknown scenario"):
        build_scenario("not-a-scenario")


def test_changing_parties_preserves_persistent_community():
    registry = build_scenario("changing-parties-persistent-community")
    assert registry.group_members("community", 0) == (
        "i1",
        "i2",
        "i3",
        "i4",
        "i5",
        "i6",
    )
    assert registry.group_members("community", 8) == (
        "i1",
        "i2",
        "i3",
        "i4",
        "i5",
        "i6",
    )
    assert registry.party_memberships[0].end_tick == 2
    assert registry.party_memberships[-1].end_tick == 8


def test_sparse_schedule_leaves_people_outside_recorded_parties():
    registry = build_scenario("sparse-party-participation")
    presence = individual_party_presence(
        registry, ("i1", "i2", "i3", "i4", "i5"), (1, 2, 3, 4)
    )
    assert presence[0][1] == ((1, True), (2, False), (3, True), (4, False))
    assert presence[2][1] == ((1, False), (2, False), (3, False), (4, False))
    assert registry.group_members("community", 4) == ("i1", "i2", "i3", "i4", "i5")


def test_cross_group_party_can_include_outsider():
    registry = build_scenario("cross-group-party-with-outsider")
    from social_dynamics_simulation.social.groups.diagnostics import (
        party_affiliation_profile,
    )

    profile = party_affiliation_profile(registry, "mixed-party", 1)
    assert profile["participants"] == ("i1", "i3", "i5")
    assert profile["outsiders"] == ("i5",)
    assert profile["separate_group_pairs"] == 1


def test_rare_party_overlap_does_not_change_group_membership():
    registry = build_scenario("persistent-affiliation-rare-party-overlap")
    assert registry.group_members("community", 0) == ("i1", "i2", "i3")
    assert registry.group_members("community", 6) == ("i1", "i2", "i3")
    assert party_size_series(registry, "party-1", (1, 2, 3)) == ((1, 2), (2, 0), (3, 0))


def test_repeated_party_participation_does_not_create_group():
    registry = build_scenario("repeated-party-without-group")
    assert registry.groups == ()
    assert registry.group_memberships == ()
    assert len(registry.party_memberships) == 9


def test_party_size_series_and_turnover():
    registry = build_scenario("changing-parties-persistent-community")
    assert party_size_series(registry, "party-1", (0, 1, 2, 3)) == (
        (0, 0),
        (1, 3),
        (2, 0),
        (3, 0),
    )
    turnover = party_roster_turnover(registry, "party-1", (0, 1, 2, 3))
    assert tuple(item.jaccard_similarity for item in turnover) == (0.0, 0.0, None)


def test_turnover_reports_partial_and_full_roster_overlap():
    registry = GroupRegistry()
    for person in ("i1", "i2", "i3"):
        registry.add_individual(person)
    registry.create_party("p", 0)
    registry.join_party("i1", "p", 0)
    registry.join_party("i2", "p", 0)
    registry.leave_party("i1", "p", 1)
    registry.leave_party("i2", "p", 1)
    registry.join_party("i2", "p", 2)
    registry.join_party("i3", "p", 2)
    registry.leave_party("i2", "p", 3)
    registry.leave_party("i3", "p", 3)
    registry.close_party("p", 3)
    assert tuple(
        item.jaccard_similarity
        for item in party_roster_turnover(registry, "p", (0, 2, 3))
    ) == (1 / 3, 0.0)


def test_turnover_reports_both_empty_rosters_as_undefined():
    registry = GroupRegistry()
    registry.create_party("p", 0)
    assert tuple(
        item.jaccard_similarity
        for item in party_roster_turnover(registry, "p", (0, 1, 2))
    ) == (None, None)


def test_turnover_reports_one_empty_roster_as_zero():
    registry = GroupRegistry()
    registry.add_individual("i1")
    registry.create_party("p", 0)
    registry.join_party("i1", "p", 0)
    registry.leave_party("i1", "p", 1)
    registry.close_party("p", 1)
    assert party_roster_turnover(registry, "p", (0, 1))[0].jaccard_similarity == 0.0


def test_turnover_reports_identical_nonempty_rosters_as_one():
    registry = build_scenario("changing-parties-persistent-community")
    assert (
        party_roster_turnover(registry, "party-1", (1, 1))[0].jaccard_similarity == 1.0
    )


def test_unknown_person_is_reported_as_not_in_a_recorded_party():
    registry = build_scenario("sparse-party-participation")
    assert individual_party_presence(registry, ("unregistered",), (1, 2)) == (
        ("unregistered", ((1, False), (2, False))),
    )


@pytest.mark.parametrize("bad_ticks", [(-1,), (True,), (2, 1)])
def test_diagnostics_reject_invalid_or_descending_ticks(bad_ticks):
    registry = GroupRegistry()
    registry.create_party("p", 0)
    with pytest.raises(ValueError):
        party_size_series(registry, "p", bad_ticks)
    with pytest.raises(ValueError):
        party_roster_turnover(registry, "p", bad_ticks)
    with pytest.raises(ValueError):
        individual_party_presence(registry, ("i1",), bad_ticks)


def test_presence_rejects_invalid_or_duplicate_individual_ids():
    registry = GroupRegistry()
    with pytest.raises(ValueError, match="non-empty"):
        individual_party_presence(registry, ("i1", ""), (0,))
    with pytest.raises(ValueError, match="unique"):
        individual_party_presence(registry, ("i1", "i1"), (0,))


def test_empty_tick_and_individual_sequences_are_supported():
    registry = GroupRegistry()
    registry.create_party("p", 0)
    assert party_size_series(registry, "p", ()) == ()
    assert party_roster_turnover(registry, "p", ()) == ()
    assert individual_party_presence(registry, (), (0,)) == ()
    assert party_roster_turnover(registry, "p", (0,)) == ()
