"""테스트용 음식점 4곳 시드 데이터.

선정 기준(왜 이 4곳인가)은 docs/decisions/0005 참고. 요약:
서울 시내 + 카테고리 다양성 + 좌표가 명확한 유명 노포 위주로 무작위 선정.
좌표(lat/lng)는 대략값이며, scripts/geocode.py 로 카카오 REST API를 써서
정밀 보정할 수 있다(KAKAO_REST_KEY 필요).
"""
from sqlalchemy.orm import Session

from . import models

SEED_RESTAURANTS = [
    {
        "name": "토속촌 삼계탕",
        "category": "한식 · 삼계탕",
        "address": "서울 종로구 체부동 85-1",
        "road_address": "서울 종로구 자하문로5길 5",
        "phone": "02-737-7444",
        "latitude": 37.57726,
        "longitude": 126.97069,
        "description": "경복궁 서촌의 대표 삼계탕 노포. 진한 국물로 유명.",
        "reviews": [
            {"author": "미식가K", "rating": 5, "content": "국물이 진하고 닭이 부드러워요. 줄 서서 먹을 가치 있음."},
            {"author": "관광객", "rating": 4, "content": "외국인에게도 인기. 점심시간엔 웨이팅 각오하세요."},
        ],
    },
    {
        "name": "우래옥",
        "category": "한식 · 평양냉면",
        "address": "서울 중구 주교동 118-1",
        "road_address": "서울 중구 창경궁로 62-29",
        "phone": "02-2265-0151",
        "latitude": 37.57028,
        "longitude": 126.99913,
        "description": "70년 넘은 평양냉면 노포. 슴슴한 육수가 시그니처.",
        "reviews": [
            {"author": "냉면덕후", "rating": 5, "content": "평냉 입문이라면 여기. 불고기도 곁들이면 완벽."},
        ],
    },
    {
        "name": "을밀대",
        "category": "한식 · 평양냉면",
        "address": "서울 마포구 염리동 147-65",
        "road_address": "서울 마포구 숭문길 24",
        "phone": "02-717-1922",
        "latitude": 37.54360,
        "longitude": 126.94790,
        "description": "살얼음 동치미 육수가 인상적인 마포 평양냉면 명가.",
        "reviews": [
            {"author": "여름냉면", "rating": 4, "content": "살얼음 육수가 시원하고 좋아요. 면이 좀 더 쫄깃하면 5점."},
        ],
    },
    {
        "name": "광장시장 순희네빈대떡",
        "category": "분식 · 빈대떡",
        "address": "서울 종로구 예지동 6-1",
        "road_address": "서울 종로구 창경궁로 88",
        "phone": "02-2272-3069",
        "latitude": 37.57007,
        "longitude": 126.99977,
        "description": "광장시장 명물 녹두빈대떡. 막걸리와 환상 궁합.",
        "reviews": [
            {"author": "전부침", "rating": 5, "content": "갓 부친 녹두전이 바삭하고 고소해요. 막걸리 필수!"},
            {"author": "시장투어", "rating": 3, "content": "맛은 좋은데 항상 붐벼서 자리 잡기가 힘드네요."},
        ],
    },
]


def seed_if_empty(db: Session) -> int:
    """음식점 테이블이 비어있을 때만 시드한다. 반환값=생성된 음식점 수."""
    if db.query(models.Restaurant).count() > 0:
        return 0

    created = 0
    for item in SEED_RESTAURANTS:
        reviews = item.pop("reviews", [])
        restaurant = models.Restaurant(**item)
        for rv in reviews:
            restaurant.reviews.append(models.Review(**rv))
        db.add(restaurant)
        created += 1
    db.commit()
    return created
