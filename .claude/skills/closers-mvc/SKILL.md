---
name: closers-mvc
description: templates 폴더의 템플릿으로 backend 하위 모듈의 model, repository, service, controller 파일과 frontend app 폴더의 page.tsx를 생성한다.
---

# MVC 구조 생성

입력값은 `$ARGUMENTS`이다. 예를 들어 `/closers-mvc orders`는 `backend/orders`와 `frontend/app/(site)/orders`를 대상으로 한다.

1. 모듈명 하나를 확인한다. 경로를 받으면 프로젝트의 `backend` 바로 아래 폴더인지 확인하고 폴더명만 사용한다. 대상이 불분명하거나 소문자 snake_case가 아니면 사용자에게 모듈명을 묻는다.
2. 프로젝트 루트에서 아래 명령의 `orders`를 확인한 모듈명으로 바꿔 실행한다. 스크립트는 `.claude/skills/closers-mvc/templates` 폴더의 템플릿을 읽어 파일을 생성한다.

    ```bash
    backend/venv/Scripts/python.exe .claude/skills/closers-mvc/templete.py orders
    ```

3. 다음 여덟 파일을 확인하고 새로 만든 파일(`Created`)과 기존 파일(`Skipped`)을 구분해 보고한다.
    - `backend/orders/model/__init__.py`
    - `backend/orders/model/orders_model.py`
    - `backend/orders/repository/__init__.py`
    - `backend/orders/repository/orders_repository.py`
    - `backend/orders/service/__init__.py`
    - `backend/orders/service/orders_service.py`
    - `backend/orders/controller/orders_controller.py`
    - `frontend/app/(site)/orders/page.tsx`

## 템플릿

신규 파일의 기본 코드는 `templates` 폴더의 파일이 원본이다. 기본 코드를 바꾸려면 이 문서가 아니라 템플릿 파일을 수정한다.

| 템플릿 | 생성 경로 |
| --- | --- |
| `templates/model.dart.tmpl` | `backend/{모듈명}/model/{모듈명}_model.py` |
| `templates/repository.dart.tmpl` | `backend/{모듈명}/repository/{모듈명}_repository.py` |
| `templates/service.dart.tmpl` | `backend/{모듈명}/service/{모듈명}_service.py` |
| `templates/controller.dart.tmpl` | `backend/{모듈명}/controller/{모듈명}_controller.py` |
| `templates/page.dart.tmpl` | `frontend/app/(site)/{모듈명}/page.tsx` |

- `model`, `repository`, `service`의 `__init__.py`는 템플릿 없이 빈 파일로 만든다. `controller`에는 만들지 않는다.
- 템플릿 안의 자리표시자는 다음 값으로 바뀐다. 예를 들어 `parking_lot` 모듈이면 다음과 같다.
    - `__NAME__` → 모듈명 그대로 (snake_case): `parking_lot`
    - `__PASCAL_NAME__` → PascalCase: `ParkingLot`
- 템플릿이 하나라도 없거나 비어 있으면 스크립트는 아무 파일도 만들지 않고 실패한다.

## 규칙

- 기존 파일은 비어 있어도 그대로 유지한다.
- 별도 요청 없이 `main.py`에 라우터를 등록하거나 비즈니스 로직을 추가하지 않는다.
- 생성한 `page.tsx`는 Server Component이며, 별도 요청 없이 API 호출이나 메뉴·레이아웃 연결을 추가하지 않는다.
