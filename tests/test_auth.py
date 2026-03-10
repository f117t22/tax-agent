"""Tests for authentication endpoints."""


def test_register(client):
    resp = client.post("/api/auth/register", json={
        "email": "new@cpa.com",
        "password": "MyPass123!",
        "full_name": "Jane CPA",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@cpa.com"
    assert data["full_name"] == "Jane CPA"


def test_register_duplicate(client):
    payload = {"email": "dup@cpa.com", "password": "Pass1!", "full_name": "Dup"}
    client.post("/api/auth/register", json=payload)
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 400


def test_login(client):
    client.post("/api/auth/register", json={
        "email": "login@cpa.com", "password": "Pass123!", "full_name": "Login",
    })
    resp = client.post("/api/auth/login", data={
        "username": "login@cpa.com", "password": "Pass123!",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_bad_password(client):
    client.post("/api/auth/register", json={
        "email": "bad@cpa.com", "password": "Good1!", "full_name": "Bad",
    })
    resp = client.post("/api/auth/login", data={
        "username": "bad@cpa.com", "password": "Wrong!",
    })
    assert resp.status_code == 401
