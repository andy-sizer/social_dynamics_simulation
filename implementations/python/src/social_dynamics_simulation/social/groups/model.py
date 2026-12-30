"""Provisional V3 social-group and party registry.

This is an intentionally small data-layer prototype. It records explicit,
time-bounded affiliations; it does not infer social groups or implement
behavioural/scientific mechanisms.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional

from social_dynamics_simulation.core.history.records import RunHistoryRecorder


@dataclass(frozen=True)
class SocialGroup:
    group_id: str
    created_tick: int
    status: str = "ACTIVE"
    dissolved_tick: Optional[int] = None


@dataclass(frozen=True)
class GroupMembership:
    membership_id: int
    individual_id: str
    group_id: str
    start_tick: int
    end_tick: Optional[int] = None
    reason: Optional[str] = None


@dataclass(frozen=True)
class Party:
    party_id: str
    created_tick: int
    activity: Optional[str] = None
    status: str = "ACTIVE"
    closed_tick: Optional[int] = None


@dataclass(frozen=True)
class PartyMembership:
    party_membership_id: int
    individual_id: str
    party_id: str
    start_tick: int
    end_tick: Optional[int] = None


@dataclass(frozen=True)
class RegistryEvent:
    sequence: int
    event_type: str
    tick: int
    individual_id: Optional[str] = None
    group_id: Optional[str] = None
    party_id: Optional[str] = None
    membership_id: Optional[int] = None
    party_membership_id: Optional[int] = None
    reason: Optional[str] = None


class GroupRegistry:
    """In-memory registry for explicit group/party affiliation histories.

    Model ticks are non-negative integers. Membership intervals are half-open:
    [start_tick, end_tick); a null end denotes an active interval.
    """

    def __init__(self, history_recorder: RunHistoryRecorder | None = None) -> None:
        if history_recorder is not None and not isinstance(
            history_recorder, RunHistoryRecorder
        ):
            raise TypeError("history_recorder must be a RunHistoryRecorder or None")
        self._history_recorder = history_recorder
        self._individuals: set[str] = set()
        self._groups: dict[str, SocialGroup] = {}
        self._group_memberships: list[GroupMembership] = []
        self._parties: dict[str, Party] = {}
        self._party_memberships: list[PartyMembership] = []
        self._events: list[RegistryEvent] = []
        self._next_membership_id = 1
        self._next_party_membership_id = 1

    def bind_history_recorder(self, recorder: RunHistoryRecorder | None) -> None:
        """Attach or detach this ledger from a run-scoped history recorder."""
        if recorder is not None and not isinstance(recorder, RunHistoryRecorder):
            raise TypeError("recorder must be a RunHistoryRecorder or None")
        self._history_recorder = recorder

    @property
    def events(self) -> tuple[RegistryEvent, ...]:
        return tuple(self._events)

    @property
    def individuals(self) -> tuple[str, ...]:
        """Return all registered individual IDs in stable order."""
        return tuple(sorted(self._individuals))

    @property
    def groups(self) -> tuple[SocialGroup, ...]:
        return tuple(self._groups[key] for key in sorted(self._groups))

    @property
    def group_memberships(self) -> tuple[GroupMembership, ...]:
        return tuple(self._group_memberships)

    @property
    def parties(self) -> tuple[Party, ...]:
        return tuple(self._parties[key] for key in sorted(self._parties))

    @property
    def party_memberships(self) -> tuple[PartyMembership, ...]:
        return tuple(self._party_memberships)

    @staticmethod
    def _require_id(name: str, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
        return value

    @staticmethod
    def _require_tick(tick: int) -> int:
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
            raise ValueError("tick must be a non-negative integer")
        return tick

    def _check_event_tick(self, tick: int) -> None:
        if self._events and tick < self._events[-1].tick:
            raise ValueError("tick cannot precede the previous registry event")

    def _record(
        self,
        event_type: str,
        tick: int,
        *,
        individual_id: Optional[str] = None,
        group_id: Optional[str] = None,
        party_id: Optional[str] = None,
        membership_id: Optional[int] = None,
        party_membership_id: Optional[int] = None,
        reason: Optional[str] = None,
    ) -> None:
        event = RegistryEvent(
            sequence=len(self._events) + 1,
            event_type=event_type,
            tick=tick,
            individual_id=individual_id,
            group_id=group_id,
            party_id=party_id,
            membership_id=membership_id,
            party_membership_id=party_membership_id,
            reason=reason,
        )
        if self._history_recorder is not None:
            self._history_recorder.record_model_event(
                tick,
                event_type,
                {
                    "individual_id": individual_id,
                    "group_id": group_id,
                    "party_id": party_id,
                    "membership_id": membership_id,
                    "party_membership_id": party_membership_id,
                    "reason": reason,
                },
            )
        self._events.append(event)

    def add_individual(self, individual_id: str, tick: int | None = None) -> None:
        """Register an individual.

        When history recording is bound, a tick is mandatory so dynamic
        population additions cannot silently bypass the logical-run history.
        """
        individual_id = self._require_id("individual_id", individual_id)
        if individual_id in self._individuals:
            raise ValueError("individual already exists")
        if tick is None:
            if self._history_recorder is not None:
                raise ValueError("tick is required when recording individual additions")
        else:
            tick = self._require_tick(tick)
            self._check_event_tick(tick)
            self._record("INDIVIDUAL_ADDED", tick, individual_id=individual_id)
        self._individuals.add(individual_id)

    def create_group(self, group_id: str, tick: int) -> SocialGroup:
        group_id = self._require_id("group_id", group_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        if group_id in self._groups:
            raise ValueError("group already exists")
        group = SocialGroup(group_id=group_id, created_tick=tick)
        self._record("GROUP_CREATED", tick, group_id=group_id)
        self._groups[group_id] = group
        return group

    def _active_group_membership(
        self, individual_id: str, group_id: str
    ) -> Optional[GroupMembership]:
        for membership in reversed(self._group_memberships):
            if (
                membership.individual_id == individual_id
                and membership.group_id == group_id
                and membership.end_tick is None
            ):
                return membership
        return None

    def join_group(
        self,
        individual_id: str,
        group_id: str,
        tick: int,
        reason: Optional[str] = None,
    ) -> GroupMembership:
        individual_id = self._require_id("individual_id", individual_id)
        group_id = self._require_id("group_id", group_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        if individual_id not in self._individuals:
            raise ValueError("unknown individual")
        group = self._groups.get(group_id)
        if group is None:
            raise ValueError("unknown group")
        if group.status != "ACTIVE":
            raise ValueError("cannot join a dissolved group")
        if self._active_group_membership(individual_id, group_id):
            raise ValueError("individual already has active group membership")
        membership = GroupMembership(
            self._next_membership_id, individual_id, group_id, tick, reason=reason
        )
        self._record(
            "MEMBER_JOINED",
            tick,
            individual_id=individual_id,
            group_id=group_id,
            membership_id=membership.membership_id,
            reason=reason,
        )
        self._next_membership_id += 1
        self._group_memberships.append(membership)
        return membership

    def leave_group(
        self,
        individual_id: str,
        group_id: str,
        tick: int,
        reason: Optional[str] = None,
    ) -> GroupMembership:
        individual_id = self._require_id("individual_id", individual_id)
        group_id = self._require_id("group_id", group_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        membership = self._active_group_membership(individual_id, group_id)
        if membership is None:
            raise ValueError("no active group membership")
        if tick <= membership.start_tick:
            raise ValueError("membership end must be after its start")
        index = self._group_memberships.index(membership)
        closed = replace(membership, end_tick=tick)
        self._record(
            "MEMBER_LEFT",
            tick,
            individual_id=individual_id,
            group_id=group_id,
            membership_id=closed.membership_id,
            reason=reason,
        )
        self._group_memberships[index] = closed
        return closed

    def group_members(self, group_id: str, tick: int) -> tuple[str, ...]:
        group_id = self._require_id("group_id", group_id)
        tick = self._require_tick(tick)
        if group_id not in self._groups:
            raise ValueError("unknown group")
        members = {
            item.individual_id
            for item in self._group_memberships
            if item.group_id == group_id
            and item.start_tick <= tick
            and (item.end_tick is None or tick < item.end_tick)
        }
        return tuple(sorted(members))

    def dissolve_group(self, group_id: str, tick: int) -> SocialGroup:
        group_id = self._require_id("group_id", group_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        group = self._groups.get(group_id)
        if group is None:
            raise ValueError("unknown group")
        if group.status != "ACTIVE":
            raise ValueError("group is already dissolved")
        if self.group_members(group_id, tick):
            raise ValueError("cannot dissolve a group with active members")
        dissolved = replace(group, status="DISSOLVED", dissolved_tick=tick)
        self._record("GROUP_DISSOLVED", tick, group_id=group_id)
        self._groups[group_id] = dissolved
        return dissolved

    def create_party(
        self, party_id: str, tick: int, activity: Optional[str] = None
    ) -> Party:
        party_id = self._require_id("party_id", party_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        if party_id in self._parties:
            raise ValueError("party already exists")
        party = Party(party_id=party_id, created_tick=tick, activity=activity)
        self._record("PARTY_CREATED", tick, party_id=party_id, reason=activity)
        self._parties[party_id] = party
        return party

    def _active_party_membership(
        self, individual_id: str, party_id: str
    ) -> Optional[PartyMembership]:
        for membership in reversed(self._party_memberships):
            if (
                membership.individual_id == individual_id
                and membership.party_id == party_id
                and membership.end_tick is None
            ):
                return membership
        return None

    def join_party(
        self, individual_id: str, party_id: str, tick: int
    ) -> PartyMembership:
        individual_id = self._require_id("individual_id", individual_id)
        party_id = self._require_id("party_id", party_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        if individual_id not in self._individuals:
            raise ValueError("unknown individual")
        party = self._parties.get(party_id)
        if party is None:
            raise ValueError("unknown party")
        if party.status != "ACTIVE":
            raise ValueError("cannot join a closed party")
        if self._active_party_membership(individual_id, party_id):
            raise ValueError("individual already participates in this party")
        membership = PartyMembership(
            self._next_party_membership_id, individual_id, party_id, tick
        )
        self._record(
            "PARTY_MEMBER_JOINED",
            tick,
            individual_id=individual_id,
            party_id=party_id,
            party_membership_id=membership.party_membership_id,
        )
        self._next_party_membership_id += 1
        self._party_memberships.append(membership)
        return membership

    def leave_party(
        self, individual_id: str, party_id: str, tick: int
    ) -> PartyMembership:
        individual_id = self._require_id("individual_id", individual_id)
        party_id = self._require_id("party_id", party_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        membership = self._active_party_membership(individual_id, party_id)
        if membership is None:
            raise ValueError("no active party membership")
        if tick <= membership.start_tick:
            raise ValueError("party membership end must be after its start")
        index = self._party_memberships.index(membership)
        closed = replace(membership, end_tick=tick)
        self._record(
            "PARTY_MEMBER_LEFT",
            tick,
            individual_id=individual_id,
            party_id=party_id,
            party_membership_id=closed.party_membership_id,
        )
        self._party_memberships[index] = closed
        return closed

    def close_party(self, party_id: str, tick: int) -> Party:
        party_id = self._require_id("party_id", party_id)
        tick = self._require_tick(tick)
        self._check_event_tick(tick)
        party = self._parties.get(party_id)
        if party is None:
            raise ValueError("unknown party")
        if party.status != "ACTIVE":
            raise ValueError("party is already closed")
        if any(
            item.party_id == party_id and item.end_tick is None
            for item in self._party_memberships
        ):
            raise ValueError("cannot close a party with active participants")
        closed = replace(party, status="CLOSED", closed_tick=tick)
        self._record("PARTY_CLOSED", tick, party_id=party_id)
        self._parties[party_id] = closed
        return closed
