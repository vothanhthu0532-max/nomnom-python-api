"""Model cho bảng categories."""
from app.models.base_model import BaseModel
from app.utils import normalize_name


class CategoryModel(BaseModel):
    def get_all(self):
        # Đếm luôn số món trong mỗi danh mục
        return self.fetch_all(
            """SELECT c.id, c.name, c.description, COUNT(r.id) AS recipe_count
               FROM categories c
               LEFT JOIN recipes r ON r.category_id = c.id
               GROUP BY c.id
               ORDER BY c.name"""
        )

    def get_by_id(self, category_id):
        return self.fetch_one("SELECT * FROM categories WHERE id = ?", (category_id,))

    def name_exists(self, name, except_id=None):
        """Kiểm tra trùng tên (không phân biệt hoa thường).

        except_id: bỏ qua chính danh mục đang sửa.
        So sánh bằng Python vì hàm lower() của SQLite không đổi được chữ có dấu
        (ví dụ "MÓN" chỉ thành "mÓn").
        """
        for category in self.fetch_all("SELECT id, name FROM categories"):
            if category["id"] == except_id:
                continue
            if normalize_name(category["name"]) == normalize_name(name):
                return True
        return False

    def create(self, name, description=""):
        cursor = self.execute(
            "INSERT INTO categories(name, description) VALUES (?, ?)", (name, description)
        )
        return self.get_by_id(cursor.lastrowid)

    def update(self, category_id, name, description=""):
        self.execute(
            "UPDATE categories SET name = ?, description = ? WHERE id = ?",
            (name, description, category_id),
        )
        return self.get_by_id(category_id)

    def delete(self, category_id):
        # Các món thuộc danh mục này sẽ có category_id = NULL (ON DELETE SET NULL)
        self.execute("DELETE FROM categories WHERE id = ?", (category_id,))
