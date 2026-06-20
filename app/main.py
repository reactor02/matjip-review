"""FastAPI 진입점. 앱 생성 + 테이블 생성 + 시드 + 라우터 등록."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from . import seed
from .config import settings
from .database import Base, SessionLocal, engine
from .routers import api, pages

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 앱 시작 시: 테이블 생성(없으면) + 테스트 데이터 시드(비어있으면)
    Base.metadata.create_all(bind=engine)
    if settings.seed_on_startup:
        db = SessionLocal()
        try:
            n = seed.seed_if_empty(db)
            if n:
                print(f"[seed] 테스트 음식점 {n}곳을 시드했습니다.")
        finally:
            db.close()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(pages.router)
app.include_router(api.router)


@app.get("/healthz", include_in_schema=False)
def healthz():
    """배포 헬스체크용 엔드포인트(NCP 로드밸런서/모니터링)."""
    return {"status": "ok"}
