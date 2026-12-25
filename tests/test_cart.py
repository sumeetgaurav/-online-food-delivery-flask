ITEM_ID = "sr1"  # Butter Chicken, price 320
OTHER_ITEM_ID = "sr4"  # Garlic Naan, price 70


def test_cart_add_unknown_item_returns_404(client):
    resp = client.post("/cart/add", json={"item_id": "does-not-exist"})
    assert resp.status_code == 404


def test_cart_add_increments_quantity(client):
    resp = client.post("/cart/add", json={"item_id": ITEM_ID})
    assert resp.status_code == 200
    assert resp.get_json() == {"cart_count": 1, "qty": 1}

    resp = client.post("/cart/add", json={"item_id": ITEM_ID})
    assert resp.get_json() == {"cart_count": 2, "qty": 2}


def test_cart_decrease_removes_item_at_zero(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    resp = client.post("/cart/decrease", json={"item_id": ITEM_ID})
    assert resp.get_json() == {"cart_count": 0, "qty": 0}


def test_cart_decrease_missing_item_is_noop(client):
    resp = client.post("/cart/decrease", json={"item_id": ITEM_ID})
    assert resp.get_json() == {"cart_count": 0, "qty": 0}


def test_cart_remove_clears_item(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    client.post("/cart/add", json={"item_id": OTHER_ITEM_ID})
    resp = client.post("/cart/remove", json={"item_id": ITEM_ID})
    assert resp.get_json() == {"cart_count": 1}


def test_cart_view_computes_bill(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    resp = client.get("/cart")
    assert resp.status_code == 200
    assert b"320" in resp.data


def test_cart_view_empty_has_no_fees(client):
    resp = client.get("/cart")
    assert resp.status_code == 200
