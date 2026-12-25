# Build context: business-os/
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/shared:/app/chief-of-staff

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY shared/pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir "fastapi>=0.115,<1.0" "httpx>=0.27,<1.0" "pydantic>=2.9,<3.0" "psycopg[binary]>=3.2,<4.0" "sqlalchemy>=2.0,<3.0" "redis>=5.2,<6.0" "qdrant-client>=1.12,<2.0" "uvicorn>=0.32,<1.0"

COPY shared/integrations /app/shared/integrations
COPY shared/knowledge /app/shared/knowledge
COPY shared/events /app/shared/events
COPY chief-of-staff /app/chief-of-staff

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"

CMD ["uvicorn", "app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]