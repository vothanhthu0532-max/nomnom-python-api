"""API gợi ý món ăn theo nguyên liệu đang có (chức năng chính của NomNom)."""
from fastapi import APIRouter, Depends, HTTPException, Query

from app.database import get_db
from app.models.recipe_model import RecipeModel
from app.schemas import RecommendRequest
from app.services.recommender import Recommender

router = APIRouter(prefix="/recommendations", tags=["8. Gợi ý món"])


def make_recommender(ingredients):
    recommender = Recommender(ingredients)
    if not recommender.available:
        raise HTTPException(422, "Danh sách nguyên liệu không được để trống")
    return recommender


@router.post("", summary="Gợi ý món theo nguyên liệu đang có")
def recommend(body: RecommendRequest, limit: int = Query(10, ge=1, le=100), db=Depends(get_db)):
    recommender = make_recommender(body.ingredients)

    # Lấy các món theo bộ lọc rồi đưa vào thuật toán chấm điểm
    recipes = RecipeModel(db).get_all_with_ingredients(
        category_id=body.category_id, region=body.region, max_time=body.max_time,
    )
    results = recommender.recommend(recipes, only_can_cook=body.only_can_cook)

    return {
        "available_ingredients": recommender.available,
        "total_matches": len(results),
        "can_cook_count": len([r for r in results if r["can_cook"]]),
        "suggestions": results[:limit],
    }


@router.post("/check/{recipe_id}", summary="Kiểm tra 1 món: đã có gì, còn thiếu gì")
def check_recipe(recipe_id: int, body: RecommendRequest, db=Depends(get_db)):
    recipe = RecipeModel(db).get_by_id(recipe_id)
    if recipe is None:
        raise HTTPException(404, "Không tìm thấy công thức")

    recommender = make_recommender(body.ingredients)
    result = recommender.score_recipe(recipe)
    if result is None:
        # Không khớp nguyên liệu chính nào: vẫn trả về danh sách còn thiếu
        missing_main = [i["name"] for i in recipe["ingredients"] if i["type"] != "gia vị"]
        missing_spices = [i["name"] for i in recipe["ingredients"] if i["type"] == "gia vị"
                          and not recommender.user_has(i["name"])]
        result = {
            "id": recipe["id"],
            "name": recipe["name"],
            "match_percentage": 0,
            "matched_ingredients": [],
            "missing_main_ingredients": sorted(missing_main),
            "missing_spices": sorted(missing_spices),
            "can_cook": False,
        }
    return result
