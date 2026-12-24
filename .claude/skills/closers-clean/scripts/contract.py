"""Dump the API contract of one feature so it can be compared before and after a refactor.

Usage (from the project root):
  backend/venv/Scripts/python.exe .claude/skills/closers-clean/scripts/contract.py \
      --path backend/spokes/abc --out before.json

The contract is the OpenAPI part (paths, methods, parameters, request/response schemas)
of every route whose endpoint function lives in the feature's package. Compare two dumps
with `cmp before.json after.json`; identical files mean the HTTP contract did not change.
Endpoints are not called, so no external service is contacted.
"""

from __future__ import annotations

import argparse
import importlib
import json
import sys
from pathlib import Path

from fastapi.routing import APIRoute


def collect_refs(node: object, schemas: dict, used: set[str]) -> None:
    if isinstance(node, dict):
        ref = node.get("$ref")
        if isinstance(ref, str):
            name = ref.rsplit("/", 1)[-1]
            if name not in used:
                used.add(name)
                collect_refs(schemas.get(name, {}), schemas, used)
        for value in node.values():
            collect_refs(value, schemas, used)
    elif isinstance(node, list):
        for value in node:
            collect_refs(value, schemas, used)


def api_routes(routes: list, prefix: str = ""):
    """Yield (full path, APIRoute), following included routers.

    Older FastAPI flattens included routes into APIRoute objects; newer versions keep
    an included-router wrapper with `original_router` and `include_context.prefix`.
    """
    for route in routes:
        if isinstance(route, APIRoute):
            yield prefix + route.path, route
        elif hasattr(route, "original_router"):
            context = getattr(route, "include_context", None)
            yield from api_routes(route.original_router.routes, prefix + getattr(context, "prefix", ""))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--path", required=True, help="Feature folder, project-relative (backend/spokes/abc)")
    parser.add_argument("--app", default="backend.main:app", help="ASGI app as module:attribute")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    sys.path.insert(0, str(Path.cwd()))
    package = ".".join(Path(args.path.replace("\\", "/").rstrip("/")).parts)
    module_name, attribute = args.app.split(":")
    app = getattr(importlib.import_module(module_name), attribute)

    owned = {
        (path, method)
        for path, route in api_routes(app.routes)
        if route.endpoint.__module__ == package or route.endpoint.__module__.startswith(package + ".")
        for method in route.methods
    }
    schema = app.openapi()
    paths: dict[str, dict] = {}
    for path, operations in schema.get("paths", {}).items():
        for method, operation in operations.items():
            if (path, method.upper()) in owned:
                operation = {k: v for k, v in operation.items() if k != "operationId"}
                paths.setdefault(path, {})[method] = operation

    components = schema.get("components", {}).get("schemas", {})
    used: set[str] = set()
    collect_refs(paths, components, used)
    contract = {"paths": paths, "schemas": {name: components[name] for name in sorted(used)}}
    args.out.write_text(json.dumps(contract, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"routes: {sum(len(v) for v in paths.values())}, schemas: {len(used)} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
