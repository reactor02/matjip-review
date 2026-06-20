"""DB 테이블 모델. 음식점(Restaurant)과 리뷰(Review)는 1:N 관계."""
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import relationship

from .database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(60), default="")
    address = Column(String(255), nullable=False)          # 지번 주소
    road_address = Column(String(255), default="")          # 도로명 주소
    phone = Column(String(40), default="")
    latitude = Column(Float, nullable=True)                 # 위도 (지도 마커)
    longitude = Column(Float, nullable=True)                # 경도
    description = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    reviews = relationship(
        "Review", back_populates="restaurant", cascade="all, delete-orphan"
    )

    @property
    def avg_rating(self):
        if not self.reviews:
            return None
        return round(sum(r.rating for r in self.reviews) / len(self.reviews), 1)

    @property
    def review_count(self):
        return len(self.reviews)


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    restaurant_id = Column(
        Integer, ForeignKey("restaurants.id", ondelete="CASCADE"), nullable=False
    )
    author = Column(String(80), default="익명")
    rating = Column(Integer, nullable=False)                # 1~5
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    restaurant = relationship("Restaurant", back_populates="reviews")
