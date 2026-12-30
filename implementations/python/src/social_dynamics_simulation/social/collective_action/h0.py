"""Deterministic, explicit-input H0 collective-action data layer.

This module stores and describes scenario-supplied records. It does not infer
interests, group formation, participation, coordination, contributions, or
outcomes, and it does not mutate any simulation registry.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import isfinite
from typing import Optional, TypeAlias

Numeric: TypeAlias = int | float


@dataclass(frozen=True)
class InterestGroupInput:
    group_id: str
    description: str
    provenance: Optional[str] = None


@dataclass(frozen=True)
class InterestMembershipInput:
    membership_id: str
    group_id: str
    actor_id: str
    start_tick: int
    end_tick: Optional[int] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class InterestClaimInput:
    claim_id: str
    group_id: str
    description: str
    start_tick: int
    end_tick: Optional[int] = None
    actor_positions: tuple[tuple[str, str], ...] = ()
    provenance: Optional[str] = None


@dataclass(frozen=True)
class EpisodeInput:
    episode_id: str
    objective: str
    start_tick: int
    end_tick: Optional[int] = None
    declared_status: str = "UNSPECIFIED"
    related_group_ids: tuple[str, ...] = ()
    issue_ref: Optional[str] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class ParticipationInput:
    participation_id: str
    episode_id: str
    actor_id: str
    participation_status: str
    start_tick: int
    end_tick: Optional[int] = None
    role_label: Optional[str] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class CommitmentInput:
    commitment_id: str
    episode_id: str
    actor_id: str
    description: str
    status: str
    expected_value: Optional[Numeric] = None
    unit: Optional[str] = None
    due_tick: Optional[int] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class ContributionInput:
    contribution_id: str
    episode_id: str
    actor_id: str
    contribution_type: str
    delivery_status: str
    tick: int
    value: Optional[Numeric] = None
    unit: Optional[str] = None
    provenance: Optional[str] = None
    commitment_id: Optional[str] = None


@dataclass(frozen=True)
class CoordinationEventInput:
    event_id: str
    episode_id: str
    sequence: int
    tick: int
    event_type: str
    actor_ids: tuple[str, ...] = ()
    details: Optional[str] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class OutcomeInput:
    outcome_id: str
    episode_id: str
    outcome_status: str
    tick: int
    objective_result: Optional[str] = None
    evidence_ref: Optional[str] = None


@dataclass(frozen=True)
class DistributionInput:
    distribution_id: str
    episode_id: str
    stakeholder_id: str
    effect_type: str
    status: str
    tick: int
    value: Optional[Numeric] = None
    unit: Optional[str] = None
    provenance: Optional[str] = None


@dataclass(frozen=True)
class H0Scenario:
    """Complete immutable collection of scenario-supplied H0 records."""

    actor_ids: tuple[str, ...] = ()
    interest_groups: tuple[InterestGroupInput, ...] = ()
    memberships: tuple[InterestMembershipInput, ...] = ()
    claims: tuple[InterestClaimInput, ...] = ()
    episodes: tuple[EpisodeInput, ...] = ()
    participation: tuple[ParticipationInput, ...] = ()
    commitments: tuple[CommitmentInput, ...] = ()
    contributions: tuple[ContributionInput, ...] = ()
    coordination_events: tuple[CoordinationEventInput, ...] = ()
    outcomes: tuple[OutcomeInput, ...] = ()
    distributions: tuple[DistributionInput, ...] = ()


@dataclass(frozen=True)
class H0Summary:
    actor_count: int
    interest_group_count: int
    membership_count: int
    claim_count: int
    episode_count: int
    participation_count: int
    commitment_count: int
    contribution_count: int
    coordination_event_count: int
    outcome_count: int
    distribution_count: int
    episodes_without_groups: int
    episodes_without_distribution_records: int


@dataclass(frozen=True)
class H0Ledger:
    """Immutable, canonically ordered snapshot of a validated H0 scenario."""

    scenario: H0Scenario

    def __post_init__(self) -> None:
        """Enforce validation and canonicalisation for every construction path."""
        validate_scenario(self.scenario)
        object.__setattr__(self, "scenario", _canonicalise_scenario(self.scenario))


def _require_id(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty string")


def _require_optional_text(value: Optional[str], field: str) -> None:
    if value is not None:
        _require_id(value, field)


def _require_tick(value: int, field: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{field} must be a non-negative integer tick")


def _require_interval(start: int, end: Optional[int], field: str) -> None:
    _require_tick(start, f"{field}.start_tick")
    if end is not None:
        _require_tick(end, f"{field}.end_tick")
        if end <= start:
            raise ValueError(f"{field}.end_tick must be after start_tick")


def _require_numeric(value: Optional[Numeric], field: str) -> None:
    if value is None:
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a finite number or None")
    if isinstance(value, int):
        return
    if not isfinite(value):
        raise ValueError(f"{field} must be a finite number")


def _unique_ids(records: tuple, field: str, namespace: str) -> set[str]:
    identifiers: set[str] = set()
    for record in records:
        identifier = getattr(record, field)
        _require_id(identifier, f"{namespace}.{field}")
        if identifier in identifiers:
            raise ValueError(f"duplicate {namespace} {field}: {identifier}")
        identifiers.add(identifier)
    return identifiers


def _require_reference(value: str, known: set[str], field: str) -> None:
    _require_id(value, field)
    if value not in known:
        raise ValueError(f"{field} references unknown ID: {value}")


def validate_scenario(scenario: H0Scenario) -> None:
    """Validate all H0 records and cross-references; never mutate the input."""
    if not isinstance(scenario, H0Scenario):
        raise ValueError("scenario must be an H0Scenario")

    collection_names = (
        "actor_ids",
        "interest_groups",
        "memberships",
        "claims",
        "episodes",
        "participation",
        "commitments",
        "contributions",
        "coordination_events",
        "outcomes",
        "distributions",
    )
    record_types = {
        "interest_groups": InterestGroupInput,
        "memberships": InterestMembershipInput,
        "claims": InterestClaimInput,
        "episodes": EpisodeInput,
        "participation": ParticipationInput,
        "commitments": CommitmentInput,
        "contributions": ContributionInput,
        "coordination_events": CoordinationEventInput,
        "outcomes": OutcomeInput,
        "distributions": DistributionInput,
    }
    for name in collection_names:
        records = getattr(scenario, name)
        if not isinstance(records, tuple):
            raise ValueError(f"{name} must be a tuple")
        expected_type = record_types.get(name)
        if expected_type is not None and any(
            not isinstance(record, expected_type) for record in records
        ):
            raise ValueError(f"{name} contains an invalid record type")

    actors: set[str] = set()
    for actor_id in scenario.actor_ids:
        _require_id(actor_id, "actor_id")
        if actor_id in actors:
            raise ValueError(f"duplicate actor_id: {actor_id}")
        actors.add(actor_id)

    groups = _unique_ids(scenario.interest_groups, "group_id", "interest group")
    memberships = _unique_ids(scenario.memberships, "membership_id", "membership")
    _ = memberships
    _unique_ids(scenario.claims, "claim_id", "claim")
    episodes = _unique_ids(scenario.episodes, "episode_id", "episode")
    _unique_ids(scenario.participation, "participation_id", "participation")
    _unique_ids(scenario.commitments, "commitment_id", "commitment")
    _unique_ids(scenario.contributions, "contribution_id", "contribution")
    _unique_ids(scenario.coordination_events, "event_id", "coordination event")
    _unique_ids(scenario.outcomes, "outcome_id", "outcome")
    _unique_ids(scenario.distributions, "distribution_id", "distribution")

    for group in scenario.interest_groups:
        _require_id(group.description, "interest_group.description")
        _require_optional_text(group.provenance, "interest_group.provenance")

    for item in scenario.memberships:
        _require_reference(item.group_id, groups, "membership.group_id")
        _require_reference(item.actor_id, actors, "membership.actor_id")
        _require_interval(item.start_tick, item.end_tick, "membership")
        _require_optional_text(item.provenance, "membership.provenance")

    for claim in scenario.claims:
        _require_reference(claim.group_id, groups, "claim.group_id")
        _require_id(claim.description, "claim.description")
        _require_interval(claim.start_tick, claim.end_tick, "claim")
        _require_optional_text(claim.provenance, "claim.provenance")
        if not isinstance(claim.actor_positions, tuple):
            raise ValueError("claim.actor_positions must be a tuple")
        seen_positions: set[str] = set()
        for position_record in claim.actor_positions:
            if not isinstance(position_record, tuple) or len(position_record) != 2:
                raise ValueError(
                    "claim actor positions must be (actor_id, position) tuples"
                )
            actor_id, position = position_record
            _require_reference(actor_id, actors, "claim.actor_id")
            _require_id(position, "claim.position")
            if actor_id in seen_positions:
                raise ValueError(f"duplicate actor position in claim: {actor_id}")
            seen_positions.add(actor_id)

    episode_by_id = {item.episode_id: item for item in scenario.episodes}
    for episode in scenario.episodes:
        _require_id(episode.objective, "episode.objective")
        _require_id(episode.declared_status, "episode.declared_status")
        _require_interval(episode.start_tick, episode.end_tick, "episode")
        _require_optional_text(episode.issue_ref, "episode.issue_ref")
        _require_optional_text(episode.provenance, "episode.provenance")
        if not isinstance(episode.related_group_ids, tuple):
            raise ValueError("episode.related_group_ids must be a tuple")
        for group_id in episode.related_group_ids:
            _require_reference(group_id, groups, "episode.related_group_id")
        if len(set(episode.related_group_ids)) != len(episode.related_group_ids):
            raise ValueError("episode.related_group_ids contains duplicates")

    for item in scenario.participation:
        _require_reference(item.episode_id, episodes, "participation.episode_id")
        _require_reference(item.actor_id, actors, "participation.actor_id")
        _require_id(item.participation_status, "participation.status")
        _require_interval(item.start_tick, item.end_tick, "participation")
        episode = episode_by_id[item.episode_id]
        if item.start_tick < episode.start_tick or (
            episode.end_tick is not None
            and (item.end_tick is None or item.end_tick > episode.end_tick)
        ):
            raise ValueError("participation interval falls outside episode interval")
        _require_optional_text(item.role_label, "participation.role_label")
        _require_optional_text(item.provenance, "participation.provenance")

    for item in scenario.commitments:
        _require_reference(item.episode_id, episodes, "commitment.episode_id")
        _require_reference(item.actor_id, actors, "commitment.actor_id")
        _require_id(item.description, "commitment.description")
        _require_id(item.status, "commitment.status")
        _require_numeric(item.expected_value, "commitment.expected_value")
        if item.expected_value is not None:
            _require_id(item.unit, "commitment.unit")
        elif item.unit is not None:
            _require_id(item.unit, "commitment.unit")
        if item.due_tick is not None:
            _require_tick(item.due_tick, "commitment.due_tick")
        _require_optional_text(item.provenance, "commitment.provenance")

    commitment_by_id = {item.commitment_id: item for item in scenario.commitments}
    for item in scenario.contributions:
        _require_reference(item.episode_id, episodes, "contribution.episode_id")
        _require_reference(item.actor_id, actors, "contribution.actor_id")
        if item.commitment_id is not None:
            _require_reference(
                item.commitment_id, set(commitment_by_id), "contribution.commitment_id"
            )
            commitment = commitment_by_id[item.commitment_id]
            if commitment.episode_id != item.episode_id:
                raise ValueError(
                    "contribution commitment belongs to a different episode"
                )
            if commitment.actor_id != item.actor_id:
                raise ValueError("contribution commitment belongs to a different actor")
        _require_id(item.contribution_type, "contribution.type")
        _require_id(item.delivery_status, "contribution.delivery_status")
        _require_tick(item.tick, "contribution.tick")
        episode = episode_by_id[item.episode_id]
        if item.tick < episode.start_tick or (
            episode.end_tick is not None and item.tick >= episode.end_tick
        ):
            raise ValueError("contribution tick falls outside episode interval")
        _require_numeric(item.value, "contribution.value")
        if item.value is not None:
            _require_id(item.unit, "contribution.unit")
        elif item.unit is not None:
            _require_id(item.unit, "contribution.unit")
        _require_optional_text(item.provenance, "contribution.provenance")

    event_sequences: set[tuple[str, int, int]] = set()
    for item in scenario.coordination_events:
        _require_reference(item.episode_id, episodes, "event.episode_id")
        _require_tick(item.tick, "event.tick")
        if (
            isinstance(item.sequence, bool)
            or not isinstance(item.sequence, int)
            or item.sequence < 1
        ):
            raise ValueError("event.sequence must be a positive integer")
        _require_id(item.event_type, "event.event_type")
        episode = episode_by_id[item.episode_id]
        if item.tick < episode.start_tick or (
            episode.end_tick is not None and item.tick >= episode.end_tick
        ):
            raise ValueError("event tick falls outside episode interval")
        key = (item.episode_id, item.tick, item.sequence)
        if key in event_sequences:
            raise ValueError("duplicate event sequence within episode and tick")
        event_sequences.add(key)
        if not isinstance(item.actor_ids, tuple):
            raise ValueError("event.actor_ids must be a tuple")
        for actor_id in item.actor_ids:
            _require_reference(actor_id, actors, "event.actor_id")
        if len(set(item.actor_ids)) != len(item.actor_ids):
            raise ValueError("event.actor_ids contains duplicates")
        _require_optional_text(item.details, "event.details")
        _require_optional_text(item.provenance, "event.provenance")

    for item in scenario.outcomes:
        _require_reference(item.episode_id, episodes, "outcome.episode_id")
        _require_id(item.outcome_status, "outcome.status")
        _require_tick(item.tick, "outcome.tick")
        episode = episode_by_id[item.episode_id]
        if item.tick < episode.start_tick or (
            episode.end_tick is not None and item.tick >= episode.end_tick
        ):
            raise ValueError("outcome tick falls outside episode interval")
        _require_optional_text(item.objective_result, "outcome.objective_result")
        _require_optional_text(item.evidence_ref, "outcome.evidence_ref")

    for item in scenario.distributions:
        _require_reference(item.episode_id, episodes, "distribution.episode_id")
        _require_id(item.stakeholder_id, "distribution.stakeholder_id")
        _require_id(item.effect_type, "distribution.effect_type")
        _require_id(item.status, "distribution.status")
        _require_tick(item.tick, "distribution.tick")
        _require_numeric(item.value, "distribution.value")
        if item.value is not None:
            _require_id(item.unit, "distribution.unit")
        elif item.unit is not None:
            _require_id(item.unit, "distribution.unit")
        episode = episode_by_id[item.episode_id]
        if item.tick < episode.start_tick or (
            episode.end_tick is not None and item.tick >= episode.end_tick
        ):
            raise ValueError("distribution tick falls outside episode interval")
        _require_optional_text(item.provenance, "distribution.provenance")


def _canonicalise_scenario(scenario: H0Scenario) -> H0Scenario:
    """Return a detached scenario with all unordered collections canonicalised."""
    return H0Scenario(
        actor_ids=tuple(sorted(scenario.actor_ids)),
        interest_groups=tuple(
            sorted(scenario.interest_groups, key=lambda x: x.group_id)
        ),
        memberships=tuple(
            sorted(
                scenario.memberships,
                key=lambda x: (x.group_id, x.actor_id, x.start_tick, x.membership_id),
            )
        ),
        claims=tuple(
            replace(
                item,
                actor_positions=tuple(sorted(item.actor_positions, key=lambda x: x[0])),
            )
            for item in sorted(scenario.claims, key=lambda x: x.claim_id)
        ),
        episodes=tuple(
            replace(item, related_group_ids=tuple(sorted(item.related_group_ids)))
            for item in sorted(scenario.episodes, key=lambda x: x.episode_id)
        ),
        participation=tuple(
            sorted(
                scenario.participation,
                key=lambda x: (
                    x.episode_id,
                    x.actor_id,
                    x.start_tick,
                    x.participation_id,
                ),
            )
        ),
        commitments=tuple(sorted(scenario.commitments, key=lambda x: x.commitment_id)),
        contributions=tuple(
            sorted(
                scenario.contributions,
                key=lambda x: (x.episode_id, x.tick, x.contribution_id),
            )
        ),
        coordination_events=tuple(
            replace(item, actor_ids=tuple(sorted(item.actor_ids)))
            for item in sorted(
                scenario.coordination_events,
                key=lambda x: (x.episode_id, x.tick, x.sequence, x.event_id),
            )
        ),
        outcomes=tuple(
            sorted(
                scenario.outcomes, key=lambda x: (x.episode_id, x.tick, x.outcome_id)
            )
        ),
        distributions=tuple(
            sorted(
                scenario.distributions,
                key=lambda x: (
                    x.episode_id,
                    x.tick,
                    x.stakeholder_id,
                    x.distribution_id,
                ),
            )
        ),
    )


def build_h0_ledger(scenario: H0Scenario) -> H0Ledger:
    """Validate and return a detached, immutable, deterministically ordered ledger."""
    return H0Ledger(scenario=scenario)


def summarise_h0(ledger: H0Ledger) -> H0Summary:
    """Return descriptive counts and explicit coverage gaps; infer no causes."""
    if not isinstance(ledger, H0Ledger):
        raise ValueError("ledger must be an H0Ledger")
    scenario = ledger.scenario
    episode_ids = {item.episode_id for item in scenario.episodes}
    episodes_with_distribution = {item.episode_id for item in scenario.distributions}
    return H0Summary(
        actor_count=len(scenario.actor_ids),
        interest_group_count=len(scenario.interest_groups),
        membership_count=len(scenario.memberships),
        claim_count=len(scenario.claims),
        episode_count=len(scenario.episodes),
        participation_count=len(scenario.participation),
        commitment_count=len(scenario.commitments),
        contribution_count=len(scenario.contributions),
        coordination_event_count=len(scenario.coordination_events),
        outcome_count=len(scenario.outcomes),
        distribution_count=len(scenario.distributions),
        episodes_without_groups=sum(
            not item.related_group_ids for item in scenario.episodes
        ),
        episodes_without_distribution_records=len(
            episode_ids - episodes_with_distribution
        ),
    )
