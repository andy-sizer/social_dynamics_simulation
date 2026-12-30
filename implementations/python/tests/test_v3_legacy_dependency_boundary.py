"""Architectural guard: V3 runtime code must not depend on frozen V2 code."""

from __future__ import annotations

import ast
from pathlib import Path

SOURCE_ROOT = Path(__file__).parents[1] / "src" / "social_dynamics_simulation"
V2_MODULE_NAMES = frozenset(
    {
        "social_dynamics",
        "sensitivity_runner",
        "targeted_interactions",
    }
)


def _canonical_v3_sources() -> list[Path]:
    """Return V3 Python sources, excluding the deliberately isolated V2 subtree."""
    return sorted(
        path
        for path in SOURCE_ROOT.rglob("*.py")
        if "legacy" not in path.relative_to(SOURCE_ROOT).parts
    )


def _imported_module_names(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
            if node.module == "social_dynamics_simulation":
                names.update(
                    "social_dynamics_simulation.legacy"
                    for alias in node.names
                    if alias.name == "legacy"
                )
        elif isinstance(node, ast.Call):
            # Also catch literal importlib.import_module("...") and __import__ calls.
            if (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "import_module"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                names.add(node.args[0].value)
            elif (
                isinstance(node.func, ast.Name)
                and node.func.id == "__import__"
                and node.args
                and isinstance(node.args[0], ast.Constant)
                and isinstance(node.args[0].value, str)
            ):
                names.add(node.args[0].value)
    return names


def test_v3_runtime_has_no_import_dependency_on_v2() -> None:
    """No V3 source module may import the V2 package or its legacy facades."""
    violations: list[str] = []
    for path in _canonical_v3_sources():
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for name in _imported_module_names(tree):
            root = name.split(".", 1)[0]
            if (
                name == "social_dynamics_simulation.legacy"
                or name.startswith("social_dynamics_simulation.legacy.")
                or ".legacy" in name
                or name in {".legacy", "..legacy", "...legacy"}
                or root in V2_MODULE_NAMES
            ):
                violations.append(f"{path.relative_to(SOURCE_ROOT)}: {name}")
    assert not violations, "V3 must not depend on V2 runtime code:\n" + "\n".join(
        sorted(violations)
    )


def test_v2_implementation_remains_inside_legacy_namespace() -> None:
    """The frozen V2 implementation must remain in its explicit legacy boundary."""
    legacy_root = SOURCE_ROOT / "legacy" / "v2"
    assert (legacy_root / "social_dynamics.py").is_file()
    assert (legacy_root / "sensitivity_runner.py").is_file()
    assert (legacy_root / "targeted_interactions.py").is_file()
