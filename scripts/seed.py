"""Tạo lại database và nạp dữ liệu mẫu từ file scripts/sample_data.json.

Chạy:  python -m scripts.seed

CHÚ Ý: lệnh này XÓA database cũ (data/nomnom.db) rồi tạo mới từ đầu.
"""
import json
from pathlib import Path

from app.database import connect_db, get_db_path, init_db
from app.models.category_model import CategoryModel
from app.models.ingredient_model import IngredientModel
from app.models.review_model import ReviewModel
from app.models.user_model import UserModel
from app.services.auth_service import AuthService
from app.services.recipe_service import RecipeService
from app.utils import normalize_name

SAMPLE_FILE = Path(__file__).resolve().parent / "sample_data.json"


def load_sample_data():
    with open(SAMPLE_FILE, encoding="utf-8") as f:
        return json.load(f)


def seed(db_path=None):
    if db_path is None:
        db_path = get_db_path()
    db_path = Path(db_path)

    # 1. Xóa database cũ để tạo lại từ đầu
    if db_path.exists():
        try:
            db_path.unlink()
        except PermissionError:
            # Trên Windows, file đang được server mở thì không xóa được
            print("Không xóa được database cũ. Hãy tắt server (Ctrl+C) rồi chạy lại lệnh seed.")
            return
    init_db(db_path)

    data = load_sample_data()
    db = connect_db(db_path)
    try:
        users = UserModel(db)
        categories = CategoryModel(db)
        ingredients = IngredientModel(db)
        reviews = ReviewModel(db)
        recipe_service = RecipeService(db)

        # 2. Người dùng
        user_ids = {}
        for u in data["users"]:
            created = users.create(u["username"], AuthService.hash_password(u["password"]),
                                   u["full_name"], u["role"])
            user_ids[u["username"]] = created["id"]

        # 3. Danh mục
        category_ids = {}
        for c in data["categories"]:
            created = categories.create(c["name"], c["description"])
            category_ids[c["name"]] = created["id"]

        # 4. Nguyên liệu (có loại)
        for i in data["ingredients"]:
            ingredients.create(normalize_name(i["name"]), i["type"])

        # 5. Công thức (admin là người tạo)
        recipe_ids = {}
        for r in data["recipes"]:
            body = {
                "name": r["name"],
                "description": r["description"],
                "instructions": r["instructions"],
                "cooking_time": r["cooking_time"],
                "servings": r["servings"],
                "difficulty": r["difficulty"],
                "region": r["region"],
                "category_id": category_ids[r["category"]],
                "ingredients": [{"name": name, "quantity": qty} for name, qty in r["ingredients"]],
            }
            created = recipe_service.create(body, user_ids["admin"])
            recipe_ids[r["name"]] = created["id"]

        # 6. Đánh giá mẫu
        for rv in data["reviews"]:
            reviews.create(user_ids[rv["username"]], recipe_ids[rv["recipe"]],
                           rv["rating"], rv["comment"])

        print(f"Đã tạo dữ liệu mẫu trong {db_path}")
        print(f"  {len(data['users'])} tài khoản, {len(data['categories'])} danh mục, "
              f"{len(data['ingredients'])} nguyên liệu, {len(data['recipes'])} công thức")
        print("  Tài khoản demo: admin / admin123   và   user / user123")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
