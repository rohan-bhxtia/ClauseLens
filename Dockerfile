# ClauseLens API (FastAPI). Build from the repo root.
FROM python:3.12-slim-trixie

# uv, pinned to a version (uv's Docker guide recommends pinning).
COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /uvx /bin/

# Shared libraries that Docling's image/PDF packages load at runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_NO_DEV=1 \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Layer 1: dependencies only. Cached until pyproject.toml or uv.lock change.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-install-project

# Layer 2: the code. This changes most often.
COPY src ./src
RUN uv sync --locked

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000
CMD ["uvicorn", "clauselens.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
