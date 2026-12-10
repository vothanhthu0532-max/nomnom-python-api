"""Chuẩn bị cho test: mỗi test dùng 1 database tạm riêng, không đụng tới data/nomnom.db."""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from scripts.seed import seed


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Trỏ database sang file tạm, rồi nạp dữ liệu mẫu vào
    db_path = tmp_path / "test.db"
    monkeypatch.setenv("NOMNOM_DB_PATH", str(db_path))
    seed(db_path)

    with TestClient(app) as test_client:
        yield test_client


def login(client, username, password):
    """Đăng nhập và trả về header chứa token."""
    response = client.post("/auth/login", data={"username": username, "password": password})
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client):
    return login(client, "admin", "admin123")


@pytest.fixture
def user_headers(client):
    return login(client, "user", "user123")
