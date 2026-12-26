"""Atomic, append-only persistence for complete logical run histories."""

# ruff: noqa: I001

from __future__ import annotations

import hashlib
import os
import tempfile
from pathlib import Path

from run_history import RunHistory, RunHistoryError


class AtomicRunHistoryStore:
    """Persist full history snapshots without allowing history truncation.

    Each save atomically replaces the on-disk snapshot only when the previous
    record sequence is an exact prefix of the new sequence. No delete operation
    is provided by this store.
    """

    def __init__(self, directory: str | Path) -> None:
        self.directory = Path(directory)

    def _path_for(self, run_id: str) -> Path:
        if not isinstance(run_id, str) or not run_id.strip():
            raise RunHistoryError("run_id must be a non-empty string")
        token = hashlib.sha256(run_id.encode("utf-8")).hexdigest()
        return self.directory / f"{token}.json"

    def load(self, run_id: str) -> RunHistory:
        path = self._path_for(run_id)
        encoded = path.read_text(encoding="utf-8")
        history = RunHistory.from_json(encoded)
        if history.run_id != run_id:
            raise RunHistoryError("stored history run ID mismatch")
        return history

    def save(self, history: RunHistory) -> Path:
        if not isinstance(history, RunHistory):
            raise TypeError("history must be a RunHistory")
        self.directory.mkdir(parents=True, exist_ok=True)
        destination = self._path_for(history.run_id)
        encoded = history.to_json()

        if destination.exists():
            previous = RunHistory.from_json(destination.read_text(encoding="utf-8"))
            old_records = tuple(record.to_record() for record in previous.records)
            new_records = tuple(record.to_record() for record in history.records)
            if (
                previous.run_id != history.run_id
                or new_records[: len(old_records)] != old_records
            ):
                raise RunHistoryError(
                    "run history persistence cannot replace or truncate prior records"
                )

        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.", suffix=".tmp", dir=self.directory
        )
        try:
            with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary_name, destination)
            try:
                directory_fd = os.open(self.directory, os.O_RDONLY)
                try:
                    os.fsync(directory_fd)
                finally:
                    os.close(directory_fd)
            except OSError:
                # Atomic replacement already succeeded; directory fsync may
                # be unsupported on some filesystems.
                pass
        except Exception:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            raise
        return destination
