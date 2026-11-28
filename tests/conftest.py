"""여러 테스트 파일이 공유하는 fixture 를 정의한다.

conftest.py 에 두면 tests 디렉터리 어디에서든 fixture 이름을 인자로 받아 쓸 수 있다.
"""

from pathlib import Path

import pytest


@pytest.fixture
def sample_csv(tmp_path: Path) -> Path:
    """단가 10,000원 2개와 5,000원 3개를 담은 CSV 를 임시 디렉터리에 만든다.

    Returns:
        테스트 전용 CSV 파일의 경로. 합계는 35,000원이다.
    """
    path = tmp_path / "sample.csv"
    path.write_text("price,quantity\n10000,2\n5000,3\n", encoding="utf-8")
    return path
