"""Kết nối SQLite và tạo bảng.

Mọi câu SQL trong dự án đều dùng dấu ? để truyền tham số
(tránh lỗi bảo mật SQL Injection).
"""
import os
import sqlite3
from pathlib import Path

from app.utils import normalize_name

# Thư mục gốc của dự án (thư mục chứa app/, sql/, scripts/ ...)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# File database mặc định: data/nomnom.db
# Có thể đổi bằng biến môi trường NOMNOM_DB_PATH (dùng khi chạy test)
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "nomnom.db"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"


def get_db_path():
    """Trả về đường dẫn file database đang dùng."""
    return Path(os.getenv("NOMNOM_DB_PATH", str(DEFAULT_DB_PATH)))


def connect_db(db_path=None):
    """Mở kết nối tới file SQLite."""
    if db_path is None:
        db_path = get_db_path()
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row             # lấy dữ liệu theo tên cột: row["name"]
    conn.execute("PRAGMA foreign_keys = ON")   # bật kiểm tra khóa ngoại

    # Thêm hàm vn_lower() để SQL chuyển chữ có dấu về chữ thường đúng
    # (hàm lower() có sẵn của SQLite không xử lý được "Ở" -> "ở")
    conn.create_function("vn_lower", 1, normalize_name)
    return conn


def init_db(db_path=None):
    """Tạo các bảng nếu chưa có (đọc từ file sql/schema.sql)."""
    conn = connect_db(db_path)
    try:
        sql = SCHEMA_PATH.read_text(encoding="utf-8")
        conn.executescript(sql)
        conn.commit()
    finally:
        conn.close()


def get_db():
    """Dùng cho FastAPI: mỗi request mở 1 kết nối, xong thì đóng."""
    conn = connect_db()
    try:
        yield conn
    finally:
        conn.close()
