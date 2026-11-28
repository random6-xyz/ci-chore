"""orderlab.csv_report.revenue_from_csv 의 파일 처리 동작을 검증한다.

모든 테스트는 tmp_path 로 격리해 실제 저장소 파일을 건드리지 않는다.
"""

import pytest

from orderlab.csv_report import revenue_from_csv


def test_csv_revenue(tmp_path):
    """정상 CSV: 10,000원 x 2 + 5,000원 x 3 은 35,000원이다."""
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text("price,quantity\n10000,2\n5000,3\n", encoding="utf-8")

    assert revenue_from_csv(csv_file) == 36_000


def test_csv_empty(tmp_path):
    """경계 입력: 헤더만 있는 CSV 의 매출은 0원이다."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("price,quantity\n", encoding="utf-8")

    assert revenue_from_csv(csv_file) == 0


def test_csv_missing_file(tmp_path):
    """예외 입력: 없는 파일 경로는 FileNotFoundError 를 발생시킨다."""
    with pytest.raises(FileNotFoundError):
        revenue_from_csv(tmp_path / "does_not_exist.csv")


def test_csv_invalid_number(tmp_path):
    """예외 입력: 숫자가 아닌 값이 있으면 ValueError 를 발생시킨다."""
    csv_file = tmp_path / "broken.csv"
    csv_file.write_text("price,quantity\nabc,2\n", encoding="utf-8")

    with pytest.raises(ValueError):
        revenue_from_csv(csv_file)


def test_csv_accepts_str_path(tmp_path):
    """경로를 Path 대신 문자열로 넘겨도 동일하게 집계한다."""
    csv_file = tmp_path / "orders.csv"
    csv_file.write_text("price,quantity\n1000,7\n", encoding="utf-8")

    assert revenue_from_csv(str(csv_file)) == 7_000


def test_fixture_revenue(sample_csv):
    """conftest.py 의 sample_csv fixture 는 35,000원을 돌려준다."""
    assert revenue_from_csv(sample_csv) == 35_000
