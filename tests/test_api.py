"""orderlab.api 의 주문 생성 · 조회 동작을 TestClient 로 검증한다.

실제 서버를 띄우지 않고도 HTTP 코드와 JSON 본문을 함께 검사할 수 있다.
"""

import pytest
from fastapi.testclient import TestClient

from orderlab.api import create_app


@pytest.fixture
def client():
    """테스트마다 저장소가 비어 있는 앱을 새로 만들어 붙인다."""
    return TestClient(create_app())


@pytest.fixture
def created_order(client):
    """주문 1건을 미리 만든 뒤 응답 본문을 돌려준다."""
    response = client.post("/orders", json={"price": 10_000, "quantity": 2})
    return response.json()


def test_create_order(client):
    """주문 생성: 201 과 함께 주문 번호 · 소계를 돌려준다."""
    response = client.post("/orders", json={"price": 10_000, "quantity": 2})

    assert response.status_code == 201
    assert response.json() == {"id": 1, "subtotal": 20_000}


def test_get_order(client, created_order):
    """주문 조회: 방금 만든 주문을 200 으로 그대로 돌려준다."""
    response = client.get(f"/orders/{created_order['id']}")

    assert response.status_code == 200
    assert response.json() == {"id": 1, "subtotal": 20_000}


def test_order_ids_increase(client):
    """주문 번호는 생성 순서대로 1, 2 로 늘어난다."""
    first = client.post("/orders", json={"price": 1_000, "quantity": 1}).json()
    second = client.post("/orders", json={"price": 2_000, "quantity": 3}).json()

    assert (first["id"], second["id"]) == (1, 2)
    assert second["subtotal"] == 6_000


def test_list_orders_empty(client):
    """주문이 없을 때 목록 조회는 빈 배열을 돌려준다."""
    response = client.get("/orders")

    assert response.status_code == 200
    assert response.json() == []


def test_list_orders(client, created_order):
    """목록 조회는 생성된 주문을 생성 순서대로 담아 돌려준다."""
    client.post("/orders", json={"price": 500, "quantity": 2})

    response = client.get("/orders")

    assert response.status_code == 200
    assert response.json() == [
        {"id": 1, "subtotal": 20_000},
        {"id": 2, "subtotal": 1_000},
    ]


def test_invalid_quantity(client):
    """유효성 검증: 수량 0 은 422 이고 오류 위치에 quantity 가 들어간다."""
    response = client.post("/orders", json={"price": 100, "quantity": 0})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "quantity"]


def test_negative_price(client):
    """유효성 검증: 음수 단가도 422 로 거절한다."""
    response = client.post("/orders", json={"price": -1, "quantity": 1})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "price"]


def test_not_found(client):
    """없는 주문 번호는 404 와 detail 메시지를 돌려준다."""
    response = client.get("/orders/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Not found"}


def test_apps_do_not_share_state():
    """create_app() 두 번 호출: 한쪽에 만든 주문이 다른 쪽에 보이지 않는다."""
    first = TestClient(create_app())
    second = TestClient(create_app())

    first.post("/orders", json={"price": 1_000, "quantity": 1})

    assert second.get("/orders/1").status_code == 404
