"""API danh mục món ăn. Ai cũng xem được, chỉ admin được thêm / sửa / xóa."""
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.dependencies import require_admin
from app.models.category_model import CategoryModel
from app.schemas import CategoryWrite
from app.utils import clean_text

router = APIRouter(prefix="/categories", tags=["3. Danh mục"])


def check_name(categories, name, except_id=None):
    name = clean_text(name)
    if not name:
        raise HTTPException(422, "Tên danh mục không được để trống")
    if categories.name_exists(name, except_id):
        raise HTTPException(409, "Tên danh mục đã tồn tại")
    return name


@router.get("", summary="Danh sách danh mục (kèm số món)")
def list_categories(db=Depends(get_db)):
    return CategoryModel(db).get_all()


@router.get("/{category_id}", summary="Xem 1 danh mục")
def get_category(category_id: int, db=Depends(get_db)):
    category = CategoryModel(db).get_by_id(category_id)
    if category is None:
        raise HTTPException(404, "Không tìm thấy danh mục")
    return category


@router.post("", status_code=201, summary="Thêm danh mục (admin)")
def create_category(body: CategoryWrite, admin=Depends(require_admin), db=Depends(get_db)):
    categories = CategoryModel(db)
    name = check_name(categories, body.name)
    return categories.create(name, body.description.strip())


@router.put("/{category_id}", summary="Sửa danh mục (admin)")
def update_category(category_id: int, body: CategoryWrite,
                    admin=Depends(require_admin), db=Depends(get_db)):
    categories = CategoryModel(db)
    if categories.get_by_id(category_id) is None:
        raise HTTPException(404, "Không tìm thấy danh mục")
    name = check_name(categories, body.name, except_id=category_id)
    return categories.update(category_id, name, body.description.strip())


@router.delete("/{category_id}", summary="Xóa danh mục (admin)")
def delete_category(category_id: int, admin=Depends(require_admin), db=Depends(get_db)):
    categories = CategoryModel(db)
    if categories.get_by_id(category_id) is None:
        raise HTTPException(404, "Không tìm thấy danh mục")
    categories.delete(category_id)
    return {"message": "Đã xóa danh mục, các món thuộc danh mục này chuyển thành 'chưa phân loại'",
            "id": category_id}
