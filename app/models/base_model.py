"""Lớp cha cho tất cả các Model.

Model là tầng làm việc trực tiếp với database (chữ M trong MVC).
Các lớp con (UserModel, RecipeModel, ...) kế thừa lớp này.
"""


class BaseModel:
    def __init__(self, db):
        # db là kết nối sqlite3 được truyền vào từ Controller
        self.db = db

    def fetch_one(self, sql, params=()):
        """Chạy câu SELECT và lấy 1 dòng (dạng dict). Không có thì trả về None."""
        row = self.db.execute(sql, params).fetchone()
        if row is None:
            return None
        return dict(row)

    def fetch_all(self, sql, params=()):
        """Chạy câu SELECT và lấy tất cả các dòng (danh sách dict)."""
        rows = self.db.execute(sql, params).fetchall()
        return [dict(row) for row in rows]

    def execute(self, sql, params=()):
        """Chạy câu INSERT / UPDATE / DELETE rồi lưu lại (commit)."""
        cursor = self.db.execute(sql, params)
        self.db.commit()
        return cursor
