from fastapi.testclient import TestClient

from app.main import app


def _auth_headers(client: TestClient) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "tester@example.com", "password": "s3cret-pw"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_project_crud_and_artifacts():
    # `with` triggers the lifespan so init_db() creates tables + seeds the user.
    with TestClient(app) as client:
        h = _auth_headers(client)

        # create
        resp = client.post(
            "/api/v1/projects",
            headers=h,
            json={
                "name": "Community Clinic",
                "jurisdiction": "Knoxville, Tennessee",
                "building_type": "Outpatient clinic",
                "stories": 1,
                "target_area_sf": 8500,
                "brief": {"occupancy_candidates": ["B"]},
            },
        )
        assert resp.status_code == 201
        project = resp.json()
        pid = project["id"]
        assert project["name"] == "Community Clinic"
        assert project["brief"]["occupancy_candidates"] == ["B"]

        # list
        resp = client.get("/api/v1/projects", headers=h)
        assert resp.status_code == 200
        assert any(p["id"] == pid for p in resp.json())

        # update
        resp = client.patch(f"/api/v1/projects/{pid}", headers=h, json={"stories": 2})
        assert resp.status_code == 200
        assert resp.json()["stories"] == 2

        # add artifacts
        resp = client.post(
            f"/api/v1/projects/{pid}/artifacts",
            headers=h,
            json={"kind": "program", "data": {"spaces": [{"id": "waiting"}]}},
        )
        assert resp.status_code == 201

        resp = client.post(
            f"/api/v1/projects/{pid}/artifacts",
            headers=h,
            json={"kind": "compliance", "data": {"total_occupant_load": 47}},
        )
        assert resp.status_code == 201

        # detail includes artifacts
        resp = client.get(f"/api/v1/projects/{pid}", headers=h)
        assert resp.status_code == 200
        detail = resp.json()
        assert len(detail["artifacts"]) == 2

        # filter artifacts by kind
        resp = client.get(
            f"/api/v1/projects/{pid}/artifacts", headers=h, params={"kind": "program"}
        )
        assert resp.status_code == 200
        kinds = [a["kind"] for a in resp.json()]
        assert kinds == ["program"]

        # delete cascades
        resp = client.delete(f"/api/v1/projects/{pid}", headers=h)
        assert resp.status_code == 204
        assert client.get(f"/api/v1/projects/{pid}", headers=h).status_code == 404
        assert client.get(f"/api/v1/projects/{pid}/artifacts", headers=h).status_code == 404


def test_missing_project_returns_404():
    with TestClient(app) as client:
        h = _auth_headers(client)
        assert client.get("/api/v1/projects/deadbeef", headers=h).status_code == 404
