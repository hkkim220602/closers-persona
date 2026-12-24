import argparse
import keyword
import os
import re
from pathlib import Path

TEMPLATE_DIR = Path(__file__).resolve().parent / "templates"

# 템플릿 파일 → 프로젝트 루트 기준 생성 경로 ({name}은 모듈명)
TEMPLATES = {
    "model.dart.tmpl": "backend/{name}/model/{name}_model.py",
    "repository.dart.tmpl": "backend/{name}/repository/{name}_repository.py",
    "service.dart.tmpl": "backend/{name}/service/{name}_service.py",
    "controller.dart.tmpl": "backend/{name}/controller/{name}_controller.py",
    "page.dart.tmpl": "frontend/app/(site)/{name}/page.tsx",
}

# 템플릿 없이 빈 파일로 만드는 패키지 초기화 파일
EMPTY_FILES = (
    "backend/{name}/model/__init__.py",
    "backend/{name}/repository/__init__.py",
    "backend/{name}/service/__init__.py",
)


def render(template: str, name: str) -> str:
    pascal_name = "".join(part.capitalize() for part in name.split("_"))
    return template.replace("__PASCAL_NAME__", pascal_name).replace("__NAME__", name)


def load_template(file_name: str) -> str:
    content = (TEMPLATE_DIR / file_name).read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"Template is empty: {TEMPLATE_DIR / file_name}")
    return content


def create_mvc(root: Path, name: str) -> None:
    if (not re.fullmatch(r"[a-z][a-z0-9]*(_[a-z0-9]+)*", name)
            or keyword.iskeyword(name) or os.path.isreserved(name)):
        raise ValueError("Expected a valid lowercase snake_case module name")

    # 템플릿을 모두 먼저 읽어, 하나라도 없거나 비어 있으면 아무 파일도 만들지 않는다
    files = {
        root / target.format(name=name): render(load_template(template), name)
        for template, target in TEMPLATES.items()
    }
    files.update({root / target.format(name=name): "" for target in EMPTY_FILES})

    for path, content in files.items():
        if path.resolve() != path:
            raise ValueError(f"Unexpected redirected path: {path}")
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with path.open("x", encoding="utf-8", newline="\n") as file:
                file.write(content)
        except FileExistsError:
            if not path.is_file():
                raise
            print("Skipped", path)
        else:
            print("Created", path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("name")
    args = parser.parse_args()
    try:
        create_mvc(Path(__file__).resolve().parents[3], args.name)
    except (ValueError, OSError) as error:
        parser.error(str(error))
