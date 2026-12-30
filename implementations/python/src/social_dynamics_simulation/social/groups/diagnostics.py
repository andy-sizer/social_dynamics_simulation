"""Descriptive diagnostics for synthetic V3 group/party schedules.

These functions summarize explicitly recorded membership. They do not infer
affiliation or claim that any synthetic schedule is empirically realistic.
"""

from __future__ import annotations

from itertools import combinations
from typing import Iterable

from social_dynamics_simulation.social.groups.model import GroupRegistry


def _tick(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("tick must be a non-negative integer")
    return value


def group_size_series(
    registry: GroupRegistry, group_id: str, ticks: Iterable[int]
) -> tuple[tuple[int, int], ...]:
    """Return (tick, active membership count) in the caller's tick order."""
    points = tuple(_tick(tick) for tick in ticks)
    return tuple((tick, len(registry.group_members(group_id, tick))) for tick in points)


def party_members_at(
    registry: GroupRegistry, party_id: str, tick: int
) -> tuple[str, ...]:
    """Return sorted party participants active at tick."""
    tick = _tick(tick)
    if party_id not in {party.party_id for party in registry.parties}:
        raise ValueError("unknown party")
    participants = {
        item.individual_id
        for item in registry.party_memberships
        if item.party_id == party_id
        and item.start_tick <= tick
        and (item.end_tick is None or tick < item.end_tick)
    }
    return tuple(sorted(participants))


def party_affiliation_profile(
    registry: GroupRegistry, party_id: str, tick: int
) -> dict:
    """Describe how a temporary party relates to persistent affiliations.

    A participant is an outsider for this diagnostic when they have no active
    group membership at the queried tick. Pair categories are mutually
    exclusive: shared-group, affiliated-but-no-shared-group, or outsider pair.
    """
    tick = _tick(tick)
    participants = party_members_at(registry, party_id, tick)
    affiliations = {}
    for person_id in participants:
        affiliations[person_id] = tuple(
            sorted(
                {
                    item.group_id
                    for item in registry.group_memberships
                    if item.individual_id == person_id
                    and item.start_tick <= tick
                    and (item.end_tick is None or tick < item.end_tick)
                }
            )
        )

    shared_group_pairs = 0
    separate_group_pairs = 0
    outsider_pairs = 0
    for left, right in combinations(participants, 2):
        left_groups = set(affiliations[left])
        right_groups = set(affiliations[right])
        if not left_groups or not right_groups:
            outsider_pairs += 1
        elif left_groups.intersection(right_groups):
            shared_group_pairs += 1
        else:
            separate_group_pairs += 1

    outsiders = tuple(
        sorted(person_id for person_id, groups in affiliations.items() if not groups)
    )
    return {
        "party_id": party_id,
        "tick": tick,
        "participants": participants,
        "outsiders": outsiders,
        "affiliations": tuple(
            (person, affiliations[person]) for person in participants
        ),
        "shared_group_pairs": shared_group_pairs,
        "separate_group_pairs": separate_group_pairs,
        "outsider_pairs": outsider_pairs,
    }


def membership_durations(
    registry: GroupRegistry, group_id: str, through_tick: int
) -> tuple[tuple[str, int], ...]:
    """Return (membership ID, person, start, observed end, duration) per episode."""
    through_tick = _tick(through_tick)
    if group_id not in {group.group_id for group in registry.groups}:
        raise ValueError("unknown group")
    durations = []
    for item in registry.group_memberships:
        if item.group_id != group_id:
            continue
        if through_tick < item.start_tick:
            raise ValueError("observation tick precedes a membership start")
        end = (
            min(item.end_tick, through_tick)
            if item.end_tick is not None
            else through_tick
        )
        durations.append(
            (
                item.membership_id,
                item.individual_id,
                item.start_tick,
                end,
                end - item.start_tick,
            )
        )
    return tuple(durations)
