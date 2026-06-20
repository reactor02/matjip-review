"""JSON REST API 라우터. FastAPI 가 /docs 에 자동 문서화한다."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..database import get_db

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/restaurants", response_model=list[schemas.RestaurantOut])
def api_list_restaurants(db: Session = Depends(get_db)):
    return crud.list_restaurants(db)


@router.get("/restaurants/{restaurant_id}", response_model=schemas.RestaurantOut)
def api_get_restaurant(restaurant_id: int, db: Session = Depends(get_db)):
    restaurant = crud.get_restaurant(db, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="음식점을 찾을 수 없습니다.")
    return restaurant


@router.get(
    "/restaurants/{restaurant_id}/reviews",
    response_model=list[schemas.ReviewOut],
)
def api_list_reviews(restaurant_id: int, db: Session = Depends(get_db)):
    if not crud.get_restaurant(db, restaurant_id):
        raise HTTPException(status_code=404, detail="음식점을 찾을 수 없습니다.")
    return crud.list_reviews(db, restaurant_id)


@router.post(
    "/restaurants/{restaurant_id}/reviews",
    response_model=schemas.ReviewOut,
    status_code=201,
)
def api_create_review(
    restaurant_id: int,
    review: schemas.ReviewCreate,
    db: Session = Depends(get_db),
):
    if not crud.get_restaurant(db, restaurant_id):
        raise HTTPException(status_code=404, detail="음식점을 찾을 수 없습니다.")
    return crud.create_review(db, restaurant_id, review)
