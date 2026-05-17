FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
COPY src/ src/
COPY fixtures/ fixtures/

RUN uv sync --frozen --no-dev

ENTRYPOINT ["uv", "run", "python", "-m", "model_armor_study"]
