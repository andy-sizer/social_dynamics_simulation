# Python Implementation

Python is the initial implementation language for Social Dynamics Simulation. This directory contains the maintained V3 implementation.

## Layout

- src/social_dynamics_simulation/ — canonical Python package and maintained V3 implementation.
- tests/ — V3 software-correctness, integration and scientific-reference tests.
- examples/ — runnable examples and demonstration scenarios.
- benchmarks/ — performance, scaling and reference workloads.
- pyproject.toml — installable package metadata, package discovery and optional dependency groups.
- requirements.txt and requirements-dev.txt — full-suite and development environment manifests.
- The repository-root pyproject.toml is Ruff/tooling configuration and is separate from this implementation-local package definition.

## Canonical package areas

- core/ — time, configuration, validation, process contracts, observability, history, persistence and randomness.
- scheduling/ — runtime, engines, adapters, compatibility, transfer and scheduler translators.
- geography/ — world grids, provenance, importers, hydrology and rivers.
- environment/ — environmental state, storms, water, river/floodplain and coupled processes.
- social/ — groups, relationships, interactions, evidence, affiliation and collective action.
- application/ — simulator composition, model history/state codec and registry adapters.
- experiments/ — scenario runners, scheduler comparisons and validation experiments.
- data/ — external reference-data adapters and provenance.
- ui/ — non-developer simulator interface and observation/control contracts.

The package architecture and migration history are documented in the V3 Python package architecture and migration plan. Historical source snapshots are recoverable from Git history but are not installed, maintained or tested as part of V3.

## Installation

The V3 core package has no mandatory third-party runtime dependencies. From this directory:

    python -m pip install -e .

Install optional capabilities only when needed:

    python -m pip install -e '.[geotiff]'
    python -m pip install -e '.[geospatial-validation]'
    python -m pip install -e '.[test,quality]'

The geospatial-validation extra remains optional. Its native/transitive licensing audit is separately deferred; declaring an optional dependency is not licence clearance.

## Development

For the existing full CI environment, use python -m pip install -r requirements-dev.txt. Run applicable full verification gates against the exact integrated candidate before proposing a review PR.
