"""Thuật toán gợi ý món ăn theo nguyên liệu người dùng đang có.

Ý tưởng:
1. Mỗi nguyên liệu của món có một "trọng số":
   - nguyên liệu chính (đạm, rau củ, tinh bột, ...) = 1 điểm
   - gia vị (muối, tỏi, nước mắm, ...)           = 0.3 điểm
   vì gia vị nhà nào cũng thường có sẵn, không quan trọng bằng nguyên liệu chính.
2. Điểm phù hợp = tổng trọng số nguyên liệu đã có / tổng trọng số của món x 100%.
3. So khớp theo TỪ: người dùng gõ "bò" vẫn khớp với "thịt bò".
4. Món đủ nguyên liệu chính (chỉ thiếu gia vị) được xem là "nấu được" (can_cook).
5. Sắp xếp: món nấu được trước -> điểm cao trước -> thiếu ít nguyên liệu chính trước
   -> đánh giá cao trước.
"""
from app.utils import normalize_name

MAIN_WEIGHT = 1.0
SPICE_WEIGHT = 0.3


class Recommender:
    def __init__(self, available_ingredients):
        # Chuẩn hóa và bỏ tên trùng, bỏ tên rỗng
        self.available = []
        for name in available_ingredients:
            name = normalize_name(name)
            if name and name not in self.available:
                self.available.append(name)

    @staticmethod
    def get_weight(ingredient_type):
        if ingredient_type == "gia vị":
            return SPICE_WEIGHT
        return MAIN_WEIGHT

    @staticmethod
    def is_match(user_name, recipe_name):
        """Hai tên khớp nhau nếu giống hệt, hoặc mọi từ của tên này đều nằm trong tên kia.

        Ví dụ: "bò" khớp "thịt bò";  "thịt bò" khớp "thịt bò";
               "gà" KHÔNG khớp "gạo" (vì khác từ).
        """
        if user_name == recipe_name:
            return True
        user_words = set(user_name.split())
        recipe_words = set(recipe_name.split())
        return user_words.issubset(recipe_words) or recipe_words.issubset(user_words)

    def user_has(self, recipe_ingredient_name):
        for name in self.available:
            if self.is_match(name, recipe_ingredient_name):
                return True
        return False

    def score_recipe(self, recipe):
        """Tính điểm cho 1 món. Trả về dict kết quả, hoặc None nếu không khớp nguyên liệu chính nào."""
        total_weight = 0
        matched_weight = 0
        matched = []
        missing_main = []
        missing_spices = []
        matched_main_count = 0

        for ingredient in recipe["ingredients"]:
            name = normalize_name(ingredient["name"])
            weight = self.get_weight(ingredient["type"])
            total_weight += weight

            if self.user_has(name):
                matched_weight += weight
                matched.append(name)
                if ingredient["type"] != "gia vị":
                    matched_main_count += 1
            elif ingredient["type"] == "gia vị":
                missing_spices.append(name)
            else:
                missing_main.append(name)

        # Không có nguyên liệu chính nào khớp thì không gợi ý món này
        if total_weight == 0 or matched_main_count == 0:
            return None

        return {
            "id": recipe["id"],
            "name": recipe["name"],
            "category_name": recipe.get("category_name"),
            "cooking_time": recipe["cooking_time"],
            "difficulty": recipe["difficulty"],
            "avg_rating": recipe.get("avg_rating"),
            "match_percentage": round(matched_weight / total_weight * 100, 1),
            "matched_ingredients": sorted(matched),
            "missing_main_ingredients": sorted(missing_main),
            "missing_spices": sorted(missing_spices),
            "can_cook": len(missing_main) == 0,  # đủ nguyên liệu chính là nấu được
        }

    def recommend(self, recipes, only_can_cook=False):
        results = []
        for recipe in recipes:
            result = self.score_recipe(recipe)
            if result is None:
                continue
            if only_can_cook and not result["can_cook"]:
                continue
            results.append(result)

        # Sắp xếp theo nhiều tiêu chí (dấu - để sắp giảm dần):
        # món nấu được ngay lên đầu -> điểm cao -> thiếu ít -> đánh giá cao -> tên
        results.sort(key=lambda r: (
            not r["can_cook"],
            -r["match_percentage"],
            len(r["missing_main_ingredients"]),
            -(r["avg_rating"] or 0),
            r["name"],
        ))
        return results
