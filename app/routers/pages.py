"""HTML 페이지 라우터 (서버사이드 렌더링, Jinja2)."""
import json
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from .. import crud, schemas
from ..config import settings
from ..database import get_db

router = APIRouter()
templates = Jinja2Templates(
    directory=Path(__file__).resolve().parent.parent / "templates"
)


def _markers_json(restaurants) -> str:
    """지도 JS 가 쓸 마커 데이터를 JSON 문자열로."""
    data = [
        {
            "id": r.id,
            "name": r.name,
            "lat": r.latitude,
            "lng": r.longitude,
            "address": r.road_address or r.address,
            "category": r.category,
        }
        for r in restaurants
    ]
    return json.dumps(data, ensure_ascii=False)


@router.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    restaurants = crud.list_restaurants(db)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "app_name": settings.app_name,
            "restaurants": restaurants,
            "markers_json": _markers_json(restaurants),
            "kakao_js_key": settings.kakao_js_key,
        },
    )


@router.get("/restaurants/{restaurant_id}", response_class=HTMLResponse)
def detail(restaurant_id: int, request: Request, db: Session = Depends(get_db)):
    restaurant = crud.get_restaurant(db, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="음식점을 찾을 수 없습니다.")
    reviews = crud.list_reviews(db, restaurant_id)
    return templates.TemplateResponse(
        request,
        "detail.html",
        {
            "app_name": settings.app_name,
            "r": restaurant,
            "reviews": reviews,
            "kakao_js_key": settings.kakao_js_key,
        },
    )


@router.post("/restaurants/{restaurant_id}/reviews")
def add_review_form(
    restaurant_id: int,
    author: str = Form("익명"),
    rating: int = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db),
):
    """HTML 폼에서 리뷰 작성 → 상세 페이지로 리다이렉트(PRG 패턴)."""
    if not crud.get_restaurant(db, restaurant_id):
        raise HTTPException(status_code=404, detail="음식점을 찾을 수 없습니다.")
    review = schemas.ReviewCreate(
        author=author or "익명", rating=rating, content=content
    )
    crud.create_review(db, restaurant_id, review)
    return RedirectResponse(url=f"/restaurants/{restaurant_id}", status_code=303)
