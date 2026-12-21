import os

from fastapi import FastAPI


def create_app() -> FastAPI:
    # Enable the schema and docs only on explicit request.
    docs = os.getenv("ENABLE_DOCS") == "1"
    api = FastAPI(
        title="FastAPI",
        openapi_url="/openapi.json" if docs else None,
        docs_url="/docs" if docs else None,
        redoc_url=None,
    )

    @api.get("/", include_in_schema=False)
    async def root() -> dict[str, str]:
        return {"service": os.getenv("SERVICE_NAME", "fastapi")}

    @api.get("/health", include_in_schema=False)
    async def health() -> dict[str, bool]:
        return {"ok": True}

    return api


app = create_app()
