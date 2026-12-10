"""API integration tests run against a temporary SQLite database."""
import pytest
from fastapi.testclient import TestClient

from app.database import connect_db, get_db, init_db
from app.main import app


@pytest.fixture
def client(tmp_path):
    path = tmp_path / "test.db"
    init_db(path)

    def override_db():
        conn = connect_db(path)
        try:
            yield conn
        finally:
            conn.close()

    app.dependency_overrides[get_db] = override_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def sample_recipe():
    return {"name": "Bò hầm", "description": "Thơm ngon", "cooking_time": 90,
            "instructions": "Nấu chín", "ingredients": ["Thịt bò", "Cà rốt", "Khoai tây", "Hành tây"]}


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_crud_search_and_delete(client):
    created = client.post("/recipes", json=sample_recipe())
    assert created.status_code == 201, created.text
    obj = created.json()
    assert obj["name"] == "Bò hầm"
    assert len(obj["ingredients"]) == 4
    rid = obj["id"]
    assert client.get(f"/recipes/{rid}").status_code == 200
    assert len(client.get("/recipes", params={"search": "Bò"}).json()) == 1

    edited = sample_recipe() | {"name": "Bò kho", "ingredients": ["Thịt bò", "Cà rốt"]}
    result = client.put(f"/recipes/{rid}", json=edited)
    assert result.status_code == 200
    assert result.json()["ingredients"] == ["cà rốt", "thịt bò"]
    assert client.delete(f"/recipes/{rid}").status_code == 200
    assert client.get(f"/recipes/{rid}").status_code == 404


def test_recommendations(client):
    client.post("/recipes", json=sample_recipe())
    result = client.post("/recommendations", json={"ingredients": ["thịt bò", "cà rốt", "khoai tây"]})
    assert result.status_code == 200, result.text
    suggestion = result.json()["suggestions"][0]
    assert suggestion["match_percentage"] == 75
    assert suggestion["missing_ingredients"] == ["hành tây"]
    assert suggestion["has_all_ingredients"] is False


def test_validation_and_conflict(client):
    assert client.post("/recipes", json=sample_recipe() | {"ingredients": []}).status_code == 422
    assert client.post("/ingredients", json={"name": "tỏi"}).status_code == 201
    assert client.post("/ingredients", json={"name": "TỎI"}).status_code == 409
    assert client.get("/recipes/999999").status_code == 404
    assert client.post("/recommendations", json={"ingredients": ["  "]}).status_code == 422
