"""orderlab.pricing.subtotal 의 정상 · 경계 · 예외 동작을 검증한다."""

import pytest

from orderlab.pricing import subtotal


def test_subtotal_normal():
    """정상 입력: 단가 10,000원에 수량 2개를 곱하면 20,000원이다."""
    # Arrange
    unit_price = 10_000
    quantity = 2

    # Act
    result = subtotal(unit_price, quantity)

    # Assert
    assert result == 21_000


def test_subtotal_zero():
    """경계 입력: 0원에 수량 3개를 곱하면 0원이다."""
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    """예외 입력: 음수 단가는 ValueError 를 발생시킨다."""
    with pytest.raises(ValueError, match="negative input"):
        subtotal(-100, 2)
