import os
from unittest.mock import MagicMock
import fakeredis
import pytest
import requests

os.environ.setdefault("MONGO_URL", "mongodb://localhost:27017")  # never contacted
import cart
import orders

def reply(status, body=None):
    res = MagicMock(status_code=status)
    res.json.return_value = body or {}
    if status >= 400:
        res.raise_for_status.side_effect = requests.HTTPError()
    return res

@pytest.fixture
def shop(monkeypatch):
    monkeypatch.setattr(cart, "r", fakeredis.FakeRedis(decode_responses=True))
    monkeypatch.setattr(cart.requests, "get", lambda *a, **k: reply(200))
    return cart.app.test_client()

def test_add_increases_quantity(shop):
    shop.post("/cart/abc", json={"product_id": 1})
    res = shop.post("/cart/abc", json={"product_id": 1, "qty": 2})
    assert res.json["items"] == {"1": 3}

@pytest.mark.parametrize("qty", [0, -1, 21, "2"])
def test_bad_quantity_rejected(shop, qty):
    assert shop.post("/cart/abc", json={"product_id": 1, "qty": qty}).status_code == 400

def test_cart_can_only_be_taken_once(shop):
    shop.post("/cart/abc", json={"product_id": 1})
    assert shop.post("/internal/cart/abc/take").json["items"] == {"1": 1}
    assert shop.post("/internal/cart/abc/take").json["items"] == {}

@pytest.mark.parametrize("reserve_status, expected", [(409, 409), (503, 500)])
def test_failed_checkout_restores_cart(monkeypatch, reserve_status, expected):
    calls = []
    def fake_post(url, **body):
        calls.append(url.rsplit("/", 1)[-1])
        if url.endswith("/take"):
            return reply(200, {"items": {"1": 2}})
        if url.endswith("/reserve"):
            return reply(reserve_status, {"error": "nope"})
        return reply(200)
    monkeypatch.setattr(orders, "post", fake_post)
    res = orders.app.test_client().post("/orders", json={"cart_id": "abc"})
    assert res.status_code == expected
    assert calls == ["take", "reserve", "restore"]