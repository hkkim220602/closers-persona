"""Scaffold a hexagonal + clean + DDD feature package (titanic layout) into an existing folder.

Every folder under the target gets an __init__.py, and each standard module gets a PascalCase
class skeleton named after the file, e.g. abc_input_dto.py -> class AbcInputDto.
*_controller.py files get an APIRouter instead (.claude/rules/naming-convention.md).
Existing files are never modified.
"""

from __future__ import annotations

import argparse
import ast
import keyword
import re
import sys
from pathlib import Path

# Modules created under the target; "{name}" is the target folder name (titanic layout).
MODULES: tuple[str, ...] = (
    # Inbound adapters: agent and HTTP API (v1)
    "adapter/inbound/agent/{name}_agent_controller.py",
    "adapter/inbound/agent/{name}_agent_presenter.py",
    "adapter/inbound/api/v1/router/{name}_router.py",
    "adapter/inbound/api/v1/presenter/{name}_presenter.py",
    "adapter/inbound/api/v1/schema/{name}_schema.py",
    "adapter/inbound/api/v1/view_model/{name}_view_model.py",
    # Outbound adapters: persistence
    "adapter/outbound/mappers/{name}_mapper.py",
    "adapter/outbound/orm/{name}_orm.py",
    "adapter/outbound/repositories/{name}_repository.py",
    # Domain (DDD)
    "domain/entities/{name}_entity.py",
    "domain/vos/{name}_vo.py",
    "domain/constants/{name}_constants.py",
    # Use cases (clean): ports, interactors, DTOs
    "use_cases/ports/{name}_input_port.py",
    "use_cases/ports/{name}_output_port.py",
    "use_cases/ports/{name}_repository_port.py",
    "use_cases/interactors/{name}_interactor.py",
    "use_cases/dtos/{name}_input_dto.py",
    "use_cases/dtos/{name}_output_dto.py",
)

# Package folders created without a module of their own.
# tests/ is created only when the feature has a dataset or test files (see needs_tests).
EMPTY_PACKAGES: tuple[str, ...] = (
    "tests",
)

SKIPPED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".pytest_cache"}
FEATURE_NAME = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")

CONTROLLER_SOURCE = "from fastapi import APIRouter\n\nrouter = APIRouter()\n"


def is_link(path: Path) -> bool:
    """Symlinks and Windows junctions are refused so writes never escape the project."""
    is_junction = getattr(path, "is_junction", None)
    return path.is_symlink() or bool(is_junction and is_junction())


def project_root() -> Path:
    """Walk up from this script to the folder that contains .git."""
    for candidate in Path(__file__).resolve().parents:
        if (candidate / ".git").exists():
            return candidate
    raise ValueError("Project root (.git) not found; pass --root.")


def resolve_target(root: Path, target: str) -> Path:
    """Accept an existing project-relative folder path, or a folder name that is unique in the project."""
    target = target.strip().replace("\\", "/").rstrip("/")
    if not target:
        raise ValueError("Pass a feature folder name or a project-relative path.")
    direct = root / target
    if direct.is_dir():
        candidates = [direct]
    else:
        candidates = [
            path
            for path in root.rglob(target)
            if path.is_dir() and not SKIPPED_DIRS.intersection(path.relative_to(root).parts)
        ]
    if not candidates:
        raise ValueError(f"Target folder not found: {target} (create the feature folder first)")
    if len(candidates) > 1:
        listed = ", ".join(path.relative_to(root).as_posix() for path in candidates)
        raise ValueError(f"Target name is ambiguous ({listed}); pass a project-relative path.")
    resolved = candidates[0].resolve(strict=True)
    if is_link(candidates[0]) or not resolved.is_relative_to(root):
        raise ValueError(f"Target must be a real folder inside the project: {target}")
    if SKIPPED_DIRS.intersection(resolved.relative_to(root).parts):
        raise ValueError(f"Target must not be inside a tool folder: {target}")
    return resolved


DATASET_SUFFIXES = {".csv", ".tsv", ".json", ".parquet", ".xlsx", ".xls"}


def needs_tests(feature: Path) -> bool:
    """tests/ is created only when the feature has a dataset or something to test."""
    if not feature.is_dir():
        return False
    for path in feature.rglob("*"):
        parts = path.relative_to(feature).parts
        if SKIPPED_DIRS.intersection(parts):
            continue
        if path.is_dir() and path.name == "data":
            return True
        if path.is_file() and (
            path.suffix.lower() in DATASET_SUFFIXES
            or path.name == "conftest.py"
            or (path.suffix == ".py" and (path.stem.startswith("test_") or path.stem.endswith("_test")))
        ):
            return True
    return False


def to_class_name(stem: str) -> str:
    """abc_input_dto -> AbcInputDto."""
    return "".join(part[:1].upper() + part[1:] for part in stem.split("_") if part)


def module_source(stem: str) -> str:
    if stem.endswith("_controller"):
        return CONTROLLER_SOURCE
    return f"class {to_class_name(stem)}:\n    def __init__(self):\n        pass\n"


def scaffold(target: Path) -> tuple[list[Path], list[Path]]:
    created: list[Path] = []
    skipped: list[Path] = []

    name = target.name
    if not FEATURE_NAME.match(name) or keyword.iskeyword(name):
        raise ValueError(f"Feature folder name must be a lowercase snake_case identifier: {name}")

    modules = [target / relative.format(name=name) for relative in MODULES]

    # Every folder from the target down to each module becomes a package, parents first.
    directories: list[Path] = [target]
    packages = [r for r in EMPTY_PACKAGES if r != "tests" or needs_tests(target)]
    for leaf in [module.parent for module in modules] + [target / relative for relative in packages]:
        current = target
        for part in leaf.relative_to(target).parts:
            current = current / part
            if current not in directories:
                directories.append(current)
    # Existing folders of the feature also become packages (every folder gets __init__.py).
    for existing in sorted(p for p in target.rglob("*") if p.is_dir()):
        if SKIPPED_DIRS.intersection(existing.relative_to(target).parts) or is_link(existing):
            continue
        if existing not in directories:
            directories.append(existing)

    plan: dict[Path, str] = {directory / "__init__.py": "" for directory in directories}
    plan.update({module: module_source(module.stem) for module in modules})

    # Validate everything before touching the filesystem.
    for directory in directories:
        if is_link(directory) or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"Directory conflict: {directory}")
    for path, source in plan.items():
        if is_link(path) or (path.exists() and not path.is_file()):
            raise ValueError(f"File conflict: {path}")
        ast.parse(source, filename=str(path))

    for directory in directories:
        directory.mkdir(exist_ok=True)
    for path, source in plan.items():
        if path.exists():
            skipped.append(path)
            continue
        # Exclusive creation: never truncate an existing file.
        try:
            with path.open("x", encoding="utf-8", newline="\n") as handle:
                handle.write(source)
            created.append(path)
        except FileExistsError:
            if is_link(path) or not path.is_file():
                raise ValueError(f"File conflict: {path}")
            skipped.append(path)
    return created, skipped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, help="Existing project-relative path or unique folder name")
    parser.add_argument("--root", type=Path, help="Explicit project root (optional for standalone testing)")
    args = parser.parse_args()
    try:
        root = (args.root if args.root is not None else project_root()).resolve(strict=True)
        if not root.is_dir():
            raise ValueError("Project root must be a directory.")
        target = resolve_target(root, args.target)
        created, skipped = scaffold(target)
        print(f"Target: {target.relative_to(root).as_posix()}")
        for path in created:
            print(f"CREATED  {path.relative_to(root).as_posix()}")
        for path in skipped:
            print(f"SKIPPED  {path.relative_to(root).as_posix()} (existing file preserved)")
        print(f"Done: {len(created)} created, {len(skipped)} preserved.")
        return 0
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
