# V3 Configuration and Input Validation — Owner Decision Packet 001

**Status:** Owner-approved (26 December 2026); implementation tasks completed, final CI verification recorded below  
**Date:** 26 December 2026  
**Review branch:** `v3.0.3-api-contract-review`  
**Scope:** CFG-01 / VAL-01  
**Dependencies:** TIME-D1 through TIME-D4 approved; RNG and RUN contracts remain pending.

## 1. Purpose and decision boundary

This packet defines the proposed public configuration and validation boundary for V3. It is intended to settle the decisions needed before implementation tasks are authorised.

It does not change source code, alter the frozen V2 model, choose an RNG algorithm, settle seed-generation policy, or approve the runtime lifecycle. It does not select a scheduler. All five scheduler implementations remain supported alternatives.

The governing compatibility rule is:

> V2 configuration, validation, model behaviour and historical outputs remain unchanged. V3 receives its own versioned configuration schema and validation entry point.

## 2. Source-level baseline

The current Python source was inspected on the review branch.

### 2.1 Existing V2 validation

- `implementations/python/src/input_validation.py` contains shared low-level helpers (`require_integer`, `require_number`) and the V2 `validate_config` function.
- The V2 validator checks that the supplied dataclass has exactly the supported V2 field set, then validates field types, ranges and the households/population cross-field constraint.
- Integer validation explicitly rejects booleans; numeric validation rejects booleans and non-finite values.
- `social_dynamics.py` calls this validator from the V2 `Config` construction and validation path. V2 runners and tests also depend on the existing behaviour.
- This is a compatibility boundary, not a suitable place to introduce V3 schema rules or a new error-reporting contract.

### 2.2 Existing runtime configuration

- `scheduler_runtime.py` currently defines a frozen `RunConfig` for scheduler selection and runtime options.
- A missing scheduler selection delegates to the registry's configured default.
- This is an execution configuration, not a complete scientific V3 model schema.
- The current runtime configuration's shallow immutability limitations are already recorded in the runtime review. This packet proposes a deeply immutable parsed V3 configuration; it does not claim the current runtime object already provides that guarantee.

### 2.3 Consequence

Do not rename, widen, repurpose or replace V2 `validate_config`. Do not treat the current runtime `RunConfig` as the final V3 public configuration contract. Introduce V3-specific parsing and validation boundaries, then integrate them with runtime construction only after the relevant contracts are approved.

## 3. Proposed configuration model

### 3.1 Separate scientific and operational settings

Use a top-level, versioned V3 run configuration with two distinct components:

- **Model configuration:** scientific model parameters that can affect the simulated world, mechanisms, agents, resources or measured outcomes.
- **Runtime configuration:** execution choices such as scheduler selection, diagnostics, checkpoint policy and output behaviour.

Illustrative shape only:

```python
@dataclass(frozen=True, slots=True)
class V3RunConfig:
    schema_version: str
    model: V3ModelConfig
    runtime: V3RuntimeConfig
```

`V3ModelConfig` and `V3RuntimeConfig` are illustrative names, not approved public names or a complete field inventory. Exact model fields must follow the approved scientific model specification; this packet does not invent or freeze them.

The selected scheduler is operational, not a scientific parameter. Changing it must not silently alter model parameters or reinterpret scientific results. Runtime settings must not leak into model configuration fingerprints except where a documented setting genuinely changes scientific semantics.

### 3.2 Versioning

- Every accepted external V3 configuration has an explicit schema version.
- The parser validates the version before interpreting version-specific fields.
- A configuration with an unsupported major schema version is rejected; no silent downgrade or reinterpretation.
- Any future migration between schema versions is explicit, deterministic and separately tested.
- Serialized run configuration records retain the schema version and canonical parsed values.

The exact schema-version string convention can be fixed during implementation planning once the owner approves versioned V3 configuration. It must not be inferred from the software package version.

### 3.3 V2 relationship

V3 should not silently wrap a V2 `Config` or call V2 `validate_config` as its general validator. If a V3 experiment explicitly runs a V2 model as a comparison or compatibility baseline, it should use a named, versioned V2 component/adapter with V2 validation unchanged. That bridge is explicit and separate from the native V3 model schema.

## 4. Proposed validation architecture

### 4.1 Public operations

Proposed conceptual API:

```python
def validate_v3_config(raw: Mapping[str, object]) -> ValidationReport: ...
def parse_v3_config(raw: Mapping[str, object]) -> V3RunConfig: ...
```

- `validate_v3_config` is pure and returns a structured report containing all independent, detectable schema issues.
- `parse_v3_config` returns a deeply immutable canonical configuration when valid; otherwise it raises a documented configuration-validation exception carrying the report.
- A separate runtime preflight validates that the requested scheduler is registered and supports the requested runtime capabilities. Schema validation itself must not construct a scheduler backend.
- A fail-fast helper may be provided for a single value or single-operation boundary, but it must use the same field rules and stable error vocabulary.

Names and signatures remain proposals pending owner approval.

### 4.2 Validation report

Proposed immutable structure:

```python
@dataclass(frozen=True, slots=True)
class ValidationIssue:
    code: str
    path: str
    message: str

@dataclass(frozen=True, slots=True)
class ValidationReport:
    issues: tuple[ValidationIssue, ...]

    @property
    def is_valid(self) -> bool: ...
```

Requirements:

- `code` is a stable machine-readable identifier; message wording may improve without changing the code.
- `path` identifies the exact field or nested location using one documented notation, for example `model.demography.annual_mortality` or `runtime.scheduler_id`.
- Issue order is deterministic and based on schema-defined field order, with a documented order for cross-field checks. It must not depend on hash iteration or arbitrary mapping insertion order.
- The validator reports independent issues together. It should suppress derivative/cascade errors when a prerequisite value is malformed and a meaningful dependent check cannot be performed.
- The report is immutable and contains no references to caller-owned mutable input objects.

### 4.3 Fail-fast versus aggregate behaviour

Use both, for different boundaries:

| Boundary | Behaviour | Reason |
|---|---|---|
| Validate a complete configuration or scenario | Aggregate independent issues in a deterministic report | Users can correct several independent mistakes in one pass |
| Parse a complete configuration | Return canonical immutable config or raise one structured exception carrying the report | A partially valid config must never enter execution |
| Validate a single value or perform a single state-changing operation | Fail fast with a documented typed error/code | No value in collecting unrelated errors for one operation |
| Runtime preflight | Aggregate independent configuration/registry compatibility issues where possible; do not instantiate a backend | Fail before resource acquisition or run registration |

A report with one issue is still an aggregate report. Do not return a partially usable configuration.

## 5. Proposed field and value rules

These rules are intended to apply consistently at all public V3 configuration boundaries.

### 5.1 Types and coercion

- Boolean fields accept actual booleans only.
- Integer fields accept exact integers only; reject booleans, floats (including integral-looking values such as `3.0`), strings and implicit conversions.
- Integer tick fields follow the approved TIME-D1/D4 contract: non-negative integer values, booleans rejected, centralised validation.
- Real-valued fields accept finite numeric values from explicitly supported real-number types, with booleans rejected. Their canonical representation must be documented by the schema; no lossy or surprising coercion.
- Enumerated fields accept only declared values; do not silently map spelling variants or aliases.
- Optional fields distinguish omission from explicit null. Null is accepted only where the field schema explicitly permits it.
- Strings are not implicitly parsed as numbers, booleans, dates or enumerations.

### 5.2 Ranges and cross-field rules

- Every numeric field declares its domain and inclusive/exclusive bounds.
- Reject NaN, positive/negative infinity and values outside declared ranges.
- Cross-field rules are explicit and tested, not scattered as hidden assumptions through constructors.
- Scheduler compatibility is a runtime preflight concern, distinct from the syntax/type validation of `runtime.scheduler_id`.
- A schema must distinguish required fields, optional fields, defaults and fields that are conditionally required.
- Defaults are declared in the versioned schema and materialised in the canonical parsed configuration. Defaults must not depend on wall-clock time, process-global state or whichever scheduler happens to be registered first.

### 5.3 Unknown fields

Reject unknown keys by default at every versioned configuration level. If extensibility is required, provide an explicitly named and separately versioned extension namespace with its own validation rules. Do not silently ignore misspelled fields; silent acceptance can make a user's intended experiment differ from the experiment actually run.

### 5.4 Nested structures and immutability

- Validate nested mappings, sequences and records recursively.
- Reject unsupported container shapes rather than accepting arbitrary objects.
- Parsing detaches all accepted values from caller-owned mutable containers.
- The resulting public configuration is deeply immutable: frozen outer objects alone are insufficient if nested dictionaries, lists or sets remain mutable.
- Use immutable canonical forms (for example tuples and immutable mappings) and document how they serialize.
- Validation and parsing must not mutate the input mapping.

### 5.5 Side-effect boundary

Validation and parsing must not:
- allocate or register a simulation run;
- instantiate or initialise a scheduler backend;
- consume random numbers or obtain an implicit random seed;
- mutate global registries or process-global configuration;
- create output files or directories.

Invalid input must fail before any of those actions occur.

## 6. Owner decisions

The six decisions below are independent enough to approve together or separately. The recommended choices form a coherent initial contract.

### CFG-D1 — Separate V3 schema and validation entry point

**Option A (recommended):** Introduce a V3-specific versioned configuration schema and V3 validation/parser entry points. Keep V2 `Config` and `validate_config` unchanged.

**Option B:** Extend the existing V2 validator to dispatch between V2 and V3 schemas.

**Recommendation:** A. It preserves the V2 compatibility boundary and prevents version-specific rules from becoming entangled.

### CFG-D2 — Unknown-field policy

**Option A (recommended):** Reject unknown fields by default at every schema level; support extensions only through an explicit namespace.

**Option B:** Ignore unknown fields for forward compatibility.

**Option C:** Preserve unknown fields without interpreting them.

**Recommendation:** A. B risks silent misspellings and configuration mistakes. C creates persistence and cross-version ambiguity and should not be introduced without a specific extension requirement.

### CFG-D3 — Model/runtime separation

**Option A (recommended):** Keep scientific model parameters separate from operational runtime settings in the top-level run configuration.

**Option B:** Use one flat configuration namespace for both.

**Recommendation:** A. Scheduler choice, diagnostics and checkpoint controls are execution concerns; they must not be mistaken for scientific parameters. A flat namespace also makes future CLI and cross-language contracts harder to stabilise.

### CFG-D4 — Relationship between native V3 and V2 model configuration

**Option A (recommended):** Define an independent native V3 model schema. If a V3 study needs to run V2 for comparison, use an explicit, separately versioned V2 compatibility component/adapter that leaves V2 validation untouched.

**Option B:** Make the V3 model configuration a wrapper around a versioned V2 `Config`, then add V3-specific fields alongside it.

**Recommendation:** A. V3 is a separate model line with its own scientific design. B risks treating V2 parameters as the implicit foundation of V3 and coupling V3 evolution to the frozen V2 schema. A does not prevent deliberate V2 comparison runs; it makes that boundary explicit.

### VAL-D1 — Aggregate validation reports

**Option A (recommended):** Whole-configuration validation returns all independent issues in a deterministic immutable report; parsing fails as a whole if any issue exists. Single-value and single-operation validation remains fail-fast.

**Option B:** Fail fast on the first issue at every boundary.

**Recommendation:** A. It improves usability for complex configurations without permitting partial execution. Deterministic ordering and cascade suppression keep reports stable.

### VAL-D2 — Strict types, no implicit coercion and deep immutability

**Option A (recommended):** Apply the type, range, no-coercion, input-detachment and deep-immutability rules in Section 5.

**Option B:** Permit selected convenience coercions (for example numeric strings or integral floats) and shallowly frozen configuration objects.

**Recommendation:** A. Implicit coercion makes configuration interpretation harder to reproduce across Python, Rust and other future implementations. Shallow immutability permits post-validation changes to a run's effective configuration.

## 7. Implementation and test plan after approval

No implementation is authorised by this packet. After approval, work should be divided into the following tasks.

| Task | Work | Acceptance evidence |
|---|---|---|
| CFG-T01 | Define versioned V3 schema and immutable model/runtime configuration records | Schema review; canonical serialization round-trip |
| CFG-T02 | Implement V3 parser, defaults and strict unknown-key handling | Required/optional/default/unknown-field tests |
| VAL-T01 | Implement stable issue codes, paths and deterministic aggregate report | Exact code/path/order tests; cascade suppression tests |
| VAL-T02 | Implement strict scalar, range and nested-container validation | Table-driven and property-based boundary tests |
| VAL-T03 | Guarantee detached, deeply immutable parsed configuration | Mutation-of-input and mutation-of-output tests |
| VAL-T04 | Add pure runtime preflight for scheduler registration/capability compatibility | All five scheduler registrations; no backend construction on invalid input |
| VAL-T05 | Prove V2 compatibility remains unchanged | V2 regression tests and source-diff boundary review |
| CFG-T06 | Add schema-version and canonical serialisation fixtures | Version rejection/migration tests; language-neutral fixture review |
| VAL-T07 | Prove validation side-effect freedom | No run allocation, backend creation, RNG use, global mutation or filesystem effects on invalid input |

Testing must include unit, API contract, property-based, integration, regression and statistical/reproducibility layers where applicable. For this configuration work, statistical tests are not a substitute for exact schema and deterministic validation tests.

The CI environment must install and run the declared test/lint dependencies (including Hypothesis and Ruff) through GitHub Actions; the network-isolated Linux workspace must not be assumed to install missing packages.

### Required test cases

- bool supplied for integer/numeric fields;
- integral and fractional floats supplied for integer fields;
- negative, boundary, too-large, NaN and infinite values;
- unknown, missing, misspelled, null and incorrectly nested fields;
- invalid schema versions and unsupported enum values;
- cross-field constraints and suppression of derivative errors;
- stable issue code, path and order across repeated runs and mapping insertion orders;
- caller mutation after parse does not affect the parsed config;
- parsed nested values cannot be mutated;
- invalid config creates no run, backend, output path or RNG activity;
- explicit and omitted scheduler selection, including all five supported alternatives;
- V2 Config construction, validation and V2 regression suite remain unchanged;
- serialised configuration preserves schema version, canonical values and model/runtime separation.

## 8. Explicitly deferred decisions

This packet does not decide:

- RNG algorithm, named stream derivation, seed requirement or entropy policy (RNG-D1 through RNG-D5);
- runtime lifecycle, concurrent mutation policy, cleanup and failure transitions (RUN-D1 through RUN-D5);
- checkpoint/restore fidelity or live scheduler-switch support;
- CLI argument spelling, file formats and language-neutral interchange numeric policy (to be specified in the CLI/cross-language contracts);
- the final list of V3 scientific model parameters, which must be derived from the approved scientific model specification;
- whether every diagnostics or output setting is available in the first public release.

## 9. Decision record

All six CFG/VAL decisions below were explicitly approved by the project owner on 26 December 2026. Approval authorises implementation of these decisions within the stated scope; it does not authorise changes to frozen V2 behaviour or settle the separately deferred RNG, RUN, CLI or cross-language decisions.

| Decision | Recommended choice | Owner status |
|---|---|---|
| CFG-D1 | Separate V3 schema and validator; V2 unchanged | **Approved 2026-12-26** |
| CFG-D2 | Reject unknown fields by default; explicit extension namespace only | **Approved 2026-12-26** |
| CFG-D3 | Separate model and runtime configuration | **Approved 2026-12-26** |
| CFG-D4 | Independent native V3 model schema; explicit V2 adapter if needed | **Approved 2026-12-26** |
| VAL-D1 | Aggregate deterministic report for whole configs; fail-fast for single operations | **Approved 2026-12-26** |
| VAL-D2 | Strict types, no implicit coercion, detached deeply immutable values | **Approved 2026-12-26** |

**Decision status:** all six decisions approved by the project owner on 2026-12-26.  
**Implementation status:** authorised to proceed, not yet implemented by this decision-record update.  
**Source changes:** none in this approval-recording change.  
**PR / merge:** none; normal review-ready PR and explicit owner merge approval still apply.


## 10. CFG-T01 structural schema foundation — implementation started

The first structural schema slice has been added on the review branch:

- `implementations/python/src/v3_config.py`
- `implementations/python/tests/test_v3_config.py`

The initial record structure is:

```python
V3RunConfig(
    schema_version="1",
    model=V3ModelConfig(
        schema_version="1",
        parameters={},
    ),
    runtime=V3RuntimeConfig(
        scheduler_id=None,  # or an explicitly selected scheduler ID
    ),
)
```

The top-level configuration schema and the scientific model schema have separate version identifiers. Scientific parameters are intentionally not populated: the initial model parameter catalogue is empty, and the structural model record rejects non-empty parameter mappings. This is a deliberate fail-closed boundary, not a claim that the scientific model has no parameters. Concrete fields must be added only from an approved V3 scientific specification.

Runtime currently contains only optional `scheduler_id`. Omission leaves scheduler-default resolution to the runtime registry. The record does not choose a default scheduler, restrict the system to one scheduler, or imply a scheduler ranking. Runtime backend options, diagnostics, checkpoint controls and RNG seed policy remain deferred to their own contracts.

The records are frozen dataclasses. The model parameter mapping is detached and read-only. A deterministic JSON serializer emits sorted keys and compact separators. The configuration constructor is a structural record boundary, not yet the complete raw-input parser or aggregate validation API; those are subsequent CFG-T02 / VAL-T01 tasks.

**CFG-T01 status:** structural record types and initial canonical serialization implemented; focused tests added; GitHub Actions verification pending. The public parser, stable validation reports and full raw-input schema validation are not yet implemented. V2 source and validation code were not changed.


### CFG-T01 verification update

- Python Code Quality (Ruff lint and changed-file formatting) passed on the final source commit `de9db5d5c3be6c676142562eb8fcd4f387a4ab32`; the later allow-list update was also checked successfully on `aaedd06470753e913865e07810f700ff4ee70348`.
- Python CI passed on the test-addition commit `24379449d1815dca2404607aac16bfb7fbb0e837`.
- Python CI for the final source commit `de9db5d5c3be6c676142562eb8fcd4f387a4ab32` was still running at the time of this update. Its final result must be checked before CFG-T01 is declared fully verified.
- The focused test file contains six tests. The final source simplification after the test-addition commit removed an unused helper and did not change the tested record/serialization behaviour; nevertheless, the final-source CI run remains the authoritative outstanding check.


- Final-source Python CI completed successfully on `de9db5d5c3be6c676142562eb8fcd4f387a4ab32`: **708 tests passed**, line coverage **100.00%**, branch coverage **100.00%**, and source/test compilation passed.
- Python Code Quality passed on the final source commit and on the subsequent workflow allow-list update.
- CFG-T01 structural implementation and focused tests are therefore verified. The 708-test suite includes the six new V3 configuration tests; the 100% coverage gate applies to the configured V2 coverage targets, not to a claim of 100% coverage for all V3 code.


## 11. CFG-T02 / VAL-T01 — parser and aggregate validation implementation

The implementation now extends `v3_config.py` with:

- `validate_v3_config(raw)` returning immutable `ValidationReport` / `ValidationIssue` records;
- `parse_v3_config(raw)` returning the canonical record or raising `V3ConfigValidationError` with the complete report;
- deterministic issue ordering independent of string-key mapping insertion order;
- strict unknown-key rejection at top level and nested model/runtime levels;
- required top-level `schema_version` and `model`; optional `runtime` defaults to an empty runtime object;
- required model schema version; omitted model `parameters` defaults to an empty mapping;
- optional `runtime.scheduler_id`; omission delegates to the runtime registry default, while explicit null, non-string and blank values are invalid;
- stable initial issue codes: `TYPE_MAPPING_REQUIRED`, `TYPE_STRING_REQUIRED`, `FIELD_REQUIRED`, `FIELD_UNKNOWN`, `KEY_TYPE_INVALID`, `SCHEMA_VERSION_UNSUPPORTED` and `VALUE_EMPTY`.

The current model parameter schema intentionally accepts no scientific parameter keys. There is no extension namespace in schema version 1. A field cannot be accepted merely because it is supplied by a caller; the scientific specification and schema must be updated first.

Focused tests cover valid parsing, defaults, strict unknown keys, deterministic issue order, missing fields, malformed types, unsupported versions, non-string keys and immutable validation reports. GitHub Actions verification for this parser/test update is pending; do not treat these tasks as closed until the final source/test commit has passing Python CI and Python Code Quality.


### CFG-T02 / VAL-T01 verification update

- Python Code Quality passed on the parser/test implementation and on the latest formatting-only test update (`d0b4125c81fbf01513182d9f6d7d81dfdbc3aa5c`).
- Python CI passed on `f27e2bf2f6125742c466a07677a82c5eaf7136b4`, including the parser, aggregate-report implementation and focused test logic.
- Python CI passed on the latest commit `d0b4125c81fbf01513182d9f6d7d81dfdbc3aa5c` (which includes the final Ruff blank-line formatting correction to the test file): 721 tests passed, line coverage 100.00%, branch coverage 100.00%, and compileall passed.
- Therefore CFG-T02 and VAL-T01 implementation and tests are verified on the latest source/test commit.


### CFG-T02 / VAL-T01 closure

**Status: implemented and verified.** The final source/test commit `d0b4125c81fbf01513182d9f6d7d81dfdbc3aa5c` passed Python Code Quality and Python CI. Python CI reported **721 tests passed in 34.91 seconds**, **100.00% line coverage**, **100.00% branch coverage** for the configured V2 coverage targets, and successful `compileall`. The full suite includes the new V3 configuration tests; the 100% coverage figures must not be misrepresented as full V3-module coverage.


## 12. VAL-T03 — detached and deeply immutable parsed configuration

A further focused test now verifies that parsing detaches the configuration from caller-owned input: changing the original runtime scheduler selection or adding a later model parameter does not change the parsed object. It also verifies that the model parameter mapping is read-only and frozen runtime records reject reassignment.

The current schema has no nested scientific parameter fields, so its parsed model mapping is an immutable empty mapping. As scientific fields are approved and added, VAL-T03 must extend the recursive freeze/detach implementation and tests to cover every nested supported container type.

**Status:** implementation/test added; final Python CI and Code Quality for the latest formatting-corrected test commit are pending.


## Approved CFG/VAL implementation — final task completion record

**Date:** 26 December 2026  
**Branch:** `v3.0.3-api-contract-review`  
**Approval:** CFG-D1 through CFG-D4 and VAL-D1 through VAL-D2 were explicitly approved by the project owner. This section supersedes earlier preparation-time statements that approval or implementation was pending.

### VAL-T02 — strict scalar and range boundaries

Implemented in `implementations/python/src/v3_config.py`:

- `require_v3_integer` accepts exact Python integers only; bool, floats, strings and null are rejected. Inclusive minimum/maximum bounds are enforced.
- `require_v3_number` accepts supported real-number values, rejects bool and implicit string parsing, rejects NaN/infinity and conversion overflow, and enforces inclusive bounds.
- Fail-fast errors carry stable `ValidationIssue` code and path.
- Property-based tests exercise non-negative integer values and finite real values; table-driven tests cover bool, integral/fractional floats, strings, null, negative/out-of-range values, NaN, infinities and oversized integers.

The scientific V3 parameter catalogue remains empty pending an approved scientific field specification. These scalar validators establish the approved reusable boundary; no scientific field or default has been invented. Field-specific range declarations and recursive nested-container validation must be applied when concrete model fields are approved.

### VAL-T04 — scheduler runtime preflight

Implemented `preflight_v3_runtime_config`. It resolves an explicitly selected scheduler or the registry default against the registered scheduler catalogue and returns a structured report for unresolved or unknown selections. It does not construct a backend, initialise a scheduler, create a run or request runtime capabilities that are not represented in schema v1. Tests cover all five supported scheduler IDs, unknown selection, missing default and zero factory calls.

### VAL-T05 — V2 compatibility regression

Added a V2 regression check proving that a valid V2 `Config` continues to pass the existing `validate_config` entry point and that the existing bool-for-integer rejection remains in force. The branch comparison against `v3.0.3` shows no changes to `input_validation.py` or `social_dynamics.py`; V2 implementation files remain untouched.

### CFG-T06 — schema version and canonical serialization fixtures

Added:
- `implementations/python/tests/fixtures/v3_config_v1_minimal.json`
- `implementations/python/tests/fixtures/v3_config_v2_unsupported.json`

Tests assert byte-for-byte canonical JSON output for the v1 fixture, parse/serialize/parse equivalence, and explicit rejection of the unsupported v2 schema version. Omitted `runtime.scheduler_id` remains omitted in canonical JSON; explicit null is rejected, preserving the approved omission/null distinction. No implicit migration or downgrade is provided.

### VAL-T07 — validation side-effect freedom

Added tests that patch run creation and RNG creation to fail if called, instrument scheduler factory construction, compare registry state before and after preflight, and assert that no output directory appears. Invalid configuration is rejected before any runtime resource acquisition.

### VAL-T03 — detached and immutable parsed values

The input-detachment and immutability test is included in the final CI-tested test set. Current schema values are immutable scalars and an empty immutable parameter mapping. Recursive freezing of future nested scientific structures remains a required extension when such structures are admitted to the schema.

### Final verification boundary

The final Python CI and Python Code Quality results are recorded in the follow-on verification entry below. The CI coverage threshold currently measures the configured V2 coverage targets; it is not a claim of 100% coverage for the new V3 configuration module. The new V3 module is exercised by its focused API, property-based, regression, fixture and side-effect tests.

### Scope and deferred items

- V2 source and validation behaviour are unchanged.
- No scientific model parameters, numeric defaults or scheduler winner have been introduced.
- Runtime lifecycle, RNG policy, checkpoint/restore, live scheduler switching, CLI/interchange and cross-language contracts remain separately deferred.
- No PR has been opened and no merge has been performed by this implementation record.


## Final CI verification — 26 December 2026

All final checks for the approved CFG/VAL implementation have passed.

| Check | GitHub Actions run | Result |
|---|---:|---|
| Python CI | `51916655951` | **Passed** — 743 tests; compileall passed |
| Python Code Quality | `51916655913` | **Passed** — Ruff lint and formatting |
| V3 Affiliation Scenario CI | `51916501747` | **Passed** — focused scenario tests, 100% line/branch coverage and compile step |

Python CI ran on commit `afaffd7020e307e9f573b2c9a7d5c11be027b9e0`. The configured coverage targets reported 100.00% line and 100.00% branch coverage (719 statements / 272 branches across the existing V2 coverage targets). This is not a 100% coverage claim for `v3_config.py`; its new behaviour is exercised by the focused tests described above.

The affiliation-scenario workflow was changed to run on matching V3 branch pushes as well as pull requests so that its focused coverage gate can be checked before PR creation. Its push run completed successfully.

Earlier branch-filter remediation evidence remains valid: 17/17 triggered push workflows passed, the common scheduler scenario harness passed, and the scheduler comparative benchmark workflow passed on both configured Ubuntu environments. The separately expected SimPy workflow filename remains unverified because it could not be fetched during the earlier audit.

**Implementation status:** CFG-T01, CFG-T02, VAL-T01, VAL-T02, VAL-T03, VAL-T04, VAL-T05, CFG-T06 and VAL-T07 are implemented and verified for the current schema. The empty scientific parameter catalogue and deferred contracts remain explicit limitations, not hidden defaults.

**PR readiness:** implementation, documentation and applicable push checks are complete. The branch is ready for owner review against `v3.0.3`; no merge has been performed.


## PR #68 integration verification — 26 December 2026

PR #68 (`v3.0.3-api-contract-review` into `v3.0.3`) is open at head commit `f94eda798140b75cbf051504e20a7250915d589f`. All **16/16 PR-triggered workflows passed**; no checks remain pending and none failed on the final head.

| Workflow | Run | Result |
|---|---:|---|
| Python CI | `51916975867` | Passed — 743 tests; compileall; configured V2 line/branch coverage 100% |
| Python Code Quality | `51916975937` | Passed — Ruff lint and formatting |
| V3 Scheduler Comparative Benchmark CI | `51916975928` | Passed on ubuntu-latest and ubuntu-24.04; repeated comparison, scaling, RSS and medium stress report completed |
| V3 Common Scheduler Scenario Harness CI | `51916975894` | Passed |
| V3 Fixed-Step ABM Prototype CI | `51916975857` | Passed |
| V3 Engine-Level Hybrid Prototype CI | `51916975876` | Passed |
| V3 Mesa-Style Hybrid ABM Prototype CI | `51916975950` | Passed |
| V3 MASON-Style Event Scheduler Prototype CI | `51916975874` | Passed after applying Ruff formatting to the event scheduler source |
| V3 Python Prototype CI | `51916975895` | Passed |
| V3 Affiliation Experiment CI | `51916975871` | Passed |
| V3 Affiliation Scenario CI | `51916975853` | Passed |
| V3 Collective Action H0 CI | `51916975955` | Passed |
| V3 Interaction Evidence CI | `51916975938` | Passed |
| V3 Observation Measurement Evidence CI | `51916975896` | Passed |
| V3 Relationship Episode CI | `51916975965` | Passed |
| V3 Registry Event Adapter CI | `51916975969` | Passed |

The latest matching push runs also passed: Python CI `51916970524` and Python Code Quality `51916970492`.

The comparative benchmark remains a characterisation exercise; no scheduler ranking, winner or default change is inferred. The focused stress report was generated on ubuntu-24.04 and retained as a workflow artifact.

**Review status:** PR #68 is open and all applicable PR checks are green. It has not been merged. Merge remains exclusively subject to explicit project-owner approval.

### PR #68 merge confirmation — 26 December 2026

GitHub confirms PR #68 was merged by the project owner into `v3.0.3` on 26 December 2026. Merge commit: `28fe558203251bbc9f7cf3f98c9a384a35f8eb6d`. The review branch `v3.0.3-api-contract-review` was deleted after merge, as confirmed by the project owner. This supersedes earlier status statements in this document that described PR #68 as open or awaiting merge. The merge incorporates the approved TIME and CFG/VAL foundations and their recorded verification; it does not approve the separately deferred RNG, RUN, checkpoint/restore, live scheduler-switching, CLI/interchange or cross-language contracts.
