---
name: closers-refactoring
description: backend/spokes/workspace의 titanic, seoul 모듈을 closers-clean 하네스대로 다시 리팩터링
argument-hint: "[대상 폴더 ...] (생략 시 titanic, seoul)"
disable-model-invocation: true
---

# Closers Refactoring

`backend/spokes/workspace` 아래 모듈을 `.claude/skills/closers-clean/SKILL.md` 하네스에 맞게 다시 리팩터링한다.

## 0. 대상 결정

- `$ARGUMENTS`가 있으면 공백으로 구분된 각 값을 대상 폴더로 사용한다.
    - `titanic`처럼 이름만 주어지면 `backend/spokes/workspace/titanic`으로 해석한다.
- `$ARGUMENTS`가 비어 있으면 다음 두 폴더를 대상으로 한다.
    - `backend/spokes/workspace/titanic`
    - `backend/spokes/workspace/seoul`
- 대상 폴더가 존재하지 않으면 해당 대상은 작업하지 않고 보고한다. 폴더를 임의로 만들거나 다른 위치(`backend/spokes/titanic` 등)로 대체하지 않는다.

## 1. 하네스 로딩 (MUST)

작업 전에 다음 문서를 **처음부터 끝까지** 읽는다. 일부만 읽거나 기억에 의존하지 않는다.

1. `.claude/skills/closers-clean/SKILL.md` — 이번 리팩터링의 **기준 하네스(SSOT)**
2. `CLAUDE.md`, `AGENTS.md`
3. `.claude/rules/` 아래 모든 규칙 (`machine-learning.md`, `naming-convention.md` 등)

- `closers-clean/SKILL.md`가 없으면 즉시 중단하고 사용자에게 알린다. 하네스 없이 임의 기준으로 리팩터링하지 않는다.
- 규칙이 충돌하면 `CLAUDE.md` §10 우선순위를 따르고, 그 안에서 구조·계층·네이밍은 `closers-clean` 하네스를 우선한다.
- 하네스에서 읽은 핵심 규칙(계층 구조, 디렉터리 배치, 네이밍, 의존 방향, 검증 기준)을 작업 시작 전에 짧게 요약해 출력한다.

## 2. 현황 분석

대상 폴더마다 다음을 확인한다. 이 단계에서는 파일을 수정하지 않는다.

- 디렉터리 트리와 각 파일의 책임
- 외부에서 참조하는 지점: `backend/main.py`의 라우터 import, 다른 모듈의 import, 테스트, `conftest.py`
- 공개 API 계약: 라우터 경로, HTTP 메서드, 요청·응답 Pydantic 모델의 필드명
- 데이터 파일(`data/` 등)과 산출물(`submission.csv` 등)의 경로와 이를 읽는 코드
- 하네스 기준에 어긋나는 항목 목록 (어느 규칙에 왜 어긋나는지 함께 적는다)

## 3. 리팩터링 계획

하네스 기준으로 대상별 계획을 표로 만든다.

| 현재 파일/코드 | 변경 후 위치/형태 | 근거 (하네스 항목) |
| -------------- | ----------------- | ------------------ |

- 계획에 포함하지 않은 변경은 하지 않는다.
- 대상이 여러 개면 **하나씩 순서대로** 진행한다. 한 대상의 5단계 검증이 통과한 뒤 다음 대상으로 넘어간다.

## 4. 리팩터링 실행

### 반드시 지킬 것 (MUST)

- **동작 보존:** 라우터 경로, HTTP 메서드, 요청·응답 필드명, 응답 구조를 바꾸지 않는다. 프론트엔드 수정이 필요해지는 변경은 하지 않는다.
- **참조 갱신:** 파일을 옮기거나 이름을 바꾸면 `backend/main.py`와 모든 import, 테스트, 데이터 파일 경로를 함께 수정한다.
- **파일 이동은 `git mv`로 한다.** 변경 이력이 남도록 한다.
- **데이터 보호:** `data/` 아래 원본 데이터와 산출물을 삭제·수정하지 않는다. 위치를 옮겨야 하면 계획 표에 적고 경로를 참조하는 코드를 모두 갱신한다.
- **범위 제한:** 대상 폴더와 그 참조 지점(`main.py`, import하는 파일)만 수정한다. 다른 spokes, facade, frontend는 건드리지 않는다.
- 새 `.py` 파일은 `naming-convention.md`를 따른다.
- 파일 이동을 마친 뒤 `backend/venv/Scripts/python.exe .claude/skills/closers-refactoring/scripts/scaffold.py --target <대상 경로>`로 모든 폴더의 `__init__.py`와 없는 표준 모듈 파일(기본 클래스)을 채운다. 기존 파일은 수정하지 않는다(`SKIPPED`).
- `tests/`는 데이터셋(`data/` 폴더 또는 `.csv`·`.tsv`·`.json`·`.parquet`·`.xlsx`·`.xls` 파일)이나 테스트할 코드(`test_*.py`·`*_test.py`·`conftest.py`)가 있을 때만 만든다. 둘 다 없으면 만들지 않는다(`scripts/scaffold.py`의 `needs_tests`). 이미 있는 `tests/`는 지우지 않는다.
- 머신러닝 코드(titanic 등)는 `machine-learning.md`를 따르고, 리팩터링 전후 스코어링 결과가 같은지 비교한다.

### 하지 않을 것

- 요청되지 않은 기능 추가, 알고리즘·하이퍼파라미터·피처 변경
- 테스트를 통과시키려고 테스트를 삭제하거나 검증 기준을 낮추는 것
- 커밋·푸시 (커밋은 사용자가 `/closers-git`으로 직접 한다)

## 5. 검증

Windows 개발 환경 기준이며, 백엔드 가상환경의 파이썬을 경로로 직접 호출한다.

```bash
cd /d/dev/persona/backend
```

1. **앱 import 확인:** 라우터 연결이 깨지지 않았는지 확인한다.

    ```bash
    ./venv/Scripts/python.exe -c "import main; print('routes:', len(main.app.routes))"
    ```

2. **대상별 테스트:** 리팩터링 전에 한 번, 후에 한 번 실행해 결과를 비교한다.

    ```bash
    ./venv/Scripts/python.exe -m pytest spokes/workspace/<대상> -q
    ```

3. **API 계약 확인:** 대상 모듈의 엔드포인트를 `TestClient`로 호출해 리팩터링 전후 상태 코드와 응답 키가 같은지 확인한다.
4. **ML 스코어링 (해당 시):** 리팩터링 전후 모델별 점수와 기준선을 표로 비교한다. 같은 시드에서 점수가 달라지면 원인을 찾을 때까지 완료로 보고하지 않는다.
5. **잔여 참조 확인:** 옮기거나 지운 모듈 경로가 코드에 남아 있지 않은지 검색한다.

- 테스트가 리팩터링 전부터 실패하던 경우, 전후 결과를 함께 보고하고 새로 생긴 실패와 구분한다.
- 실행하지 못한 검증은 이유와 함께 "미검증"으로 보고한다. 실행하지 않은 검증을 통과했다고 보고하지 않는다.

## 6. 결과 보고

대상별로 다음 내용을 보고한다.

- 적용한 하네스 핵심 규칙 요약
- 변경된 파일 (이동·생성·수정·삭제 구분)
- 수정한 참조 지점 (`main.py`, import)
- 검증 결과: 앱 import, 테스트 전후, API 계약, ML 스코어링 표
- 하네스와 다르게 처리한 부분과 그 이유
- 미해결 문제와 미검증 항목
- 다음 단계: 확인 후 `/closers-git "커밋 메시지"`로 커밋
