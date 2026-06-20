# 아키텍처 개요

## 한눈에
```
                  ┌─────────────────────────────────────────┐
   브라우저  ───▶ │  FastAPI (Uvicorn)                        │
   (카카오맵 JS)  │   ├─ pages 라우터  : Jinja2 SSR (/ , /restaurants/{id})
                  │   ├─ api 라우터    : REST JSON (/api/..., /docs)
                  │   └─ /healthz                              │
                  │            │ SQLAlchemy ORM                 │
                  └────────────┼──────────────────────────────┘
                               ▼
            로컬: SQLite   /   프로덕션: PostgreSQL (NCP Cloud DB)
                        (DATABASE_URL 로 전환)
```

## 디렉터리
```
app/
  main.py          앱 생성 · lifespan(테이블 생성+시드) · 라우터 등록 · /healthz
  config.py        환경변수 설정 (pydantic-settings)
  database.py      엔진/세션 · URL 정규화(postgres:// → postgresql+psycopg://)
  models.py        Restaurant, Review (1:N), 평균별점=계산 프로퍼티
  schemas.py       Pydantic 입출력 스키마 (별점 1~5 검증 등)
  crud.py          DB 접근 로직 (라우터와 분리)
  seed.py          테스트 음식점 4곳 + 샘플 리뷰
  routers/
    pages.py       HTML 페이지 (지도 마커 JSON 주입)
    api.py         REST API
  templates/       base / index(목록+지도) / detail(상세+지도+리뷰)
  static/css/      스타일
scripts/geocode.py 카카오 REST API로 좌표 정밀 보정
tests/test_api.py  API/페이지 스모크 테스트 (7개)
docs/              의사결정 보고서(ADR) + 이 문서 + 프롬프트 가이드
Dockerfile · docker-compose.yml · .github/workflows/  배포
```

## 요청 흐름 (목록 페이지)
1. `GET /` → `pages.index` → `crud.list_restaurants(db)`
2. 음식점 목록을 카드로 렌더 + 마커 좌표를 `markers_json`으로 템플릿에 주입
3. 브라우저가 카카오 JS SDK 로드 → 마커 표시, 좌표 없으면 주소로 지오코딩 폴백

## 설정 (환경변수)
| 변수 | 용도 | 로컬 기본 |
|------|------|-----------|
| `DATABASE_URL` | DB 연결 | `sqlite:///./dev.db` |
| `KAKAO_JS_KEY` | 지도 SDK | (없으면 지도 비활성) |
| `KAKAO_REST_KEY` | 지오코딩 스크립트 | (선택) |
| `SEED_ON_STARTUP` | 시작 시 시드 | `true` |

## 배포
GitHub push → Actions가 이미지 빌드 → NCP Container Registry → NCP Server에서 재기동.
자세한 내용은 [decisions/0007](decisions/0007-네이버클라우드-배포.md).
