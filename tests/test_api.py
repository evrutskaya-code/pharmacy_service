"""API tests using TestClient"""

from fastapi.testclient import TestClient

from tests.conftest import auth_headers


def test_register_login_and_protected_create(client: TestClient) -> None:
    r = client.post("/auth/register", json={"email": "user@example.com", "password": "secret12"})
    assert r.status_code == 201
    assert r.json()["email"] == "user@example.com"

    r = client.post("/chains", json={"name": "Net"})
    assert r.status_code == 401

    headers = auth_headers(client, "user@example.com", "secret12")
    r = client.post("/chains", json={"name": "Net"}, headers=headers)
    assert r.status_code == 201
    assert r.json()["name"] == "Net"


def test_public_get_after_create(client: TestClient) -> None:
    client.post("/auth/register", json={"email": "u2@example.com", "password": "secret12"})
    headers = auth_headers(client, "u2@example.com", "secret12")

    r = client.post("/chains", json={"name": "A"}, headers=headers)
    chain_id = r.json()["id"]

    r = client.get(f"/chains/{chain_id}")
    assert r.status_code == 200
    assert r.json()["name"] == "A"


def test_business_search_sorted_by_price(client: TestClient) -> None:
    client.post("/auth/register", json={"email": "admin@example.com", "password": "secret12"})
    h = auth_headers(client, "admin@example.com", "secret12")

    c1 = client.post("/chains", json={"name": "CheapCo"}, headers=h).json()
    c2 = client.post("/chains", json={"name": "PricyCo"}, headers=h).json()

    d1 = client.post(
        "/drugs",
        json={"brand_name": "MedA", "active_substance": "Ibuprofen"},
        headers=h,
    ).json()
    d2 = client.post(
        "/drugs",
        json={"brand_name": "MedB", "active_substance": "Ibuprofen"},
        headers=h,
    ).json()

    o1 = client.post(
        "/outlets",
        json={"city": "Moscow", "address": "St 1", "chain_id": c1["id"]},
        headers=h,
    ).json()
    o2 = client.post(
        "/outlets",
        json={"city": "Moscow", "address": "St 2", "chain_id": c2["id"]},
        headers=h,
    ).json()

    client.post(
        "/prices",
        json={"chain_id": c1["id"], "drug_id": d1["id"], "price": 120},
        headers=h,
    )
    client.post(
        "/prices",
        json={"chain_id": c2["id"], "drug_id": d2["id"], "price": 90},
        headers=h,
    )

    client.post(
        "/stocks",
        json={"outlet_id": o1["id"], "drug_id": d1["id"], "quantity": 5},
        headers=h,
    )
    client.post(
        "/stocks",
        json={"outlet_id": o2["id"], "drug_id": d2["id"], "quantity": 10},
        headers=h,
    )

    r = client.get(
        "/business/search",
        params={"city": "moscow", "active_substance": "IBUPROFEN", "quantity": 3},
    )
    assert r.status_code == 200
    offers = r.json()
    assert len(offers) == 2
    prices = [x["price"] for x in offers]
    assert prices == sorted(prices)
    assert offers[0]["price"] == 90
    assert offers[1]["price"] == 120


def test_business_search_insufficient_stock_excluded(client: TestClient) -> None:
    client.post("/auth/register", json={"email": "x@example.com", "password": "secret12"})
    h = auth_headers(client, "x@example.com", "secret12")
    chain = client.post("/chains", json={"name": "C"}, headers=h).json()
    drug = client.post(
        "/drugs",
        json={"brand_name": "X", "active_substance": "Para"},
        headers=h,
    ).json()
    out = client.post(
        "/outlets",
        json={"city": "Spb", "address": "Nevsky", "chain_id": chain["id"]},
        headers=h,
    ).json()
    client.post(
        "/prices",
        json={"chain_id": chain["id"], "drug_id": drug["id"], "price": 50},
        headers=h,
    )
    client.post(
        "/stocks",
        json={"outlet_id": out["id"], "drug_id": drug["id"], "quantity": 2},
        headers=h,
    )

    r = client.get(
        "/business/search",
        params={"city": "spb", "active_substance": "para", "quantity": 5},
    )
    assert r.status_code == 200
    assert r.json() == []
