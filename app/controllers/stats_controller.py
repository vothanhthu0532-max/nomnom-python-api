"""API thống kê tổng quan (chỉ admin)."""
from fastapi import APIRouter, Depends

from app.database import get_db
from app.dependencies import require_admin
from app.models.recipe_model import RecipeModel

router = APIRouter(prefix="/stats", tags=["9. Thống kê (admin)"])


def count_rows(db, table):
    # table chỉ nhận tên bảng viết sẵn trong code bên dưới, không lấy từ người dùng
    return db.execute(f"SELECT COUNT(*) AS total FROM {table}").fetchone()["total"]


@router.get("", summary="Thống kê số lượng, món được đánh giá cao, món được yêu thích")
def get_stats(admin=Depends(require_admin), db=Depends(get_db)):
    recipes = RecipeModel(db)
    return {
        "totals": {
            "users": count_rows(db, "users"),
            "recipes": count_rows(db, "recipes"),
            "ingredients": count_rows(db, "ingredients"),
            "categories": count_rows(db, "categories"),
            "reviews": count_rows(db, "reviews"),
            "favorites": count_rows(db, "favorites"),
        },
        "recipes_by_category": recipes.count_by_category(),
        "top_rated": recipes.top_rated(5),
        "most_favorited": recipes.most_favorited(5),
    }
