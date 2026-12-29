# Python Source Package

The maintained Python implementation is being organised as the `social_dynamics_simulation` package under:

```text
src/social_dynamics_simulation/
```

The package currently contains `core/process_contracts.py` and `core/observability.py`. The 77 pre-existing flat source modules remain in place while the dependency/public-API audit and staged migration proceed. Existing compatibility imports are retained and tested. Do not add new top-level modules to perpetuate the flat layout; new canonical source should follow the approved package direction.

See [V3 Python package architecture and migration plan](../../../docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md).
