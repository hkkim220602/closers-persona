---
name: closers-clean
description: 백엔드 기능 폴더를 헥사고날 + 클린 아키텍처 + DDD 표준 구조로 만든다. 폴더가 없으면 신규 생성하고, 기존 코드가 있으면 API 호환을 유지하며 표준 구조로 리팩터링한다.
---

# 헥사고날 + 클린 + DDD 구조 (신규 생성 · 기존 리팩터링)

입력값은 `$ARGUMENTS`이다. 폴더명(`abc`) 또는 프로젝트 기준 경로(`backend/spokes/abc`)를 받는다.
특정 서비스·도메인에 종속되지 않는 범용 절차이며, 아래 명령의 `abc`는 입력값으로 바꾼다.

```bash
PY=backend/venv/Scripts/python.exe
S=.claude/skills/closers-clean/scripts
F=.claude/skills/closers-refactoring/scripts/scaffold.py   # 표준 모듈 파일·__init__.py 생성
```

명령은 모두 프로젝트 루트에서 실행한다.

## 0. 대상과 모드 결정

1. `$ARGUMENTS`가 비어 있으면 작업하지 않고 대상 폴더명 또는 경로를 묻는다.
2. 모드를 판정한다.

    ```bash
    $PY $S/scaffold.py resolve --target abc
    ```

    | 출력 | 의미 | 다음 단계 |
    | --- | --- | --- |
    | `MODE: CREATE` | 폴더가 없거나 코드가 없는 빈 폴더 | 1. 신규 생성 |
    | `MODE: REFACTOR` | 코드가 있는 기존 폴더 | 2. 기존 리팩터링 |
    | `MODE: AMBIGUOUS` + `CANDIDATE` 목록 (exit 2) | 같은 이름의 폴더가 여러 개 | `CANDIDATE` 경로를 선택지로 사용자에게 묻고, 고른 경로로 다시 시작 |
    | `ERROR` (exit 1) | snake_case 위반, 프로젝트 밖·링크·`venv` 등 금지 경로 | 사유를 알리고 올바른 이름·경로를 묻는다 |

    - 경로(`/` 포함)를 받으면 그 경로를 그대로 쓴다. 없으면 그 위치에 만든다.
    - 폴더명만 받으면 `backend/` 아래에서 같은 이름의 폴더를 찾는다. 없으면 `backend/spokes/<이름>`에 만든다.
    - 폴더명(경로의 마지막 부분)은 소문자 snake_case여야 한다.

## 1. 신규 생성 (CREATE)

```bash
$PY $S/scaffold.py create --target abc   # 폴더가 없으면 만들고 표준 폴더를 구성
$PY $F --target <PATH>                   # resolve가 출력한 PATH. 표준 모듈 파일과 __init__.py 생성
```

- 모든 폴더에 `__init__.py`를 만든다.
- `tests/`는 데이터셋(`data/` 폴더 또는 `.csv`·`.tsv`·`.json`·`.parquet`·`.xlsx`·`.xls` 파일)이나 테스트할 코드(`test_*.py`·`*_test.py`·`conftest.py`)가 있을 때만 만든다. 둘 다 없으면 만들지 않는다.
- 표준 모듈 파일(아래 "표준 구조")을 만들고, 파일명의 PascalCase 클래스와 기본 생성자만 둔다. 예: `abc_input_dto.py` → `class AbcInputDto:`. `*_controller.py`는 `.claude/rules/naming-convention.md`에 따라 클래스 없이 `router = APIRouter()`만 둔다.
- 기본 클래스 외의 속성·메서드·로직은 만들지 않는다. 별도 요청 없이 `main.py`에 라우터를 등록하지 않는다.
- 결과로 `CREATED`/`SKIPPED` 목록과 3의 검증 결과를 보고한다.

## 2. 기존 리팩터링 (REFACTOR)

기존 비즈니스 로직과 API 계약(경로, 메서드, 요청·응답 필드)을 바꾸지 않는 구조 개선만 한다.

### 2.1 현황 분석 (파일 수정 없음)

```bash
$PY $S/scaffold.py inspect --target abc
$PY $S/contract.py --path backend/spokes/abc --out <scratchpad>/abc_before.json
$PY -m pytest backend/spokes/abc -q
```

- `inspect`는 표준 밖 폴더, 표준 밖 모듈과 권장 위치, `domain/`의 의존 위반, 누락된 `__init__.py`, 외부 참조(`main.py` 등)를 출력한다.
    - 권장 위치는 파일명 접미사 기준이다. `MANUAL`과 `[I/O]`, `[framework]` 힌트가 붙은 파일은 내용을 읽고 책임으로 판단한다.
- `contract.py`는 대상 패키지 라우트의 OpenAPI 계약을 저장한다. 엔드포인트를 호출하지 않으므로 외부 API 비용이 없다.
- 테스트 결과와 계약 파일을 리팩터링 전 기준으로 남긴다. 리팩터링 전부터 실패하던 테스트는 따로 기록한다.

### 2.2 계획

`| 현재 파일/코드 | 변경 후 위치/형태 | 근거 |` 표를 만든 뒤 실행한다. 계획에 없는 변경은 하지 않는다.

### 2.3 배치 기준

| 책임 | 위치 | 파일명 → 클래스명 (`abc` 기준) |
| --- | --- | --- |
| HTTP 라우트 (요청 수신·검증·호출·응답) | `adapter/inbound/api/v1/router` | `abc_router.py` (`APIRouter`) |
| 요청·응답 Pydantic 모델 | `adapter/inbound/api/v1/schema` | `abc_schema.py` |
| 응답·화면 형식 변환 (HTML, 이미지 등) | `adapter/inbound/api/v1/presenter` | `abc_presenter.py` → `AbcPresenter` |
| 화면 전용 모델 | `adapter/inbound/api/v1/view_model` | `abc_view_model.py` → `AbcViewModel` |
| 에이전트 진입점·출력 | `adapter/inbound/agent` | `abc_agent_controller.py` (`APIRouter`), `abc_agent_presenter.py` |
| 파일·DB·외부 API 읽기/쓰기 | `adapter/outbound/repositories` | `abc_repository.py` → `AbcRepository` |
| 저장 형식 ↔ 도메인 변환, 파생 데이터 생성 | `adapter/outbound/mappers` | `abc_mapper.py` → `AbcMapper` |
| ORM 모델 | `adapter/outbound/orm` | `abc_orm.py` → `AbcOrm` |
| 엔티티 (식별자·상태) | `domain/entities` | `abc_entity.py` → `AbcEntity` |
| 값 객체 (불변) | `domain/vos` | `abc_vo.py` → `AbcVo` |
| 교체 가능한 알고리즘 | `domain/strategies` | `abc_strategy.py` → `AbcStrategy` |
| 도메인 상수 | `domain/constants` | `abc_constants.py` → `AbcConstants` |
| 유스케이스 구현 (조율) | `use_cases/interactors` | `abc_interactor.py` → `AbcInteractor` |
| 유스케이스 입출력 데이터 | `use_cases/dtos` | `abc_input_dto.py` → `AbcInputDto`, `abc_output_dto.py` → `AbcOutputDto` |
| 포트 (추상 인터페이스) | `use_cases/ports` | `abc_input_port.py`, `abc_output_port.py`, `abc_repository_port.py` |
| 테스트 (데이터셋이나 테스트할 코드가 있을 때만) | `tests` | `test_abc.py` |

- 의존 방향은 `adapter → use_cases → domain`이다. `domain`은 파일 I/O, DB, 웹 프레임워크, `adapter`·`use_cases`를 import하지 않는다.
- Router는 검증·호출·응답만 하고, 데이터 매핑과 비즈니스 로직은 interactor·domain에 둔다.
- 한 파일에 여러 책임이 섞여 있으면 책임별로 나눈다(예: 라우터 안의 Pydantic 모델 → `schema`). 나눈 클래스 이름은 유지해 API 스키마 이름이 바뀌지 않게 한다.
- 옮긴 파일의 클래스는 새 파일명의 PascalCase로 바꾸고, 모든 참조를 함께 고친다. 새로 만드는 `.py`는 `.claude/rules/naming-convention.md`를 따른다.
- 표에 맞는 위치가 없으면 가장 가까운 계층 아래에 폴더를 만들고 보고에 사유를 적는다.

### 2.4 실행

- 파일 이동·이름 변경은 `git mv`로 한다. 이동 전 대상 파일이 이미 있으면 덮어쓰지 않고 멈춰 사용자에게 묻는다.
- 기존 파일을 삭제하지 않는다. 깨졌거나 잘못 복사된 파일도 목록으로 보고하고, 삭제는 사용자 승인 후에만 한다.
- `data/` 등 원본 데이터와 산출물은 옮기거나 수정하지 않는다. 옮긴 모듈의 `Path(__file__).parents[N]` 같은 경로 계산은 새 깊이에 맞춰 고치고, 실제 파일이 존재하는지 확인한다.
- 대상 내부 import, 외부 참조(`backend/main.py`의 두 import 분기 포함), 테스트 import를 모두 고친다.
- 마지막에 이동 후 비어 있는 옛 폴더(파일이 없거나 `__pycache__`만 남은 폴더)를 정리하고, 표준 구조를 채운다. `prune`은 실제 파일이 하나라도 있는 폴더는 지우지 않는다. `$F`는 모든 폴더에 `__init__.py`를 만들고, 없는 표준 모듈 파일만 기본 클래스로 만든다(기존 파일은 `SKIPPED`).

    ```bash
    $PY $S/scaffold.py prune --target abc
    $PY $F --target <PATH>
    ```

- 기존 코드를 표준 파일명으로 옮길 때는 `$F`보다 먼저 `git mv`한다. 표준 파일이 먼저 생기면 `git mv`가 덮어쓰기를 막는다.
- 알고리즘, 하이퍼파라미터, 응답 구조, 테스트 기준을 바꾸지 않는다. 커밋·푸시하지 않는다.

## 3. 검증

| 항목 | 명령 / 방법 | 통과 기준 |
| --- | --- | --- |
| 구조 | `$PY $S/scaffold.py inspect --target abc` | 표준 밖 항목은 계획에 사유를 적은 것만 남음 |
| 앱 import | `$PY -c "import backend.main as m; print(len(m.app.routes))"` | 오류 없음, 라우트 수 동일 |
| 테스트 | `$PY -m pytest backend/spokes/abc -q` | 리팩터링 전과 같은 결과 |
| API 계약 | `contract.py --out abc_after.json` 후 `cmp abc_before.json abc_after.json` | 동일 |
| 응답 (해당 시) | 외부 API를 부르지 않는 엔드포인트를 `TestClient`로 호출해 전후 비교 | 동일 (매 실행 달라지는 HTML·이미지는 상태 코드·형식만) |
| ML (해당 시) | `.claude/rules/machine-learning.md`에 따라 전후 점수·기준선 표 | 같은 시드에서 동일 |
| 잔여 참조 | 옮긴 모듈의 옛 경로·클래스명을 `grep` | 0건 (한글이 붙은 주석의 이름도 확인) |
| 데이터 | `git status <대상>/data` | 변경 없음 |

- 신규 생성은 구조·앱 import만 확인한다.
- 실행하지 못한 검증은 "미검증"과 사유로 보고한다.

## 4. 결과 보고

- 모드(CREATE / REFACTOR)와 대상 경로
- 생성·이동·수정한 폴더와 파일 (변경 후 폴더 트리 포함)
- 수정한 외부 참조 (`main.py` 등)
- 검증 결과 표와 전후 비교
- 표준과 다르게 처리한 부분과 사유, 삭제 승인이 필요한 파일, 미검증 항목

## 표준 구조

폴더는 `scripts/scaffold.py`의 `LAYOUT`, 표준 모듈 파일은 `.claude/skills/closers-refactoring/scripts/scaffold.py`의 `MODULES`·`EMPTY_PACKAGES`가 원본이다. 구조를 바꾸려면 이 문서가 아니라 스크립트를 수정한다.

```text
abc/
├── adapter/
│   ├── inbound/                                  # 들어오는 요청 (Driving)
│   │   ├── agent/
│   │   │   ├── abc_agent_controller.py           # router = APIRouter()
│   │   │   └── abc_agent_presenter.py            # AbcAgentPresenter
│   │   └── api/v1/
│   │       ├── router/abc_router.py              # AbcRouter
│   │       ├── presenter/abc_presenter.py        # AbcPresenter
│   │       ├── schema/abc_schema.py              # AbcSchema
│   │       └── view_model/abc_view_model.py      # AbcViewModel
│   └── outbound/                                 # 나가는 요청 (Driven)
│       ├── mappers/abc_mapper.py                 # AbcMapper
│       ├── orm/abc_orm.py                        # AbcOrm
│       └── repositories/abc_repository.py        # AbcRepository
├── domain/                                       # DDD
│   ├── entities/abc_entity.py                    # AbcEntity
│   ├── vos/abc_vo.py                             # AbcVo
│   ├── constants/abc_constants.py                # AbcConstants
│   └── strategies/                               # 교체 가능한 알고리즘이 있을 때 사용
├── use_cases/                                    # 클린: 애플리케이션 계층
│   ├── ports/abc_input_port.py, abc_output_port.py, abc_repository_port.py
│   ├── interactors/abc_interactor.py             # AbcInteractor
│   └── dtos/abc_input_dto.py, abc_output_dto.py  # AbcInputDto, AbcOutputDto
└── tests/                                        # 데이터셋이나 테스트할 코드가 있을 때만
```

## 공통 규칙

- 기존 파일은 덮어쓰거나 삭제하지 않는다. 스크립트는 `__init__.py`도 없을 때만 만든다.
- 심볼릭 링크·정션, 프로젝트 밖 경로, `venv`·`node_modules` 안, 파일과 이름이 겹치는 폴더는 거부한다.
- 별도 요청 없이 `main.py`에 라우터를 등록하거나 기능 코드를 추가하지 않는다.
