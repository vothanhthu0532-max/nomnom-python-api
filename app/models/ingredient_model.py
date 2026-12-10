"""Model cho bảng ingredients."""
from app.models.base_model import BaseModel


class IngredientModel(BaseModel):
    def get_all(self, ingredient_type=None, search=""):
        sql = "SELECT * FROM ingredients WHERE name LIKE ?"
        params = [f"%{search}%"]
        if ingredient_type:
            sql += " AND type = ?"
            params.append(ingredient_type)
        sql += " ORDER BY type, name"
        return self.fetch_all(sql, params)

    def get_by_id(self, ingredient_id):
        return self.fetch_one("SELECT * FROM ingredients WHERE id = ?", (ingredient_id,))

    def get_by_name(self, name):
        return self.fetch_one("SELECT * FROM ingredients WHERE name = ?", (name,))

    def create(self, name, ingredient_type="khác"):
        cursor = self.execute(
            "INSERT INTO ingredients(name, type) VALUES (?, ?)", (name, ingredient_type)
        )
        return self.get_by_id(cursor.lastrowid)

    def get_or_create(self, name, ingredient_type="khác"):
        """Có rồi thì lấy ra, chưa có thì tạo mới. Trả về id."""
        found = self.get_by_name(name)
        if found:
            return found["id"]
        return self.create(name, ingredient_type)["id"]

    def update(self, ingredient_id, name, ingredient_type):
        self.execute(
            "UPDATE ingredients SET name = ?, type = ? WHERE id = ?",
            (name, ingredient_type, ingredient_id),
        )
        return self.get_by_id(ingredient_id)

    def count_recipes_using(self, ingredient_id):
        row = self.fetch_one(
            "SELECT COUNT(*) AS total FROM recipe_ingredients WHERE ingredient_id = ?",
            (ingredient_id,),
        )
        return row["total"]

    def delete(self, ingredient_id):
        self.execute("DELETE FROM ingredients WHERE id = ?", (ingredient_id,))
