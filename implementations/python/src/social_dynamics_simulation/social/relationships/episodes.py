"""Explicit, time-bounded relationship assertions for V3.

This ledger records relationships supplied by an external process or dataset.
It does not infer relationships from interactions, co-presence, kinship, or
group membership. Directed and undirected relationships remain distinct.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional

from social_dynamics_simulation.core.history.records import RunHistoryRecorder


@dataclass(frozen=True)
class RelationshipEpisode:
    episode_id: int
    source_id: str
    target_id: str
    relationship_type: str
    directed: bool
    start_tick: int
    end_tick: Optional[int]
    evidence_ref: str


@dataclass(frozen=True)
class RelationshipEvent:
    sequence: int
    event_type: str
    tick: int
    episode_id: int
    source_id: str
    target_id: str
    relationship_type: str
    evidence_ref: str


class RelationshipEpisodeLedger:
    """Append-only lifecycle event log with immutable episode snapshots.

    Episode intervals are half-open [start_tick, end_tick). A missing end
    denotes an active episode. No relationship type or valence is prescribed.
    """

    def __init__(self, history_recorder: RunHistoryRecorder | None = None) -> None:
        if history_recorder is not None and not isinstance(
            history_recorder, RunHistoryRecorder
        ):
            raise TypeError("history_recorder must be a RunHistoryRecorder or None")
        self._history_recorder = history_recorder
        self._episodes: list[RelationshipEpisode] = []
        self._events: list[RelationshipEvent] = []

    @staticmethod
    def _require_text(value: str, name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string")
        return value

    @staticmethod
    def _require_tick(tick: int) -> int:
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
            raise ValueError("tick must be a non-negative integer")
        return tick

    @staticmethod
    def _require_episode_id(episode_id: int) -> int:
        if (
            isinstance(episode_id, bool)
            or not isinstance(episode_id, int)
            or episode_id < 1
        ):
            raise ValueError("episode_id must be a positive integer")
        return episode_id

    def _check_event_tick(self, tick: int) -> None:
        if self._events and tick < self._events[-1].tick:
            raise ValueError("tick cannot precede the previous ledger event")

    def bind_history_recorder(self, recorder: RunHistoryRecorder | None) -> None:
        """Attach or detach this ledger from a run-scoped history recorder."""
        if recorder is not None and not isinstance(recorder, RunHistoryRecorder):
            raise TypeError("recorder must be a RunHistoryRecorder or None")
        self._history_recorder = recorder

    @property
    def episodes(self) -> tuple[RelationshipEpisode, ...]:
        return tuple(self._episodes)

    @property
    def events(self) -> tuple[RelationshipEvent, ...]:
        return tuple(self._events)

    def _record(self, event_type: str, tick: int, episode: RelationshipEpisode) -> None:
        event = RelationshipEvent(
            sequence=len(self._events) + 1,
            event_type=event_type,
            tick=tick,
            episode_id=episode.episode_id,
            source_id=episode.source_id,
            target_id=episode.target_id,
            relationship_type=episode.relationship_type,
            evidence_ref=episode.evidence_ref,
        )
        if self._history_recorder is not None:
            self._history_recorder.record_model_event(
                tick,
                event_type,
                {
                    "episode_id": episode.episode_id,
                    "source_id": episode.source_id,
                    "target_id": episode.target_id,
                    "relationship_type": episode.relationship_type,
                    "directed": episode.directed,
                    "start_tick": episode.start_tick,
                    "end_tick": episode.end_tick,
                    "evidence_ref": episode.evidence_ref,
                },
            )
        self._events.append(event)

    @staticmethod
    def _identity(
        source_id: str, target_id: str, relationship_type: str, directed: bool
    ) -> tuple[str, str, str, bool]:
        if not directed and target_id < source_id:
            source_id, target_id = target_id, source_id
        return source_id, target_id, relationship_type, directed

    def start_episode(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str,
        start_tick: int,
        evidence_ref: str,
        *,
        directed: bool = False,
    ) -> RelationshipEpisode:
        source_id = self._require_text(source_id, "source_id")
        target_id = self._require_text(target_id, "target_id")
        relationship_type = self._require_text(relationship_type, "relationship_type")
        evidence_ref = self._require_text(evidence_ref, "evidence_ref")
        start_tick = self._require_tick(start_tick)
        if source_id == target_id:
            raise ValueError("a relationship episode requires two distinct individuals")
        if not isinstance(directed, bool):
            raise ValueError("directed must be a boolean")
        self._check_event_tick(start_tick)

        identity = self._identity(source_id, target_id, relationship_type, directed)
        if any(
            self._identity(
                item.source_id, item.target_id, item.relationship_type, item.directed
            )
            == identity
            and item.end_tick is None
            for item in self._episodes
        ):
            raise ValueError(
                "an episode with this relationship identity is already active"
            )

        if not directed and target_id < source_id:
            source_id, target_id = target_id, source_id
        episode = RelationshipEpisode(
            episode_id=len(self._episodes) + 1,
            source_id=source_id,
            target_id=target_id,
            relationship_type=relationship_type,
            directed=directed,
            start_tick=start_tick,
            end_tick=None,
            evidence_ref=evidence_ref,
        )
        self._record("RELATIONSHIP_STARTED", start_tick, episode)
        self._episodes.append(episode)
        return episode

    def end_episode(
        self, episode_id: int, end_tick: int, evidence_ref: str
    ) -> RelationshipEpisode:
        episode_id = self._require_episode_id(episode_id)
        end_tick = self._require_tick(end_tick)
        evidence_ref = self._require_text(evidence_ref, "evidence_ref")
        self._check_event_tick(end_tick)
        episode = next(
            (item for item in self._episodes if item.episode_id == episode_id), None
        )
        if episode is None:
            raise ValueError("unknown relationship episode")
        if episode.end_tick is not None:
            raise ValueError("relationship episode is already closed")
        if end_tick <= episode.start_tick:
            raise ValueError("episode end must be after its start")
        index = self._episodes.index(episode)
        closed = replace(episode, end_tick=end_tick, evidence_ref=evidence_ref)
        self._record("RELATIONSHIP_ENDED", end_tick, closed)
        self._episodes[index] = closed
        return closed

    def active_at(self, tick: int) -> tuple[RelationshipEpisode, ...]:
        tick = self._require_tick(tick)
        return tuple(
            item
            for item in self._episodes
            if item.start_tick <= tick
            and (item.end_tick is None or tick < item.end_tick)
        )

    def history_for(self, individual_id: str) -> tuple[RelationshipEpisode, ...]:
        individual_id = self._require_text(individual_id, "individual_id")
        return tuple(
            item
            for item in self._episodes
            if item.source_id == individual_id or item.target_id == individual_id
        )
