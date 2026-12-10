# BẮT ĐẦU Ở ĐÂY – NomNom Python API

## Mục tiêu bản đầu

Có Backend Python chạy trên máy, lưu công thức bằng SQL và gợi ý món theo nguyên liệu. **Không cần giao diện.**

## 1. Chuẩn bị

- Cài Python 3.10 trở lên và VS Code.
- Giải nén file ZIP, vào VS Code → **File → Open Folder** → chọn thư mục `nomnom-python-api`.
- Mở **Terminal → New Terminal** (PowerShell).

## 2. Chạy lần đầu

Gõ lần lượt (đang ở thư mục gốc dự án):

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Sau đó mở **http://127.0.0.1:8000/docs**.

Nếu PowerShell báo lỗi `py`, thử thay bằng `python` ở dòng tạo môi trường. Nếu máy chưa cài Python, cài Python rồi chạy lại.

## 3. Thử các API

Trong `/docs`:

1. Mở `GET /recipes`, chọn **Try it out → Execute**: xem công thức mẫu.
2. Mở `POST /recommendations`, gửi:

```json
{"ingredients": ["thịt bò", "cà rốt", "khoai tây"]}
```

3. Xem tỷ lệ phù hợp và nguyên liệu còn thiếu.
4. Thử `POST /recipes` để thêm công thức; `PUT` sửa; `DELETE` xóa.

## 4. Kiểm thử

Mở Terminal khác (hoặc dừng server bằng Ctrl+C) rồi chạy:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## 5. Lưu code lên GitHub

- Tạo repository **Private** tên `nomnom-python-api` trên GitHub.
- Trong VS Code mở Source Control, khởi tạo Git repository, commit sau khi chạy thành công.
- Chọn **Publish Branch** hoặc nối remote theo hướng dẫn GitHub để push lên repository riêng.
- **Không đưa `.venv`, `.env`, `data/*.db` lên GitHub**; chúng đã nằm trong `.gitignore`.

## 6. Phần chưa làm

Đây mới là **MVP**: chưa có đăng nhập/phân quyền, chưa deploy public, chưa có thuật toán gợi ý theo định lượng, chưa có báo cáo chính thức. Xem `docs/PHAM_VI.md`.

**Ưu tiên hiện tại:** chạy API và kiểm thử thành công; học chi tiết code sau.
