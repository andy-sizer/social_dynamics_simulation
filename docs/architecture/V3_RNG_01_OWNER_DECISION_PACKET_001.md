# V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001

**Document ID:** V3-RNG-01-ODP-001  
**Status:** Proposed for project-owner decision; no RNG policy approved by this packet  
**Review branch:** `v3.0.3-rng-01-owner-decision`  
**Integration branch:** `v3.0.3`  
**Baseline:** merge commit `18c79f878b86573051dede939675ab2faacca772`  
**Date:** 26 December 2026

## 1. Purpose and boundary

This packet addresses the five pending RNG owner decisions in section 5.5 of [V3 Foundational Contracts — Time, Validation, RNG and Runtime 001](V3_FOUNDATIONAL_CONTRACTS_TIME_VALIDATION_RNG_RUNTIME_001.md). It is a proposal only: it does not authorise implementation, change V2, add scientific mechanisms, approve full checkpoint/restore, or claim cross-language code already exists.

Non-negotiable constraints:
- Every V3 run owns its RNG descriptor and streams; stochastic V3 operations receive an injected stream or run context.
- Determinism must not depend on process-global RNG state, wall-clock time, Python `hash()`, object identity, worker completion order, or unrelated stream consumption.
- V2 seed derivation and outputs remain unchanged.
- All five scheduler implementations remain supported alternatives. RNG identity must not depend on scheduler choice, worker ID, or scheduler execution order.
- This is a simulation RNG, not a cryptographic security facility.

## 2. Decisions and recommendations

| Decision | Recommendation | Rationale |
|---|---|---|
| RNG-D1 | Approve per-run RNG ownership and mandatory injection into every stochastic V3 operation. Prohibit unseeded process-global RNG use in V3. | Makes stochastic state explicit and attributable to a run. |
| RNG-D2 | Approve deterministic named streams derived from stable semantic labels and explicit integer index paths, independent of call order. | Isolates mechanisms/entities and supports parallel, scheduler-neutral execution. |
| RNG-D3 | Select **Philox4x64-10** as the initial normative bit generator, wrapped in a versioned V3 derivation schema. | Counter-based addressing, native 64-bit words, portable fixed-width integer operations, and suitable language-neutral vectors. |
| RNG-D4 | Approve immutable, versioned RNG snapshots and language-neutral conformance vectors. | Enables exact continuation and lays the RNG foundation for later checkpoint/restore. |
| RNG-D5 | Require an explicit seed policy: caller-supplied root seed by default; OS entropy only when explicitly requested, with the generated seed recorded before the first draw. | Strict reproducibility by default without preventing deliberate exploratory runs. |

These are recommendations, not accepted decisions. The owner may approve all, amend, or defer individual items.

## 3. Candidate algorithm comparison

### 3.1 Philox4x64-10 — recommended

Philox is a keyed counter-based generator in the Random123 family. A deterministic transformation of a counter and key produces an output block; blocks can be addressed without relying on one global sequential call history. The Random123 paper describes counter-based generators for parallel statistical simulation and reports TestU01 BigCrush testing. The exact Philox4x64-10 word operations, counter layout and reference vectors must be frozen before implementation.

**Strengths:** natural separation of stream identity and draw position; 64-bit output words; parallel-friendly counter addressing; compact snapshots; independent Python/Rust/Julia implementations can share integer-only vectors.

**Costs:** project-defined label/index derivation must itself be versioned; performance must be benchmarked; counter exhaustion and stream-path collision assumptions must be explicit; not cryptographic.

### 3.2 Philox4x32-10 — fallback

The widely documented 32-bit-word variant has a 128-bit counter and two 32-bit key words. It has a strong reference ecosystem and the same counter-based advantages. Its main disadvantage here is the need to define and assemble pairs of 32-bit words for 64-bit simulation values. It is a credible fallback if target-language support or measured performance favours it.

### 3.3 Threefry — alternative

Threefry is another Random123 counter-based family, based on a Threefish-style ARX construction. It offers counter-addressable streams and portable integer operations. It requires a separate word-width/round-count choice and vector set; no identified project requirement currently gives it a decisive advantage over Philox.

### 3.4 PCG64DXSM — strong stateful alternative

NumPy documents PCG64DXSM as a 128-bit PCG implementation with a 128-bit state and increment, arbitrary advance, many streams, and improved properties in parallel contexts. NumPy recommends it for heavily parallel use cases. It is mature and practical, but its stateful stream means independent named paths need an additional project seed/spawn mapping, and per-stream draw assignment remains sensitive to call order. Cross-language parity would require a separately specified and tested initialization/state contract.

### 3.5 Summary

| Criterion | Philox4x64-10 | Philox4x32-10 | Threefry | PCG64DXSM |
|---|---|---|---|---|
| Counter-addressable | Yes | Yes | Yes | No; stateful |
| Native 64-bit output | Yes | No | Variant-dependent | Yes |
| Named streams without spawn-order dependence | Natural with project derivation | Natural with project derivation | Natural with project derivation | Requires project mapping |
| Snapshot representation | Key/path/counter/offset | Key/path/counter/offset | Key/path/counter/offset | Full generator state |
| Ecosystem | NumPy support | NumPy support | Less common | Excellent NumPy support |
| Cross-language path | Fixed-width reference implementation | Fixed-width reference implementation | Fixed-width reference implementation | Requires compatible implementation |
| Performance | Benchmark | Benchmark | Benchmark | NumPy documents strong performance |
| Disposition | **Preferred** | Fallback | Alternative | Benchmark/reference alternative |

No algorithm choice selects or ranks a scheduler. All five adapters consume the same run-owned RNG API.

## 4. Proposed identity, stream and derivation contract

### 4.1 Descriptor

A run has an immutable descriptor containing:
- `algorithm_id = "philox4x64"`;
- `algorithm_version = "10"`;
- `root_seed`: unsigned 128-bit integer;
- `derivation_schema_version`, initially `v1`;
- `seed_origin`: caller-supplied or explicitly generated entropy.

The selected scheduler is excluded from the descriptor and stream derivation.

### 4.2 Proposed API

```python
@dataclass(frozen=True, slots=True)
class RNGDescriptor:
    algorithm_id: str
    algorithm_version: str
    root_seed: int
    derivation_schema_version: str
    seed_origin: str

class RunRandomStreams(Protocol):
    def stream(self, name: str, *indices: int) -> RandomStream: ...
    def snapshot(self) -> RNGSnapshot: ...
    def restore(self, snapshot: RNGSnapshot) -> None: ...
```

- `name` is a stable, non-empty, version-controlled semantic label.
- `indices` are explicit non-negative integers forming a stable substream path (e.g. mechanism and entity/replicate identity).
- Canonical encoding is mandatory. No Python `hash()`, implicit stringification, object identity, UUID, wall-clock time, dictionary order, or worker identity may enter derivation.
- Creating or consuming another stream must not alter this stream.
- Candidate labels include `demography`, `resources`, `interaction`, `disease`, `warfare`, `migration`, and `experimental`. These labels do not imply that those mechanisms exist in the model.
- Entity indices use stable model identities, not iteration positions or scheduler-local handles.

### 4.3 Recommended Philox mapping

Use the 128-bit root seed as the Philox key. Derive a stream-specific counter namespace from a domain-separated SHA-256 digest over the derivation schema version, canonical label and canonical index tuple. Reserve a fixed-width counter suffix for the block number; fail explicitly on exhaustion rather than wrap. Digest truncation, byte order, field lengths, signedness and exact encoding must be fully specified and pinned by cross-language vectors.

This separates run key, semantic stream identity, and draw position (counter block plus output-word offset). The hash maps a stable path to a counter namespace; it is not the RNG and does not make the system cryptographically secure. The schema must document collision assumptions and reject malformed/ambiguous paths.

### 4.4 Raw words and distributions

The normative primitive should first expose unsigned 64-bit words. Distribution transforms are a separate, versioned layer:
- define exact bit selection and rounding for uniform floating-point conversion;
- use unbiased bounded-integer sampling (e.g. rejection sampling), not biased modulo reduction;
- version normal, Poisson, gamma and other distribution algorithms separately;
- do not let a distribution-transform change silently alter the underlying bitstream.

Initial implementation should avoid adding unrequested scientific distributions. It should provide raw words and only explicitly approved conversions.

## 5. RNG snapshot contract

An immutable, schema-versioned RNG snapshot contains:
- snapshot schema version;
- algorithm ID/version and derivation schema version;
- root seed and seed-origin/provenance;
- each materialised stream's canonical label/index path;
- current counter block and output-word offset;
- validation/integrity metadata sufficient to reject malformed or incompatible values.

Restore validates all versions and ranges before changing live RNG state. Unsupported versions fail explicitly; no best-effort reinterpretation. Snapshot/restore reproduces the exact subsequent raw words and approved distribution outputs.

This approves only RNG snapshot semantics. A full simulation checkpoint additionally needs model state, model time, scheduler execution state where serializable, config/source provenance and runtime metadata. RNG-D4 does not approve full checkpoint/restore or imply scheduler execution states are portable.

## 6. Seed policy recommendation

1. **Default:** caller supplies a root seed. Missing seed is a validation error before run creation.
2. **Explicit entropy mode:** caller deliberately selects an entropy policy; runtime obtains one 128-bit seed from OS entropy, records the exact seed and origin in the run descriptor/manifest, then permits the first draw.
3. No implicit `None`, time-based seed, global RNG fallback or hidden reseeding.
4. Root seed is immutable after run start; active-run reseeding is unsupported.
5. Recording the generated seed makes an entropy-seeded run reproducible later. The seed is provenance, not a cryptographic secret.

## 7. Acceptance and conformance tests

### Algorithm/vector tests
- Official/reference Philox4x64-10 vectors match exactly.
- Project wrapper vectors cover zero/maximal keys, zero/maximal counters, carry boundaries and representative blocks.
- Fixed-width overflow and word ordering match across languages.
- Core integer transformation uses no floating-point arithmetic.

### Stream isolation
- Same descriptor/path yields identical words.
- Different paths yield deterministic sequences under documented collision assumptions.
- Unrelated stream creation/consumption, stream interleaving and stream-creation order do not change per-path output.
- Worker count, worker completion order and scheduler selection do not change per-path output.
- Invalid labels, indices, seeds and ambiguous encodings reject before mutation.

### Snapshot/restore
- Restore reproduces exact subsequent words, including mid-block offsets.
- Snapshots are detached and immutable.
- Unsupported versions, corruption, invalid offsets and counter overflow fail explicitly and atomically.
- Canonical serialization round-trips without value changes.

### Seed/provenance
- Missing seed fails by default before run/backend creation or RNG consumption.
- Explicit entropy mode records the seed before the first draw.
- Replaying with that seed reproduces the stream.
- Deterministic path uses no hidden entropy/global RNG/wall-clock source.
- V2 seed and output regression fixtures remain unchanged.

### Statistical/performance evidence
- Statistical batteries supplement, not replace, exact conformance vectors.
- Where practical, run TestU01/PractRand-style validation and record implementation/version/configuration.
- Benchmark raw-word throughput and representative end-to-end workloads with hardware, runtime/compiler, warm-up, repetitions and uncertainty.
- Performance does not select a scheduler or override deterministic correctness.
- Do not claim statistical independence from finite tests alone.

## 8. Implementation sequence after approval

1. Freeze algorithm specification, canonical encoding and vector provenance.
2. Implement a small pure-Python reference core without external runtime dependency.
3. Add property-based tests for counter arithmetic, encoding, stream isolation and snapshot validation.
4. Add language-neutral fixtures; implement Rust/Julia when their project milestones call for them.
5. Inject run-owned RNG into V3 runtime/model boundaries without changing V2.
6. Record run-manifest provenance and prove validation/preflight consumes no random values.
7. Benchmark/profile before optimisation or native extensions.

Hypothesis and Ruff availability in the Linux execution environment is not assumed. CI must install and run declared development dependencies.

## 9. Explicit exclusions

No V2 RNG change; scientific mechanism/parameter approval; scheduler winner or scheduler-specific stream; full simulation checkpoint/restore; live scheduler switching; distributed execution; cryptographic randomness; unversioned distribution changes; or claim of existing cross-language implementations/statistical results.

## 10. Owner decisions requested

- **RNG-D1 — Run ownership/injection:** approve run-owned descriptor/streams; inject into every stochastic V3 operation; prohibit unseeded global RNG in V3.
- **RNG-D2 — Named streams:** approve stable semantic labels plus explicit integer index paths, independent of call order, workers, object identity, wall-clock time and Python `hash()`.
- **RNG-D3 — Algorithm/version:** approve Philox4x64-10 as initial normative bit generator with versioned V3 derivation; require reference and project vectors before implementation.
- **RNG-D4 — Snapshots/conformance:** approve immutable versioned RNG snapshots and language-neutral vectors; require exact subsequent-draw equivalence. This does not approve full simulation checkpoint/restore.
- **RNG-D5 — Seed policy:** approve caller-supplied seed by default; permit entropy only on explicit request and persist the generated 128-bit seed and provenance before the first draw.

**Approval rule:** implementation is authorised only for decisions explicitly approved by the project owner. Amendments must be recorded in the decision register and reflected in contract/tests before implementation.

## 11. References

1. Salmon, Moraes, Dror & Shaw (2011), *Parallel Random Numbers: As Easy as 1, 2, 3*: https://www.thesalmons.org/john/random123/papers/random123sc11.pdf
2. Random123 reference library and counter-based generators: https://github.com/DEShawResearch/random123
3. oneAPI Philox4x32x10 algorithm description: https://oneapi-spec.uxlfoundation.org/specifications/oneapi/v1.1-rev-1/oneapi-spec.pdf
4. NumPy PCG64DXSM algorithm/state/parallel-stream documentation: https://numpy.org/doc/stable/reference/random/bit_generators/pcg64dxsm.html
5. NumPy bit-generator performance guidance and Philox/PCG64DXSM trade-offs: https://numpy.org/doc/stable/reference/random/performance.html

## 12. Change history

| Version | Date | Change |
|---|---|---|
| 0.1 | 26 Dec 2026 | Initial owner-decision packet; compares candidates and proposes RNG-D1 through RNG-D5. |
