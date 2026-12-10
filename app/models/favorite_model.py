"""Model cho bảng favorites (món yêu thích)."""
from app.models.base_model import BaseModel


class FavoriteModel(BaseModel):
    def get_by_user(self, user_id):
        return self.fetch_all(
            """SELECT r.id, r.name, r.cooking_time, r.difficulty, r.region, f.created_at AS saved_at
               FROM favorites f
               JOIN recipes r ON r.id = f.recipe_id
               WHERE f.user_id = ?
               ORDER BY f.created_at DESC, r.id DESC""",
            (user_id,),
        )

    def exists(self, user_id, recipe_id):
        row = self.fetch_one(
            "SELECT 1 FROM favorites WHERE user_id = ? AND recipe_id = ?", (user_id, recipe_id)
        )
        return row is not None

    def add(self, user_id, recipe_id):
        self.execute("INSERT INTO favorites(user_id, recipe_id) VALUES (?, ?)", (user_id, recipe_id))

    def remove(self, user_id, recipe_id):
        self.execute("DELETE FROM favorites WHERE user_id = ? AND recipe_id = ?", (user_id, recipe_id))
