FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
COPY api/ api/
COPY pipeline/ pipeline/
COPY warehouse/ warehouse/
COPY config/ config/

RUN uv sync --frozen --no-dev --extra api --extra report

RUN useradd --uid 10001 --create-home --shell /bin/bash appuser \
    && mkdir -p /data \
    && chown -R appuser:appuser /data /app

ENV COMPETE_API_HOST=0.0.0.0 \
    COMPETE_API_PORT=8000 \
    COMPETE_DATA_DIR=/data \
    COMPETE_DUCKDB_PATH=/data/compete.duckdb \
    COMPETE_LLM_PROVIDER=mock \
    COMPETE_EMBED_PROVIDER=hashing

USER appuser

EXPOSE 8000

CMD ["uv", "run", "--no-sync", "compete-api"]
