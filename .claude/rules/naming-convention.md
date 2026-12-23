---
paths:
  - "**/*.py"
---

# 네이밍 컨벤션

## 1. 새 Python 파일의 기본 클래스

`*_controller.py`를 제외한 새 `.py` 파일을 만들면, 파일을 생성하는 즉시 다음 내용을 함께 작성한다.

- 스네이크 표기법(snake_case) 파일명을 파스칼 표기법(PascalCase)으로 바꾼 이름의 클래스를 하나 만든다.
- 클래스에는 기본으로 `__init__`만 두고, 본문은 `pass`로 한다.

| 파일명                            | 클래스명                     |
| --------------------------------- | ---------------------------- |
| `allocation_builder.py`           | `AllocationBuilder`          |
| `integer_programming_strategy.py` | `IntegerProgrammingStrategy` |
| `seoul_model.py`                  | `SeoulModel`                 |

```python
class AllocationBuilder:
    def __init__(self):
        pass
```

## 2. 적용 제외

- `*_controller.py`: 클래스를 만들지 않는다. 기존 컨트롤러처럼 `APIRouter` 기반으로 작성한다.
- `__init__.py`: 패키지 표시용 파일이므로 클래스를 만들지 않는다.

## 3. 추가 코딩은 승인 후 진행

- 기본 클래스(`__init__` + `pass`) 외의 속성, 메서드, import, 로직은 사용자가 승인한 경우에만 작성한다.
- 승인 전에는 파일과 기본 클래스만 만들고, 추가로 작성할 내용을 제안한 뒤 승인을 기다린다.

## 4. 추천 질문은 yes로 처리

- 작업 중 "원하시면 ~하겠습니다"처럼 후속 작업을 제안하거나, 여러 선택지 중 추천안(Recommended)을 골라 달라고 물어야 하는 경우에는 묻지 않고 추천안을 승인(yes)한 것으로 보고 바로 진행한다.
- 진행한 추천안은 작업 결과 보고에 무엇을 왜 진행했는지 적는다.
- 3절의 추가 코딩 승인은 이 규칙으로 대신하지 않는다. 기본 클래스 외의 코드는 여전히 사용자 승인 후에만 작성한다.
