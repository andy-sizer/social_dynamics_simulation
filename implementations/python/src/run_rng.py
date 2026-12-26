"""Run-owned deterministic random streams for V3.

The normative bit generator is Random123 Philox4x64-10. Stream identities are
derived with the versioned, language-neutral SDS derivation schema; the module
has no NumPy or other runtime dependency.
"""

from __future__ import annotations

import hashlib
import json
import re
import secrets
from dataclasses import dataclass
from threading import RLock
from typing import Any

ALGORITHM_ID = "philox4x64"
ALGORITHM_VERSION = "10"
DERIVATION_SCHEMA_VERSION = "v1"
SNAPSHOT_SCHEMA_VERSION = "sds-rng-snapshot-v1"

_WORD_MASK = (1 << 64) - 1
_SEED_LIMIT = 1 << 128
_COUNTER_LIMIT = 1 << 64
_MULTIPLIER_0 = 0xD2E7470EE14C6C93
_MULTIPLIER_1 = 0xCA5A826395121157
_WEYL_0 = 0x9E3779B97F4A7C15
_WEYL_1 = 0xBB67AE8584CAA73B
_DERIVATION_DOMAIN = b"SDS-V3-RNG-DERIVE\x00"
_LABEL_PATTERN = re.compile(r"[a-z][a-z0-9_.-]{0,63}\Z")


class RNGError(ValueError):
    """Base class for invalid RNG descriptors, paths, or snapshots."""


class RNGCounterExhausted(OverflowError):
    """Raised rather than wrapping a Philox stream counter."""


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate JSON keys instead of accepting parser-dependent meaning."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RNGError(f"duplicate JSON object key: {key!r}")
        result[key] = value
    return result


@dataclass(frozen=True, slots=True)
class RNGDescriptor:
    """Immutable algorithm and seed provenance for one run."""

    algorithm_id: str
    algorithm_version: str
    root_seed: int
    derivation_schema_version: str
    seed_origin: str

    def __post_init__(self) -> None:
        if self.algorithm_id != ALGORITHM_ID:
            raise RNGError(f"unsupported RNG algorithm: {self.algorithm_id!r}")
        if self.algorithm_version != ALGORITHM_VERSION:
            raise RNGError(
                f"unsupported RNG algorithm version: {self.algorithm_version!r}"
            )
        if type(self.root_seed) is not int or not 0 <= self.root_seed < _SEED_LIMIT:
            raise RNGError("root_seed must be an unsigned 128-bit integer")
        if self.derivation_schema_version != DERIVATION_SCHEMA_VERSION:
            raise RNGError(
                "unsupported stream derivation schema: "
                f"{self.derivation_schema_version!r}"
            )
        if not isinstance(self.seed_origin, str) or self.seed_origin not in {
            "caller",
            "os_entropy",
        }:
            raise RNGError("seed_origin must be 'caller' or 'os_entropy'")


@dataclass(frozen=True, slots=True)
class RNGStreamSnapshot:
    """Position of one named stream; the current block is derivable."""

    name: str
    indices: tuple[int, ...]
    next_block: int
    word_offset: int

    def __post_init__(self) -> None:
        _validate_path(self.name, self.indices)
        if (
            type(self.next_block) is not int
            or not 0 <= self.next_block <= _COUNTER_LIMIT
        ):
            raise RNGError("next_block is outside the supported counter range")
        if type(self.word_offset) is not int or not 0 <= self.word_offset <= 4:
            raise RNGError("word_offset must be between 0 and 4")
        if self.word_offset < 4 and self.next_block == 0:
            raise RNGError("a buffered block requires next_block >= 1")


@dataclass(frozen=True, slots=True)
class RNGSnapshot:
    """Detached, immutable, versioned RNG continuation state."""

    schema_version: str
    descriptor: RNGDescriptor
    streams: tuple[RNGStreamSnapshot, ...]

    def __post_init__(self) -> None:
        if self.schema_version != SNAPSHOT_SCHEMA_VERSION:
            raise RNGError(f"unsupported RNG snapshot schema: {self.schema_version!r}")
        if not isinstance(self.descriptor, RNGDescriptor):
            raise TypeError("descriptor must be an RNGDescriptor")
        streams = tuple(self.streams)
        if not all(isinstance(item, RNGStreamSnapshot) for item in streams):
            raise TypeError("streams must contain RNGStreamSnapshot records")
        paths = [(item.name, item.indices) for item in streams]
        if len(paths) != len(set(paths)):
            raise RNGError("snapshot contains duplicate stream paths")
        if paths != sorted(paths):
            raise RNGError("snapshot streams must be in canonical path order")
        object.__setattr__(self, "streams", streams)

    def to_json(self) -> str:
        """Serialize using canonical JSON and decimal integer values."""
        payload = {
            "schema_version": self.schema_version,
            "descriptor": {
                "algorithm_id": self.descriptor.algorithm_id,
                "algorithm_version": self.descriptor.algorithm_version,
                "root_seed": str(self.descriptor.root_seed),
                "derivation_schema_version": self.descriptor.derivation_schema_version,
                "seed_origin": self.descriptor.seed_origin,
            },
            "streams": [
                {
                    "name": item.name,
                    "indices": list(item.indices),
                    "next_block": item.next_block,
                    "word_offset": item.word_offset,
                }
                for item in self.streams
            ],
        }
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
        )

    @classmethod
    def from_json(cls, encoded: str) -> RNGSnapshot:
        """Parse and strictly validate canonical-schema snapshot data."""
        if not isinstance(encoded, str):
            raise TypeError("encoded snapshot must be a string")
        try:
            payload = json.loads(encoded, object_pairs_hook=_unique_json_object)
            if not isinstance(payload, dict) or set(payload) != {
                "schema_version",
                "descriptor",
                "streams",
            }:
                raise RNGError(
                    "snapshot must contain exactly the defined top-level fields"
                )
            descriptor_raw = payload["descriptor"]
            if not isinstance(descriptor_raw, dict) or set(descriptor_raw) != {
                "algorithm_id",
                "algorithm_version",
                "root_seed",
                "derivation_schema_version",
                "seed_origin",
            }:
                raise RNGError("snapshot descriptor fields are invalid")
            seed_text = descriptor_raw["root_seed"]
            if (
                not isinstance(seed_text, str)
                or re.fullmatch(r"0|[1-9][0-9]*", seed_text) is None
            ):
                raise RNGError(
                    "root_seed must be encoded as an unsigned decimal string"
                )
            descriptor = RNGDescriptor(
                algorithm_id=descriptor_raw["algorithm_id"],
                algorithm_version=descriptor_raw["algorithm_version"],
                root_seed=int(seed_text),
                derivation_schema_version=descriptor_raw["derivation_schema_version"],
                seed_origin=descriptor_raw["seed_origin"],
            )
            raw_streams = payload["streams"]
            if not isinstance(raw_streams, list):
                raise RNGError("streams must be a list")
            streams = []
            for raw in raw_streams:
                if not isinstance(raw, dict) or set(raw) != {
                    "name",
                    "indices",
                    "next_block",
                    "word_offset",
                }:
                    raise RNGError("stream snapshot fields are invalid")
                if not isinstance(raw["indices"], list):
                    raise RNGError("stream indices must be a list")
                streams.append(
                    RNGStreamSnapshot(
                        name=raw["name"],
                        indices=tuple(raw["indices"]),
                        next_block=raw["next_block"],
                        word_offset=raw["word_offset"],
                    )
                )
            return cls(
                schema_version=payload["schema_version"],
                descriptor=descriptor,
                streams=tuple(streams),
            )
        except RNGError:
            raise
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise RNGError(f"invalid RNG snapshot: {exc}") from exc


@dataclass(slots=True)
class _StreamState:
    next_block: int = 0
    word_offset: int = 4
    block: tuple[int, int, int, int] | None = None


def _validate_path(name: object, indices: object) -> tuple[str, tuple[int, ...]]:
    if not isinstance(name, str) or _LABEL_PATTERN.fullmatch(name) is None:
        raise RNGError("stream name must match [a-z][a-z0-9_.-]{0,63}")
    if not isinstance(indices, tuple):
        raise TypeError("indices must be supplied as an integer argument path")
    for index in indices:
        if type(index) is not int or not 0 <= index <= _WORD_MASK:
            raise RNGError("stream indices must be unsigned 64-bit integers")
    return name, indices


def _multiply_high_low(multiplier: int, value: int) -> tuple[int, int]:
    product = multiplier * value
    return (product >> 64) & _WORD_MASK, product & _WORD_MASK


def philox4x64_10(
    counter: tuple[int, int, int, int],
    key: tuple[int, int],
) -> tuple[int, int, int, int]:
    """Return one normative Philox4x64-10 block (Random123 word ordering)."""
    if len(counter) != 4 or len(key) != 2:
        raise RNGError("Philox requires four counter words and two key words")
    if any(
        type(word) is not int or not 0 <= word <= _WORD_MASK for word in counter + key
    ):
        raise RNGError("Philox counter and key words must be unsigned 64-bit integers")

    c0, c1, c2, c3 = counter
    k0, k1 = key
    for round_index in range(10):
        hi0, lo0 = _multiply_high_low(_MULTIPLIER_0, c0)
        hi1, lo1 = _multiply_high_low(_MULTIPLIER_1, c2)
        c0, c1, c2, c3 = (
            hi1 ^ c1 ^ k0,
            lo1,
            hi0 ^ c3 ^ k1,
            lo0,
        )
        if round_index != 9:
            k0 = (k0 + _WEYL_0) & _WORD_MASK
            k1 = (k1 + _WEYL_1) & _WORD_MASK
    return c0, c1, c2, c3


def _stream_namespace(name: str, indices: tuple[int, ...]) -> tuple[int, int, int]:
    """Map a canonical semantic path to three fixed-width counter words."""
    name_bytes = name.encode("utf-8")
    if len(name_bytes) > 0xFFFFFFFF or len(indices) > 0xFFFFFFFF:
        raise RNGError("stream path is too long")
    encoded = bytearray(_DERIVATION_DOMAIN)
    encoded.extend(DERIVATION_SCHEMA_VERSION.encode("ascii"))
    encoded.extend(len(name_bytes).to_bytes(4, "big"))
    encoded.extend(name_bytes)
    encoded.extend(len(indices).to_bytes(4, "big"))
    for index in indices:
        encoded.extend(index.to_bytes(8, "big"))
    digest = hashlib.sha256(encoded).digest()
    return tuple(
        int.from_bytes(digest[offset : offset + 8], "big") for offset in (0, 8, 16)
    )


class RandomStream:
    """A stateful view of one deterministic named stream."""

    __slots__ = ("_owner", "_path")

    def __init__(self, owner: RunRandomStreams, path: tuple[str, tuple[int, ...]]):
        self._owner = owner
        self._path = path

    @property
    def name(self) -> str:
        return self._path[0]

    @property
    def indices(self) -> tuple[int, ...]:
        return self._path[1]

    def next_uint64(self) -> int:
        """Return the next unsigned 64-bit raw word."""
        return self._owner._next_uint64(self._path)


class RunRandomStreams:
    """Owns all deterministic streams for one run.

    A path is stable across repeated stream() calls. For parallel work, use
    explicit entity/replicate indices so workers do not compete for one path.
    """

    def __init__(self, root_seed: int):
        self._descriptor = RNGDescriptor(
            ALGORITHM_ID,
            ALGORITHM_VERSION,
            root_seed,
            DERIVATION_SCHEMA_VERSION,
            "caller",
        )
        self._states: dict[tuple[str, tuple[int, ...]], _StreamState] = {}
        self._lock = RLock()

    @classmethod
    def from_entropy(cls) -> RunRandomStreams:
        """Explicitly create a run seed from OS entropy, before any draw."""
        seed = int.from_bytes(secrets.token_bytes(16), "big")
        instance = cls(seed)
        instance._descriptor = RNGDescriptor(
            ALGORITHM_ID,
            ALGORITHM_VERSION,
            seed,
            DERIVATION_SCHEMA_VERSION,
            "os_entropy",
        )
        return instance

    @property
    def descriptor(self) -> RNGDescriptor:
        return self._descriptor

    def stream(self, name: str, *indices: int) -> RandomStream:
        """Get the stable stateful stream for a semantic path."""
        path = _validate_path(name, indices)
        with self._lock:
            self._states.setdefault(path, _StreamState())
        return RandomStream(self, path)

    def _key(self) -> tuple[int, int]:
        seed_bytes = self._descriptor.root_seed.to_bytes(16, "big")
        return (
            int.from_bytes(seed_bytes[:8], "big"),
            int.from_bytes(seed_bytes[8:], "big"),
        )

    def _next_uint64(self, path: tuple[str, tuple[int, ...]]) -> int:
        namespace = _stream_namespace(*path)
        with self._lock:
            state = self._states.setdefault(path, _StreamState())
            if state.word_offset == 4:
                if state.next_block >= _COUNTER_LIMIT:
                    raise RNGCounterExhausted("Philox stream counter exhausted")
                counter = (*namespace, state.next_block)
                state.block = philox4x64_10(counter, self._key())
                state.next_block += 1
                state.word_offset = 0
            assert state.block is not None
            value = state.block[state.word_offset]
            state.word_offset += 1
            return value

    def snapshot(self) -> RNGSnapshot:
        """Capture all materialised stream positions in canonical path order."""
        with self._lock:
            items = tuple(
                RNGStreamSnapshot(
                    name=path[0],
                    indices=path[1],
                    next_block=state.next_block,
                    word_offset=state.word_offset,
                )
                for path, state in sorted(self._states.items())
            )
            return RNGSnapshot(SNAPSHOT_SCHEMA_VERSION, self._descriptor, items)

    def restore(self, snapshot: RNGSnapshot) -> None:
        """Atomically replace stream positions after complete validation."""
        if not isinstance(snapshot, RNGSnapshot):
            raise TypeError("snapshot must be an RNGSnapshot")
        if snapshot.descriptor != self._descriptor:
            raise RNGError("snapshot descriptor does not match this run RNG")
        restored: dict[tuple[str, tuple[int, ...]], _StreamState] = {}
        for item in snapshot.streams:
            path = _validate_path(item.name, item.indices)
            state = _StreamState(item.next_block, item.word_offset)
            if state.word_offset < 4:
                if state.next_block == 0:
                    raise RNGError("buffered stream state has no preceding block")
                # Recreate the partially consumed block without advancing state.
                namespace = _stream_namespace(*path)
                block = philox4x64_10((*namespace, state.next_block - 1), self._key())
                state.block = block
            restored[path] = state
        with self._lock:
            self._states = restored

    def to_snapshot_json(self) -> str:
        """Convenience wrapper for the canonical snapshot representation."""
        return self.snapshot().to_json()

    @classmethod
    def from_snapshot_json(cls, encoded: str) -> RunRandomStreams:
        snapshot = RNGSnapshot.from_json(encoded)
        instance = cls(snapshot.descriptor.root_seed)
        instance._descriptor = snapshot.descriptor
        instance.restore(snapshot)
        return instance
