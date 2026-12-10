"""Model cho bảng recipes và recipe_ingredients."""
from app.models.base_model import BaseModel
from app.utils import normalize_name

# Câu SELECT dùng chung: lấy công thức + tên danh mục + điểm đánh giá trung bình
RECIPE_SELECT = """
    SELECT r.*,
           c.name AS category_name,
           (SELECT ROUND(AVG(rating), 1) FROM reviews WHERE recipe_id = r.id) AS avg_rating,
           (SELECT COUNT(*) FROM reviews WHERE recipe_id = r.id) AS review_count
    FROM recipes r
    LEFT JOIN categories c ON c.id = r.category_id
"""


class RecipeModel(BaseModel):
    # ---------- Đọc dữ liệu ----------
    def get_ingredients(self, recipe_id):
        """Danh sách nguyên liệu của 1 món: tên, loại, định lượng."""
        return self.fetch_all(
            """SELECT i.id, i.name, i.type, ri.quantity
               FROM recipe_ingredients ri
               JOIN ingredients i ON i.id = ri.ingredient_id
               WHERE ri.recipe_id = ?
               ORDER BY i.name""",
            (recipe_id,),
        )

    def get_by_id(self, recipe_id):
        recipe = self.fetch_one(RECIPE_SELECT + " WHERE r.id = ?", (recipe_id,))
        if recipe is None:
            return None
        recipe["ingredients"] = self.get_ingredients(recipe_id)
        return recipe

    def get_list(self, search="", category_id=None, region=None, difficulty=None,
                 max_time=None, ingredient=None, sort="newest", offset=0, limit=20):
        """Tìm kiếm + lọc + sắp xếp + phân trang.

        Trả về (danh sách món, tổng số món tìm được).
        """
        # Tìm theo tên không phân biệt hoa thường: "PHỞ" vẫn tìm được "Phở bò"
        where = ["vn_lower(r.name) LIKE ?"]
        params = [f"%{normalize_name(search)}%"]

        if category_id is not None:
            where.append("r.category_id = ?")
            params.append(category_id)
        if region:
            where.append("r.region = ?")
            params.append(region)
        if difficulty:
            where.append("r.difficulty = ?")
            params.append(difficulty)
        if max_time is not None:
            where.append("r.cooking_time <= ?")
            params.append(max_time)
        if ingredient:
            # Món có chứa nguyên liệu này
            where.append(
                """r.id IN (SELECT ri.recipe_id FROM recipe_ingredients ri
                            JOIN ingredients i ON i.id = ri.ingredient_id
                            WHERE i.name LIKE ?)"""
            )
            params.append(f"%{ingredient}%")

        where_sql = " WHERE " + " AND ".join(where)

        # Sắp xếp: chỉ cho phép các kiểu có sẵn (không ghép chuỗi người dùng gửi vào SQL)
        order_options = {
            "newest": "r.id DESC",
            "name": "r.name",
            "time": "r.cooking_time, r.name",
            "rating": "avg_rating DESC, review_count DESC, r.name",
        }
        order_sql = " ORDER BY " + order_options.get(sort, "r.id DESC")

        total = self.fetch_one(
            "SELECT COUNT(*) AS total FROM recipes r" + where_sql, params
        )["total"]

        items = self.fetch_all(
            RECIPE_SELECT + where_sql + order_sql + " LIMIT ? OFFSET ?",
            params + [limit, offset],
        )
        for item in items:
            item["ingredients"] = self.get_ingredients(item["id"])
        return items, total

    def get_all_with_ingredients(self, category_id=None, region=None, max_time=None):
        """Lấy tất cả món (có lọc) để đưa vào thuật toán gợi ý."""
        items, _ = self.get_list(
            category_id=category_id, region=region, max_time=max_time,
            offset=0, limit=100000,
        )
        return items

    # ---------- Ghi dữ liệu ----------
    def create(self, data, user_id):
        """data là dict gồm các cột của bảng recipes (không có ingredients)."""
        cursor = self.execute(
            """INSERT INTO recipes(name, description, instructions, cooking_time,
                                   servings, difficulty, region, category_id, created_by)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (data["name"], data["description"], data["instructions"], data["cooking_time"],
             data["servings"], data["difficulty"], data["region"], data["category_id"], user_id),
        )
        return cursor.lastrowid

    def update(self, recipe_id, data):
        self.execute(
            """UPDATE recipes
               SET name = ?, description = ?, instructions = ?, cooking_time = ?,
                   servings = ?, difficulty = ?, region = ?, category_id = ?
               WHERE id = ?""",
            (data["name"], data["description"], data["instructions"], data["cooking_time"],
             data["servings"], data["difficulty"], data["region"], data["category_id"], recipe_id),
        )

    def set_ingredients(self, recipe_id, items):
        """Lưu lại danh sách nguyên liệu của món.

        items: danh sách (ingredient_id, quantity).
        Xóa danh sách cũ rồi thêm danh sách mới.
        """
        self.execute("DELETE FROM recipe_ingredients WHERE recipe_id = ?", (recipe_id,))
        for ingredient_id, quantity in items:
            self.execute(
                "INSERT INTO recipe_ingredients(recipe_id, ingredient_id, quantity) VALUES (?, ?, ?)",
                (recipe_id, ingredient_id, quantity),
            )

    def delete(self, recipe_id):
        # recipe_ingredients, favorites, reviews tự xóa theo (ON DELETE CASCADE)
        self.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))

    # ---------- Thống kê ----------
    def count(self):
        return self.fetch_one("SELECT COUNT(*) AS total FROM recipes")["total"]

    def top_rated(self, limit=5):
        return self.fetch_all(
            RECIPE_SELECT + " WHERE review_count > 0 ORDER BY avg_rating DESC, review_count DESC LIMIT ?",
            (limit,),
        )

    def most_favorited(self, limit=5):
        return self.fetch_all(
            """SELECT r.id, r.name, COUNT(f.user_id) AS favorite_count
               FROM recipes r
               JOIN favorites f ON f.recipe_id = r.id
               GROUP BY r.id
               ORDER BY favorite_count DESC, r.name
               LIMIT ?""",
            (limit,),
        )

    def count_by_category(self):
        return self.fetch_all(
            """SELECT COALESCE(c.name, 'Chưa phân loại') AS category, COUNT(r.id) AS total
               FROM recipes r
               LEFT JOIN categories c ON c.id = r.category_id
               GROUP BY c.id
               ORDER BY total DESC"""
        )
