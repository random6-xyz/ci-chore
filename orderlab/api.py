"""주문 관리 API.

전역 상태를 두지 않고 `create_app()` 팩토리로 앱을 만든다.
테스트마다 앱을 새로 만들면 저장소가 섞이지 않아 테스트가 서로 간섭하지 않는다.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from orderlab.pricing import subtotal


class OrderIn(BaseModel):
    """주문 생성 요청 본문."""

    price: int = Field(ge=0, description="상품 단가(원). 0 이상")
    quantity: int = Field(gt=0, description="주문 수량. 1 이상")


def create_app() -> FastAPI:
    """주문을 메모리에 저장하는 FastAPI 앱을 새로 만들어 반환한다.

    Returns:
        주문 저장소가 비어 있는 새 앱.
    """
    app = FastAPI(title="OrderLab API", version="0.1.0")
    store: dict[int, int] = {}

    @app.post("/orders", status_code=201)
    def create_order(data: OrderIn) -> dict[str, int]:
        """주문을 만들고 주문 번호와 소계를 반환한다."""
        order_id = len(store) + 1
        store[order_id] = subtotal(data.price, data.quantity)
        return {"id": order_id, "subtotal": store[order_id]}

    @app.get("/orders")
    def list_orders() -> dict[str, list[dict[str, int]]]:
        """저장된 주문 전체를 생성 순서대로 반환한다."""
        return {
            "orders": [{"id": order_id, "subtotal": amount} for order_id, amount in store.items()]
        }

    @app.get("/orders/{order_id}")
    def get_order(order_id: int) -> dict[str, int]:
        """저장된 주문을 조회한다. 없으면 404 를 반환한다."""
        if order_id not in store:
            raise HTTPException(status_code=404, detail="Not found")
        return {"id": order_id, "subtotal": store[order_id]}

    return app


# uvicorn orderlab.api:app 처럼 바로 띄울 때 쓰는 기본 앱.
app = create_app()
