from fastapi.testclient import TestClient

# conftest.py sets the temp DB and seeds tester@example.com / s3cret-pw before
# any app import.
from app.main import app


def _login(client: TestClient, email: str, password: str):
    return client.post("/api/v1/auth/login", json={"email": email, "password": password})


def test_login_success_and_me():
    with TestClient(app) as client:
        resp = _login(client, "tester@example.com", "s3cret-pw")
        assert resp.status_code == 200
        token = resp.json()["access_token"]

        me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["email"] == "tester@example.com"


def test_login_wrong_password():
    with TestClient(app) as client:
        assert _login(client, "tester@example.com", "wrong").status_code == 401


def test_protected_route_requires_token():
    with TestClient(app) as client:
        # No token -> 401
        assert client.get("/api/v1/projects").status_code == 401

        # Valid token -> allowed
        token = _login(client, "tester@example.com", "s3cret-pw").json()["access_token"]
        resp = client.get("/api/v1/projects", headers={"Authorization": f"Bearer {token}"})
        assert resp.status_code == 200


def test_health_stays_open():
    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200


def test_bad_token_rejected():
    with TestClient(app) as client:
        resp = client.get(
            "/api/v1/projects", headers={"Authorization": "Bearer not-a-real-token"}
        )
        assert resp.status_code == 401
