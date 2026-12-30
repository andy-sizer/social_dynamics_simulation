"""Observation provenance and measurement-quality evidence for V3.

Reports are independent observations, not ground truth. This module records
sampling effort, observer/method/protocol provenance, explicit unknowns,
conflicting reports and event-time uncertainty. It computes no observer
reliability score and resolves no disagreement automatically.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from numbers import Real

from social_dynamics_simulation.core.history.records import RunHistoryRecorder

STATUSES = ("present", "absent", "unknown")


@dataclass(frozen=True)
class ObservationReport:
    report_id: int
    pair: tuple[str, str]
    construct: str
    status: str
    observer_id: str
    method: str
    protocol_id: str
    sample_start_tick: int
    sample_end_tick: int
    event_earliest_tick: int | None
    event_latest_tick: int | None
    effort: float | None
    effort_unit: str | None
    evidence_ref: str


@dataclass(frozen=True)
class ObservationConflict:
    pair: tuple[str, str]
    construct: str
    protocol_id: str
    method: str
    sample_start_tick: int
    sample_end_tick: int
    present_observers: tuple[str, ...]
    absent_observers: tuple[str, ...]


@dataclass(frozen=True)
class ReplicateSummary:
    pair: tuple[str, str]
    construct: str
    protocol_id: str
    method: str
    sample_start_tick: int
    sample_end_tick: int
    report_count: int
    observer_count: int
    comparable_pair_count: int
    agreeing_pair_count: int
    disagreeing_pair_count: int
    unknown_report_count: int


class ObservationEvidenceLedger:
    """Append-only, provenance-preserving reports for a dyadic construct."""

    def __init__(self, history_recorder: RunHistoryRecorder | None = None) -> None:
        if history_recorder is not None and not isinstance(
            history_recorder, RunHistoryRecorder
        ):
            raise TypeError("history_recorder must be a RunHistoryRecorder or None")
        self._history_recorder = history_recorder
        self._reports: list[ObservationReport] = []

    def bind_history_recorder(self, recorder: RunHistoryRecorder | None) -> None:
        """Attach or detach this ledger from a run-scoped history recorder."""
        if recorder is not None and not isinstance(recorder, RunHistoryRecorder):
            raise TypeError("recorder must be a RunHistoryRecorder or None")
        self._history_recorder = recorder

    @property
    def reports(self) -> tuple[ObservationReport, ...]:
        return tuple(self._reports)

    @staticmethod
    def _text(value: str, field: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string")
        return value

    @staticmethod
    def _tick(value: int, field: str) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{field} must be a non-negative integer")
        return value

    @staticmethod
    def _key(report: ObservationReport) -> tuple[object, ...]:
        return (
            report.pair,
            report.construct,
            report.protocol_id,
            report.method,
            report.sample_start_tick,
            report.sample_end_tick,
        )

    def record(
        self,
        first_id: str,
        second_id: str,
        construct: str,
        status: str,
        observer_id: str,
        method: str,
        protocol_id: str,
        sample_start_tick: int,
        sample_end_tick: int,
        evidence_ref: str,
        *,
        event_earliest_tick: int | None = None,
        event_latest_tick: int | None = None,
        effort: Real | None = None,
        effort_unit: str | None = None,
    ) -> ObservationReport:
        first_id = self._text(first_id, "first_id")
        second_id = self._text(second_id, "second_id")
        construct = self._text(construct, "construct")
        observer_id = self._text(observer_id, "observer_id")
        method = self._text(method, "method")
        protocol_id = self._text(protocol_id, "protocol_id")
        evidence_ref = self._text(evidence_ref, "evidence_ref")
        if first_id == second_id:
            raise ValueError("a dyadic report requires two distinct individuals")
        if status not in STATUSES:
            raise ValueError("status must be present, absent, or unknown")
        start = self._tick(sample_start_tick, "sample_start_tick")
        end = self._tick(sample_end_tick, "sample_end_tick")
        if end <= start:
            raise ValueError("sample interval must be non-empty and half-open")
        if (event_earliest_tick is None) != (event_latest_tick is None):
            raise ValueError("event-time uncertainty requires both bounds")
        if event_earliest_tick is not None:
            earliest = self._tick(event_earliest_tick, "event_earliest_tick")
            latest = self._tick(event_latest_tick, "event_latest_tick")
            if latest < earliest:
                raise ValueError("event-time uncertainty bounds are reversed")
            if earliest < start or latest >= end:
                raise ValueError(
                    "event-time uncertainty must lie within the sample interval"
                )
        else:
            earliest = latest = None
        if effort is None:
            if effort_unit is not None:
                raise ValueError("effort_unit requires an effort value")
            normalized_effort = None
        else:
            if isinstance(effort, bool) or not isinstance(effort, Real):
                raise ValueError("effort must be a finite positive number")
            if not isfinite(float(effort)) or float(effort) <= 0:
                raise ValueError("effort must be a finite positive number")
            normalized_effort = float(effort)
            self._text(effort_unit, "effort_unit")
        pair = tuple(sorted((first_id, second_id)))
        candidate = ObservationReport(
            len(self._reports) + 1,
            pair,
            construct,
            status,
            observer_id,
            method,
            protocol_id,
            start,
            end,
            earliest,
            latest,
            normalized_effort,
            effort_unit,
            evidence_ref,
        )
        key = self._key(candidate)
        if any(
            self._key(item) == key and item.observer_id == observer_id
            for item in self._reports
        ):
            raise ValueError(
                "duplicate report by observer for the same comparison window"
            )
        if self._history_recorder is not None:
            self._history_recorder.record_observation(
                end,
                "dyadic_observation_report",
                {
                    "report_id": candidate.report_id,
                    "pair": list(pair),
                    "construct": construct,
                    "status": status,
                    "observer_id": observer_id,
                    "method": method,
                    "protocol_id": protocol_id,
                    "sample_start_tick": start,
                    "sample_end_tick": end,
                    "event_earliest_tick": earliest,
                    "event_latest_tick": latest,
                    "effort": normalized_effort,
                    "effort_unit": effort_unit,
                    "evidence_ref": evidence_ref,
                },
            )
        self._reports.append(candidate)
        return candidate

    def conflicts(self) -> tuple[ObservationConflict, ...]:
        grouped: dict[tuple[object, ...], list[ObservationReport]] = {}
        for report in self._reports:
            grouped.setdefault(self._key(report), []).append(report)
        result = []
        for key, reports in sorted(grouped.items(), key=lambda item: repr(item[0])):
            present = tuple(
                sorted({r.observer_id for r in reports if r.status == "present"})
            )
            absent = tuple(
                sorted({r.observer_id for r in reports if r.status == "absent"})
            )
            if present and absent:
                pair, construct, protocol, method, start, end = key
                result.append(
                    ObservationConflict(
                        pair, construct, protocol, method, start, end, present, absent
                    )
                )
        return tuple(result)

    def replicate_summaries(self) -> tuple[ReplicateSummary, ...]:
        grouped: dict[tuple[object, ...], list[ObservationReport]] = {}
        for report in self._reports:
            grouped.setdefault(self._key(report), []).append(report)
        result = []
        for key, reports in sorted(grouped.items(), key=lambda item: repr(item[0])):
            coded = [r for r in reports if r.status != "unknown"]
            by_observer: dict[str, set[str]] = {}
            for report in coded:
                by_observer.setdefault(report.observer_id, set()).add(report.status)
            observers = sorted(by_observer)
            agreeing = disagreeing = 0
            for index, observer in enumerate(observers):
                for other in observers[index + 1 :]:
                    left, right = by_observer[observer], by_observer[other]
                    if left == right:
                        agreeing += 1
                    else:
                        disagreeing += 1
            pair, construct, protocol, method, start, end = key
            result.append(
                ReplicateSummary(
                    pair,
                    construct,
                    protocol,
                    method,
                    start,
                    end,
                    len(reports),
                    len(observers),
                    agreeing + disagreeing,
                    agreeing,
                    disagreeing,
                    sum(r.status == "unknown" for r in reports),
                )
            )
        return tuple(result)
