# V3 RNG-01 — Run-Owned Deterministic Random Streams: Owner Decision Packet 001

**Document ID:** V3-RNG-01-ODP-001  
**Status:** Owner-approved; RNG-D1 through RNG-D5 approved without amendment on 26 December 2026; implementation in progress  
**Review branch:** `v3.0.3-rng-01-owner-decision`  
**Integration branch:** `v3.0.3`  
**Baseline:** merge commit `18c79f878b86573051dede939675ab2faacca772`  
**Date:** 26 December 2026

## 1. Purpose and boundary

This packet records the five RNG owner decisions in section 5.5 of [V3 Foundational Contracts — Time, Validation, RNG and Runtime 001](V3_FOUNDATIONAL_CONTRACTS_TIME_VALIDATION_RNG_RUNTIME_001.md). The project owner explicitly accepted all five recommendations without amendment on 26 December 2026. Implementation is authorised within this packet's scope; it does not change V2, add scientific mechanisms, approve full simulation checkpoint/restore, or claim cross-language code already exists.

Non-negotiable constraints:
- Every V3 run owns its RNG descriptor and streams; stochastic V3 operations receive an injected stream or run context.
- Determinism must not depend on process-global RNG state, wall-clock time, Python `hash()`, object identity, worker completion order, or unrelated stream consumption.
- V2 seed derivation and outputs remain unchanged.
- All five scheduler implementations remain supported alternatives. RNG identity must not depend on scheduler choice, worker ID, or scheduler execution order.
- This is a simulation RNG, not a cryptographic security facility.

## 2. Approved decisions and rationale

| Decision | Approved decision | Rationale |
|---|---|---|
| RNG-D1 | Approve per-run RNG ownership and mandatory injection into every stochastic V3 operation. Prohibit unseeded process-global RNG use in V3. | Makes stochastic state explicit and attributable to a run. |
| RNG-D2 | Approve deterministic named streams derived from stable semantic labels and explicit integer index paths, independent of call order. | Isolates mechanisms/entities and supports parallel, scheduler-neutral execution. |
| RNG-D3 | Select **Philox4x64-10** as the initial normative bit generator, wrapped in a versioned V3 derivation schema. | Counter-based addressing, native 64-bit words, portable fixed-width integer operations, and suitable language-neutral vectors. |
| RNG-D4 | Approve immutable, versioned RNG snapshots and language-neutral conformance vectors. | Enables exact continuation and lays the RNG foundation for later checkpoint/restore. |
| RNG-D5 | Require an explicit seed policy: caller-supplied root seed by default; OS entropy only when explicitly requested, with the generated seed recorded before the first draw. | Strict reproducibility by default without preventing deliberate exploratory runs. |

**Owner decision — 26 December 2026:** the project owner accepted all five recommendations (RNG-D1 through RNG-D5) without amendment. All five decisions are approved and implementation is authorised within the defined scope and exclusions.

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

Use the 128-bit root seed as the Philox key, encoded as 16 unsigned big-endian bytes and split into two 64-bit big-endian key words. The stream namespace is fixed by derivation schema `v1`: SHA-256 over (1) the domain bytes `SDS-V3-RNG-DERIVE` followed by one NUL byte, (2) ASCII `v1`, (3) the UTF-8 label byte length as unsigned 32-bit big-endian, (4) the UTF-8 label bytes, (5) the index count as unsigned 32-bit big-endian, and (6) each path index as unsigned 64-bit big-endian. The first 24 digest bytes are split into three unsigned 64-bit big-endian namespace words. The Philox counter is `(namespace_word_0, namespace_word_1, namespace_word_2, block_counter)`, with a 64-bit unsigned block counter starting at zero. The counter increments once per four-word block; exhaustion is an explicit error and never wraps. Labels match `[a-z][a-z0-9_.-]{0,63}`; indices are exact unsigned 64-bit integers. No implicit conversions are permitted.

The first 192 digest bits define the namespace. Collisions are treated as a negligible but non-zero birthday-bound risk and are not represented as mathematical impossibility. The hash maps a stable path to a counter namespace; it is not the RNG and does not make the system cryptographically secure. Word ordering and byte order are normative and pinned by language-neutral fixtures.

### 4.4 Raw words and distributions

The normative primitive should first expose unsigned 64-bit words. Distribution transforms are a separate, versioned layer:
- define exact bit selection and rounding for uniform floating-point conversion;
- use unbiased bounded-integer sampling (e.g. rejection sampling), not biased modulo reduction;
- version normal, Poisson, gamma and other distribution algorithms separately;
- do not let a distribution-transform change silently alter the underlying bitstream.

Initial implementation should avoid adding unrequested scientific distributions. It should provide raw words and only explicitly approved conversions.

## 5. RNG snapshot contract

An immutable, schema-versioned RNG snapshot contains:
- snapshot schema version `sds-rng-snapshot-v1`;
- algorithm ID/version and derivation schema version;
- root seed as an unsigned decimal string and seed-origin/provenance;
- each materialised stream's canonical label/index path, sorted lexically by label then lexicographically by index tuple;
- the next 64-bit block counter and next output-word offset (0–3 for a buffered block; 4 means no buffered block; the buffered block is derivable from the preceding counter);
- strict field/range validation and canonical JSON serialization.

The JSON object has exactly `schema_version`, `descriptor` and `streams` at top level. The descriptor has exactly `algorithm_id`, `algorithm_version`, `root_seed`, `derivation_schema_version` and `seed_origin`. Each stream has exactly `name`, `indices`, `next_block` and `word_offset`. Unknown fields, unsupported versions, duplicate/unsorted paths, invalid offsets and incompatible descriptors are rejected. Restore validates into detached state before atomically replacing the live stream map.

Restore validates all versions and ranges before changing live RNG state. Unsupported versions fail explicitly; no best-effort reinterpretation. Snapshot/restore reproduces the exact subsequent raw words and approved distribution outputs.

This approves only RNG snapshot semantics. A full simulation checkpoint additionally needs model state, model time, scheduler execution state where serializable, config/source provenance and runtime metadata. RNG-D4 does not approve full checkpoint/restore or imply scheduler execution states are portable.

## 6. Approved seed policy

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

## 10. Owner decisions approved

- **RNG-D1 — Run ownership/injection:** approve run-owned descriptor/streams; inject into every stochastic V3 operation; prohibit unseeded global RNG in V3.
- **RNG-D2 — Named streams:** approve stable semantic labels plus explicit integer index paths, independent of call order, workers, object identity, wall-clock time and Python `hash()`.
- **RNG-D3 — Algorithm/version:** approve Philox4x64-10 as initial normative bit generator with versioned V3 derivation; require reference and project vectors before implementation.
- **RNG-D4 — Snapshots/conformance:** approve immutable versioned RNG snapshots and language-neutral vectors; require exact subsequent-draw equivalence. This does not approve full simulation checkpoint/restore.
- **RNG-D5 — Seed policy:** approve caller-supplied seed by default; permit entropy only on explicit request and persist the generated 128-bit seed and provenance before the first draw.

**Owner approval recorded — 26 December 2026:** the project owner explicitly accepted all five recommendations, without amendment. RNG-D1 through RNG-D5 are approved. Implementation is authorised within this scope. Any future amendment must be recorded in the decision register and reflected in contract/tests before it is implemented.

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


## 13. Owner approval and implementation record — 26 December 2026

The project owner explicitly accepted all five proposals in this packet without amendment:
- **RNG-D1 — APPROVED:** per-run RNG descriptor and stream ownership; mandatory injection into stochastic V3 operations; no unseeded process-global RNG in V3.
- **RNG-D2 — APPROVED:** deterministic semantic named streams plus explicit unsigned 64-bit index paths; derivation is independent of call order, workers, object identity, wall-clock time, Python `hash()`, scheduler choice and unrelated stream consumption.
- **RNG-D3 — APPROVED:** Philox4x64-10 is the initial normative bit generator; derivation schema `v1` is versioned and specified in Section 4.3.
- **RNG-D4 — APPROVED:** immutable, versioned RNG snapshots and language-neutral exact conformance vectors; this is RNG-state continuation only, not full simulation checkpoint/restore.
- **RNG-D5 — APPROVED:** caller-supplied unsigned 128-bit root seed is mandatory by default; OS entropy is allowed only through explicit selection and the generated seed/origin is recorded before the first draw. Active-run reseeding is not supported.

### Initial Python core implementation

Implemented on `v3.0.3-rng-01-owner-decision`:
- `implementations/python/src/run_rng.py`: pure-Python Philox4x64-10 core, versioned derivation, run-owned named streams, explicit entropy constructor, immutable descriptor/snapshot records, canonical JSON and atomic restore validation.
- `implementations/python/tests/fixtures/v3_rng_vectors_v1.json`: Random123 zero-key/zero-counter known-answer vector and project stream vectors.
- `implementations/python/tests/test_run_rng.py`: algorithm/vector, seed validation, path validation, stream isolation/order, snapshot/restore, entropy provenance and counter exhaustion tests.

**Verification status:** source and focused tests are committed; GitHub Actions verification is pending. This is the first RNG implementation slice. Runtime/model injection into stochastic V3 operations, run-manifest integration and performance benchmarking remain subsequent tasks within the approved RNG scope. V2 remains unchanged. Full simulation checkpoint/restore and live scheduler switching remain separate contracts.


### Verification checkpoint — 26 December 2026

Latest implementation/test head at this checkpoint: `1371c87239ff6c7ca2769cbc09b97eadcb973e05`.
- Python Code Quality / Ruff run `51949611746`: passed, including lint and formatting of changed Python files.
- Python CI run `51949611773`: still in progress at the time of this record; its test step had not yet reported a conclusion.
- Previous source/test head `d645911bbf7ff80a2084e0b6d32326edc13fe157`: Python CI run `51949476021` passed with 814 tests, compileall, and 100.00% line/branch coverage for the configured V2 coverage targets only. This does not imply 100% coverage of the new RNG module.
- The duplicate-JSON-key rejection test was added after that 814-test run and is included in the latest pending run.

Do not mark the current head fully verified until run `51949611773` completes successfully. PR #70 remains draft/open/unmerged.


### Final first-slice verification — 26 December 2026

The final RNG source/test commit `1371c87239ff6c7ca2769cbc09b97eadcb973e05` is verified:
- Python CI run `51949611773`: passed; **815 tests passed in 38.37s**, compileall passed, coverage artifact uploaded.
- Python Code Quality run `51949611746`: passed; Ruff lint and changed-file formatting passed.
- Coverage qualification: 100.00% line and branch coverage applies to the workflow's configured V2 coverage targets only. It is not a claim of 100% coverage for `run_rng.py`.
- The duplicate JSON-key rejection test is included in the 815-test run.

Subsequent branch commits changed documentation only; no Python source/test changed after the verified implementation commit. PR #70 remains draft/open/unmerged while runtime/model injection and run-manifest integration are still outstanding.


### Runtime integration, configuration migration and benchmark baseline — 26 December 2026

The first RNG-01 implementation is now integrated into the run lifecycle:
- `RunConfig` requires an explicit unsigned 128-bit caller seed, or an explicit `os_entropy` policy. No implicit default seed is permitted.
- The runtime constructs a run-owned `RunContext` and injects it into all five scheduler adapter providers. The context exposes the original model state and the run-owned RNG.
- Cross-adapter tests verify that the same root seed and semantic stream path produce the same word under all five scheduler choices. Scheduler identity is not part of stream derivation.
- The runtime captures an immutable `RunManifest` before adapter initialization/first draw. It records scheduler and runtime schema identity, RNG algorithm/version, derivation schema, exact seed and origin, plus canonical V3 configuration and runtime fingerprints. `RunManifest.to_json()` provides canonical export; persistence to a user-selected filesystem location is intentionally not an implicit runtime side effect.
- Runtime config and run snapshot schema identifiers are now `runtime-config-v2` and `run-snapshot-v2`. The V3 configuration schema was advanced from v1 to v2 because the seed policy is now required. The JSON seed is a canonical unsigned decimal string to preserve all 128 bits across languages. The v1 fixture remains preserved and is explicitly rejected rather than silently migrated.
- A source audit found no process-global `random`/`numpy.random` use in the V3 implementation modules. Existing `numpy.random` use in the frozen V2 `social_dynamics.py` remains untouched; V2 source and behaviour are unchanged.
- V3 model stochastic call sites are not yet present in the current model modules. The run-context injection point is now available; future stochastic V3 operations must obtain randomness through `RunContext.rng`, not process-global RNGs.
- Added a descriptive, non-gating benchmark harness and pull-request workflow. It measures reused-stream draws, named-stream lookup, per-entity stream creation, and snapshot JSON serialization. It does not rank schedulers or impose timing thresholds.

#### Verification on PR head `c52ec8ca450afa7797293fb880b34456415a0eaf`

- Python CI run `51954792313`: **839 tests passed in 25.96s**, compileall passed, coverage artifact uploaded.
- Python Code Quality run `51954792249`: Ruff lint and formatting passed.
- Mesa adapter run `51954792239`: passed.
- Engine hybrid adapter run `51954792222`: passed.
- MASON event adapter run `51954792259`: passed.
- Collective Action H0 run `51954792268`: passed.
- RNG descriptive benchmark run `51954792263`: passed and uploaded artifact [v3-rng-benchmark-c52ec8ca450afa7797293fb880b34456415a0eaf](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51954792263/artifacts/17915000335).

Benchmark baseline (GitHub-hosted Ubuntu 26.04, Python 3.13.18, 50,000 operations, five repeats, seed 123456789):
- Reused stream: median 0.3083 s, approximately 162,168 uint64 draws/s.
- Named-stream lookup plus draw: median 0.3889 s, approximately 128,570 operations/s.
- Per-entity stream creation plus draw: median 0.8022 s, approximately 62,331 operations/s.
- Snapshot JSON for 10,000 materialised streams: median 0.0388 s, approximately 257,520 streams/s.

These are machine- and load-dependent descriptive baselines, not optimisation targets or comparative scheduler results. The workflow stores raw samples, checksums, environment metadata and commit provenance in the artifact. The 100.00% line/branch coverage result above applies only to the repository's configured V2 coverage targets; it is not a claim of full coverage for the new RNG/runtime modules.

PR #70 remains open and unmerged. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and model-specific stochastic call sites remain separate follow-on work.


### Final PR-head verification — 26 December 2026

Verified against PR #70 head `22f54c28dd696294884c61148d0e4b830e201760`:
- All seven GitHub Actions checks completed successfully: Python CI, Python Code Quality/Ruff, Mesa-style hybrid adapter contract, engine-level hybrid adapter contract, MASON-style event scheduler contract, Collective Action H0 contract, and the non-gating RNG descriptive benchmark.
- Python CI reports **839 passed in 35.44s**, compileall passed, and the configured coverage gate reported 100.00% line and branch coverage for its configured V2 targets. The Python command explicitly excludes `tests/test_scheduler_experiment.py` and `tests/test_scheduler_adapters.py`; the separate adapter/contract workflows listed above passed. The coverage percentage is not a claim of 100% coverage for the new RNG/runtime modules.
- Ruff lint and formatting passed.
- The RNG benchmark completed with 50,000 operations and five repeats and uploaded artifact [v3-rng-benchmark-22f54c28dd696294884c61148d0e4b830e201760](https://github.com/andy-sizer/social_dynamics_simulation/actions/runs/51955085509/artifacts/17915200596). Reported approximate throughput: reused stream 304,820 draws/s; named-stream lookup plus draw 145,339 operations/s; per-entity stream creation plus draw 70,259 operations/s; materialised-stream snapshot JSON 183,856 operations/s. These are descriptive, machine-dependent measurements, not scheduler rankings or timing gates.
- PR #70 remains open, draft, and unmerged. The project owner retains review and merge authority. Full simulation checkpoint/restore, live scheduler switching, and future model-specific stochastic call-site adoption remain outside this completed implementation slice.
