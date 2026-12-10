"""API quản lý người dùng (chỉ admin)."""
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.dependencies import require_admin
from app.models.user_model import UserModel
from app.schemas import RoleUpdate

router = APIRouter(prefix="/users", tags=["2. Người dùng (admin)"])


@router.get("", summary="Danh sách người dùng")
def list_users(admin=Depends(require_admin), db=Depends(get_db)):
    return UserModel(db).get_all()


@router.get("/{user_id}", summary="Xem 1 người dùng")
def get_user(user_id: int, admin=Depends(require_admin), db=Depends(get_db)):
    user = UserModel(db).get_by_id(user_id)
    if user is None:
        raise HTTPException(404, "Không tìm thấy người dùng")
    return user


@router.put("/{user_id}/role", summary="Đổi quyền admin / user")
def change_role(user_id: int, body: RoleUpdate, admin=Depends(require_admin), db=Depends(get_db)):
    users = UserModel(db)
    user = users.get_by_id(user_id)
    if user is None:
        raise HTTPException(404, "Không tìm thấy người dùng")

    # Không cho hạ quyền admin cuối cùng, nếu không sẽ không còn ai quản lý
    if user["role"] == "admin" and body.role == "user" and users.count_admins() == 1:
        raise HTTPException(400, "Hệ thống phải còn ít nhất 1 admin")

    return users.update_role(user_id, body.role)


@router.delete("/{user_id}", summary="Xóa người dùng")
def delete_user(user_id: int, admin=Depends(require_admin), db=Depends(get_db)):
    users = UserModel(db)
    if users.get_by_id(user_id) is None:
        raise HTTPException(404, "Không tìm thấy người dùng")
    if user_id == admin["id"]:
        raise HTTPException(400, "Không thể tự xóa tài khoản của mình")

    users.delete(user_id)
    return {"message": "Đã xóa người dùng", "id": user_id}
