"""DB 접근 로직을 한곳에 모음. 라우터는 이 함수들만 호출한다(관심사 분리)."""
from sqlalchemy.orm import Session

from . import models, schemas


def list_restaurants(db: Session) -> list[models.Restaurant]:
    return db.query(models.Restaurant).order_by(models.Restaurant.id).all()


def get_restaurant(db: Session, restaurant_id: int) -> models.Restaurant | None:
    return (
        db.query(models.Restaurant)
        .filter(models.Restaurant.id == restaurant_id)
        .first()
    )


def list_reviews(db: Session, restaurant_id: int) -> list[models.Review]:
    return (
        db.query(models.Review)
        .filter(models.Review.restaurant_id == restaurant_id)
        .order_by(models.Review.created_at.desc())
        .all()
    )


def create_review(
    db: Session, restaurant_id: int, review: schemas.ReviewCreate
) -> models.Review:
    db_review = models.Review(
        restaurant_id=restaurant_id,
        author=review.author or "익명",
        rating=review.rating,
        content=review.content,
    )
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review
