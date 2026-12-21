FROM python:3.13-slim-bookworm AS build
WORKDIR /srv
COPY pyproject.toml uv.lock ./
RUN pip install --disable-pip-version-check --no-cache-dir uv==0.11.8 \
    && uv sync --locked --no-dev --no-install-project --no-cache

FROM python:3.13-slim-bookworm
WORKDIR /srv
ENV PATH="/srv/.venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
COPY --from=build /srv/.venv /srv/.venv
COPY app/ ./app/
USER 10001:10001
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-server-header", "--timeout-graceful-shutdown", "20"]
