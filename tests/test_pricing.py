"""orderlab.pricing 의 정상 · 경계 · 예외 동작을 검증한다.

Level 1 의 소계 테스트는 그대로 두고, Level 2 의 할인 · 배송비 테스트를 덧붙인다.
Level 1 테스트를 지우지 않는 것이 회귀 방지의 기본이다.
"""

import pytest

from orderlab.pricing import final_total, subtotal


# ---------------------------------------------------------------------------
# Level 1 — 소계 계산
# ---------------------------------------------------------------------------
def test_subtotal_normal():
    """정상 입력: 단가 10,000원에 수량 2개를 곱하면 20,000원이다."""
    # Arrange
    unit_price = 10_000
    quantity = 2

    # Act
    result = subtotal(unit_price, quantity)

    # Assert
    assert result == 20_000


def test_subtotal_zero():
    """경계 입력: 0원에 수량 3개를 곱하면 0원이다."""
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    """예외 입력: 음수 단가는 ValueError 를 발생시킨다."""
    with pytest.raises(ValueError, match="negative input"):
        subtotal(-100, 2)


# ---------------------------------------------------------------------------
# Level 2 — 할인과 배송비
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("unit_price", "quantity", "discount", "expected"),
    [
        pytest.param(10_000, 2, 0, 23_000, id="no-discount-with-shipping"),
        pytest.param(49_999, 1, 0, 52_999, id="free-shipping-just-below"),
        pytest.param(50_000, 1, 0, 50_000, id="free-shipping-boundary"),
        pytest.param(50_001, 1, 0, 50_001, id="free-shipping-just-above"),
        pytest.param(10_000, 2, 10, 21_000, id="discount-10-percent"),
    ],
)
def test_final_total(unit_price: int, quantity: int, discount: int, expected: int):
    """할인 후 금액이 50,000원을 기준으로 배송비가 붙거나 면제되는지 확인한다."""
    assert final_total(unit_price, quantity, discount) == expected


def test_final_total_zero_amount_has_no_shipping():
    """경계 입력: 결제 금액이 0원이면 배송비도 붙지 않는다."""
    assert final_total(0, 5, 0) == 0


@pytest.mark.parametrize("discount", [-1, 101])
def test_final_total_invalid_discount(discount: int):
    """예외 입력: 할인율이 0~100 범위를 벗어나면 ValueError 가 발생한다."""
    with pytest.raises(ValueError, match="invalid discount"):
        final_total(10_000, 2, discount)


def test_final_total_negative_price():
    """예외 입력: 음수 단가는 소계 단계에서 ValueError 로 이어진다."""
    with pytest.raises(ValueError, match="negative input"):
        final_total(-100, 2, 0)
