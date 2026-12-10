# Ghi chú để viết báo cáo IE221

## Phụ lục tóm tắt kết quả (điền vào template)

| STT | Nội dung | Kết quả |
|---|---|---|
| 1 | Chủ đề | RESTful API Server (Backend API) |
| 2 | Giải pháp lập trình | MVC (Model – View – Controller) + tầng Service |
| 3 | Các loại user | Admin: `admin` / `admin123` — User: `user` / `user123` |
| 4 | Số lượng chức năng | 9 nhóm chức năng (xem bên dưới) |
| 5 | Chức năng hài lòng nhất | Gợi ý món theo nguyên liệu (có trọng số gia vị, so khớp theo từ) |
| 6 | Số lượng API | 36 |
| 7 | API hài lòng nhất | `POST /recommendations` |
| 8 | Cơ sở dữ liệu | SQLite, 8 bảng |
| 9 | Bảo mật | Băm mật khẩu PBKDF2, token Bearer, phân quyền 401/403, chống SQL Injection |
| 10 | Kiểm thử | Có: 24 test pytest (6 unit test + 18 integration test) |

## 9 nhóm chức năng

1. Đăng ký, đăng nhập, đăng xuất, đổi mật khẩu
2. Quản lý người dùng, phân quyền (admin)
3. Quản lý danh mục món
4. Quản lý nguyên liệu (có phân loại)
5. Quản lý công thức: tìm kiếm, lọc, sắp xếp, phân trang
6. Món yêu thích
7. Đánh giá món (1–5 sao)
8. Gợi ý món theo nguyên liệu + kiểm tra món còn thiếu gì
9. Thống kê (admin)

## Các lớp (để vẽ sơ đồ lớp)

- `BaseModel` (lớp cha): `fetch_one`, `fetch_all`, `execute`
  - kế thừa: `UserModel`, `TokenModel`, `CategoryModel`, `IngredientModel`, `RecipeModel`, `FavoriteModel`, `ReviewModel`
- `AuthService`: dùng `UserModel`, `TokenModel`
- `RecipeService`: dùng `RecipeModel`, `IngredientModel`, `CategoryModel`
- `Recommender`: thuật toán gợi ý (không phụ thuộc database)

## Tính minh bạch (đoạn 2 phần Giới thiệu)

Phải ghi rõ: phiên bản đầu (khung API cơ bản) được tạo với sự hỗ trợ của công cụ AI,
sau đó phát triển thêm: chia lại theo MVC, đăng nhập/phân quyền, 5 bảng mới,
thuật toán gợi ý có trọng số, thống kê, bộ kiểm thử.
