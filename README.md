# OrderLab — Ruff · pytest · GitHub Actions 실습

[![OrderLab CI-CD](https://github.com/random6-xyz/ci-chore/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/random6-xyz/ci-chore/actions/workflows/ci-cd.yml)

주문 계산기에서 시작해 CSV 집계, 주문 API, 정적 보고서 배포까지 다섯 단계로 확장하는
파이썬 CI/CD 실습 저장소입니다. 단계를 올릴 때 이전 단계의 코드와 테스트를 지우지 않고
덧붙였고, 일부러 실패를 만들어 CI 가 잡아내는지 확인한 기록도 지우지 않고 남겼습니다.

| 항목 | 값 |
| --- | --- |
| 저장소 | <https://github.com/random6-xyz/ci-chore> |
| 배포 주소 | <https://random6-xyz.github.io/ci-chore/> |
| 테스트 | 27개 통과 (ubuntu-latest, windows-latest 양쪽) |
| 커버리지 | `orderlab` 100% (`coverage.xml` 을 artifact 로 보관) |
| CI 검사 | 정적 검사 1개 + 테스트 2개(OS matrix) + Pages 배포 1개 |

## 1. 목표와 결과

| 단계 | 확장 기능 | pytest 핵심 | 자동화 | 결과 |
| --- | --- | --- | --- | --- |
| Level 1 | 가격 · 수량 소계 | `assert`, 테스트 탐색 규칙 | Push 마다 CI | Ruff · pytest 실패를 각각 재현 |
| Level 2 | 할인 · 배송비 규칙 | `pytest.raises`, `parametrize` | 실패 시 병합 차단 | 경계값이 실제 버그를 검출 |
| Level 3 | CSV 매출 집계 | `tmp_path`, fixture | 커버리지 artifact | 100% 측정, artifact 업로드 확인 |
| Level 4 | 주문 관리 API | `TestClient`, fixture | lint · test job 분리 | 3개 검사, Windows 포함 통과 |
| Level 5 | 정적 통계 보고서 | 회귀 테스트 유지 | GitHub Pages 배포 | main Push 에서만 자동 배포 |

## 2. 프로젝트 구조

```text
.
├── .github/workflows/ci-cd.yml   # CI + CD 를 담은 단일 워크플로
├── data/sample_orders.csv        # 보고서 생성용 주문 데이터
├── orderlab/                     # 프로그램 코드 (패키지)
│   ├── __init__.py
│   ├── api.py                    # Level 4 — 주문 API (create_app 팩토리)
│   ├── csv_report.py             # Level 3 — CSV 매출 집계
│   └── pricing.py                # Level 1·2 — 소계, 할인, 배송비
├── tests/
│   ├── conftest.py               # sample_csv fixture
│   ├── test_api.py               # Level 4
│   ├── test_csv_report.py        # Level 3
│   └── test_pricing.py           # Level 1·2
├── generate_report.py            # Level 5 — site/index.html 생성 (site/ 는 git 제외)
├── requirements-dev.txt          # 로컬과 CI 가 함께 쓰는 의존성
├── pyproject.toml                # Ruff, pytest, coverage 설정
└── .python-version               # 3.14
```

## 3. 실행 방법

### 3.1 준비

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python --version                 # 3.14.x 확인
python -m pip install -r requirements-dev.txt
```

### 3.2 품질 검사와 테스트

```bash
ruff check .                 # 정적 분석 (CI 와 같은 명령)
ruff format --check .        # 포맷 검사 (수정하지 않고 검사만)
python -m pytest -q          # 테스트 27개
```

로컬에서만 자동 수정할 때는 `ruff check . --fix`, `ruff format .` 을 씁니다.
CI 는 항상 수정 없이 검사만 하므로, 고치지 않은 채로 push 하면 빨간불이 됩니다.

### 3.3 커버리지

```bash
python -m pytest --cov=orderlab --cov-report=term-missing --cov-report=xml
```

CI 는 같은 명령에 `--cov-report=xml` 을 더해 `coverage.xml` 을 만들고,
`actions/upload-artifact` 로 실행 결과에 첨부합니다. 테스트가 실패해도 남깁니다.

### 3.4 API 실행

```bash
python -m uvicorn orderlab.api:app --reload
```

```bash
curl -X POST localhost:8000/orders -H 'Content-Type: application/json' \
     -d '{"price": 10000, "quantity": 2}'      # 201 {"id":1,"subtotal":20000}
curl localhost:8000/orders                      # 200 [{"id":1,"subtotal":20000}]
curl -i localhost:8000/orders/999               # 404 {"detail":"Not found"}
curl -i -X POST localhost:8000/orders \
     -H 'Content-Type: application/json' -d '{"price":100,"quantity":0}'   # 422
```

전역 상태를 두지 않고 `create_app()` 팩토리로 앱을 만듭니다. 테스트는 테스트마다 새 앱을
만들기 때문에 실행 순서가 바뀌어도 서로 간섭하지 않습니다.

### 3.5 정적 보고서 생성

```bash
python generate_report.py     # site/index.html 생성, 매출 45,000 KRW
```

## 4. CI/CD 파이프라인

워크플로 파일은 `.github/workflows/ci-cd.yml` 하나입니다. 스크립트가 늘어나도 워크플로를
여러 개로 쪼개지 않고 job 으로 나눠 관리합니다.

### 4.1 트리거

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

`main` 을 대상으로 하는 Push 와 Pull Request 에서만 실행합니다. 다른 브랜치에 그냥 push 해도
CI 가 돌지 않으므로, 작업 브랜치는 반드시 PR 을 열어 검사를 받게 됩니다.

### 4.2 job 구성

| job | 실행 환경 | 역할 | 비고 |
| --- | --- | --- | --- |
| `lint` | ubuntu-latest | `ruff check`, `ruff format --check` | OS 와 무관하므로 1회만, 의존성은 ruff 만 설치 |
| `test` | ubuntu-latest, windows-latest | `pytest` + 커버리지 | `fail-fast: false` 로 한쪽이 실패해도 둘 다 확인 |
| `deploy` | ubuntu-latest | 보고서 생성 후 Pages 배포 | `needs: [lint, test]`, `if` 로 push 만 허용 |

### 4.3 배포 조건 3중 장치

1. **이벤트**: `if: github.event_name == 'push'` — Pull Request 에서는 배포 job 을 건너뜁니다.
2. **의존 관계**: `needs: [lint, test]` — 정적 검사와 두 OS 테스트가 모두 성공해야 실행됩니다.
3. **권한과 환경**: 워크플로 전체는 `contents: read` 만 갖고, `deploy` job 만 `pages: write` 와
   `id-token: write` 를 추가로 받습니다. `environment: github-pages` 로 배포 이력을 남기고,
   `concurrency: pages` 로 배포가 겹치지 않게 직렬화합니다.

배포 job 은 저장소 내용을 그대로 올리지 않습니다. `python generate_report.py` 로 만든
`site/` 디렉토리만 artifact 로 올려 Pages 에 배포합니다.

## 5. Level별 진행 기록

### Level 1 — 첫 CI 와 실패 로그

- 추가: `orderlab/pricing.py` 의 `subtotal(unit_price, quantity)`, 테스트 3개, 첫 `ci.yml`
- 확인한 실패 2종 (일부러 만들고 원복)

| 재현한 실패 | 무엇을 바꿨나 | 실패한 단계 | 링크 |
| --- | --- | --- | --- |
| pytest 실패 | 기대값 20,000 을 21,000 으로 변경 | `pytest 실행` | [실패 로그](https://github.com/random6-xyz/ci-chore/actions/runs/46109822229) |
| Ruff 실패 | 쓰지 않는 `import json` 추가 (F401) | `Ruff 정적 분석` | [실패 로그](https://github.com/random6-xyz/ci-chore/actions/runs/46109924445) |

- 배운 점: Ruff 단계에서 멈추면 뒤의 포맷 검사와 pytest 는 `-` 로 건너뜁니다. 검사를 앞에
  두면 값싼 검사에서 먼저 멈춰 시간을 아낄 수 있습니다.
- 원복 후 [첫 녹색 실행](https://github.com/random6-xyz/ci-chore/actions/runs/46109965403)

### Level 2 — 조건 · 예외 · 경계값

- 추가: `final_total(unit_price, quantity, discount)`
  - 할인율 `0 <= discount <= 100` 검증, 범위를 벗어나면 `ValueError("invalid discount")`
  - `amount -= amount * discount // 100`
  - `shipping = 3_000 if 0 < amount < 50_000 else 0` (0원은 배송비 없음)
- 테스트: `parametrize` 5행(49,999 / 50,000 / 50,001 / 할인 10% / 기본 배송비),
  `pytest.raises` 로 -1% 와 101%, 0원 경계 1건
- 실패 재현: 배송비 조건을 `<` 에서 `<=` 로 바꿔 50,000원 경계에서 배송비가 붙는 결함을 만들고
  [CI 가 잡는 것을 확인](https://github.com/random6-xyz/ci-chore/actions/runs/46110070845)
  - 로그: `FAILED tests/test_pricing.py::test_final_total[free-shipping-boundary] - assert 53000 == 50000`
  - `parametrize` 의 `id` 덕분에 어느 조합이 깨졌는지 이름만 보고 알 수 있었습니다.
- 수정: [조건을 원복](https://github.com/random6-xyz/ci-chore/actions/runs/46110125149)
- Level 1 테스트 3개는 손대지 않고 유지 (회귀 방지)

### Level 3 — 파일 · fixture · 커버리지

- 추가: `orderlab/csv_report.py` 의 `revenue_from_csv(path)` (`str | Path` 허용),
  `tests/conftest.py` 의 `sample_csv` fixture, `data/sample_orders.csv`
- 테스트: 정상 35,000 / 헤더만 있는 CSV 0 / 없는 파일 `FileNotFoundError` /
  숫자 변환 실패 `ValueError` / 문자열 경로 / fixture 재사용 — 전부 `tmp_path` 로 격리
- CI: pytest 단계를 커버리지 측정으로 바꾸고 `upload-artifact` 로 `coverage.xml` 보관
  ([실행](https://github.com/random6-xyz/ci-chore/actions/runs/46110194057), artifact `coverage-xml` 603 bytes)
- `if: always()` 덕분에 테스트가 실패한 실행에서도 리포트가 남습니다.

### Level 4 — FastAPI 와 matrix

- 추가: `orderlab/api.py`
  - `OrderIn`: `price` 는 `ge=0`, `quantity` 는 `gt=0` — 잘못된 입력은 422 로 거절
  - `create_app()` 팩토리 + `POST /orders`(201), `GET /orders/{order_id}`(200), 없는 ID(404)
- 테스트: `client` / `created_order` fixture, 201 · 200 · 422 두 종류 · 404 ·
  `create_app()` 두 번 호출 시 저장소 비공유까지 7건
- CI: `quality` job 을 `lint` + `test` 로 분리하고 `test` 에 OS matrix 적용
  ([3개 검사 통과](https://github.com/random6-xyz/ci-chore/actions/runs/46110369414))
- Windows runner 에서도 같은 27개가 통과했습니다. 경로는 `tmp_path`, 파일은 항상
  `encoding="utf-8"` 과 `newline=""` 로 다뤄 플랫폼 차이를 없앴습니다.

### Level 5 — CI 에서 CD 로

- 추가: `generate_report.py` — `data/sample_orders.csv` 매출을 계산해 `site/index.html` 생성
- 워크플로를 `ci-cd.yml` 로 확장하고 `deploy` job 추가
  ([배포 성공](https://github.com/random6-xyz/ci-chore/actions/runs/46110490837))
- 배포 주소 <https://random6-xyz.github.io/ci-chore/> 에서 `45,000 KRW` 확인
- 의도적 테스트 실패로 배포 차단 검증 (main 에서 직접 확인)

| 상황 | 실행 결과 | 링크 |
| --- | --- | --- |
| 기대값을 36,000 으로 바꾼 커밋 | 정적 검사 success / 테스트(ubuntu·windows) failure / **Pages 배포 skipped** | [실패 로그](https://github.com/random6-xyz/ci-chore/actions/runs/46111129766) |
| 원복 커밋 | 4개 job 모두 success, Pages 재배포 | [원복 후 실행](https://github.com/random6-xyz/ci-chore/actions/runs/46111193111) |

두 실행의 차이는 `deploy` 의 `needs: [lint, test]` 하나입니다. 테스트가 **실패하면** `deploy` 는
`skipped` 로 남고(빨간불 아님, 실행 대상에서 제외), 테스트가 **통과하면** 같은 커밋 흐름에서
배포까지 이어집니다. 배포 job 에 별도 `if` 를 걸지 않아도 `needs` 만으로 차단되지만,
Pull Request 이벤트까지 막아야 하므로 `github.event_name == 'push'` 조건을 함께 둡니다.

## 6. 협업 흐름 재현 (PR → 차단 → 수정 → 병합 → 배포)

`main` 에 필수 상태 검사를 걸어 두고 실제로 PR 을 한 번 통과시켰습니다.

| 단계 | 한 일 | GitHub 에 남은 기록 |
| --- | --- | --- |
| 1 | `feature/orders-list` 브랜치에서 `GET /orders` 를 응답 형식이 틀린 상태로 push | [실패한 PR 검사](https://github.com/random6-xyz/ci-chore/actions/runs/46110645775) |
| 2 | PR #1 생성, CI 결과 확인 | `정적 검사` 통과 / `테스트 (ubuntu·windows)` 실패 / `Pages 배포` SKIPPED |
| 3 | 병합 가능 여부 확인 | `mergeStateStatus: BLOCKED` — 필수 검사 실패로 병합 차단 |
| 4 | 응답을 배열로 바로 반환하도록 수정해 push | [통과한 PR 검사](https://github.com/random6-xyz/ci-chore/actions/runs/46110739109), `mergeStateStatus: CLEAN` |
| 5 | `main` 으로 병합 | [병합 후 실행](https://github.com/random6-xyz/ci-chore/actions/runs/46110823971) — 4개 job 모두 초록, Pages 재배포 |

핵심은 2번과 5번의 차이입니다. 같은 워크플로인데 **PR 에서는 `deploy` 가 SKIPPED**,
**main Push 에서는 `deploy` 까지 실행**됩니다. 배포는 "검사를 통과한 main" 에서만 일어납니다.

`main` 브랜치 보호 설정(저장소 관리자만 변경 가능):

- 필수 상태 검사: `정적 검사`, `테스트 (ubuntu-latest)`, `테스트 (windows-latest)`
- 병합 전 최신 브랜치 필요(`strict`), 강제 push 와 브랜치 삭제 금지

## 7. 트러블슈팅 기록

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| `I001 Import block is un-sorted` | `pyproject.toml` 의 Ruff `src` 가 `["orderlab", "tests"]` 라 `orderlab` 이 1st-party 로 인식되지 않음 | `src = ["."]` 와 `known-first-party = ["orderlab"]` 로 고정 |
| `Node.js 20 is deprecated ... actions/upload-artifact@v4` | v4 가 Node.js 20 런타임을 씀 | 유지보수되는 `upload-artifact@v7` 로 갱신해 경고 제거 |
| matrix 로 두 번 실행되면 artifact 이름 충돌 | 한 실행 안에서 artifact 이름은 유일해야 함 | `if: always() && runner.os == 'Linux'` 로 Linux 결과만 업로드 |
| `StarletteDeprecationWarning: Using httpx with starlette.testclient is deprecated` | starlette 1.x 가 `httpx2` 로 이동 중 | `requirements-dev.txt` 에 `httpx2` 추가 (구형 starlette 용 `httpx` 도 유지) |
| Pages 배포가 "Get Pages site failed" 로 실패할 수 있음 | 저장소 Pages 가 꺼져 있으면 `deploy-pages` 가 실패 | Settings → Pages → Source 를 **GitHub Actions** 로 설정 (아래 참고) |

## 8. PDF 예시와 다르게 적용한 부분

과제 지문의 예시 코드를 그대로 옮기되, 그대로 쓰면 동작하지 않거나 경고가 남는 지점만
이유를 남기고 바꿨습니다.

| 항목 | PDF 예시 | 이 저장소 | 이유 |
| --- | --- | --- | --- |
| `upload-artifact` | `@v4` | `@v7` | v4 는 Node.js 20 지원 종료 경고가 실행마다 붙음 |
| `upload-pages-artifact` | `@v3` | `@v5` | 최신 메이저 사용 (입력값은 동일) |
| `deploy-pages` | `@v4` | `@v5` | 최신 메이저 사용 (입력값은 동일) |
| Level 5 job 구성 | `quality` 단일 job | `lint` + `test`(matrix) + `deploy` | Level 4 에서 만든 matrix 를 버리지 않기 위해 `needs: [lint, test]` 로 확장 |
| HTTP 클라이언트 | `httpx` | `httpx` + `httpx2` | starlette 1.x 의 deprecation 경고 해소 |
| 배포 직렬화 | 없음 | `concurrency: {group: pages}` | 배포가 겹칠 때 이전 배포가 끊기지 않게 순서 보장 |

## 9. 저장소 설정 (사람이 직접 하는 부분)

워크플로 파일만으로는 켜지지 않는 설정입니다. 이 저장소는 아래 상태로 맞춰 두었습니다.

1. **기본 브랜치**: `main`
2. **Pages**: Settings → Pages → Build and deployment → Source 를 **GitHub Actions** 로 선택
   (API 로 `build_type: workflow` 를 설정해 두었습니다)
3. **브랜치 보호**: 필수 상태 검사 3개, 강제 push · 삭제 금지
4. **워크플로 권한**: 기본 `GITHUB_TOKEN` 은 읽기 전용으로 두고, job 에서 필요한 만큼만 올림

## 10. 커밋 이력

단계마다 "기능 추가 → 실패 재현 → 원복" 을 커밋으로 남겨 CI 기록과 대조할 수 있게 했습니다.

```text
feat: Level 2 할인·배송비 규칙과 경계/예외 테스트 추가
test: Level 2 경계 조건 버그 재현 (< 를 <= 로 변경)     # CI 실패
fix:  Level 2 배송비 조건 원복 (경계 버그 수정)          # CI 통과
```

`git log --oneline` 으로 전체 이력을, GitHub Actions 탭에서 실행별 로그를 볼 수 있습니다.
