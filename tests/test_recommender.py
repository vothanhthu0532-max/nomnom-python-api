"""Kiểm thử đơn vị (unit test) cho thuật toán gợi ý - không cần server, không cần database."""
from app.services.auth_service import AuthService
from app.services.recommender import Recommender
from app.utils import normalize_name

BO_HAM = {
    "id": 1, "name": "Bò hầm", "cooking_time": 90, "difficulty": "dễ", "avg_rating": 5,
    "ingredients": [
        {"name": "thịt bò", "type": "đạm"},
        {"name": "cà rốt", "type": "rau củ"},
        {"name": "khoai tây", "type": "tinh bột"},
        {"name": "muối", "type": "gia vị"},
    ],
}
CANH_RAU = {
    "id": 2, "name": "Canh rau muống", "cooking_time": 15, "difficulty": "dễ", "avg_rating": None,
    "ingredients": [
        {"name": "rau muống", "type": "rau củ"},
        {"name": "muối", "type": "gia vị"},
    ],
}


def test_normalize_name():
    assert normalize_name("  Thịt   BÒ ") == "thịt bò"
    assert normalize_name(None) == ""


def test_match_by_word():
    assert Recommender.is_match("bò", "thịt bò")
    assert Recommender.is_match("thịt bò", "thịt bò")
    assert not Recommender.is_match("gà", "gạo")


def test_spice_has_lower_weight():
    # Có đủ 3 nguyên liệu chính, chỉ thiếu muối -> điểm cao và nấu được
    result = Recommender(["thịt bò", "cà rốt", "khoai tây"]).score_recipe(BO_HAM)
    assert result["match_percentage"] == round(3 / 3.3 * 100, 1)
    assert result["missing_spices"] == ["muối"]
    assert result["missing_main_ingredients"] == []
    assert result["can_cook"] is True


def test_only_spices_is_not_suggested():
    # Chỉ có muối thì không gợi ý món nào
    assert Recommender(["muối"]).recommend([BO_HAM, CANH_RAU]) == []


def test_sort_and_filter_can_cook():
    recommender = Recommender(["bò", "rau muống"])
    results = recommender.recommend([BO_HAM, CANH_RAU])
    assert [r["name"] for r in results] == ["Canh rau muống", "Bò hầm"]  # món nấu được lên trước
    only = recommender.recommend([BO_HAM, CANH_RAU], only_can_cook=True)
    assert [r["name"] for r in only] == ["Canh rau muống"]


def test_password_hash():
    saved = AuthService.hash_password("matkhau123")
    assert saved != "matkhau123"                       # không lưu mật khẩu gốc
    assert AuthService.verify_password("matkhau123", saved)
    assert not AuthService.verify_password("sai", saved)
