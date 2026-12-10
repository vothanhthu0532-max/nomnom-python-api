"""Model cho bảng reviews (đánh giá món ăn)."""
from app.models.base_model import BaseModel

REVIEW_SELECT = """
    SELECT rv.id, rv.recipe_id, rv.user_id, u.username, rv.rating, rv.comment, rv.created_at
    FROM reviews rv
    JOIN users u ON u.id = rv.user_id
"""


class ReviewModel(BaseModel):
    def get_by_recipe(self, recipe_id):
        return self.fetch_all(
            REVIEW_SELECT + " WHERE rv.recipe_id = ? ORDER BY rv.id DESC", (recipe_id,)
        )

    def get_by_id(self, review_id):
        return self.fetch_one(REVIEW_SELECT + " WHERE rv.id = ?", (review_id,))

    def find(self, user_id, recipe_id):
        """Tìm đánh giá của 1 người cho 1 món (mỗi người chỉ được 1 đánh giá / món)."""
        return self.fetch_one(
            REVIEW_SELECT + " WHERE rv.user_id = ? AND rv.recipe_id = ?", (user_id, recipe_id)
        )

    def create(self, user_id, recipe_id, rating, comment=""):
        cursor = self.execute(
            "INSERT INTO reviews(user_id, recipe_id, rating, comment) VALUES (?, ?, ?, ?)",
            (user_id, recipe_id, rating, comment),
        )
        return self.get_by_id(cursor.lastrowid)

    def update(self, review_id, rating, comment=""):
        self.execute(
            "UPDATE reviews SET rating = ?, comment = ? WHERE id = ?", (rating, comment, review_id)
        )
        return self.get_by_id(review_id)

    def delete(self, review_id):
        self.execute("DELETE FROM reviews WHERE id = ?", (review_id,))
