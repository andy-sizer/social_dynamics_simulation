# V2.0.5 Python API Contract Register

## Purpose

This register makes the Python interfaces that other modules, tests, notebooks and future implementations depend on explicit. It is an engineering contract for the frozen V2.0.4 scientific model; it does not authorize scientific-model changes.

A contract change requires an intentional review, updated tests and documentation. Internal helpers prefixed with an underscore are not stable public interfaces unless explicitly listed below.

## Core model module: `social_dynamics.py`

| Interface | Accepted input / preconditions | Observable result / postconditions |
|---|---|---|
| `Config(**fields)` | Exactly the declared configuration fields; integer counts and seed; finite numeric parameters in documented ranges; households cannot exceed population. | Validated mutable configuration instance; invalid values raise `ValueError` at construction. |
| `Config.validate()` | Existing Config instance, including one possibly mutated after construction. | Revalidates and returns the same instance; invalid state raises `ValueError`. |
| `Population(cfg, rng)` | Valid Config and `numpy.random.Generator`. | Initial population and household state consistent with Config; invalid arguments raise `ValueError`. |
| `Population.population_size()` | No arguments. | Current number of individual records. |
| `Population.validate_state()` | Existing population state. | Returns true only when person/household membership is one-to-one, IDs and demographic fields are valid, and all resource ledgers are finite and non-negative within numerical tolerance; otherwise raises `ValueError`. |
| `Population.decay_overflow(spoilage_rate)` | Finite rate in [0, 1]. | Decays inaccessible overflow, updates cumulative spoiled amount, returns amount spoiled. |
| `Population.update_demography()` | Valid internal population/household state and configured RNG. | Applies ageing, demographic transitions, reserve accounting and target-population regulation. |
| `gini(values)` | One-dimensional finite numeric sequence. | Finite Gini coefficient; empty/all-zero inputs return zero; negative values retain the model's historical clipping-to-zero behaviour. |
| `top_share(values, fraction)` | One-dimensional finite non-negative numeric sequence; fraction in [0, 1]. | Share of total represented by the selected upper tail; empty/all-zero inputs return zero. |
| `assign_camps(pop, cfg, rng)` | Population constructed with that exact Config object and a NumPy Generator. | Assigns each extant household to a camp and returns household ID groups. |
| `season_supply(cfg, rng)` | Valid Config and NumPy Generator. | One non-negative seasonal supply draw. |
| `run_one(cfg, seed)` | Valid Config and non-negative integer seed. | Annual results DataFrame; same configuration and seed reproduce identical results. |
| `run_experiment(cfg)` | Valid Config with positive run count. | Concatenated annual results for deterministic seed schedule `seed + i*7919`. |

## Sensitivity module: `sensitivity_runner.py`

| Interface | Contract |
|---|---|
| `orthogonal_array(n_factors)` | Integer factor count 1–13; returns a 27-row, three-level OA with every pair of columns balanced over all nine level combinations. |
| `validate_design(design)` | Valid 27×N integer matrix, N 1–13, levels 0–2; returns true or raises a clear validation/assertion error for a malformed or unbalanced design. |
| `config_for(base, factors, values)` | Valid base Config; unique supported factor names; equal-length factor/value sequences; each value belongs to that factor's declared levels; returns a validated copy and leaves base unchanged. |
| `seed_for(base_seed, run_index)` | Non-negative integer base seed and run index; returns `base_seed + run_index*7919`. |
| `run_design_condition(base, factors, design_row, design_id, runs)` | Valid factor names, row of matching length with levels 0–2, non-empty ID and positive run count; returns one concatenated annual DataFrame with design and seed metadata. |
| `ci95(series)` | Numeric observations; NaNs are omitted, infinities and non-numeric values rejected; returns mean and normal-approximation 95% interval (undefined bounds for fewer than two observations). |
| `paired_block_contrasts(run_df, factors)` | DataFrame containing required run IDs, factor columns and all required outcome columns; returns paired high-minus-low contrasts using seed blocks as independent units. |
| `summarize(annual, factors)` | Annual DataFrame containing required design/run/seed/year, factor and metric columns; returns run-level, main-effect, interaction-surface and paired-contrast tables. |
| `make_plots(main_effects, out)` | Valid main-effect summary table and writable output path; writes plots without mutating input data. |
| `main()` | Parses and validates CLI arguments, manifests, checkpoint state and output paths before running the study. |

The runner's private checkpoint and JSON helpers are implementation details. Their persisted formats are nevertheless treated as compatibility-sensitive data contracts and are covered by corruption, identity, schema and recovery tests.

## Targeted interaction module: `targeted_interactions.py`

| Interface | Contract |
|---|---|
| `atomic_json(path, obj)` | Destination path and JSON-serializable finite payload; writes a complete JSON document atomically, creating parent directories. |
| `cfg_for(base, pair, bg, v1, v2)` | Valid base Config, one of the declared factor pairs, one of the declared backgrounds, and legal declared factor levels; returns a validated independent Config copy. |
| `main()` | Validates CLI inputs and study identity; only produces inferential contrasts for a complete study; failed or corrupt checkpoints are reported, not silently accepted. |

## Benchmark module: `benchmarks/run_baseline.py`

| Interface | Contract |
|---|---|
| `build_config(years, population, seed)` | Positive integer horizon/population and non-negative integer seed; returns a valid model Config with household/camp counts bounded by population, including population sizes below the standard baseline. |
| `measure(years, population, seed)` | Validated single-horizon workload; returns a complete annual-row count, elapsed wall time, Python-traced peak allocation and final model metrics. |
| `main()` | Validates population, repeat count, seed and output path before starting the 10/100/1,000-year benchmark series; writes a reproducible JSON report with model and harness hashes. |

## Cross-cutting requirements

- Reject malformed inputs at the boundary, before model state changes or expensive work.
- Do not silently truncate, ignore unknown factor names, or accept mismatched factor/value lengths.
- Do not mutate caller-owned Config objects when producing experimental configurations.
- Persisted checkpoints must be bound to the exact study identity and schema; reject corrupt, incomplete or non-finite records.
- Seed schedules must be deterministic and independent of execution order.
- Errors should identify the invalid field or violated contract.
- Every public interface has signature tests and behaviour tests; any intentional API change updates this register in the same pull request.

## Test layers and current status

This register is the basis for API-contract tests. Property-based tests exercise arithmetic domains, Gini scale invariance, seed scheduling and the full supported OA factor-count range. Integration, regression and statistical/reproducibility tests remain separate acceptance layers and are not implied complete by this register.
