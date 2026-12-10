# NomNom API

**Đề tài:** Xây dựng RESTful API quản lý và gợi ý công thức nấu ăn dựa trên nguyên liệu người dùng đang có.

- Ngôn ngữ: **Python 3.10+**
- Framework: **FastAPI** (tự sinh trang thử API tại `/docs`)
- Cơ sở dữ liệu: **SQLite** (8 bảng, có khóa chính / khóa ngoại)
- Mô hình: **MVC** (Model – View – Controller) + tầng Service
- Kiểm thử: **pytest** (24 test: unit test + integration test)

## Chạy dự án (Windows / PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Mở **http://127.0.0.1:8000/docs** để thử API.

Chạy kiểm thử:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

> Lệnh `scripts.seed` **xóa và tạo lại** database `data/nomnom.db` với dữ liệu mẫu. Nhớ tắt server trước khi chạy.

## Tài khoản demo

| Quyền | Tên đăng nhập | Mật khẩu | Được làm gì |
|---|---|---|---|
| Admin | `admin` | `admin123` | Mọi chức năng: quản lý người dùng, danh mục, nguyên liệu, công thức, xem thống kê |
| User | `user` | `user123` | Xem / tìm món, gợi ý món, lưu món yêu thích, đánh giá món |

Trên trang `/docs`, bấm nút **Authorize** (góc phải) → nhập username + password → **Authorize**. Các API có ổ khóa sẽ tự gửi kèm token.

## Cấu trúc thư mục

```
nomnom-python-api/
├── app/
│   ├── main.py              # Khởi động ứng dụng, gắn các controller
│   ├── database.py          # Kết nối SQLite, tạo bảng
│   ├── schemas.py           # View: định dạng dữ liệu vào (Pydantic)
│   ├── dependencies.py      # Kiểm tra đăng nhập, phân quyền
│   ├── utils.py             # Hàm dùng chung (chuẩn hóa tên)
│   ├── models/              # Model: làm việc với database (mỗi bảng 1 lớp)
│   ├── controllers/         # Controller: các API
│   └── services/            # Nghiệp vụ: mật khẩu, lưu công thức, thuật toán gợi ý
├── sql/schema.sql           # Thiết kế 8 bảng
├── scripts/
│   ├── seed.py              # Nạp dữ liệu mẫu
│   └── sample_data.json     # 24 món, 33 nguyên liệu, 6 danh mục, 2 tài khoản
├── tests/                   # Kiểm thử bằng pytest
└── docs/                    # Ghi chú cho báo cáo
```

## Cơ sở dữ liệu (8 bảng)

| Bảng | Ý nghĩa |
|---|---|
| `users` | Người dùng, quyền `admin` / `user`, mật khẩu được băm |
| `tokens` | Token đăng nhập |
| `categories` | Danh mục món (món xào, món canh, ...) |
| `ingredients` | Nguyên liệu, có loại: đạm, tinh bột, rau củ, trái cây, gia vị, khác |
| `recipes` | Công thức: thời gian, khẩu phần, độ khó, vùng miền, danh mục |
| `recipe_ingredients` | Nguyên liệu của từng món + định lượng (quan hệ nhiều – nhiều) |
| `favorites` | Món yêu thích của người dùng |
| `reviews` | Đánh giá 1–5 sao, mỗi người 1 lần / món |

## Danh sách API (36 API)

🔒 = cần đăng nhập, 👑 = chỉ admin

| Nhóm | Method | Endpoint | Ý nghĩa |
|---|---|---|---|
| Hệ thống | GET | `/` | Giới thiệu |
| | GET | `/health` | Kiểm tra server |
| Đăng nhập | POST | `/auth/register` | Đăng ký (quyền user) |
| | POST | `/auth/login` | Đăng nhập, nhận token |
| | POST | `/auth/logout` 🔒 | Đăng xuất |
| | GET | `/auth/me` 🔒 | Thông tin tài khoản |
| | PUT | `/auth/me/password` 🔒 | Đổi mật khẩu |
| Người dùng | GET | `/users` 👑 | Danh sách người dùng |
| | GET | `/users/{id}` 👑 | Xem 1 người dùng |
| | PUT | `/users/{id}/role` 👑 | Đổi quyền |
| | DELETE | `/users/{id}` 👑 | Xóa người dùng |
| Danh mục | GET | `/categories` | Danh sách (kèm số món) |
| | GET | `/categories/{id}` | Xem 1 danh mục |
| | POST | `/categories` 👑 | Thêm |
| | PUT | `/categories/{id}` 👑 | Sửa |
| | DELETE | `/categories/{id}` 👑 | Xóa |
| Nguyên liệu | GET | `/ingredients?type=&search=` | Danh sách, lọc theo loại |
| | GET | `/ingredients/{id}` | Xem 1 nguyên liệu |
| | POST | `/ingredients` 👑 | Thêm |
| | PUT | `/ingredients/{id}` 👑 | Sửa |
| | DELETE | `/ingredients/{id}` 👑 | Xóa (chặn nếu đang dùng) |
| Công thức | GET | `/recipes` | Tìm kiếm, lọc (danh mục, vùng miền, độ khó, thời gian, nguyên liệu), sắp xếp, phân trang |
| | GET | `/recipes/{id}` | Chi tiết món |
| | POST | `/recipes` 👑 | Thêm món |
| | PUT | `/recipes/{id}` 👑 | Sửa món |
| | DELETE | `/recipes/{id}` 👑 | Xóa món |
| Yêu thích | GET | `/favorites` 🔒 | Món yêu thích của tôi |
| | POST | `/favorites/{recipe_id}` 🔒 | Thêm vào yêu thích |
| | DELETE | `/favorites/{recipe_id}` 🔒 | Bỏ yêu thích |
| Đánh giá | GET | `/recipes/{id}/reviews` | Xem đánh giá của món |
| | POST | `/recipes/{id}/reviews` 🔒 | Đánh giá món |
| | PUT | `/reviews/{id}` 🔒 | Sửa đánh giá của mình |
| | DELETE | `/reviews/{id}` 🔒 | Xóa (của mình, hoặc admin) |
| Gợi ý món | POST | `/recommendations` | Gợi ý món theo nguyên liệu đang có (có bộ lọc) |
| | POST | `/recommendations/check/{id}` | Kiểm tra 1 món còn thiếu gì |
| Thống kê | GET | `/stats` 👑 | Tổng số lượng, món đánh giá cao, món được yêu thích |

## Thuật toán gợi ý món

Gửi lên danh sách nguyên liệu đang có, ví dụ:

```json
{"ingredients": ["bò", "cà rốt", "khoai tây", "hành tây"], "max_time": 120, "only_can_cook": false}
```

1. **Trọng số:** nguyên liệu chính = 1 điểm, gia vị = 0.3 điểm (vì gia vị nhà nào cũng thường có sẵn).
2. **Điểm phù hợp** = tổng trọng số nguyên liệu đã có / tổng trọng số của món × 100%.
3. **So khớp theo từ:** gõ `bò` vẫn khớp `thịt bò`, nhưng `gà` không khớp `gạo`.
4. Món **đủ nguyên liệu chính** (chỉ thiếu gia vị) được đánh dấu `can_cook = true`.
5. **Sắp xếp:** món nấu được → điểm cao → thiếu ít nguyên liệu → đánh giá cao.
6. Kết quả trả về: % phù hợp, nguyên liệu đã có, nguyên liệu chính còn thiếu, gia vị còn thiếu.

Có thể lọc thêm theo `category_id`, `region`, `max_time`, `only_can_cook`.

## Bảo mật

- Mật khẩu băm bằng **PBKDF2-SHA256** có muối (thư viện `hashlib`), không lưu mật khẩu gốc.
- Đăng nhập bằng **token** (chuẩn OAuth2 Bearer), đăng xuất thì token bị xóa.
- Phân quyền: lỗi **401** khi chưa đăng nhập, **403** khi không đủ quyền.
- Mọi câu SQL dùng tham số `?` để chống **SQL Injection**.
- Dữ liệu vào được kiểm tra bằng **Pydantic** (lỗi **422**), trùng dữ liệu trả lỗi **409**, không tìm thấy trả lỗi **404**.

Đây là bản chạy trên máy (local) để demo, chưa triển khai lên Internet.
