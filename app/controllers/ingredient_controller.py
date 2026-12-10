"""API nguyên liệu. Ai cũng xem được, chỉ admin được thêm / sửa / xóa."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.dependencies import require_admin
from app.models.ingredient_model import IngredientModel
from app.schemas import IngredientType, IngredientWrite
from app.utils import normalize_name

router = APIRouter(prefix="/ingredients", tags=["4. Nguyên liệu"])


@router.get("", summary="Danh sách nguyên liệu (lọc theo loại, tìm theo tên)")
def list_ingredients(type: Optional[IngredientType] = None, search: str = "", db=Depends(get_db)):
    return IngredientModel(db).get_all(type, normalize_name(search))


@router.get("/{ingredient_id}", summary="Xem 1 nguyên liệu")
def get_ingredient(ingredient_id: int, db=Depends(get_db)):
    ingredient = IngredientModel(db).get_by_id(ingredient_id)
    if ingredient is None:
        raise HTTPException(404, "Không tìm thấy nguyên liệu")
    return ingredient


@router.post("", status_code=201, summary="Thêm nguyên liệu (admin)")
def create_ingredient(body: IngredientWrite, admin=Depends(require_admin), db=Depends(get_db)):
    ingredients = IngredientModel(db)
    name = normalize_name(body.name)
    if not name:
        raise HTTPException(422, "Tên nguyên liệu không được để trống")
    if ingredients.get_by_name(name):
        raise HTTPException(409, "Nguyên liệu đã tồn tại")
    return ingredients.create(name, body.type)


@router.put("/{ingredient_id}", summary="Sửa nguyên liệu (admin)")
def update_ingredient(ingredient_id: int, body: IngredientWrite,
                      admin=Depends(require_admin), db=Depends(get_db)):
    ingredients = IngredientModel(db)
    if ingredients.get_by_id(ingredient_id) is None:
        raise HTTPException(404, "Không tìm thấy nguyên liệu")

    name = normalize_name(body.name)
    if not name:
        raise HTTPException(422, "Tên nguyên liệu không được để trống")
    same_name = ingredients.get_by_name(name)
    if same_name and same_name["id"] != ingredient_id:
        raise HTTPException(409, "Nguyên liệu đã tồn tại")

    return ingredients.update(ingredient_id, name, body.type)


@router.delete("/{ingredient_id}", summary="Xóa nguyên liệu (admin)")
def delete_ingredient(ingredient_id: int, admin=Depends(require_admin), db=Depends(get_db)):
    ingredients = IngredientModel(db)
    if ingredients.get_by_id(ingredient_id) is None:
        raise HTTPException(404, "Không tìm thấy nguyên liệu")

    used = ingredients.count_recipes_using(ingredient_id)
    if used > 0:
        raise HTTPException(409, f"Không xóa được: nguyên liệu đang dùng trong {used} món")

    ingredients.delete(ingredient_id)
    return {"message": "Đã xóa nguyên liệu", "id": ingredient_id}
