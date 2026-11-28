FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN useradd -m -u 1000 appuser && mkdir -p /app/data && chown -R appuser:appuser /app

COPY pyproject.toml .
RUN uv sync --no-install-project --no-dev

COPY --chown=appuser:appuser src/ ./src/

ENV PYTHONPATH=/app/src

USER appuser

EXPOSE 8000

CMD ["uv", "run", "--no-dev", "--no-sync", "-m", "sshpuppet"]
