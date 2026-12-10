# BẮT ĐẦU Ở ĐÂY – NomNom API 2.0

## 1. Thay bản cũ bằng bản mới (trong thư mục đã nối GitHub)

1. **Tắt server** đang chạy (bấm Ctrl+C trong Terminal).
2. Mở thư mục `nomnom-python-api` cũ, **xóa hết mọi thứ, CHỪA LẠI** 2 thư mục:
   - `.git` (thư mục ẩn, giữ để còn nối với GitHub)
   - `.venv` (giữ để khỏi cài lại thư viện)
3. Chép toàn bộ nội dung bản mới vào thư mục đó.

## 2. Chạy

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m scripts.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Mở **http://127.0.0.1:8000/docs**.

## 3. Kiểm thử

Mở Terminal thứ 2:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Kết quả đúng: **24 passed**.

## 4. Thử nhanh trên /docs

1. Bấm **Authorize** (góc phải) → `admin` / `admin123` → **Authorize** → **Close**.
2. `GET /recipes` → **Try it out** → **Execute**: xem 24 món mẫu.
3. `POST /recommendations` → gửi:
   ```json
   {"ingredients": ["bò", "cà rốt", "khoai tây", "hành tây"]}
   ```
4. `GET /stats`: thống kê (chỉ admin).
5. Bấm **Authorize** → **Logout**, đăng nhập lại bằng `user` / `user123` rồi thử `GET /stats` → bị chặn **403**.

## 5. Lưu lên GitHub

VS Code → Source Control → ghi `Phien ban 2.0: MVC, dang nhap, phan quyen` → **Commit** → **Sync Changes**.
