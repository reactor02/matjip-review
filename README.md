# 맛집 리뷰 (Matjip Review)

음식점을 **지도(카카오맵)와 함께 보고, 별점 리뷰를 남기는** 사이트.
FastAPI + SQLAlchemy(SQLite/PostgreSQL) + 카카오맵, Docker로 네이버 클라우드(NCP) 배포.

> 기획→개발→배포의 **모든 결정 근거**는 [`docs/`](docs/README.md) 의 ADR 보고서에 있습니다.
> 다음에 비슷한 작업을 시킬 때 **어떻게 명령하면 되는지**는
> [`docs/HOW_TO_PROMPT.md`](docs/HOW_TO_PROMPT.md) 참고.

## 빠른 시작 (로컬)

```bash
# 1) 가상환경 + 의존성
python -m venv .venv
.venv\Scripts\activate          # (Windows)  /  source .venv/bin/activate (mac/linux)
pip install -r requirements.txt

# 2) 환경변수
copy .env.example .env          # (Windows)  /  cp .env.example .env
#  -> .env 에 KAKAO_JS_KEY 를 넣으면 지도가 뜹니다(없어도 앱은 동작).

# 3) 실행
uvicorn app.main:app --reload
#  http://127.0.0.1:8000  (목록+지도) / http://127.0.0.1:8000/docs (API 문서)
```

처음 실행 시 테스트 음식점 4곳이 자동 시드됩니다.

## 테스트

```bash
pytest -q          # API/페이지 스모크 테스트 7개
```

## 카카오맵 키 (지도 표시에 필요)

1. https://developers.kakao.com 에서 앱 생성
2. **JavaScript 키** → `.env` 의 `KAKAO_JS_KEY`
3. (선택) **REST API 키** → `KAKAO_REST_KEY` → 좌표 정밀 보정: `python -m scripts.geocode`
4. 플랫폼 > 웹에 사이트 도메인 등록(로컬: `http://localhost:8000`)

## 프로덕션 유사 실행 (Docker + PostgreSQL)

```bash
docker compose up --build       # http://localhost:8000 , Postgres 포함
```

## 배포 (네이버 클라우드)

`main` 브랜치에 push → GitHub Actions가 이미지 빌드 → NCP Container Registry →
NCP Server(VM)에서 재기동. DB는 NCP Cloud DB for PostgreSQL.
필요한 NCP 콘솔 준비물과 GitHub Secrets 목록은
[`docs/decisions/0007`](docs/decisions/0007-네이버클라우드-배포.md) 참고.

## 주요 엔드포인트

| 경로 | 설명 |
|------|------|
| `GET /` | 음식점 목록 + 지도 |
| `GET /restaurants/{id}` | 상세 + 지도 + 리뷰 |
| `POST /restaurants/{id}/reviews` | 리뷰 작성(폼) |
| `GET /api/restaurants` | 음식점 목록(JSON) |
| `GET /api/restaurants/{id}/reviews` | 리뷰 목록(JSON) |
| `POST /api/restaurants/{id}/reviews` | 리뷰 작성(JSON) |
| `GET /docs` | 자동 생성 API 문서 |
| `GET /healthz` | 헬스체크 |

## 라이선스
데모/학습용.
