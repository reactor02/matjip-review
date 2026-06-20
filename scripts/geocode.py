"""음식점 주소 -> 위도/경도 정밀 보정 스크립트.

카카오 로컬 REST API(주소 검색)를 호출해 DB의 lat/lng 를 갱신한다.
시드의 좌표는 대략값이므로, 운영 전 한 번 돌려 정확한 좌표로 맞추는 용도.

사용법 (프로젝트 루트에서):
    # .env 에 KAKAO_REST_KEY 설정 후
    python -m scripts.geocode
"""
import sys

import httpx

from app import models
from app.config import settings
from app.database import SessionLocal

KAKAO_URL = "https://dapi.kakao.com/v2/local/search/address.json"


def geocode(address: str, key: str):
    resp = httpx.get(
        KAKAO_URL,
        params={"query": address},
        headers={"Authorization": f"KakaoAK {key}"},
        timeout=10,
    )
    resp.raise_for_status()
    docs = resp.json().get("documents", [])
    if not docs:
        return None
    d = docs[0]
    return float(d["y"]), float(d["x"])  # (위도, 경도)


def main():
    key = settings.kakao_rest_key
    if not key:
        print("KAKAO_REST_KEY 가 설정되지 않았습니다. .env 에 키를 넣어주세요.")
        sys.exit(1)

    db = SessionLocal()
    try:
        for r in db.query(models.Restaurant).all():
            address = r.road_address or r.address
            result = geocode(address, key)
            if result:
                r.latitude, r.longitude = result
                print(f"OK  {r.name}: {result}")
            else:
                print(f"--  {r.name}: 좌표 못 찾음 ({address})")
        db.commit()
        print("완료. DB 좌표를 갱신했습니다.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
