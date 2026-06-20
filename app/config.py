"""애플리케이션 설정. 환경변수(.env)로 주입한다.

왜 pydantic-settings 인가: 타입 검증 + .env 자동 로드 + 환경변수 우선순위를
공짜로 얻는다. 12-factor 방식(설정은 환경에서 주입)으로 로컬/프로덕션을
코드 변경 없이 전환하기 위함. 자세한 근거는 docs/decisions/0002 참고.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "맛집 리뷰"

    # 기본값은 SQLite. 프로덕션에선 DATABASE_URL 환경변수로 PostgreSQL 주입.
    database_url: str = "sqlite:///./dev.db"

    # 카카오맵 키 (없으면 지도 대신 안내 문구가 뜨도록 graceful degradation)
    kakao_js_key: str = ""
    kakao_rest_key: str = ""

    # 시작 시 테스트 데이터 자동 시드
    seed_on_startup: bool = True


settings = Settings()
