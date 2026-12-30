# Python Source Package

The canonical Python implementation lives in:

```text
src/social_dynamics_simulation/
```

It currently contains 77 non-initialiser Python modules and 33 package initialisers. Domain ownership is separated into core, scheduling, geography, environment, social, application, experiments, data, UI and legacy/V2 areas.

The historical 77 flat modules under `src/` remain as compatibility facades/re-exports. They preserve existing top-level imports while delegating to one canonical implementation. Do not add new top-level implementation modules. New code and internal package imports should use `social_dynamics_simulation.*` canonical paths.

Frozen V2 model/experiment modules are under `legacy/v2`. Their top-level facades preserve existing imports and CLI entry points. Shared validation is canonically owned by `core/validation`.

See the [Python package architecture and migration plan](../../../docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md) and the [source module inventory/dependency audit](../../../docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md).
