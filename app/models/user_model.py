"""Model cho bảng users và tokens."""
import secrets

from app.models.base_model import BaseModel

# Các cột được phép trả ra ngoài (KHÔNG có password_hash)
USER_COLUMNS = "id, username, full_name, role, created_at"


class UserModel(BaseModel):
    def get_all(self):
        return self.fetch_all(f"SELECT {USER_COLUMNS} FROM users ORDER BY id")

    def get_by_id(self, user_id):
        return self.fetch_one(f"SELECT {USER_COLUMNS} FROM users WHERE id = ?", (user_id,))

    def get_by_username_with_password(self, username):
        """Lấy cả password_hash, chỉ dùng lúc đăng nhập."""
        return self.fetch_one("SELECT * FROM users WHERE username = ?", (username,))

    def username_exists(self, username):
        return self.fetch_one("SELECT id FROM users WHERE username = ?", (username,)) is not None

    def create(self, username, password_hash, full_name="", role="user"):
        cursor = self.execute(
            "INSERT INTO users(username, password_hash, full_name, role) VALUES (?, ?, ?, ?)",
            (username, password_hash, full_name, role),
        )
        return self.get_by_id(cursor.lastrowid)

    def update_role(self, user_id, role):
        self.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
        return self.get_by_id(user_id)

    def update_password(self, user_id, password_hash):
        self.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))

    def delete(self, user_id):
        self.execute("DELETE FROM users WHERE id = ?", (user_id,))

    def count_admins(self):
        row = self.fetch_one("SELECT COUNT(*) AS total FROM users WHERE role = 'admin'")
        return row["total"]


class TokenModel(BaseModel):
    def create(self, user_id):
        """Tạo token ngẫu nhiên (chuỗi 64 ký tự) cho người dùng."""
        token = secrets.token_hex(32)
        self.execute("INSERT INTO tokens(token, user_id) VALUES (?, ?)", (token, user_id))
        return token

    def get_user_id(self, token):
        row = self.fetch_one("SELECT user_id FROM tokens WHERE token = ?", (token,))
        if row is None:
            return None
        return row["user_id"]

    def delete(self, token):
        self.execute("DELETE FROM tokens WHERE token = ?", (token,))

    def delete_all_of_user(self, user_id):
        """Đăng xuất khỏi mọi thiết bị (dùng khi đổi mật khẩu)."""
        self.execute("DELETE FROM tokens WHERE user_id = ?", (user_id,))
