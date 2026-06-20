"""API/페이지 스모크 테스트. 격리를 위해 임시 SQLite 파일을 쓴다."""
import os
from pathlib import Path

# 앱 import 전에 환경을 고정 (config 가 import 시점에 읽기 때문)
os.environ["DATABASE_URL"] = "sqlite:///./test_tmp.db"
os.environ["SEED_ON_STARTUP"] = "true"
os.environ["KAKAO_JS_KEY"] = ""  # 지도 비활성 상태로 테스트
Path("test_tmp.db").unlink(missing_ok=True)

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    # with 블록 안에서 lifespan(테이블 생성 + 시드)이 실행된다
    with TestClient(app) as c:
        yield c


def test_healthz(client):
    assert client.get("/healthz").json() == {"status": "ok"}


def test_seeded_four_restaurants(client):
    res = client.get("/api/restaurants")
    assert res.status_code == 200
    assert len(res.json()) == 4


def test_index_page(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "맛집 목록" in res.text


def test_detail_page(client):
    res = client.get("/restaurants/1")
    assert res.status_code == 200
    assert res.text  # 음식점 이름 등 렌더링


def test_detail_404(client):
    assert client.get("/restaurants/9999").status_code == 404


def test_create_review_and_avg(client):
    payload = {"author": "테스터", "rating": 5, "content": "정말 맛있어요!"}
    res = client.post("/api/restaurants/1/reviews", json=payload)
    assert res.status_code == 201
    assert res.json()["rating"] == 5

    detail = client.get("/api/restaurants/1").json()
    assert detail["review_count"] >= 1
    assert detail["avg_rating"] is not None


def test_invalid_rating_rejected(client):
    res = client.post(
        "/api/restaurants/1/reviews", json={"rating": 9, "content": "별점 범위 밖"}
    )
    assert res.status_code == 422  # pydantic 검증 실패
