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
    """Return package sources except the deliberately isolated V2 subtree."""
    return sorted(
        path
        for path in SOURCE_ROOT.rglob("*.py")
        if path.relative_to(SOURCE_ROOT).parts[:2] != ("legacy", "v2")
    )


def _imported_module_names(tree: ast.AST) -> set[str]:
    """Collect absolute and relative imports, including literal dynamic imports."""
    names: set[str] = set()
    import_module_aliases = {"import_module"}
    dynamic_import_aliases = {"__import__"}

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.add(alias.name)
                if alias.name == "importlib":
                    import_module_aliases.add(alias.asname or "importlib")
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.add(node.module)
            if node.level:
                relative_module = "." * node.level + (node.module or "")
                names.add(relative_module)
            for alias in node.names:
                if (
                    node.module == "social_dynamics_simulation"
                    and alias.name == "legacy"
                ):
                    names.add("social_dynamics_simulation.legacy")
                if node.level and alias.name == "legacy":
                    names.add("." * node.level + "legacy")
                if node.module == "importlib" and alias.name == "import_module":
                    import_module_aliases.add(alias.asname or alias.name)
                if node.module == "builtins" and alias.name == "__import__":
                    dynamic_import_aliases.add(alias.asname or alias.name)
        elif isinstance(node, ast.Call):
            is_import_module = (
                isinstance(node.func, ast.Attribute)
                and node.func.attr == "import_module"
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id in import_module_aliases
            ) or (
                isinstance(node.func, ast.Name)
                and node.func.id in import_module_aliases
            )
            is_builtin_import = (
                isinstance(node.func, ast.Name)
                and node.func.id in dynamic_import_aliases
            )
            if (
                (is_import_module or is_builtin_import)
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
            root = name.lstrip(".").split(".", 1)[0]
            if (
                name == "social_dynamics_simulation.legacy"
                or name.startswith("social_dynamics_simulation.legacy.")
                or ".legacy" in name
                or "legacy" in name.lstrip(".").split(".")
                or root in V2_MODULE_NAMES
            ):
                violations.append(f"{path.relative_to(SOURCE_ROOT)}: {name}")
    assert not violations, "V3 must not depend on V2 runtime code:\\n" + "\\n".join(
        sorted(violations)
    )


def test_v2_implementation_remains_inside_legacy_namespace() -> None:
    """The frozen V2 implementation must remain in its explicit legacy boundary."""
    legacy_root = SOURCE_ROOT / "legacy" / "v2"
    assert (legacy_root / "social_dynamics.py").is_file()
    assert (legacy_root / "sensitivity_runner.py").is_file()
    assert (legacy_root / "targeted_interactions.py").is_file()
