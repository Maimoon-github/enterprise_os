# Build context: business-os/shared/
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/platform

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY pyproject.toml /app/pyproject.toml
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir "fastapi>=0.115,<1.0" "httpx>=0.27,<1.0" "psycopg[binary]>=3.2,<4.0" "pydantic>=2.9,<3.0" "sqlalchemy>=2.0,<3.0" "uvicorn>=0.32,<1.0"

COPY integrations/__init__.py /app/integrations/__init__.py
COPY integrations/schemas /app/integrations/schemas
COPY platform/platform_sim /app/platform/platform_sim

RUN chown -R appuser:appuser /app
USER appuser

EXPOSE 8010

HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8010/health', timeout=2)"

CMD ["uvicorn", "platform_sim.simulator:create_app", "--factory", "--host", "0.0.0.0", "--port", "8010", "--workers", "1", "--timeout-keep-alive", "5", "--limit-concurrency", "64"]
