"""API món yêu thích của người dùng đang đăng nhập."""
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.dependencies import get_current_user
from app.models.favorite_model import FavoriteModel
from app.models.recipe_model import RecipeModel

router = APIRouter(prefix="/favorites", tags=["6. Yêu thích"])


@router.get("", summary="Danh sách món yêu thích của tôi")
def list_favorites(user=Depends(get_current_user), db=Depends(get_db)):
    return FavoriteModel(db).get_by_user(user["id"])


@router.post("/{recipe_id}", status_code=201, summary="Thêm món vào yêu thích")
def add_favorite(recipe_id: int, user=Depends(get_current_user), db=Depends(get_db)):
    if RecipeModel(db).get_by_id(recipe_id) is None:
        raise HTTPException(404, "Không tìm thấy công thức")

    favorites = FavoriteModel(db)
    if favorites.exists(user["id"], recipe_id):
        raise HTTPException(409, "Món này đã có trong danh sách yêu thích")

    favorites.add(user["id"], recipe_id)
    return {"message": "Đã thêm vào yêu thích", "recipe_id": recipe_id}


@router.delete("/{recipe_id}", summary="Bỏ món khỏi yêu thích")
def remove_favorite(recipe_id: int, user=Depends(get_current_user), db=Depends(get_db)):
    favorites = FavoriteModel(db)
    if not favorites.exists(user["id"], recipe_id):
        raise HTTPException(404, "Món này không có trong danh sách yêu thích")

    favorites.remove(user["id"], recipe_id)
    return {"message": "Đã bỏ khỏi yêu thích", "recipe_id": recipe_id}
