"""Tests for client management."""


def test_create_client(auth_client):
    resp = auth_client.post("/api/clients/", json={
        "name": "Pizza Palace LLC",
        "business_type": "LLC",
        "ein": "12-3456789",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Pizza Palace LLC"


def test_list_clients(auth_client):
    auth_client.post("/api/clients/", json={"name": "Client A"})
    auth_client.post("/api/clients/", json={"name": "Client B"})
    resp = auth_client.get("/api/clients/")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_client(auth_client):
    create = auth_client.post("/api/clients/", json={"name": "Single"})
    cid = create.json()["id"]
    resp = auth_client.get(f"/api/clients/{cid}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Single"
