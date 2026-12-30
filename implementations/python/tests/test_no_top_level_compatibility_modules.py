"""Guard against reintroducing removed top-level compatibility modules."""

import ast
import re
from importlib.util import find_spec
from pathlib import Path

LEGACY_TOP_LEVEL_MODULES = [
    "callback_registry",
    "checkpointing",
    "coastal_outlet_mask",
    "collective_action_h0",
    "d8_hydrological_conditioning",
    "d8_network_comparison",
    "engine_hybrid",
    "engine_hybrid_scheduler_adapter",
    "environment_state",
    "environment_step_process",
    "event_scheduler",
    "fixed_step_abm",
    "fixed_step_mason_event_pump",
    "fixed_step_scheduler_adapter",
    "geographic_data_provenance",
    "geographic_geotiff_reader",
    "geographic_layer_import",
    "geography_world",
    "hybrid_abm",
    "hydrorivers_d8_validation",
    "hydrorivers_reference",
    "input_validation",
    "logical_process_des",
    "mason_event_scheduler_adapter",
    "mesa_hybrid_scheduler_adapter",
    "model_time",
    "observation_history",
    "portable_engine_hybrid",
    "portable_hybrid_abm",
    "portable_mason_scheduler",
    "portable_scheduler_contracts",
    "process_des",
    "rainfall_river_floodplain_process",
    "real_terrain_hydrology_validation",
    "registry_event_adapters",
    "river_catchment_delineation",
    "river_channel_response",
    "river_floodplain_exchange",
    "river_floodplain_process",
    "river_network_integration",
    "river_reach_network",
    "run_history",
    "run_history_store",
    "run_rng",
    "scheduler_adapters",
    "scheduler_experiment",
    "scheduler_pair_translators",
    "scheduler_registry_factory",
    "scheduler_runtime",
    "scheduler_switch_compatibility",
    "scheduler_transfer",
    "sensitivity_runner",
    "simpy_process_scheduler_adapter",
    "social_affiliation_experiments",
    "social_affiliation_scenarios",
    "social_dynamics",
    "social_group_diagnostics",
    "social_group_scenarios",
    "social_group_schedule_diagnostics",
    "social_groups",
    "social_interaction_evidence",
    "social_observation_evidence",
    "social_relationship_episodes",
    "storm_model",
    "storm_scheduler_events",
    "surface_runoff_routing",
    "targeted_interactions",
    "terrain_environment_scenario_runner",
    "terrain_environment_simulation",
    "ui_live_scenario",
    "ui_observation_contracts",
    "ui_runtime_control",
    "ui_scenario_timeline",
    "ui_static_explorer",
    "v3_config",
    "v3_model_history",
    "v3_model_state_codec",
]


def test_legacy_top_level_modules_are_not_importable() -> None:
    """All supported imports must use the canonical package namespace."""
    for module_name in LEGACY_TOP_LEVEL_MODULES:
        assert find_spec(module_name) is None, module_name


def test_source_tree_has_no_top_level_python_modules() -> None:
    """The source root must contain only the canonical package directory."""
    source_root = Path(__file__).parents[1] / "src"
    assert not list(source_root.glob("*.py"))


def test_project_code_does_not_import_removed_top_level_modules() -> None:
    """No project-owned Python file may retain an obsolete import path."""
    project_root = Path(__file__).parents[3]
    scan_roots = (
        project_root / "implementations" / "python" / "src",
        project_root / "implementations" / "python" / "tests",
        project_root / "implementations" / "python" / "examples",
        project_root / "implementations" / "python" / "benchmarks",
        project_root / "experiments",
        project_root / "scripts",
        project_root / "tools",
    )
    removed = set(LEGACY_TOP_LEVEL_MODULES)
    violations = []
    for root in scan_roots:
        if not root.exists():
            continue
        for path in root.rglob("*.py"):
            if path == Path(__file__):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                imported = []
                if isinstance(node, ast.Import):
                    imported.extend(alias.name.split(".", 1)[0] for alias in node.names)
                elif (
                    isinstance(node, ast.ImportFrom) and node.module and node.level == 0
                ):
                    imported.append(node.module.split(".", 1)[0])
                if isinstance(node, ast.Call) and node.args:
                    function_name = (
                        node.func.attr
                        if isinstance(node.func, ast.Attribute)
                        else node.func.id
                        if isinstance(node.func, ast.Name)
                        else ""
                    )
                    if function_name in {"import_module", "__import__"}:
                        first = node.args[0]
                        if isinstance(first, ast.Constant) and isinstance(
                            first.value, str
                        ):
                            imported.append(first.value.split(".", 1)[0])
                for module_name in imported:
                    if module_name in removed:
                        violations.append(
                            f"{path.relative_to(project_root)}: {module_name}"
                        )
    workflow_root = project_root / ".github" / "workflows"
    if workflow_root.exists():
        for path in workflow_root.rglob("*.yml"):
            workflow_text = path.read_text(encoding="utf-8")
            for module_name in removed:
                import_pattern = (
                    rf"(?m)^\s*(?:from|import)\s+{re.escape(module_name)}(?:\b|$)"
                )
                dynamic_pattern = (
                    r"(?:import_module|__import__)\(\s*['\"]"
                    + re.escape(module_name)
                    + r"(?:\.|['\"])"
                )
                path_patterns = (
                    f"implementations/python/src/{module_name}.py",
                    f"src/{module_name}.py",
                )
                if re.search(import_pattern, workflow_text):
                    violations.append(
                        f"{path.relative_to(project_root)}: import {module_name}"
                    )
                if re.search(dynamic_pattern, workflow_text):
                    violations.append(
                        f"{path.relative_to(project_root)}: dynamic import {module_name}"
                    )
                if any(reference in workflow_text for reference in path_patterns):
                    violations.append(
                        f"{path.relative_to(project_root)}: source path {module_name}.py"
                    )

    assert not violations, "\n".join(sorted(violations))
