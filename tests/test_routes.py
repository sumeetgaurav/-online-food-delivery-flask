from data.menu import RESTAURANTS


def test_index_lists_restaurants(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert RESTAURANTS[0]["name"].encode() in resp.data


def test_index_search_filters_by_cuisine(client):
    resp = client.get("/?q=pizza")
    assert resp.status_code == 200
    assert b"Pizza Piazza" in resp.data
    assert b"Dragon Wok" not in resp.data


def test_index_search_no_match_returns_empty_list(client):
    resp = client.get("/?q=nonexistent-cuisine-xyz")
    assert resp.status_code == 200
    assert b"Spice Route" not in resp.data


def test_restaurant_detail_known_id(client):
    restaurant = RESTAURANTS[0]
    resp = client.get(f"/restaurant/{restaurant['id']}")
    assert resp.status_code == 200
    assert restaurant["name"].encode() in resp.data


def test_restaurant_detail_unknown_id_redirects_home(client):
    resp = client.get("/restaurant/does-not-exist")
    assert resp.status_code == 302
    assert resp.headers["Location"] == "/"
