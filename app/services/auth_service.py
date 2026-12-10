"""Xử lý mật khẩu và đăng nhập.

Mật khẩu KHÔNG lưu dạng chữ thường mà được băm (hash) bằng PBKDF2-SHA256
(có sẵn trong thư viện hashlib của Python, không cần cài thêm).
Chuỗi lưu trong database có dạng:  muối$mã_băm
"""
import hashlib
import secrets

from app.models.user_model import TokenModel, UserModel

HASH_ROUNDS = 100_000  # số vòng băm, càng nhiều càng khó dò mật khẩu


class AuthService:
    # ---------- Mật khẩu ----------
    @staticmethod
    def hash_password(password):
        salt = secrets.token_hex(16)  # chuỗi ngẫu nhiên, mỗi người 1 chuỗi khác nhau
        hashed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                     salt.encode("utf-8"), HASH_ROUNDS)
        return salt + "$" + hashed.hex()

    @staticmethod
    def verify_password(password, saved_hash):
        """So sánh mật khẩu người dùng nhập với chuỗi đã lưu."""
        try:
            salt, old_hash = saved_hash.split("$")
        except ValueError:
            return False
        new_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                       salt.encode("utf-8"), HASH_ROUNDS).hex()
        # compare_digest so sánh an toàn hơn dấu ==
        return secrets.compare_digest(new_hash, old_hash)

    # ---------- Đăng nhập / đăng xuất ----------
    def __init__(self, db):
        self.users = UserModel(db)
        self.tokens = TokenModel(db)

    def login(self, username, password):
        """Đúng tài khoản thì trả về token, sai thì trả về None."""
        user = self.users.get_by_username_with_password(username)
        if user is None:
            return None
        if not self.verify_password(password, user["password_hash"]):
            return None
        return self.tokens.create(user["id"])

    def get_user_by_token(self, token):
        user_id = self.tokens.get_user_id(token)
        if user_id is None:
            return None
        return self.users.get_by_id(user_id)

    def logout(self, token):
        self.tokens.delete(token)
