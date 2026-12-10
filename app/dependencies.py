"""Các hàm kiểm tra đăng nhập và phân quyền, dùng chung cho các Controller.

Cách dùng trong 1 API:
    user = Depends(get_current_user)   -> bắt buộc đăng nhập
    admin = Depends(require_admin)     -> bắt buộc là admin
"""
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

from app.database import get_db
from app.services.auth_service import AuthService

# Báo cho FastAPI biết token lấy từ API /auth/login
# (nhờ vậy trang /docs có nút "Authorize" để đăng nhập)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token=Depends(oauth2_scheme), db=Depends(get_db)):
    """Đọc token trong header Authorization và tìm người dùng tương ứng."""
    user = AuthService(db).get_user_by_token(token)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Chưa đăng nhập hoặc token không hợp lệ",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_admin(user=Depends(get_current_user)):
    """Chỉ cho admin đi tiếp, người dùng thường bị chặn (lỗi 403)."""
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Chỉ admin mới được dùng chức năng này")
    return user
