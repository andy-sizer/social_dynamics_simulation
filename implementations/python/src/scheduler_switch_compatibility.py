"""Evidence-gated directed scheduler-switch compatibility matrix."""

# ruff: noqa: I001

from __future__ import annotations

from dataclasses import dataclass

from scheduler_transfer import SCHEDULER_IDS


STATUSES = frozenset({"SUPPORTED", "UNSUPPORTED", "NOT_ASSESSED"})


class CompatibilityMatrixError(ValueError):
    """Raised when a pair assessment lacks required evidence or is invalid."""


@dataclass(frozen=True, slots=True)
class CompatibilityEntry:
    source_scheduler: str
    target_scheduler: str
    status: str = "NOT_ASSESSED"
    feature_profile: str | None = None
    reason: str | None = None
    evidence_refs: tuple[str, ...] = ()


class SwitchCompatibilityMatrix:
    """Complete directed matrix; support requires explicit profile and evidence."""

    def __init__(self) -> None:
        self._entries = {
            (source, target): CompatibilityEntry(source, target)
            for source in SCHEDULER_IDS
            for target in SCHEDULER_IDS
            if source != target
        }

    @property
    def entries(self) -> tuple[CompatibilityEntry, ...]:
        return tuple(self._entries.values())

    def get(self, source: str, target: str) -> CompatibilityEntry:
        try:
            return self._entries[(source, target)]
        except KeyError as exc:
            raise CompatibilityMatrixError(
                "unknown scheduler pair or self-pair"
            ) from exc

    def assess(
        self,
        source: str,
        target: str,
        status: str,
        *,
        feature_profile: str | None = None,
        reason: str | None = None,
        evidence_refs: tuple[str, ...] = (),
    ) -> CompatibilityEntry:
        key = (source, target)
        if key not in self._entries:
            raise CompatibilityMatrixError("unknown scheduler pair or self-pair")
        if status not in STATUSES:
            raise CompatibilityMatrixError("invalid compatibility status")
        if status == "SUPPORTED":
            if not feature_profile or not evidence_refs:
                raise CompatibilityMatrixError(
                    "supported pairs require a feature profile and test evidence"
                )
            if reason is not None:
                raise CompatibilityMatrixError(
                    "supported pair must not carry an unsupported reason"
                )
        elif status == "UNSUPPORTED":
            if not reason or not reason.strip():
                raise CompatibilityMatrixError(
                    "unsupported pairs require a specific reason"
                )
            if evidence_refs and not all(evidence_refs):
                raise CompatibilityMatrixError("evidence references must be non-empty")
        elif feature_profile is not None or reason is not None or evidence_refs:
            raise CompatibilityMatrixError(
                "not-assessed pairs cannot carry assessment claims"
            )
        entry = CompatibilityEntry(
            source, target, status, feature_profile, reason, tuple(evidence_refs)
        )
        self._entries[key] = entry
        return entry

    def supported_pairs(self) -> tuple[CompatibilityEntry, ...]:
        return tuple(entry for entry in self.entries if entry.status == "SUPPORTED")
