"""Điểm khởi động của NomNom API.

Chạy server:  python -m uvicorn app.main:app --reload
Trang thử API: http://127.0.0.1:8000/docs

Cấu trúc theo mô hình MVC:
    app/models/       -> Model: làm việc với database
    app/schemas.py    -> View: định dạng dữ liệu JSON vào / ra
    app/controllers/  -> Controller: các API
    app/services/     -> xử lý nghiệp vụ (mật khẩu, thuật toán gợi ý)
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.controllers import (
    auth_controller,
    category_controller,
    favorite_controller,
    ingredient_controller,
    recipe_controller,
    recommend_controller,
    review_controller,
    stats_controller,
    user_controller,
)
from app.database import init_db


@asynccontextmanager
async def lifespan(app):
    init_db()  # tạo bảng khi server khởi động (nếu chưa có)
    yield


app = FastAPI(
    title="NomNom Recipe API",
    description=(
        "RESTful API quản lý và gợi ý công thức nấu ăn theo nguyên liệu.\n\n"
        "**Tài khoản demo:** admin / admin123 (quản trị) — user / user123 (người dùng).\n\n"
        "Bấm nút **Authorize** ở góc phải để đăng nhập trước khi thử các API có ổ khóa."
    ),
    version="2.0.0",
    lifespan=lifespan,
)

# Cho phép trang web khác (frontend) gọi API này
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Gắn các Controller vào ứng dụng
app.include_router(auth_controller.router)
app.include_router(user_controller.router)
app.include_router(category_controller.router)
app.include_router(ingredient_controller.router)
app.include_router(recipe_controller.router)
app.include_router(favorite_controller.router)
app.include_router(review_controller.router)
app.include_router(recommend_controller.router)
app.include_router(stats_controller.router)


@app.get("/", tags=["0. Hệ thống"], summary="Giới thiệu")
def home():
    return {"message": "Chào mừng đến với NomNom API", "docs": "/docs"}


@app.get("/health", tags=["0. Hệ thống"], summary="Kiểm tra server")
def health():
    return {"status": "ok", "service": "nomnom-api"}
