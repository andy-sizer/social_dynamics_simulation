"""Descriptive diagnostics for deterministic multi-individual party schedules.

These functions report explicit party participation only. Not appearing in a
recorded party is not evidence of social isolation or absence of other ties.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from social_dynamics_simulation.social.groups.model import GroupRegistry


@dataclass(frozen=True)
class RosterTurnover:
    from_tick: int
    to_tick: int
    jaccard_similarity: float | None


def _ticks(values: Iterable[int]) -> tuple[int, ...]:
    ticks = tuple(values)
    for tick in ticks:
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
            raise ValueError("ticks must be non-negative integers")
    if any(right < left for left, right in zip(ticks, ticks[1:])):
        raise ValueError("ticks must be non-decreasing")
    return ticks


def party_size_series(
    registry: GroupRegistry, party_id: str, ticks: Iterable[int]
) -> tuple[tuple[int, int], ...]:
    """Return the active roster size for one party at each requested tick."""
    from .diagnostics import party_members_at

    return tuple(
        (tick, len(party_members_at(registry, party_id, tick)))
        for tick in _ticks(ticks)
    )


def individual_party_presence(
    registry: GroupRegistry, individual_ids: Iterable[str], ticks: Iterable[int]
) -> tuple[tuple[str, tuple[tuple[int, bool], ...]], ...]:
    """Report whether each named person is in any recorded party at each tick."""
    people = tuple(individual_ids)
    if any(not isinstance(person, str) or not person.strip() for person in people):
        raise ValueError("individual IDs must be non-empty strings")
    if len(set(people)) != len(people):
        raise ValueError("individual IDs must be unique")
    sampled_ticks = _ticks(ticks)
    result = []
    for person in people:
        observations = []
        for tick in sampled_ticks:
            present = any(
                item.individual_id == person
                and item.start_tick <= tick
                and (item.end_tick is None or tick < item.end_tick)
                for item in registry.party_memberships
            )
            observations.append((tick, present))
        result.append((person, tuple(observations)))
    return tuple(result)


def party_roster_turnover(
    registry: GroupRegistry, party_id: str, ticks: Iterable[int]
) -> tuple[RosterTurnover, ...]:
    """Return Jaccard similarity for consecutive sampled rosters.

    Similarity is None only when both consecutive rosters are empty. A value
    of 0.0 means no shared participants; 1.0 means identical non-empty sets.
    """
    from social_dynamics_simulation.social.groups.diagnostics import party_members_at

    sampled_ticks = _ticks(ticks)
    rosters = [
        set(party_members_at(registry, party_id, tick)) for tick in sampled_ticks
    ]
    results = []
    for index in range(len(sampled_ticks) - 1):
        left, right = rosters[index], rosters[index + 1]
        union = left | right
        similarity = len(left & right) / len(union) if union else None
        results.append(
            RosterTurnover(sampled_ticks[index], sampled_ticks[index + 1], similarity)
        )
    return tuple(results)
