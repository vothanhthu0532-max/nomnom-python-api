"""API công thức nấu ăn và đánh giá món."""
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.models.recipe_model import RecipeModel
from app.models.review_model import ReviewModel
from app.schemas import Difficulty, RecipeWrite, Region, ReviewWrite
from app.services.recipe_service import RecipeService
from app.utils import normalize_name

router = APIRouter(prefix="/recipes", tags=["5. Công thức"])


def find_recipe_or_404(db, recipe_id):
    recipe = RecipeModel(db).get_by_id(recipe_id)
    if recipe is None:
        raise HTTPException(404, "Không tìm thấy công thức")
    return recipe


# ================= CÔNG THỨC =================
@router.get("", summary="Danh sách công thức: tìm kiếm, lọc, sắp xếp, phân trang")
def list_recipes(
    search: str = Query("", description="Tìm theo tên món"),
    category_id: Optional[int] = None,
    region: Optional[Region] = None,
    difficulty: Optional[Difficulty] = None,
    max_time: Optional[int] = Query(None, ge=1, description="Thời gian nấu tối đa (phút)"),
    ingredient: str = Query("", description="Món có chứa nguyên liệu này"),
    sort: Literal["newest", "name", "time", "rating"] = "newest",
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db=Depends(get_db),
):
    offset = (page - 1) * page_size
    items, total = RecipeModel(db).get_list(
        search=search.strip(), category_id=category_id, region=region,
        difficulty=difficulty, max_time=max_time, ingredient=normalize_name(ingredient),
        sort=sort, offset=offset, limit=page_size,
    )
    total_pages = (total + page_size - 1) // page_size  # làm tròn lên
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "items": items,
    }


@router.get("/{recipe_id}", summary="Xem chi tiết 1 công thức")
def get_recipe(recipe_id: int, db=Depends(get_db)):
    return find_recipe_or_404(db, recipe_id)


@router.post("", status_code=201, summary="Thêm công thức (admin)")
def create_recipe(body: RecipeWrite, admin=Depends(require_admin), db=Depends(get_db)):
    return RecipeService(db).create(body.model_dump(), admin["id"])


@router.put("/{recipe_id}", summary="Sửa công thức (admin)")
def update_recipe(recipe_id: int, body: RecipeWrite,
                  admin=Depends(require_admin), db=Depends(get_db)):
    return RecipeService(db).update(recipe_id, body.model_dump())


@router.delete("/{recipe_id}", summary="Xóa công thức (admin)")
def delete_recipe(recipe_id: int, admin=Depends(require_admin), db=Depends(get_db)):
    find_recipe_or_404(db, recipe_id)
    RecipeModel(db).delete(recipe_id)
    return {"message": "Đã xóa công thức", "id": recipe_id}


# ================= ĐÁNH GIÁ =================
@router.get("/{recipe_id}/reviews", tags=["7. Đánh giá"], summary="Xem đánh giá của 1 món")
def list_reviews(recipe_id: int, db=Depends(get_db)):
    find_recipe_or_404(db, recipe_id)
    return ReviewModel(db).get_by_recipe(recipe_id)


@router.post("/{recipe_id}/reviews", status_code=201, tags=["7. Đánh giá"],
             summary="Đánh giá 1 món (mỗi người 1 lần)")
def create_review(recipe_id: int, body: ReviewWrite,
                  user=Depends(get_current_user), db=Depends(get_db)):
    find_recipe_or_404(db, recipe_id)
    reviews = ReviewModel(db)
    if reviews.find(user["id"], recipe_id):
        raise HTTPException(409, "Bạn đã đánh giá món này rồi, hãy dùng PUT /reviews/{id} để sửa")
    return reviews.create(user["id"], recipe_id, body.rating, body.comment.strip())
