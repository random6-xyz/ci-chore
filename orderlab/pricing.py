"""가격과 수량으로 주문 금액을 계산하는 모듈.

Level 1 에서는 소계 계산만 제공하고, Level 2 에서 할인과 배송비 규칙을 덧붙인다.
"""

import json


def subtotal(unit_price: int, quantity: int) -> int:
    """단가와 수량을 곱한 소계를 반환한다.

    Args:
        unit_price: 상품 단가(원). 0 이상이어야 한다.
        quantity: 주문 수량. 0 이상이어야 한다.

    Returns:
        단가와 수량을 곱한 정수 금액.

    Raises:
        ValueError: 단가나 수량이 음수일 때.
    """
    if unit_price < 0 or quantity < 0:
        raise ValueError("negative input")
    return unit_price * quantity
