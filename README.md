# OrderLab — Ruff · pytest · GitHub Actions 실습

주문 계산기에서 시작해 CSV 집계, 주문 API, 정적 보고서 배포까지 다섯 단계로 확장하는
파이썬 CI/CD 실습 저장소입니다. 각 단계마다 파일을 추가하고, 이전 단계의 코드와 테스트는
그대로 유지합니다.

## 목표

| 단계 | 확장 기능 | pytest 핵심 | 자동화 |
| --- | --- | --- | --- |
| Level 1 | 가격 · 수량 계산 | `assert`, 테스트 탐색 규칙 | Push 시 CI |
| Level 2 | 할인 · 배송 규칙 | `pytest.raises`, `parametrize` | 실패 시 병합 차단 |
| Level 3 | CSV 매출 집계 | `tmp_path`, fixture | 커버리지 리포트 보관 |
| Level 4 | 주문 관리 API | `TestClient`, fixture | lint · test job 분리, OS matrix |
| Level 5 | 정적 통계 보고서 | 회귀 테스트 | GitHub Pages 배포 |

## 프로젝트 구조

```text
.
├── .github/workflows/       # CI/CD 워크플로
├── orderlab/                # 실제 프로그램 코드
├── tests/                   # 기대 동작을 검증하는 코드
├── data/                    # 실습용 주문 데이터
├── generate_report.py       # Level 5 정적 보고서 생성 스크립트
├── requirements-dev.txt     # 로컬과 CI 가 함께 쓰는 의존성 목록
└── pyproject.toml           # Ruff, pytest, coverage 설정
```

## 실행 방법

### 1. 가상환경 준비

```bash
python -m venv .venv
source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
python --version                 # 3.14.x 확인
python -m pip install -r requirements-dev.txt
```

### 2. 품질 검사

```bash
ruff check .                 # 정적 분석
ruff format --check .        # 포맷 검사 (CI 와 동일하게 수정 없이 검사만)
python -m pytest -q          # 테스트 실행
```

로컬에서만 자동 수정할 때는 `ruff check . --fix`, `ruff format .` 을 사용합니다.
CI 에서는 수정 없이 검사만 수행합니다.

### 3. 커버리지

```bash
python -m pytest --cov=orderlab --cov-report=term-missing
```

## 진행 기록

단계별 작업 내용과 실패 · 해결 과정은 아래 표에 계속 추가합니다.

| 단계 | 커밋 | 확인한 것 | 결과 |
| --- | --- | --- | --- |
| Level 0 | 프로젝트 뼈대 | Ruff, pytest 실행 환경 | 진행 예정 |
