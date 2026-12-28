# Build from the repository root so knowledge/ is in the build context:
#   docker build -f backend/Dockerfile -t my-ai-portfolio-backend .
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app/backend

COPY backend/requirements.txt .
RUN pip install -r requirements.txt \
    && playwright install --with-deps chromium

COPY backend/ .
COPY knowledge/ /app/knowledge/

ENV CHROMA_PATH=/tmp/chroma_db \
    AUTO_INDEX_ON_STARTUP=true

# Cloud Run sets $PORT; default to 8080 elsewhere
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
