"""Kiểm thử tích hợp (integration test): gọi API thật qua HTTP với database tạm."""
from tests.conftest import login

NEW_RECIPE = {
    "name": "Canh cà rốt",
    "description": "Canh đơn giản",
    "instructions": "Luộc chín cà rốt, nêm muối",
    "cooking_time": 20,
    "servings": 2,
    "difficulty": "dễ",
    "region": "khác",
    "category_id": None,
    "ingredients": [{"name": "Cà rốt", "quantity": "2 củ"}, {"name": "muối", "quantity": "1 ít"}],
}


# ---------- Hệ thống ----------
def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


# ---------- Đăng nhập / phân quyền ----------
def test_register_login_me(client):
    response = client.post("/auth/register",
                           json={"username": "ThanhThu", "password": "123456", "full_name": "Thư"})
    assert response.status_code == 201
    assert response.json()["role"] == "user"
    assert "password_hash" not in response.json()   # không lộ mật khẩu

    # Trùng tên đăng nhập
    again = client.post("/auth/register", json={"username": "thanhthu", "password": "123456"})
    assert again.status_code == 409

    headers = login(client, "thanhthu", "123456")
    assert client.get("/auth/me", headers=headers).json()["username"] == "thanhthu"


def test_wrong_password_and_no_token(client):
    response = client.post("/auth/login", data={"username": "admin", "password": "sai"})
    assert response.status_code == 401
    assert client.get("/auth/me").status_code == 401


def test_logout(client, user_headers):
    assert client.post("/auth/logout", headers=user_headers).status_code == 200
    assert client.get("/auth/me", headers=user_headers).status_code == 401


def test_change_password(client, user_headers):
    wrong = client.put("/auth/me/password", headers=user_headers,
                       json={"old_password": "sai", "new_password": "moi12345"})
    assert wrong.status_code == 400
    ok = client.put("/auth/me/password", headers=user_headers,
                    json={"old_password": "user123", "new_password": "moi12345"})
    assert ok.status_code == 200
    login(client, "user", "moi12345")


def test_user_cannot_use_admin_api(client, user_headers):
    assert client.get("/users", headers=user_headers).status_code == 403
    assert client.post("/recipes", json=NEW_RECIPE, headers=user_headers).status_code == 403
    assert client.get("/stats", headers=user_headers).status_code == 403


def test_admin_manage_users(client, admin_headers):
    users = client.get("/users", headers=admin_headers).json()
    assert len(users) == 2
    user_id = [u for u in users if u["username"] == "user"][0]["id"]
    admin_id = [u for u in users if u["username"] == "admin"][0]["id"]

    # Không được tự hạ quyền admin cuối cùng, không được tự xóa mình
    assert client.put(f"/users/{admin_id}/role", json={"role": "user"},
                      headers=admin_headers).status_code == 400
    assert client.delete(f"/users/{admin_id}", headers=admin_headers).status_code == 400

    assert client.put(f"/users/{user_id}/role", json={"role": "admin"},
                      headers=admin_headers).json()["role"] == "admin"
    assert client.delete(f"/users/{user_id}", headers=admin_headers).status_code == 200


# ---------- Danh mục, nguyên liệu ----------
def test_categories(client, admin_headers):
    assert len(client.get("/categories").json()) == 6
    created = client.post("/categories", json={"name": "Món chay"}, headers=admin_headers)
    assert created.status_code == 201
    cid = created.json()["id"]
    assert client.post("/categories", json={"name": "MÓN CHAY"},
                       headers=admin_headers).status_code == 409
    assert client.put(f"/categories/{cid}", json={"name": "Món chay ngon"},
                      headers=admin_headers).json()["name"] == "Món chay ngon"
    assert client.delete(f"/categories/{cid}", headers=admin_headers).status_code == 200
    assert client.get(f"/categories/{cid}").status_code == 404


def test_ingredients(client, admin_headers):
    spices = client.get("/ingredients", params={"type": "gia vị"}).json()
    assert all(i["type"] == "gia vị" for i in spices)

    created = client.post("/ingredients", json={"name": "Nấm Đông Cô", "type": "rau củ"},
                          headers=admin_headers)
    assert created.status_code == 201
    assert created.json()["name"] == "nấm đông cô"
    assert client.post("/ingredients", json={"name": "nấm đông cô"},
                       headers=admin_headers).status_code == 409

    # Nguyên liệu đang dùng trong món thì không xóa được
    beef = client.get("/ingredients", params={"search": "thịt bò"}).json()[0]
    assert client.delete(f"/ingredients/{beef['id']}", headers=admin_headers).status_code == 409
    assert client.delete(f"/ingredients/{created.json()['id']}",
                         headers=admin_headers).status_code == 200


# ---------- Công thức ----------
def test_list_filter_and_paging(client):
    data = client.get("/recipes", params={"page_size": 5}).json()
    assert data["total"] == 24
    assert data["total_pages"] == 5
    assert len(data["items"]) == 5

    # Tìm không phân biệt hoa thường, kể cả chữ có dấu
    pho = client.get("/recipes", params={"search": "PHỞ"}).json()
    assert [r["name"] for r in pho["items"]] == ["Phở bò"]

    beef = client.get("/recipes", params={"ingredient": "thịt bò"}).json()
    assert beef["total"] > 0
    for recipe in beef["items"]:
        assert "thịt bò" in [i["name"] for i in recipe["ingredients"]]

    quick = client.get("/recipes", params={"max_time": 15}).json()["items"]
    assert all(r["cooking_time"] <= 15 for r in quick)


def test_recipe_crud(client, admin_headers):
    created = client.post("/recipes", json=NEW_RECIPE, headers=admin_headers)
    assert created.status_code == 201, created.text
    recipe = created.json()
    rid = recipe["id"]
    assert [i["name"] for i in recipe["ingredients"]] == ["cà rốt", "muối"]

    edited = NEW_RECIPE | {"name": "Canh cà rốt khoai tây",
                           "ingredients": NEW_RECIPE["ingredients"] + [{"name": "khoai tây"}]}
    updated = client.put(f"/recipes/{rid}", json=edited, headers=admin_headers)
    assert updated.status_code == 200
    assert len(updated.json()["ingredients"]) == 3

    assert client.delete(f"/recipes/{rid}", headers=admin_headers).status_code == 200
    assert client.get(f"/recipes/{rid}").status_code == 404


def test_recipe_validation(client, admin_headers):
    no_ingredient = NEW_RECIPE | {"ingredients": []}
    assert client.post("/recipes", json=no_ingredient, headers=admin_headers).status_code == 422
    bad_time = NEW_RECIPE | {"cooking_time": -5}
    assert client.post("/recipes", json=bad_time, headers=admin_headers).status_code == 422
    bad_category = NEW_RECIPE | {"category_id": 9999}
    assert client.post("/recipes", json=bad_category, headers=admin_headers).status_code == 404
    assert client.get("/recipes/9999").status_code == 404


# ---------- Yêu thích, đánh giá ----------
def test_favorites(client, user_headers):
    assert client.post("/favorites/1", headers=user_headers).status_code == 201
    assert client.post("/favorites/1", headers=user_headers).status_code == 409
    assert len(client.get("/favorites", headers=user_headers).json()) == 1
    assert client.delete("/favorites/1", headers=user_headers).status_code == 200
    assert client.get("/favorites", headers=user_headers).json() == []
    assert client.post("/favorites/9999", headers=user_headers).status_code == 404


def test_reviews(client, user_headers, admin_headers):
    recipe_id = 3
    created = client.post(f"/recipes/{recipe_id}/reviews",
                          json={"rating": 4, "comment": "Ngon"}, headers=user_headers)
    assert created.status_code == 201
    review_id = created.json()["id"]

    # Mỗi người 1 đánh giá / món, điểm phải từ 1 - 5
    assert client.post(f"/recipes/{recipe_id}/reviews", json={"rating": 5},
                       headers=user_headers).status_code == 409
    assert client.post(f"/recipes/{recipe_id}/reviews", json={"rating": 9},
                       headers=admin_headers).status_code == 422

    assert client.put(f"/reviews/{review_id}", json={"rating": 2},
                      headers=user_headers).json()["rating"] == 2

    # Người dùng khác (không phải admin, không phải chủ) không xóa được
    client.post("/auth/register", json={"username": "khach", "password": "123456"})
    other = login(client, "khach", "123456")
    assert client.delete(f"/reviews/{review_id}", headers=other).status_code == 403
    assert client.delete(f"/reviews/{review_id}", headers=admin_headers).status_code == 200


# ---------- Gợi ý món ----------
def test_recommendations(client):
    response = client.post("/recommendations",
                           json={"ingredients": ["bò", "cà rốt", "khoai tây", "hành tây"]})
    assert response.status_code == 200, response.text
    data = response.json()
    top = data["suggestions"][0]
    assert top["name"] == "Bò hầm rau củ"
    assert top["can_cook"] is True
    assert data["can_cook_count"] >= 1


def test_recommendations_with_filter(client):
    data = client.post("/recommendations",
                       json={"ingredients": ["thịt bò"], "max_time": 30}).json()
    assert all(s["cooking_time"] <= 30 for s in data["suggestions"])

    only = client.post("/recommendations",
                       json={"ingredients": ["rau muống", "tỏi"], "only_can_cook": True}).json()
    assert all(s["can_cook"] for s in only["suggestions"])

    assert client.post("/recommendations", json={"ingredients": ["  "]}).status_code == 422


def test_check_recipe(client):
    result = client.post("/recommendations/check/1", json={"ingredients": ["thịt bò"]}).json()
    assert "cà rốt" in result["missing_main_ingredients"]
    assert result["can_cook"] is False


# ---------- Thống kê ----------
def test_stats(client, admin_headers):
    data = client.get("/stats", headers=admin_headers).json()
    assert data["totals"]["recipes"] == 24
    assert data["top_rated"][0]["avg_rating"] == 5.0
