"""Hexagonal + Clean Architecture + DDD helper for /closers-clean.

Commands (run from anywhere; the project root is the folder that contains .git):
  resolve  --target T   Decide the mode for T: CREATE, REFACTOR or AMBIGUOUS.
  create   --target T   Create a new feature folder with the standard package layout.
  inspect  --target T   Report what in an existing folder is off the standard layout.
  init     --target T   Add missing __init__.py to package folders of an existing feature.
  prune    --target T   Remove folders left empty (or holding only caches) after moving files.

T is a project-relative path (backend/spokes/abc) or a bare folder name (abc).
A bare name is searched under backend/; if nothing is found it means backend/spokes/<name>.
Existing files are never overwritten or deleted, and no placeholder modules are created.
"""

from __future__ import annotations

import argparse
import ast
import keyword
import re
import sys
from dataclasses import dataclass
from pathlib import Path

# Package folders of the standard layout, relative to the feature folder.
LAYOUT: tuple[str, ...] = (
    "adapter/inbound/agent",
    "adapter/inbound/api/v1/presenter",
    "adapter/inbound/api/v1/router",
    "adapter/inbound/api/v1/schema",
    "adapter/inbound/api/v1/view_model",
    "adapter/outbound/mappers",
    "adapter/outbound/orm",
    "adapter/outbound/repositories",
    "domain/constants",
    "domain/entities",
    "domain/strategies",
    "domain/vos",
    "use_cases/dtos",
    "use_cases/interactors",
    "use_cases/ports",
    "tests",
)

# File-name suffix -> standard folder. First match wins; None means a manual decision.
SUFFIX_RULES: tuple[tuple[str, str | None, str], ...] = (
    ("_agent_controller", "adapter/inbound/agent", "agent entry point"),
    ("_agent_presenter", "adapter/inbound/agent", "agent output"),
    ("_router", "adapter/inbound/api/v1/router", "HTTP routes"),
    ("_controller", "adapter/inbound/api/v1/router", "HTTP routes; rename *_controller -> *_router"),
    ("_schema", "adapter/inbound/api/v1/schema", "request/response models"),
    ("_presenter", "adapter/inbound/api/v1/presenter", "output formatting"),
    ("_view_model", "adapter/inbound/api/v1/view_model", "view model"),
    ("_mapper", "adapter/outbound/mappers", "data conversion"),
    ("_orm", "adapter/outbound/orm", "ORM model"),
    ("_repository", "adapter/outbound/repositories", "data access"),
    ("_entity", "domain/entities", "domain entity"),
    ("_vo", "domain/vos", "value object"),
    ("_strategy", "domain/strategies", "interchangeable algorithm"),
    ("_constants", "domain/constants", "domain constants"),
    ("_dto", "use_cases/dtos", "use case data"),
    ("_interactor", "use_cases/interactors", "use case implementation"),
    ("_use_case", "use_cases/ports", "input port"),
    ("_port", "use_cases/ports", "port"),
    ("_service", None, "interactor if it only orchestrates; outbound adapter if it does I/O"),
    ("_model", None, "entity/vo if pure; repository if it reads or writes data"),
    ("_handler", None, "domain rule if pure; adapter if it does I/O"),
    ("_builder", None, "use_cases/dtos if it assembles input; domain if pure"),
)

IO_MARKERS = re.compile(
    r"\b(read_csv|to_csv|read_json|open\(|httpx|requests\.|urlopen|sqlalchemy|supabase|load_dotenv|"
    r"Path\(__file__\))"
)
FRAMEWORK_MARKERS = re.compile(r"^\s*(from|import) (fastapi|starlette|pydantic)\b", re.MULTILINE)

SKIPPED_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", ".next", ".pytest_cache"}
NON_PACKAGE_DIRS = {"data", "__pycache__", ".pytest_cache"}
FEATURE_NAME = re.compile(r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$")
SEARCH_BASE = "backend"
CREATE_BASE = "backend/spokes"


@dataclass(frozen=True)
class Resolution:
    mode: str  # CREATE, REFACTOR or AMBIGUOUS
    path: Path | None
    candidates: tuple[Path, ...] = ()


def is_link(path: Path) -> bool:
    """Symlinks and Windows junctions are refused so writes never escape the project."""
    is_junction = getattr(path, "is_junction", None)
    return path.is_symlink() or bool(is_junction and is_junction())


def project_root() -> Path:
    for candidate in Path(__file__).resolve().parents:
        if (candidate / ".git").exists():
            return candidate
    raise ValueError("Project root (.git) not found; pass --root.")


def check_name(name: str) -> None:
    if not FEATURE_NAME.match(name) or keyword.iskeyword(name):
        raise ValueError(f"Folder name must be lowercase snake_case and a valid Python identifier: {name}")


def inside_project(root: Path, path: Path) -> Path:
    """Return the resolved path after checking it stays in the project and avoids links."""
    current = root
    for part in path.relative_to(root).parts:
        current = current / part
        if current.exists() and is_link(current):
            raise ValueError(f"Links are not allowed in the target path: {current}")
        if part in SKIPPED_DIRS:
            raise ValueError(f"Target must not be inside {part}: {path}")
    resolved = path.resolve()
    if not resolved.is_relative_to(root):
        raise ValueError(f"Target must be inside the project: {path}")
    return resolved


def has_code(folder: Path) -> bool:
    """True when the folder holds any file other than __init__.py and caches."""
    for path in folder.rglob("*"):
        if SKIPPED_DIRS.intersection(path.relative_to(folder).parts):
            continue
        if path.is_file() and path.name != "__init__.py":
            return True
    return False


def resolve(root: Path, target: str) -> Resolution:
    target = target.strip().replace("\\", "/").rstrip("/")
    if not target:
        raise ValueError("Pass a folder name or a project-relative path.")
    if "/" in target:
        path = root / target
        check_name(path.name)
        resolved = inside_project(root, path)
        if resolved.exists() and not resolved.is_dir():
            raise ValueError(f"Target exists and is not a folder: {target}")
        mode = "REFACTOR" if resolved.is_dir() and has_code(resolved) else "CREATE"
        return Resolution(mode, resolved)

    check_name(target)
    base = root / SEARCH_BASE
    candidates = tuple(
        sorted(
            path.resolve()
            for path in base.rglob(target)
            if path.is_dir()
            and not is_link(path)
            and not SKIPPED_DIRS.intersection(path.relative_to(root).parts)
        )
    )
    if len(candidates) > 1:
        return Resolution("AMBIGUOUS", None, candidates)
    if candidates:
        found = candidates[0]
        return Resolution("REFACTOR" if has_code(found) else "CREATE", found)
    return Resolution("CREATE", inside_project(root, root / CREATE_BASE / target))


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


def layout_dirs(feature: Path) -> list[Path]:
    """The feature folder and every layout folder, parents first (tests/ only when needed)."""
    directories = [feature]
    for relative in LAYOUT:
        if relative == "tests" and not needs_tests(feature):
            continue
        current = feature
        for part in Path(relative).parts:
            current = current / part
            if current not in directories:
                directories.append(current)
    return directories


def write_init(path: Path) -> bool:
    if is_link(path) or (path.exists() and not path.is_file()):
        raise ValueError(f"File conflict: {path}")
    try:
        with path.open("x", encoding="utf-8", newline="\n"):
            pass
        return True
    except FileExistsError:
        return False


def create(root: Path, resolution: Resolution) -> list[Path]:
    feature = resolution.path
    assert feature is not None
    directories = layout_dirs(feature)
    for directory in directories:
        if is_link(directory) or (directory.exists() and not directory.is_dir()):
            raise ValueError(f"Directory conflict: {directory}")
    created: list[Path] = []
    if not feature.parent.exists():
        inside_project(root, feature.parent)
    for directory in directories:
        if not directory.exists():
            directory.mkdir(parents=True)
            created.append(directory)
        init = directory / "__init__.py"
        if write_init(init):
            created.append(init)
    return created


def package_dirs(feature: Path) -> list[Path]:
    """Folders that hold Python code (directly or below), excluding data folders."""
    result = []
    for directory in [feature, *sorted(p for p in feature.rglob("*") if p.is_dir())]:
        parts = directory.relative_to(feature).parts
        if NON_PACKAGE_DIRS.intersection(parts) or SKIPPED_DIRS.intersection(parts):
            continue
        if any(p.suffix == ".py" for p in directory.rglob("*.py") if "__pycache__" not in p.parts):
            result.append(directory)
    return result


def init_packages(feature: Path) -> list[Path]:
    return [d / "__init__.py" for d in package_dirs(feature) if write_init(d / "__init__.py")]


def prune(feature: Path) -> list[Path]:
    """Remove folders left empty after moves: no files at all, or only Python caches inside."""
    removed: list[Path] = []
    cache_dirs = {"__pycache__", ".pytest_cache"}

    def removable(directory: Path) -> bool:
        for entry in directory.iterdir():
            if is_link(entry) or entry.is_file():
                return False
            if entry.name not in cache_dirs and not removable(entry):
                return False
        return True

    for directory in sorted((p for p in feature.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True):
        if not directory.exists() or directory.name in cache_dirs or is_link(directory):
            continue
        if removable(directory):
            for cache in sorted(directory.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                cache.unlink() if cache.is_file() else cache.rmdir()
            directory.rmdir()
            removed.append(directory)
    return removed


def suggestion(stem: str) -> tuple[str | None, str]:
    if stem.startswith("test_") or stem.endswith("_test"):
        return "tests", "tests"
    for suffix, folder, reason in SUFFIX_RULES:
        if stem.endswith(suffix):
            return folder, reason
    return None, "no naming rule matched; decide by responsibility"


def dotted(root: Path, path: Path) -> str:
    return ".".join(path.relative_to(root).with_suffix("").parts)


def inspect(root: Path, feature: Path) -> int:
    layout = {str(Path(p)) for p in LAYOUT}
    layout |= {str(Path(*Path(p).parts[:i])) for p in LAYOUT for i in range(1, len(Path(p).parts))}
    issues = 0
    print(f"Feature: {feature.relative_to(root).as_posix()}  (package {dotted(root, feature)})")

    print("\n[Folders off the standard layout]")
    for directory in sorted(p for p in feature.rglob("*") if p.is_dir()):
        rel = directory.relative_to(feature)
        if SKIPPED_DIRS.intersection(rel.parts) or rel.parts[0] in NON_PACKAGE_DIRS:
            continue
        if str(rel) not in layout:
            issues += 1
            print(f"  {rel.as_posix()}/")

    print("\n[Modules off the standard layout] current -> suggested folder (reason) [hints]")
    for path in sorted(feature.rglob("*.py")):
        rel = path.relative_to(feature)
        if path.name in {"__init__.py", "conftest.py"} or SKIPPED_DIRS.intersection(rel.parts):
            continue
        if rel.parts[0] in NON_PACKAGE_DIRS:
            continue
        folder, reason = suggestion(path.stem)
        current = rel.parent.as_posix()
        # Already placed: in the suggested folder, or in a standard folder when no rule decides.
        if folder == current or (folder is None and current in {Path(p).as_posix() for p in LAYOUT}):
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        hints = []
        if not source.strip():
            hints.append("empty")
        if IO_MARKERS.search(source):
            hints.append("I/O")
        if FRAMEWORK_MARKERS.search(source):
            hints.append("framework")
        try:
            ast.parse(source)
        except SyntaxError:
            hints.append("syntax error")
        issues += 1
        print(f"  {rel.as_posix()} -> {folder or 'MANUAL'}/ ({reason})" + (f" [{', '.join(hints)}]" if hints else ""))

    print("\n[Domain dependency violations] domain/ must not use I/O or web frameworks")
    domain = feature / "domain"
    for path in sorted(domain.rglob("*.py")) if domain.is_dir() else []:
        if "__pycache__" in path.parts:
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        bad = [m for m, rx in (("I/O", IO_MARKERS), ("framework", FRAMEWORK_MARKERS)) if rx.search(source)]
        if re.search(r"^\s*from \.+(adapter|use_cases)\b", source, re.MULTILINE):
            bad.append("imports adapter/use_cases")
        if bad:
            issues += 1
            print(f"  {path.relative_to(feature).as_posix()} [{', '.join(bad)}]")

    print("\n[Missing __init__.py]")
    for directory in package_dirs(feature):
        if not (directory / "__init__.py").exists():
            issues += 1
            print(f"  {directory.relative_to(feature).as_posix() or '.'}/")

    print("\n[References from outside the feature]")
    package = dotted(root, feature)
    short = package.split(".", 1)[1] if "." in package else package
    pattern = re.compile(rf"\b({re.escape(package)}|{re.escape(short)})\.")
    for path in sorted((root / SEARCH_BASE).rglob("*.py")):
        rel_parts = path.relative_to(root).parts
        if SKIPPED_DIRS.intersection(rel_parts) or path.is_relative_to(feature):
            continue
        lines = [
            f"{i}: {line.strip()}"
            for i, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1)
            if pattern.search(line)
        ]
        for line in lines:
            print(f"  {path.relative_to(root).as_posix()}:{line}")

    print(f"\nIssues: {issues}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("resolve", "create", "inspect", "init", "prune"))
    parser.add_argument("--target", required=True, help="Folder name or project-relative path")
    parser.add_argument("--root", type=Path, help="Explicit project root (for testing)")
    args = parser.parse_args()
    try:
        root = (args.root if args.root is not None else project_root()).resolve(strict=True)
        resolution = resolve(root, args.target)
        if resolution.mode == "AMBIGUOUS":
            print("MODE: AMBIGUOUS")
            for candidate in resolution.candidates:
                print(f"CANDIDATE  {candidate.relative_to(root).as_posix()}")
            return 2
        feature = resolution.path
        assert feature is not None
        rel = feature.relative_to(root).as_posix()

        if args.command == "resolve":
            print(f"MODE: {resolution.mode}")
            print(f"PATH: {rel}")
            return 0
        if args.command == "create":
            if resolution.mode != "CREATE":
                raise ValueError(f"{rel} already has code; use the refactor flow (inspect/init).")
            created = create(root, resolution)
            print(f"MODE: CREATE\nPATH: {rel}")
            for path in created:
                kind = "DIR " if path.is_dir() else "FILE"
                print(f"CREATED {kind} {path.relative_to(root).as_posix()}")
            print(f"Done: {len(created)} created.")
            return 0
        if resolution.mode != "REFACTOR":
            raise ValueError(f"{rel} has no code to {args.command}; use create.")
        if args.command == "inspect":
            return inspect(root, feature)
        if args.command == "prune":
            removed = prune(feature)
            for path in removed:
                print(f"REMOVED DIR {path.relative_to(root).as_posix()}")
            print(f"Done: {len(removed)} empty folders removed.")
            return 0
        created = init_packages(feature)
        for path in created:
            print(f"CREATED FILE {path.relative_to(root).as_posix()}")
        print(f"Done: {len(created)} __init__.py created.")
        return 0
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
