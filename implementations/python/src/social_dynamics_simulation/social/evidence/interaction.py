"""Typed, time-varying dyadic interaction observations for V3.

This is an evidence ledger, not a relationship-strength or affiliation model.
A recorded observation window may be complete or partial. No event in a
partial window is unknown; no event in a complete window means only that no
interaction of the coded types was recorded during that window.
"""

from __future__ import annotations

from dataclasses import dataclass

from social_dynamics_simulation.core.history.records import RunHistoryRecorder

INTERACTION_TYPES = (
    "cooperation",
    "care",
    "conflict",
    "avoidance",
    "neutral_association",
)


@dataclass(frozen=True)
class ObservationWindow:
    pair: tuple[str, str]
    tick: int
    complete: bool


@dataclass(frozen=True)
class InteractionEvent:
    event_id: int
    actor_id: str
    target_id: str
    tick: int
    interaction_type: str

    @property
    def pair(self) -> tuple[str, str]:
        return tuple(sorted((self.actor_id, self.target_id)))


@dataclass(frozen=True)
class InteractionCount:
    pair: tuple[str, str]
    interaction_type: str
    count: int


class SocialInteractionEvidence:
    """Append-only ledger of observation windows and typed directed events."""

    def __init__(self, history_recorder: RunHistoryRecorder | None = None) -> None:
        if history_recorder is not None and not isinstance(
            history_recorder, RunHistoryRecorder
        ):
            raise TypeError("history_recorder must be a RunHistoryRecorder or None")
        self._history_recorder = history_recorder
        self._windows: list[ObservationWindow] = []
        self._events: list[InteractionEvent] = []

    def bind_history_recorder(self, recorder: RunHistoryRecorder | None) -> None:
        """Attach or detach this ledger from a run-scoped history recorder."""
        if recorder is not None and not isinstance(recorder, RunHistoryRecorder):
            raise TypeError("recorder must be a RunHistoryRecorder or None")
        self._history_recorder = recorder

    @staticmethod
    def _validate_id(value: str, label: str) -> None:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} must be a non-empty string")

    @staticmethod
    def _validate_tick(tick: int) -> None:
        if isinstance(tick, bool) or not isinstance(tick, int) or tick < 0:
            raise ValueError("tick must be a non-negative integer")

    @property
    def windows(self) -> tuple[ObservationWindow, ...]:
        return tuple(self._windows)

    @property
    def events(self) -> tuple[InteractionEvent, ...]:
        return tuple(self._events)

    def record_window(
        self, first_id: str, second_id: str, tick: int, *, complete: bool = False
    ) -> ObservationWindow:
        self._validate_id(first_id, "first_id")
        self._validate_id(second_id, "second_id")
        self._validate_tick(tick)
        if first_id == second_id:
            raise ValueError("an observation window requires two distinct individuals")
        if not isinstance(complete, bool):
            raise ValueError("complete must be a boolean")
        pair = tuple(sorted((first_id, second_id)))
        if any(item.pair == pair and item.tick == tick for item in self._windows):
            raise ValueError("duplicate observation window for dyad and tick")
        item = ObservationWindow(pair, tick, complete)
        if self._history_recorder is not None:
            self._history_recorder.record_observation(
                tick,
                "interaction_observation_window",
                {"pair": list(pair), "complete": complete},
            )
        self._windows.append(item)
        return item

    def record_interaction(
        self,
        actor_id: str,
        target_id: str,
        tick: int,
        interaction_type: str,
    ) -> InteractionEvent:
        self._validate_id(actor_id, "actor_id")
        self._validate_id(target_id, "target_id")
        self._validate_tick(tick)
        if actor_id == target_id:
            raise ValueError("an interaction requires two distinct individuals")
        if interaction_type not in INTERACTION_TYPES:
            raise ValueError("unknown interaction_type")
        pair = tuple(sorted((actor_id, target_id)))
        if not any(item.pair == pair and item.tick == tick for item in self._windows):
            raise ValueError("interaction requires a recorded observation window")
        if any(
            item.actor_id == actor_id
            and item.target_id == target_id
            and item.tick == tick
            and item.interaction_type == interaction_type
            for item in self._events
        ):
            raise ValueError("duplicate typed interaction event")
        event = InteractionEvent(
            len(self._events) + 1, actor_id, target_id, tick, interaction_type
        )
        if self._history_recorder is not None:
            self._history_recorder.record_observation(
                tick,
                "typed_social_interaction",
                {
                    "event_id": event.event_id,
                    "actor_id": actor_id,
                    "target_id": target_id,
                    "interaction_type": interaction_type,
                },
            )
        self._events.append(event)
        return event

    def counts(self) -> tuple[InteractionCount, ...]:
        totals: dict[tuple[tuple[str, str], str], int] = {}
        for event in self._events:
            key = (event.pair, event.interaction_type)
            totals[key] = totals.get(key, 0) + 1
        return tuple(
            InteractionCount(pair, kind, totals[(pair, kind)])
            for pair, kind in sorted(totals)
        )

    def complete_windows_without_events(self) -> tuple[ObservationWindow, ...]:
        """Return complete windows with no coded event; not proof of no social tie."""
        occupied = {(event.pair, event.tick) for event in self._events}
        return tuple(
            window
            for window in self._windows
            if window.complete and (window.pair, window.tick) not in occupied
        )
