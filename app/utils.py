"""Các hàm nhỏ dùng chung cho nhiều file."""


def normalize_name(text):
    """Chuẩn hóa tên: bỏ khoảng trắng thừa và chuyển về chữ thường.

    Vẫn giữ nguyên dấu tiếng Việt.
    Ví dụ: "  Thịt   BÒ " -> "thịt bò"
    """
    if text is None:
        return ""
    return " ".join(text.strip().lower().split())


def clean_text(text):
    """Bỏ khoảng trắng thừa nhưng giữ nguyên chữ hoa/thường.

    Ví dụ: "  Bò  hầm " -> "Bò hầm"
    """
    if text is None:
        return ""
    return " ".join(text.strip().split())
