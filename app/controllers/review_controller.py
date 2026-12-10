"""API sửa / xóa đánh giá.

(Xem và thêm đánh giá nằm trong recipe_controller: /recipes/{id}/reviews)
"""
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.dependencies import get_current_user
from app.models.review_model import ReviewModel
from app.schemas import ReviewWrite

router = APIRouter(prefix="/reviews", tags=["7. Đánh giá"])


def find_own_review(reviews, review_id, user):
    """Tìm đánh giá và kiểm tra quyền: chủ đánh giá hoặc admin mới được sửa / xóa."""
    review = reviews.get_by_id(review_id)
    if review is None:
        raise HTTPException(404, "Không tìm thấy đánh giá")
    if review["user_id"] != user["id"] and user["role"] != "admin":
        raise HTTPException(403, "Bạn chỉ được sửa / xóa đánh giá của mình")
    return review


@router.put("/{review_id}", summary="Sửa đánh giá của mình")
def update_review(review_id: int, body: ReviewWrite,
                  user=Depends(get_current_user), db=Depends(get_db)):
    reviews = ReviewModel(db)
    find_own_review(reviews, review_id, user)
    return reviews.update(review_id, body.rating, body.comment.strip())


@router.delete("/{review_id}", summary="Xóa đánh giá (của mình, hoặc admin xóa bất kỳ)")
def delete_review(review_id: int, user=Depends(get_current_user), db=Depends(get_db)):
    reviews = ReviewModel(db)
    find_own_review(reviews, review_id, user)
    reviews.delete(review_id)
    return {"message": "Đã xóa đánh giá", "id": review_id}
