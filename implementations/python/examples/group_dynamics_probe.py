"""Run a deterministic V3 group/party representation probe.

From implementations/python:
    PYTHONPATH=src python examples/group_dynamics_probe.py

The output is descriptive synthetic data, not an empirical prediction.
"""
from __future__ import annotations

import json

from social_dynamics_simulation.social.groups.diagnostics import (
    group_size_series,
    membership_durations,
    party_affiliation_profile,
)
from social_dynamics_simulation.social.groups.model import GroupRegistry


def build_probe() -> GroupRegistry:
    registry = GroupRegistry()
    for person in ("A", "B", "C", "D", "E", "visitor"):
        registry.add_individual(person)

    registry.create_group("community-west", 0)
    registry.create_group("community-east", 0)
    for person in ("A", "B", "C", "D"):
        registry.join_group(person, "community-west", 0)
    registry.join_group("E", "community-east", 0)

    parties = (
        ("morning-party", 1, ("A", "B")),
        ("afternoon-party", 2, ("C", "D")),
        ("mixed-party", 3, ("A", "E", "visitor")),
    )
    for party_id, start_tick, people in parties:
        registry.create_party(party_id, start_tick)
        for person in people:
            registry.join_party(person, party_id, start_tick)
        for person in people:
            registry.leave_party(person, party_id, start_tick + 1)
        registry.close_party(party_id, start_tick + 1)
    return registry


def build_report(registry: GroupRegistry) -> dict:
    return {
        "note": "Synthetic representational probe; not an empirical prediction.",
        "persistent_group_sizes": group_size_series(
            registry, "community-west", range(0, 5)
        ),
        "party_profiles": {
            "morning-party": party_affiliation_profile(
                registry, "morning-party", 1
            ),
            "afternoon-party": party_affiliation_profile(
                registry, "afternoon-party", 2
            ),
            "mixed-party": party_affiliation_profile(
                registry, "mixed-party", 3
            ),
        },
        "membership_episodes": membership_durations(
            registry, "community-west", 4
        ),
    }


def main() -> None:
    print(json.dumps(build_report(build_probe()), indent=2))


if __name__ == "__main__":
    main()
