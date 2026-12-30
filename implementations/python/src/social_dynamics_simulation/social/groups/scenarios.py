"""Deterministic multi-individual social-group and party schedule fixtures.

These synthetic schedules exercise the distinction between persistent group
membership and temporary party participation. They are not empirical models.
"""

from __future__ import annotations

from dataclasses import dataclass

from social_dynamics_simulation.social.groups.model import GroupRegistry


@dataclass(frozen=True)
class GroupPlan:
    group_id: str
    members: tuple[str, ...]


@dataclass(frozen=True)
class PartyPlan:
    party_id: str
    start_tick: int
    participants: tuple[str, ...]


@dataclass(frozen=True)
class ScenarioPlan:
    scenario_id: str
    individual_ids: tuple[str, ...]
    groups: tuple[GroupPlan, ...]
    parties: tuple[PartyPlan, ...]


_PLANS = (
    ScenarioPlan(
        "changing-parties-persistent-community",
        ("i1", "i2", "i3", "i4", "i5", "i6"),
        (GroupPlan("community", ("i1", "i2", "i3", "i4", "i5", "i6")),),
        (
            PartyPlan("party-1", 1, ("i1", "i2", "i3")),
            PartyPlan("party-2", 3, ("i3", "i4")),
            PartyPlan("party-3", 5, ("i1", "i5")),
            PartyPlan("party-4", 7, ("i2", "i6")),
        ),
    ),
    ScenarioPlan(
        "sparse-party-participation",
        ("i1", "i2", "i3", "i4", "i5"),
        (GroupPlan("community", ("i1", "i2", "i3", "i4", "i5")),),
        (
            PartyPlan("party-1", 1, ("i1", "i2")),
            PartyPlan("party-2", 3, ("i1", "i2")),
        ),
    ),
    ScenarioPlan(
        "cross-group-party-with-outsider",
        ("i1", "i2", "i3", "i4", "i5"),
        (
            GroupPlan("community-a", ("i1", "i2")),
            GroupPlan("community-b", ("i3", "i4")),
        ),
        (PartyPlan("mixed-party", 1, ("i1", "i3", "i5")),),
    ),
    ScenarioPlan(
        "persistent-affiliation-rare-party-overlap",
        ("i1", "i2", "i3"),
        (GroupPlan("community", ("i1", "i2", "i3")),),
        (
            PartyPlan("party-1", 1, ("i1", "i3")),
            PartyPlan("party-2", 3, ("i1",)),
            PartyPlan("party-3", 5, ("i2", "i3")),
        ),
    ),
    ScenarioPlan(
        "repeated-party-without-group",
        ("i1", "i2", "i3"),
        (),
        (
            PartyPlan("party-1", 1, ("i1", "i2", "i3")),
            PartyPlan("party-2", 3, ("i1", "i2", "i3")),
            PartyPlan("party-3", 5, ("i1", "i2", "i3")),
        ),
    ),
)


def scenario_catalogue() -> tuple[str, ...]:
    """Return scenario identifiers in stable, documented order."""
    return tuple(plan.scenario_id for plan in _PLANS)


def build_scenario(scenario_id: str) -> GroupRegistry:
    """Build one deterministic registry from an explicit multi-person plan.

    Party intervals are one tick long. Group memberships remain open for the
    observation window unless a scenario plan explicitly changes in future.
    """
    if not isinstance(scenario_id, str) or not scenario_id.strip():
        raise ValueError("scenario_id must be a non-empty string")
    plan = next((item for item in _PLANS if item.scenario_id == scenario_id), None)
    if plan is None:
        raise ValueError("unknown scenario")

    registry = GroupRegistry()
    for individual_id in plan.individual_ids:
        registry.add_individual(individual_id)
    for group in plan.groups:
        registry.create_group(group.group_id, 0)
        for individual_id in group.members:
            registry.join_group(individual_id, group.group_id, 0)
    for party in plan.parties:
        end_tick = party.start_tick + 1
        registry.create_party(party.party_id, party.start_tick)
        for individual_id in party.participants:
            registry.join_party(individual_id, party.party_id, party.start_tick)
        for individual_id in party.participants:
            registry.leave_party(individual_id, party.party_id, end_tick)
        registry.close_party(party.party_id, end_tick)
    return registry
