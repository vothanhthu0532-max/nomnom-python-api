"""Xử lý nghiệp vụ khi thêm / sửa công thức.

Tách ra đây để Controller gọn hơn, và file seed cũng dùng lại được.
"""
from fastapi import HTTPException

from app.models.category_model import CategoryModel
from app.models.ingredient_model import IngredientModel
from app.models.recipe_model import RecipeModel
from app.utils import clean_text, normalize_name


class RecipeService:
    def __init__(self, db):
        self.recipes = RecipeModel(db)
        self.ingredients = IngredientModel(db)
        self.categories = CategoryModel(db)

    def prepare_data(self, body):
        """Làm sạch dữ liệu và kiểm tra trước khi lưu.

        body là dict (lấy từ RecipeWrite.model_dump()).
        """
        name = clean_text(body["name"])
        if not name:
            raise HTTPException(422, "Tên món không được để trống")

        category_id = body.get("category_id")
        if category_id is not None and self.categories.get_by_id(category_id) is None:
            raise HTTPException(404, "Không tìm thấy danh mục")

        # Gom nguyên liệu: chuẩn hóa tên, bỏ tên rỗng, bỏ tên trùng
        ingredient_list = []
        seen_names = []
        for item in body["ingredients"]:
            ing_name = normalize_name(item["name"])
            if not ing_name:
                raise HTTPException(422, "Tên nguyên liệu không được để trống")
            if ing_name in seen_names:
                continue
            seen_names.append(ing_name)
            ingredient_list.append((ing_name, clean_text(item.get("quantity", ""))))

        data = {
            "name": name,
            "description": body.get("description", "").strip(),
            "instructions": body.get("instructions", "").strip(),
            "cooking_time": body.get("cooking_time", 0),
            "servings": body.get("servings", 1),
            "difficulty": body.get("difficulty", "dễ"),
            "region": body.get("region", "khác"),
            "category_id": category_id,
        }
        return data, ingredient_list

    def save_ingredients(self, recipe_id, ingredient_list):
        """Nguyên liệu chưa có trong bảng ingredients thì tự tạo mới (loại 'khác')."""
        items = []
        for ing_name, quantity in ingredient_list:
            ingredient_id = self.ingredients.get_or_create(ing_name)
            items.append((ingredient_id, quantity))
        self.recipes.set_ingredients(recipe_id, items)

    def create(self, body, user_id):
        data, ingredient_list = self.prepare_data(body)
        recipe_id = self.recipes.create(data, user_id)
        self.save_ingredients(recipe_id, ingredient_list)
        return self.recipes.get_by_id(recipe_id)

    def update(self, recipe_id, body):
        if self.recipes.get_by_id(recipe_id) is None:
            raise HTTPException(404, "Không tìm thấy công thức")
        data, ingredient_list = self.prepare_data(body)
        self.recipes.update(recipe_id, data)
        self.save_ingredients(recipe_id, ingredient_list)
        return self.recipes.get_by_id(recipe_id)
