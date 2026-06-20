"""DB 엔진/세션. SQLAlchemy ORM 한 벌로 SQLite(로컬)·PostgreSQL(프로덕션) 모두 지원.

근거: docs/decisions/0003 참고.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from .config import settings


def _normalize_db_url(url: str) -> str:
    """클라우드 제공자(NCP/Heroku 등)는 'postgres://' 스킴을 주지만
    SQLAlchemy + psycopg v3 는 'postgresql+psycopg://' 를 요구한다. 자동 변환."""
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


DATABASE_URL = _normalize_db_url(settings.database_url)

# SQLite 는 단일 스레드 기본값이라 FastAPI(멀티스레드)에서 쓰려면 옵션 필요.
connect_args = (
    {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI 의존성. 요청마다 세션을 열고 끝나면 닫는다."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
