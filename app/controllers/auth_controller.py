"""API đăng ký, đăng nhập, đăng xuất, xem thông tin cá nhân."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.database import get_db
from app.dependencies import get_current_user, oauth2_scheme
from app.models.user_model import TokenModel, UserModel
from app.schemas import PasswordChange, UserRegister
from app.services.auth_service import AuthService
from app.utils import clean_text

router = APIRouter(prefix="/auth", tags=["1. Đăng nhập"])


@router.post("/register", status_code=201, summary="Đăng ký tài khoản (quyền user)")
def register(body: UserRegister, db=Depends(get_db)):
    users = UserModel(db)
    username = body.username.strip().lower()

    if " " in username:
        raise HTTPException(422, "Tên đăng nhập không được có khoảng trắng")
    if users.username_exists(username):
        raise HTTPException(409, "Tên đăng nhập đã tồn tại")

    password_hash = AuthService.hash_password(body.password)
    # Người tự đăng ký luôn là 'user', chỉ admin mới đổi quyền được
    return users.create(username, password_hash, clean_text(body.full_name), "user")


@router.post("/login", summary="Đăng nhập, nhận token")
def login(form: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    # form có 2 trường username, password (nhập ở nút Authorize trên /docs)
    token = AuthService(db).login(form.username.strip().lower(), form.password)
    if token is None:
        raise HTTPException(401, "Sai tên đăng nhập hoặc mật khẩu")
    return {"access_token": token, "token_type": "bearer"}


@router.post("/logout", summary="Đăng xuất")
def logout(token=Depends(oauth2_scheme), user=Depends(get_current_user), db=Depends(get_db)):
    AuthService(db).logout(token)
    return {"message": "Đã đăng xuất"}


@router.get("/me", summary="Xem thông tin tài khoản đang đăng nhập")
def me(user=Depends(get_current_user)):
    return user


@router.put("/me/password", summary="Đổi mật khẩu")
def change_password(body: PasswordChange, user=Depends(get_current_user), db=Depends(get_db)):
    users = UserModel(db)
    full_user = users.get_by_username_with_password(user["username"])

    if not AuthService.verify_password(body.old_password, full_user["password_hash"]):
        raise HTTPException(400, "Mật khẩu cũ không đúng")

    users.update_password(user["id"], AuthService.hash_password(body.new_password))
    TokenModel(db).delete_all_of_user(user["id"])  # bắt đăng nhập lại
    return {"message": "Đổi mật khẩu thành công, vui lòng đăng nhập lại"}
