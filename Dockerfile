# 프로덕션 이미지. 로컬은 3.14를 쓰지만, 모든 휠이 안정적으로 제공되는
# 3.12-slim 을 컨테이너 기준으로 고정한다(재현성·안정성).
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PORT=8000

WORKDIR /app

# 의존성 레이어를 먼저 캐시 (코드만 바뀌면 재설치 안 함)
COPY requirements.txt requirements-prod.txt ./
RUN pip install --no-cache-dir -r requirements-prod.txt

COPY app ./app

EXPOSE 8000

# NCP/플랫폼이 주입하는 PORT 환경변수를 따른다(없으면 8000)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
