"""가격과 수량으로 주문 금액을 계산하는 모듈.

Level 1 에서 소계를, Level 2 에서 할인과 배송비 규칙을 추가했다.
"""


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


def final_total(unit_price: int, quantity: int, discount: int) -> int:
    """할인과 배송비를 반영한 최종 결제 금액을 반환한다.

    규칙:
        - 할인율은 0 이상 100 이하의 정수 퍼센트만 허용한다.
        - 할인은 소계에 대해 한 번만 적용하고 원 단위 미만은 버린다.
        - 할인 적용 금액이 0 원이면 배송비를 받지 않는다.
        - 할인 적용 금액이 0 원 초과 50,000 원 미만이면 배송비 3,000 원을 더한다.
        - 할인 적용 금액이 50,000 원 이상이면 배송비를 받지 않는다.

    Args:
        unit_price: 상품 단가(원). 0 이상이어야 한다.
        quantity: 주문 수량. 0 이상이어야 한다.
        discount: 할인율(퍼센트). 0 이상 100 이하이어야 한다.

    Returns:
        할인과 배송비를 반영한 최종 결제 금액.

    Raises:
        ValueError: 할인율이 0 미만이거나 100 초과일 때.
        ValueError: 단가나 수량이 음수일 때.
    """
    if not 0 <= discount <= 100:
        raise ValueError("invalid discount")

    amount = subtotal(unit_price, quantity)
    amount -= amount * discount // 100
    shipping = 3_000 if 0 < amount <= 50_000 else 0
    return amount + shipping
