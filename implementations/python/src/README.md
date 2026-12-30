# Python Source Package

The canonical Python implementation lives in:

```text
src/social_dynamics_simulation/
```

It currently contains 77 non-initialiser Python modules and 33 package initialisers. Domain ownership is separated into core, scheduling, geography, environment, social, application, experiments, data, UI and legacy/V2 areas.

All 77 historical flat modules under `src/` have been removed; the source root now contains only this canonical package. They are not supported public interfaces: all consumers are project-controlled and must use canonical `social_dynamics_simulation.*` imports. Frozen V2 model/experiment modules remain under `legacy/v2`; V2 tests, runners and entry points must import them through that package. Shared validation is canonically owned by `core/validation`.

See the [Python package architecture and migration plan](../../../docs/architecture/V3_PYTHON_PACKAGE_ARCHITECTURE_AND_MIGRATION_001.md) and the [source module inventory/dependency audit](../../../docs/architecture/V3_PYTHON_SOURCE_MODULE_INVENTORY_AND_DEPENDENCY_AUDIT_001.md).
