# Python Implementation

Python is the initial implementation language for Social Dynamics Simulation.

## Layout

- `src/social_dynamics_simulation/` — maintained Python package (being established through the staged V3 package-architecture migration).
- `tests/` — automated tests, organised by responsibility as migration proceeds.
- `examples/` — runnable examples and demonstration scenarios.
- `benchmarks/` — performance and scaling workloads.
- Dependency and test configuration remains at this implementation root.

The package architecture and migration acceptance criteria are defined in [V3 Python package architecture and migration plan](../../docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md).

## Migration status

The package-organisation direction is approved. The existing flat source modules have not yet been moved. The first task is to inventory module responsibilities, dependencies, public import paths and test/build configuration before moving coherent groups. Do not assume that the target layout diagram is a completed tree.

## Development

Use the repository's documented Python environment and CI workflows. Structural changes must preserve model behaviour, deterministic results, checkpoint semantics and existing test meaning. Run the applicable full verification gates against the exact integrated candidate before proposing a review PR.
