"""Khai báo dữ liệu đầu vào (JSON gửi lên) bằng Pydantic.

Pydantic tự kiểm tra kiểu dữ liệu và độ dài.
Nếu dữ liệu sai, FastAPI tự trả về lỗi 422.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field

# Các giá trị cho phép (giống phần CHECK trong sql/schema.sql)
Role = Literal["admin", "user"]
IngredientType = Literal["đạm", "tinh bột", "rau củ", "trái cây", "gia vị", "khác"]
Difficulty = Literal["dễ", "trung bình", "khó"]
Region = Literal["bắc", "trung", "nam", "khác"]


# ---------- Người dùng ----------
class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=30, examples=["thanhthu"])
    password: str = Field(min_length=6, max_length=50, examples=["matkhau123"])
    full_name: str = Field(default="", max_length=100, examples=["Võ Thanh Thư"])


class PasswordChange(BaseModel):
    old_password: str = Field(min_length=1)
    new_password: str = Field(min_length=6, max_length=50)


class RoleUpdate(BaseModel):
    role: Role


# ---------- Danh mục ----------
class CategoryWrite(BaseModel):
    name: str = Field(min_length=1, max_length=50, examples=["Món chay"])
    description: str = Field(default="", max_length=255)


# ---------- Nguyên liệu ----------
class IngredientWrite(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["nấm đông cô"])
    type: IngredientType = "khác"


# ---------- Công thức ----------
class RecipeIngredientIn(BaseModel):
    name: str = Field(min_length=1, max_length=100, examples=["thịt bò"])
    quantity: str = Field(default="", max_length=50, examples=["300g"])


class RecipeWrite(BaseModel):
    name: str = Field(min_length=1, max_length=120, examples=["Canh cà rốt"])
    description: str = Field(default="", max_length=500)
    instructions: str = Field(default="", max_length=5000)
    cooking_time: int = Field(default=0, ge=0, le=1440, description="Số phút")
    servings: int = Field(default=1, ge=1, le=50, description="Số người ăn")
    difficulty: Difficulty = "dễ"
    region: Region = "khác"
    category_id: Optional[int] = None
    ingredients: list[RecipeIngredientIn] = Field(min_length=1)


# ---------- Đánh giá ----------
class ReviewWrite(BaseModel):
    rating: int = Field(ge=1, le=5, examples=[5])
    comment: str = Field(default="", max_length=500, examples=["Món rất ngon"])


# ---------- Gợi ý món ----------
class RecommendRequest(BaseModel):
    ingredients: list[str] = Field(min_length=1, examples=[["thịt bò", "cà rốt", "khoai tây"]])
    category_id: Optional[int] = None
    region: Optional[Region] = None
    max_time: Optional[int] = Field(default=None, ge=1, description="Thời gian nấu tối đa (phút)")
    only_can_cook: bool = Field(default=False, description="Chỉ lấy món đã đủ nguyên liệu chính")
