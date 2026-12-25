ITEM_ID = "sr1"  # Butter Chicken, price 320

VALID_FORM = {
    "full_name": "Sumeet Gaurav",
    "phone_code": "+91",
    "phone_number": "9876543210",
    "address": "Flat 302, Palm Residency, MG Road",
    "payment_method": "upi",
}


def test_checkout_redirects_home_when_cart_empty(client):
    resp = client.get("/checkout")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"


def test_checkout_get_renders_form_with_items_in_cart(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    resp = client.get("/checkout")
    assert resp.status_code == 200


def test_checkout_post_missing_fields_shows_errors(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    resp = client.post("/checkout", data={})
    assert resp.status_code == 200
    assert b"Please enter your full name." in resp.data
    assert b"Please enter a delivery address." in resp.data


def test_checkout_post_invalid_phone_code_shows_error(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    form = {**VALID_FORM, "phone_code": "91"}
    resp = client.post("/checkout", data=form)
    assert resp.status_code == 200
    assert b"Enter a valid country code" in resp.data


def test_checkout_post_success_redirects_to_order_success_and_clears_cart(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    resp = client.post("/checkout", data=VALID_FORM)
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/order/success"

    cart_resp = client.get("/cart")
    assert b"320" not in cart_resp.data


def test_order_success_without_order_redirects_home(client):
    resp = client.get("/order/success")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"


def test_order_success_after_checkout_shows_order(client):
    client.post("/cart/add", json={"item_id": ITEM_ID})
    client.post("/checkout", data=VALID_FORM)
    resp = client.get("/order/success")
    assert resp.status_code == 200
