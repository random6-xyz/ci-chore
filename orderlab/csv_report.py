"""CSV 주문 데이터를 읽어 매출을 집계하는 모듈.

Level 3 에서 추가했다. 외부 파일에 의존하므로 테스트는 tmp_path 로 격리한다.
"""

import csv
from pathlib import Path


def revenue_from_csv(path: str | Path) -> int:
    """CSV 의 단가 x 수량 합계를 매출로 반환한다.

    Args:
        path: price 와 quantity 열을 가진 CSV 파일 경로. 문자열과 Path 를 모두 받는다.

    Returns:
        모든 행의 단가 x 수량 합계. 데이터 행이 없으면 0.

    Raises:
        FileNotFoundError: 지정한 경로에 파일이 없을 때.
        ValueError: price 나 quantity 를 정수로 바꿀 수 없을 때.
        KeyError: price 또는 quantity 열이 없을 때.
    """
    with open(path, encoding="utf-8", newline="") as file:
        rows = csv.DictReader(file)
        return sum(int(row["price"]) * int(row["quantity"]) for row in rows)
