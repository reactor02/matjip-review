"""API 입출력 스키마(Pydantic). DB 모델과 분리해 검증/직렬화를 담당."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ReviewCreate(BaseModel):
    author: str = Field(default="익명", max_length=80)
    rating: int = Field(ge=1, le=5)                          # 별점 1~5 강제
    content: str = Field(min_length=1, max_length=2000)


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    restaurant_id: int
    author: str
    rating: int
    content: str
    created_at: datetime


class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: str
    address: str
    road_address: str
    phone: str
    latitude: float | None = None
    longitude: float | None = None
    description: str
    avg_rating: float | None = None
    review_count: int = 0
